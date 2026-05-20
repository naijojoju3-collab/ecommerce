from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from catalog.models import Product
from orders.models import Order


@method_decorator(staff_member_required, name="dispatch")
class SalesDashboardView(TemplateView):
    template_name = "core/admin_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        paid_orders = Order.objects.exclude(status=Order.STATUS_CANCELLED)
        context.update(
            {
                "total_orders": paid_orders.count(),
                "total_revenue": paid_orders.aggregate(total=Sum("total"))["total"] or 0,
                "low_stock_products": Product.objects.filter(stock__lte=5, is_active=True).order_by("stock")[:10],
                "recent_orders": Order.objects.select_related("user").order_by("-created_at")[:10],
                "status_counts": paid_orders.values("status").annotate(count=Count("id")).order_by("status"),
            }
        )
        return context
