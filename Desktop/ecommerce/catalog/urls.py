from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.ProductListView.as_view(), name="product_list"),
    path("wishlist/", views.WishlistView.as_view(), name="wishlist"),
    path("products/<slug:slug>/", views.ProductDetailView.as_view(), name="product_detail"),
    path("products/<slug:slug>/review/", views.AddReviewView.as_view(), name="add_review"),
    path("products/<slug:slug>/wishlist/", views.ToggleWishlistView.as_view(), name="toggle_wishlist"),
]
