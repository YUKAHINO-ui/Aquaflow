from django import forms
from .models import Payment
class OrderForm(forms.Form):
    product = forms.ModelChoiceField(queryset=None)
    quantity = forms.IntegerField(min_value=1, initial=1)
    order_type = forms.ChoiceField(choices=[("PICKUP", "Pickup"), ("DELIVERY", "Delivery")])
    delivery_address = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
    def __init__(self, *args, **kwargs):
        from products.models import Product
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.filter(is_active=True)
class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["amount", "method", "reference_number"]
