from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order

from .models import Payment


@login_required
def start(request, order_id):
    order = get_object_or_404(request.user.orders, pk=order_id)
    provider = request.GET.get("provider", Payment.PROVIDER_RAZORPAY)
    payment, _ = Payment.objects.get_or_create(
        order=order,
        defaults={"provider": provider, "amount": order.total, "provider_reference": f"demo-{order.pk}"},
    )
    return render(request, "payments/start.html", {"order": order, "payment": payment})


@login_required
def success(request, order_id):
    order = get_object_or_404(request.user.orders, pk=order_id)
    payment = order.payment
    payment.status = Payment.STATUS_SUCCESS
    payment.save(update_fields=["status"])
    order.status = Order.STATUS_PAID
    order.save(update_fields=["status"])
    messages.success(request, "Payment successful.")
    return redirect(order)


@login_required
def failure(request, order_id):
    order = get_object_or_404(request.user.orders, pk=order_id)
    payment = order.payment
    payment.status = Payment.STATUS_FAILED
    payment.save(update_fields=["status"])
    messages.error(request, "Payment failed. You can retry from this page.")
    return redirect("payments:start", order_id=order.pk)

# Create your views here.
