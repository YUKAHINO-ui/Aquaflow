from django import forms
from .models import Product
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "description", "size_liters", "price", "is_active"]
