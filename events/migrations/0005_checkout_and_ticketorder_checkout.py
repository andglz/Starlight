import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("events", "0004_cartitem_constraints_and_themes"),
    ]

    operations = [
        migrations.CreateModel(
            name="Checkout",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("reference", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("buyer_name", models.CharField(max_length=150, verbose_name="Nombre del comprador")),
                ("buyer_email", models.EmailField(max_length=254, verbose_name="Correo del comprador")),
                ("buyer_phone", models.CharField(blank=True, max_length=30, verbose_name="Teléfono")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Fecha de compra")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="checkouts", to=settings.AUTH_USER_MODEL)),
            ],
            options={"verbose_name": "compra", "verbose_name_plural": "compras", "ordering": ["-created_at"]},
        ),
        migrations.AddField(
            model_name="ticketorder",
            name="checkout",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="orders", to="events.checkout"),
        ),
    ]
