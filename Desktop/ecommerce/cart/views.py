from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .services import add_to_cart, cart_summary, update_cart


def detail(request):
    return render(request, "cart/detail.html", cart_summary(request))


@require_POST
def add(request):
    quantity = request.POST.get("quantity", 1)
    product_id = request.POST["product_id"]
    add_to_cart(request, product_id, quantity)
    summary = cart_summary(request)
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "count": summary["count"], "subtotal": str(summary["subtotal"])})
    messages.success(request, "Added to cart.")
    return redirect("cart:detail")


@require_POST
def update(request):
    update_cart(request, request.POST["product_id"], request.POST.get("quantity", 1))
    summary = cart_summary(request)
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "count": summary["count"], "subtotal": str(summary["subtotal"])})
    return redirect("cart:detail")

# Create your views here.
