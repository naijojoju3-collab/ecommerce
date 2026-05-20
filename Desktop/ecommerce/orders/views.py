from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from cart.services import cart_summary, clear_cart
from coupons.models import Coupon

from .forms import CheckoutForm
from .models import Order, OrderItem


@login_required
def checkout(request):
    summary = cart_summary(request)
    if not summary["items"]:
        messages.info(request, "Your cart is empty.")
        return redirect("catalog:product_list")

    form = CheckoutForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        for item in summary["items"]:
            product = item["product"]
            if product.stock < item["quantity"]:
                messages.error(request, f"Only {product.stock} units of {product.name} are available.")
                return render(request, "orders/checkout.html", {"form": form, **summary})
        with transaction.atomic():
            order = form.save(commit=False)
            order.user = request.user
            saved_address = form.cleaned_data.get("saved_address")
            if saved_address:
                order.shipping_address = saved_address
                order.full_name = saved_address.full_name
                order.phone = saved_address.phone
                order.address = saved_address.one_line
                order.city = saved_address.city
                order.state = saved_address.state
                order.postal_code = saved_address.postal_code
            code = form.cleaned_data.get("coupon_code")
            if code:
                coupon = Coupon.objects.filter(code__iexact=code).first()
                if coupon and coupon.is_valid():
                    order.coupon = coupon
                else:
                    messages.error(request, "Coupon is invalid or expired.")
                    return render(request, "orders/checkout.html", {"form": form, **summary})
            order.save()
            for item in summary["items"]:
                product = item["product"]
                quantity = item["quantity"]
                locked = product.__class__.objects.select_for_update().get(pk=product.pk)
                if locked.stock < quantity:
                    messages.error(request, f"Only {locked.stock} units of {locked.name} are available.")
                    transaction.set_rollback(True)
                    return render(request, "orders/checkout.html", {"form": form, **summary})
                locked.stock -= quantity
                locked.save(update_fields=["stock"])
                OrderItem.objects.create(
                    order=order,
                    product=locked,
                    product_name=locked.name,
                    unit_price=locked.selling_price,
                    quantity=quantity,
                )
            order.calculate_totals()
            clear_cart(request)
        send_mail(
            subject=f"Order #{order.pk} confirmation",
            message=f"Thanks for your order. Total: {order.total}",
            from_email=None,
            recipient_list=[order.email],
            fail_silently=True,
        )
        messages.success(request, "Order created. Choose a demo payment option.")
        if order.payment_method == "cod":
            return redirect(order)
        return redirect(f"{reverse('payments:start', kwargs={'order_id': order.pk})}?provider={order.payment_method}")

    return render(request, "orders/checkout.html", {"form": form, **summary})


@login_required
def detail(request, pk):
    order = get_object_or_404(request.user.orders.prefetch_related("items__product"), pk=pk)
    return render(request, "orders/detail.html", {"order": order})


@login_required
def list_orders(request):
    return render(request, "orders/list.html", {"orders": request.user.orders.all()})

# Create your views here.
