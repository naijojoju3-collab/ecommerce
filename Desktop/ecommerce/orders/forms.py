from django import forms

from accounts.models import Address
from .models import Order


class CheckoutForm(forms.ModelForm):
    coupon_code = forms.CharField(required=False)
    saved_address = forms.ModelChoiceField(queryset=Address.objects.none(), required=False)

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            self.fields["saved_address"].queryset = user.addresses.all()

    class Meta:
        model = Order
        fields = [
            "saved_address",
            "full_name",
            "email",
            "phone",
            "address",
            "city",
            "state",
            "postal_code",
            "payment_method",
            "coupon_code",
        ]

    def clean(self):
        cleaned = super().clean()
        saved_address = cleaned.get("saved_address")
        if saved_address:
            cleaned["full_name"] = saved_address.full_name
            cleaned["phone"] = saved_address.phone
            cleaned["address"] = saved_address.one_line
            cleaned["city"] = saved_address.city
            cleaned["state"] = saved_address.state
            cleaned["postal_code"] = saved_address.postal_code
        return cleaned
