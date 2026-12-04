from decimal import Decimal
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

class Concert(models.Model):
    class VisualTheme(models.TextChoices):
        STARS = "stars", "TOMBOCHIO · Stars"
        EDITORIAL = "editorial", "Edición Especial · Editorial"
        HERITAGE = "heritage", "Herencia de Grandes · Clásico dorado"
        REGIONAL = "regional", "Cornelio Vega · Regional moderno"
        NOIR = "noir", "Noir · Elegante oscuro"
        REBELDE = "rebelde", "Rebeldes · Norteño contemporáneo"
        SIERRENO = "sierreno", "Sierreño · Acústico"
        FEROZ = "feroz", "Feroz · Neón norteño"
        PANTER = "panter", "Panter · Urbano regional"
        BARRON = "barron", "Barrón · Tradición sinaloense"
        PERSONAL = "personal", "Clase Personal · Minimalista"
        SINALOA = "sinaloa", "Perdidos de Sinaloa · Sierra"
        OLIVAS = "olivas", "Olivas · Vino y oro"
        KOMANDER = "komander", "Komander · Negro y plata"
        CARDENALES = "cardenales", "Cardenales · Clásico regional"
        TERCER = "tercer", "Tercer Elemento · Horizonte"

    title = models.CharField("Nombre del concierto", max_length=120)
    artist = models.CharField("Artista", max_length=120)
    venue = models.CharField("Lugar", max_length=160)
    city = models.CharField("Ciudad", max_length=100)
    date = models.DateTimeField("Fecha y hora")
    description = models.TextField("Descripción")
    price = models.DecimalField("Precio del boleto", max_digits=9, decimal_places=2)
    capacity = models.PositiveIntegerField("Boletos disponibles")
    image_url = models.URLField("URL de imagen (opcional)", blank=True)
    visual_theme = models.CharField("Diseño del cartel", max_length=20, choices=VisualTheme.choices, default=VisualTheme.STARS)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date"]
        verbose_name = "concierto"
        verbose_name_plural = "conciertos"

    def __str__(self):
        return f"{self.artist} — {self.title}"

    @property
    def is_upcoming(self):
        return self.date >= timezone.now()

    @property
    def tickets_sold(self):
        return sum(order.quantity for order in self.orders.all())

    @property
    def tickets_left(self):
        return max(self.capacity - self.tickets_sold, 0)


class Checkout(models.Model):
    """Registro de una compra simulada realizada desde el carrito."""
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="checkouts")
    buyer_name = models.CharField("Nombre del comprador", max_length=150)
    buyer_email = models.EmailField("Correo del comprador")
    buyer_phone = models.CharField("Teléfono", max_length=30, blank=True)
    created_at = models.DateTimeField("Fecha de compra", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "compra"
        verbose_name_plural = "compras"

    def __str__(self):
        return f"Compra {self.reference} — {self.buyer_name}"

    @property
    def total(self):
        return sum((order.total for order in self.orders.all()), Decimal("0.00"))


class TicketOrder(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ticket_orders")
    checkout = models.ForeignKey(Checkout, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    concert = models.ForeignKey(Concert, on_delete=models.CASCADE, related_name="orders")
    quantity = models.PositiveIntegerField("Cantidad")
    total = models.DecimalField("Total", max_digits=10, decimal_places=2)
    created_at = models.DateTimeField("Fecha de compra", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "compra de boletos"
        verbose_name_plural = "compras de boletos"

    def __str__(self):
        return f"Orden #{self.pk} — {self.user}"


class Cart(models.Model):
    """Carrito persistente y exclusivo de un usuario."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Carrito de {self.user}"

    @property
    def subtotal(self):
        return sum((item.subtotal for item in self.items.select_related("concert")), Decimal("0.00"))

    @property
    def total(self):
        # En este Sprint no se agregan impuestos ni cargos adicionales.
        return self.subtotal


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    concert = models.ForeignKey(Concert, on_delete=models.CASCADE, related_name="cart_items")
    quantity = models.PositiveIntegerField("Cantidad", default=1)
    unit_price = models.DecimalField("Precio al agregar", max_digits=9, decimal_places=2)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["cart", "concert"], name="unique_concert_per_cart"),
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="cart_item_quantity_gte_1"),
            models.CheckConstraint(condition=models.Q(unit_price__gt=0), name="cart_item_price_gt_0"),
        ]
        ordering = ["added_at"]
        verbose_name = "producto del carrito"
        verbose_name_plural = "productos del carrito"

    def __str__(self):
        return f"{self.concert.title} x {self.quantity}"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
