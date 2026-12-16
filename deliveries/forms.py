from django import forms
from django.contrib.auth import get_user_model

from orders.models import Order


class DeliveryAssignmentForm(forms.Form):
    order = forms.ModelChoiceField(
        queryset=Order.objects.none(),
        label="Delivery order",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    assigned_to = forms.ModelChoiceField(
        queryset=get_user_model().objects.none(),
        label="Delivery rider",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["order"].queryset = (
            Order.objects.filter(order_type="DELIVERY", status__in=("READY", "OUT"))
            .select_related("customer")
            .order_by("-created_at")
        )
        self.fields["order"].label_from_instance = lambda order: (
            f"Order #{order.pk} - "
            f"{order.customer.get_full_name() or order.customer.username}"
        )
        self.fields["assigned_to"].queryset = get_user_model().objects.filter(
            role="DELIVERY_MAN", is_active=True
        ).order_by("username")
