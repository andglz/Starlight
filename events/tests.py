from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Cart, CartItem, Concert


class SprintFourCartTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="alumno1", password="ClaveSegura123")
        self.other_user = User.objects.create_user(username="alumno2", password="ClaveSegura123")
        self.concert = Concert.objects.create(
            title="Noche de prueba", artist="Artista", venue="Foro", city="Tijuana",
            date=timezone.now() + timedelta(days=30), description="Evento de prueba",
            price=Decimal("500.00"), capacity=20,
        )

    def test_add_to_cart_and_increment_quantity(self):
        self.client.login(username="alumno1", password="ClaveSegura123")
        url = reverse("cart_add", args=[self.concert.pk])
        self.client.post(url)
        self.client.post(url)
        cart = Cart.objects.get(user=self.user)
        item = cart.items.get(concert=self.concert)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.unit_price, Decimal("500.00"))

    def test_user_cannot_change_another_users_cart_item(self):
        cart = Cart.objects.create(user=self.user)
        item = CartItem.objects.create(cart=cart, concert=self.concert, quantity=1, unit_price=self.concert.price)
        self.client.login(username="alumno2", password="ClaveSegura123")
        response = self.client.post(reverse("cart_remove", args=[item.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(CartItem.objects.filter(pk=item.pk).exists())

    def test_cart_requires_login(self):
        response = self.client.get(reverse("cart_detail"))
        self.assertEqual(response.status_code, 302)


    def test_update_quantity_recalculates_subtotal_from_saved_price(self):
        self.client.login(username="alumno1", password="ClaveSegura123")
        self.client.post(reverse("cart_add", args=[self.concert.pk]))
        item = CartItem.objects.get(cart__user=self.user, concert=self.concert)
        self.concert.price = Decimal("900.00")
        self.concert.save(update_fields=["price"])
        self.client.post(reverse("cart_update", args=[item.pk]), {"quantity": 3})
        item.refresh_from_db()
        self.assertEqual(item.unit_price, Decimal("500.00"))
        self.assertEqual(item.subtotal, Decimal("1500.00"))

    def test_remove_item_from_own_cart(self):
        cart = Cart.objects.create(user=self.user)
        item = CartItem.objects.create(cart=cart, concert=self.concert, quantity=1, unit_price=self.concert.price)
        self.client.login(username="alumno1", password="ClaveSegura123")
        self.client.post(reverse("cart_remove", args=[item.pk]))
        self.assertFalse(CartItem.objects.filter(pk=item.pk).exists())

    def test_get_request_cannot_mutate_cart(self):
        self.client.login(username="alumno1", password="ClaveSegura123")
        response = self.client.get(reverse("cart_add", args=[self.concert.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertFalse(Cart.objects.filter(user=self.user).exists())

    def test_quantity_cannot_exceed_available_tickets(self):
        self.concert.capacity = 2
        self.concert.save(update_fields=["capacity"])
        cart = Cart.objects.create(user=self.user)
        item = CartItem.objects.create(cart=cart, concert=self.concert, quantity=1, unit_price=self.concert.price)
        self.client.login(username="alumno1", password="ClaveSegura123")
        self.client.post(reverse("cart_update", args=[item.pk]), {"quantity": 3})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 1)

    def test_quantity_must_be_positive(self):
        cart = Cart.objects.create(user=self.user)
        item = CartItem.objects.create(cart=cart, concert=self.concert, quantity=1, unit_price=self.concert.price)
        self.client.login(username="alumno1", password="ClaveSegura123")
        self.client.post(reverse("cart_update", args=[item.pk]), {"quantity": 0})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 1)


class EventDateFilterTests(TestCase):
    def setUp(self):
        self.day = timezone.localdate() + timedelta(days=40)
        for offset, title in [(0, "Concierto uno"), (2, "Concierto dos"), (5, "Concierto fuera")]:
            Concert.objects.create(
                title=title, artist="Artista", venue="Foro", city="Tijuana",
                date=timezone.make_aware(timezone.datetime.combine(self.day + timedelta(days=offset), timezone.datetime.min.time())),
                description="Evento de prueba", price=Decimal("300.00"), capacity=10,
            )

    def test_date_range_only_shows_events_inside_selected_days(self):
        response = self.client.get(reverse("home"), {
            "desde": self.day.isoformat(), "hasta": (self.day + timedelta(days=2)).isoformat()
        })
        self.assertContains(response, "Concierto uno")
        self.assertContains(response, "Concierto dos")
        self.assertNotContains(response, "Concierto fuera")


class CartCheckoutFlowTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User
        from django.utils import timezone
        from datetime import timedelta
        from decimal import Decimal
        from .models import Concert, Cart, CartItem
        self.user = User.objects.create_user(username="checkout_test", password="test-pass-123")
        self.concert = Concert.objects.create(
            title="Concierto de prueba", artist="Artista", venue="Foro", city="Tijuana",
            date=timezone.now() + timedelta(days=30), description="Prueba",
            price=Decimal("500.00"), capacity=20,
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, concert=self.concert, quantity=2, unit_price=Decimal("500.00"))

    def test_checkout_creates_receipt_and_clears_cart(self):
        self.client.login(username="checkout_test", password="test-pass-123")
        response = self.client.post("/carrito/finalizar/", {
            "buyer_name": "Persona de prueba", "buyer_email": "prueba@example.com", "buyer_phone": "",
        })
        self.assertEqual(response.status_code, 302)
        from .models import Checkout, TicketOrder
        checkout = Checkout.objects.get(user=self.user)
        self.assertEqual(TicketOrder.objects.filter(checkout=checkout).count(), 1)
        self.assertEqual(checkout.total, Decimal("1000.00"))
        self.assertEqual(self.cart.items.count(), 0)
        receipt = self.client.get(f"/compra/{checkout.reference}/comprobante/")
        self.assertEqual(receipt.status_code, 200)
