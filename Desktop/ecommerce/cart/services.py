from decimal import Decimal

from catalog.models import Product

SESSION_CART_KEY = "cart"


def _session_cart(request):
    return request.session.setdefault(SESSION_CART_KEY, {})


def add_to_cart(request, product_id, quantity=1):
    product = Product.objects.get(pk=product_id, is_active=True)
    quantity = max(1, int(quantity))
    if request.user.is_authenticated:
        item, created = request.user.cart_items.get_or_create(product=product, defaults={"quantity": 0})
        item.quantity = min(product.stock, item.quantity + quantity)
        item.save()
        return item.quantity

    cart = _session_cart(request)
    key = str(product_id)
    cart[key] = min(product.stock, int(cart.get(key, 0)) + quantity)
    request.session.modified = True
    return cart[key]


def update_cart(request, product_id, quantity):
    quantity = max(0, int(quantity))
    if request.user.is_authenticated:
        request.user.cart_items.filter(product_id=product_id).delete() if quantity == 0 else None
        if quantity:
            product = Product.objects.get(pk=product_id, is_active=True)
            item, _ = request.user.cart_items.get_or_create(product=product)
            item.quantity = min(product.stock, quantity)
            item.save()
        return

    cart = _session_cart(request)
    key = str(product_id)
    if quantity:
        product = Product.objects.get(pk=product_id, is_active=True)
        cart[key] = min(product.stock, quantity)
    else:
        cart.pop(key, None)
    request.session.modified = True


def cart_items(request):
    if request.user.is_authenticated:
        for item in request.user.cart_items.select_related("product"):
            yield {"product": item.product, "quantity": item.quantity, "line_total": item.line_total}
        return

    cart = _session_cart(request)
    products = Product.objects.filter(id__in=cart.keys(), is_active=True)
    for product in products:
        quantity = int(cart.get(str(product.id), 0))
        yield {"product": product, "quantity": quantity, "line_total": product.selling_price * quantity}


def cart_summary(request):
    items = list(cart_items(request))
    subtotal = sum((item["line_total"] for item in items), Decimal("0.00"))
    count = sum(item["quantity"] for item in items)
    return {"items": items, "subtotal": subtotal, "count": count}


def clear_cart(request):
    if request.user.is_authenticated:
        request.user.cart_items.all().delete()
    else:
        request.session[SESSION_CART_KEY] = {}
        request.session.modified = True
