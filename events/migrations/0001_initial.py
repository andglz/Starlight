from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Concert",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120, verbose_name="Nombre del concierto")),
                ("artist", models.CharField(max_length=120, verbose_name="Artista")),
                ("venue", models.CharField(max_length=160, verbose_name="Lugar")),
                ("city", models.CharField(max_length=100, verbose_name="Ciudad")),
                ("date", models.DateTimeField(verbose_name="Fecha y hora")),
                ("description", models.TextField(verbose_name="Descripción")),
                ("price", models.DecimalField(decimal_places=2, max_digits=9, verbose_name="Precio del boleto")),
                ("capacity", models.PositiveIntegerField(verbose_name="Boletos disponibles")),
                ("image_url", models.URLField(blank=True, verbose_name="URL de imagen (opcional)")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"verbose_name": "concierto", "verbose_name_plural": "conciertos", "ordering": ["date"]},
        ),
        migrations.CreateModel(
            name="TicketOrder",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.PositiveIntegerField(verbose_name="Cantidad")),
                ("total", models.DecimalField(decimal_places=2, max_digits=10, verbose_name="Total")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Fecha de compra")),
                ("concert", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="orders", to="events.concert")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ticket_orders", to=settings.AUTH_USER_MODEL)),
            ],
            options={"verbose_name": "compra de boletos", "verbose_name_plural": "compras de boletos", "ordering": ["-created_at"]},
        ),
    ]
