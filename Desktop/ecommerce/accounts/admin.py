from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Address, User


class AddressInline(admin.TabularInline):
    model = Address
    extra = 0


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (("Commerce", {"fields": ("phone",)}),)
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (("Contact", {"fields": ("email", "phone")}),)
    list_display = ("username", "email", "first_name", "last_name", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name")
    inlines = [AddressInline]


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "city", "postal_code", "is_default")
    list_filter = ("city", "is_default")
    search_fields = ("full_name", "phone", "line1", "city", "postal_code")
