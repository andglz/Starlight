from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import ConcertForm
from .models import Concert


class SprintFiveCatalogTests(TestCase):
    def setUp(self):
        future = timezone.now() + timedelta(days=30)
        for number in range(9):
            Concert.objects.create(
                title=f"Noche musical {number}",
                artist="Artista Estelar" if number < 2 else "Otro artista",
                venue="Foro principal",
                city="Tijuana",
                date=future + timedelta(days=number),
                description="Concierto de prueba",
                price=Decimal("450.00"),
                capacity=30,
                visual_theme=Concert.VisualTheme.STARS if number < 3 else Concert.VisualTheme.NOIR,
            )

    def test_search_matches_artist_or_title(self):
        response = self.client.get(reverse("home"), {"q": "Estelar"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Noche musical 0")
        self.assertNotContains(response, "Noche musical 5")

    def test_category_filter_limits_catalog(self):
        response = self.client.get(reverse("home"), {"categoria": Concert.VisualTheme.STARS})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Noche musical 0")
        self.assertNotContains(response, "Noche musical 5")

    def test_search_and_category_can_be_combined(self):
        response = self.client.get(reverse("home"), {
            "q": "Estelar", "categoria": Concert.VisualTheme.STARS
        })
        self.assertContains(response, "Noche musical 0")
        self.assertNotContains(response, "Noche musical 5")

    def test_catalog_has_eight_items_per_page_and_keeps_filters(self):
        response = self.client.get(reverse("home"), {"q": "Noche"})
        self.assertEqual(response.context["page_obj"].paginator.per_page, 8)
        self.assertEqual(response.context["page_obj"].paginator.count, 9)
        self.assertContains(response, "page=2")


class SprintFiveCapacityValidationTests(TestCase):
    def setUp(self):
        self.concert = Concert.objects.create(
            title="Evento con ventas",
            artist="Artista",
            venue="Foro",
            city="Tijuana",
            date=timezone.now() + timedelta(days=30),
            description="Prueba de inventario",
            price=Decimal("300.00"),
            capacity=10,
        )
        User = get_user_model()
        self.user = User.objects.create_user(username="cliente_stock", password="ClaveSegura123")
        from .models import TicketOrder
        TicketOrder.objects.create(
            user=self.user, concert=self.concert, quantity=6, total=Decimal("1800.00")
        )

    def test_capacity_cannot_be_reduced_below_tickets_already_sold(self):
        data = {
            "title": self.concert.title,
            "artist": self.concert.artist,
            "venue": self.concert.venue,
            "city": self.concert.city,
            "date": self.concert.date.strftime("%Y-%m-%dT%H:%M"),
            "description": self.concert.description,
            "price": self.concert.price,
            "capacity": 5,
            "visual_theme": self.concert.visual_theme,
            "image_url": "",
        }
        form = ConcertForm(data=data, instance=self.concert)
        self.assertFalse(form.is_valid())
        self.assertIn("capacity", form.errors)
