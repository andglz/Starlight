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


class TicketOrder(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ticket_orders")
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
