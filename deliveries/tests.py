from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from orders.models import Order, Payment
from products.models import Product
from .models import Delivery, OrderNotification


class DeliveryPaymentTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.customer = user_model.objects.create_user(
            username="customer", password="test-password", role="CUSTOMER"
        )
        self.driver = user_model.objects.create_user(
            username="driver", password="test-password", role="DELIVERY_MAN"
        )
        self.staff = user_model.objects.create_user(
            username="staff", password="test-password", role="STAFF"
        )
        self.admin = user_model.objects.create_user(
            username="admin", password="test-password", role="ADMIN"
        )
        product = Product.objects.create(name="Water", price="25.00")
        self.order = Order.objects.create(
            customer=self.customer,
            order_type="DELIVERY",
            status="OUT",
            total="25.00",
        )
        self.order.items.create(
            product=product,
            quantity=1,
            unit_price="25.00",
            subtotal="25.00",
        )
        Delivery.objects.create(order=self.order, assigned_to=self.driver)
        self.client.force_login(self.driver)

    def test_driver_collects_payment_then_delivers_and_notifies_recipients(self):
        payment_response = self.client.post(
            reverse("accept_delivery_payment", args=[self.order.pk]),
        )
        self.assertRedirects(payment_response, reverse("delivery_list"))
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, "PAID")
        payment = Payment.objects.get(order=self.order)
        self.assertEqual(payment.amount, self.order.total)
        self.assertEqual(payment.method, "CASH")
        self.assertEqual(payment.received_by, self.driver)

        delivery_response = self.client.post(
            reverse("mark_delivered", args=[self.order.pk])
        )
        self.assertRedirects(delivery_response, reverse("delivery_list"))
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "DELIVERED")
        recipients = set(
            OrderNotification.objects.filter(order=self.order).values_list(
                "recipient_id", flat=True
            )
        )
        self.assertSetEqual(
            recipients, {self.customer.pk, self.staff.pk, self.admin.pk}
        )

        self.client.force_login(self.customer)
        notification_response = self.client.get(reverse("notification_list"))
        self.assertContains(notification_response, f"Order #{self.order.pk} has been delivered.")
        self.assertEqual(notification_response.context["unread_notification_count"], 1)
        read_response = self.client.post(
            reverse("notification_list"), {"action": "mark_all_read"}
        )
        self.assertRedirects(read_response, reverse("notification_list"))
        self.assertEqual(
            OrderNotification.objects.filter(recipient=self.customer, is_read=False).count(),
            0,
        )

    def test_driver_cannot_mark_unpaid_order_delivered(self):
        response = self.client.post(reverse("mark_delivered", args=[self.order.pk]))

        self.assertRedirects(response, reverse("delivery_list"))
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "OUT")
        self.assertFalse(OrderNotification.objects.filter(order=self.order).exists())

    def test_accepting_payment_records_only_the_remaining_balance(self):
        Payment.objects.create(
            order=self.order,
            amount="10.00",
            method="CASH",
            received_by=self.staff,
        )
        self.order.payment_status = "PARTIAL"
        self.order.save(update_fields=["payment_status", "updated_at"])

        response = self.client.post(
            reverse("accept_delivery_payment", args=[self.order.pk])
        )

        self.assertRedirects(response, reverse("delivery_list"))
        self.assertEqual(
            Payment.objects.filter(order=self.order).order_by("id").last().amount,
            Decimal("15.00"),
        )
        self.assertEqual(Payment.objects.filter(order=self.order).count(), 2)
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, "PAID")

    def test_get_request_does_not_record_payment(self):
        response = self.client.get(
            reverse("accept_delivery_payment", args=[self.order.pk])
        )

        self.assertRedirects(response, reverse("delivery_list"))
        self.assertFalse(Payment.objects.filter(order=self.order).exists())

    def test_delivery_dashboard_shows_assigned_order(self):
        response = self.client.get(reverse("dashboard"))

        self.assertContains(response, f"#{self.order.pk}")
        self.assertContains(response, "View deliveries")
        self.assertNotContains(response, 'href="/orders/"')

    def test_staff_and_admin_dashboards_show_sales_and_daily_income(self):
        Payment.objects.create(
            order=self.order,
            amount="25.00",
            method="CASH",
            received_by=self.driver,
        )
        self.order.payment_status = "PAID"
        self.order.save(update_fields=["payment_status", "updated_at"])

        for user in (self.staff, self.admin):
            self.client.force_login(user)
            response = self.client.get(reverse("dashboard"))
            self.assertContains(response, "Paid orders today")
            self.assertContains(response, "Income received today")
            self.assertContains(response, "₱25.00")

    def test_driver_cannot_accept_payment_for_an_unassigned_order(self):
        other_driver = get_user_model().objects.create_user(
            username="other-driver", password="test-password", role="DELIVERY_MAN"
        )
        Delivery.objects.filter(order=self.order).update(assigned_to=other_driver)

        response = self.client.post(
            reverse("accept_delivery_payment", args=[self.order.pk]),
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Payment.objects.filter(order=self.order).exists())

    def test_staff_can_assign_a_rider_to_a_ready_delivery_order(self):
        rider = get_user_model().objects.create_user(
            username="new-rider", password="test-password", role="DELIVERY_MAN"
        )
        self.order.status = "READY"
        self.order.save(update_fields=["status", "updated_at"])
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("assign_delivery"),
            {"order": self.order.pk, "assigned_to": rider.pk},
        )

        self.assertRedirects(response, reverse("delivery_list"))
        self.assertEqual(
            Delivery.objects.get(order=self.order).assigned_to_id, rider.pk
        )
        notification = OrderNotification.objects.get(
            order=self.order,
            recipient=rider,
            event=OrderNotification.EVENT_ORDER_ASSIGNED,
        )
        self.assertIn(f"#{self.order.pk}", notification.message)

        self.client.post(
            reverse("assign_delivery"),
            {"order": self.order.pk, "assigned_to": rider.pk},
        )
        self.assertEqual(
            OrderNotification.objects.filter(
                order=self.order,
                recipient=rider,
                event=OrderNotification.EVENT_ORDER_ASSIGNED,
            ).count(),
            1,
        )
        self.client.force_login(rider)
        rider_notifications = self.client.get(reverse("notification_list"))
        self.assertContains(rider_notifications, notification.message)
        self.assertContains(
            rider_notifications,
            f'href="{reverse("delivery_list")}" class="small">View delivery</a>',
        )

    def test_staff_assignment_creates_delivery_for_ready_order(self):
        rider = get_user_model().objects.create_user(
            username="new-rider", password="test-password", role="DELIVERY_MAN"
        )
        self.order.status = "READY"
        self.order.save(update_fields=["status", "updated_at"])
        Delivery.objects.filter(order=self.order).delete()
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("assign_delivery"),
            {"order": self.order.pk, "assigned_to": rider.pk},
        )

        self.assertRedirects(response, reverse("delivery_list"))
        self.assertEqual(
            Delivery.objects.get(order=self.order).assigned_to_id, rider.pk
        )
        self.assertEqual(
            OrderNotification.objects.filter(
                order=self.order,
                recipient=rider,
                event=OrderNotification.EVENT_ORDER_ASSIGNED,
            ).count(),
            1,
        )
