from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import DetailView, ListView

from .forms import ProductFilterForm, ReviewForm
from .models import Category, Product, Wishlist


class ProductListView(ListView):
    template_name = "catalog/product_list.html"
    context_object_name = "products"
    paginate_by = 9

    def get_queryset(self):
        self.filter_form = ProductFilterForm(self.request.GET)
        products = Product.objects.filter(is_active=True).select_related("category").annotate(avg_rating=Avg("reviews__rating"))
        if self.filter_form.is_valid():
            q = self.filter_form.cleaned_data.get("q")
            category = self.filter_form.cleaned_data.get("category")
            min_price = self.filter_form.cleaned_data.get("min_price")
            max_price = self.filter_form.cleaned_data.get("max_price")
            sort = self.filter_form.cleaned_data.get("sort")
            if q:
                products = products.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(sku__icontains=q))
            if category:
                products = products.filter(category__slug=category)
            if min_price is not None:
                products = products.filter(price__gte=min_price)
            if max_price is not None:
                products = products.filter(price__lte=max_price)
            if sort == "price_asc":
                products = products.order_by("discount_price", "price")
            elif sort == "price_desc":
                products = products.order_by("-discount_price", "-price")
            elif sort == "rating":
                products = products.order_by("-avg_rating", "-created_at")
        return products

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        context["categories"] = cache.get_or_set("active_categories", Category.objects.filter(is_active=True), 300)
        if self.request.user.is_authenticated:
            context["wishlist_ids"] = set(self.request.user.wishlist_items.values_list("product_id", flat=True))
        return context


class ProductDetailView(DetailView):
    queryset = Product.objects.filter(is_active=True).select_related("category").prefetch_related("images", "reviews__user")
    template_name = "catalog/product_detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object
        context["review_form"] = ReviewForm()
        context["recommendations"] = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
        context["is_wishlisted"] = (
            self.request.user.is_authenticated
            and self.request.user.wishlist_items.filter(product=product).exists()
        )
        return context


class AddReviewView(LoginRequiredMixin, View):
    def post(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)
        form = ReviewForm(request.POST)
        if form.is_valid():
            product.reviews.update_or_create(
                user=request.user,
                defaults={"rating": form.cleaned_data["rating"], "comment": form.cleaned_data["comment"]},
            )
            messages.success(request, "Thanks for reviewing this product.")
        else:
            messages.error(request, "Please fix the review form.")
        return redirect(product)


class WishlistView(LoginRequiredMixin, ListView):
    template_name = "catalog/wishlist.html"
    context_object_name = "wishlist_items"

    def get_queryset(self):
        return self.request.user.wishlist_items.select_related("product", "product__category")


class ToggleWishlistView(LoginRequiredMixin, View):
    def post(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)
        item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
        if created:
            messages.success(request, "Added to wishlist.")
        else:
            item.delete()
            messages.info(request, "Removed from wishlist.")
        return redirect(request.POST.get("next") or product)
