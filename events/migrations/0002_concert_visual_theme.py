from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("events", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="concert",
            name="visual_theme",
            field=models.CharField(
                choices=[
                    ("stars", "TOMBOCHIO · Stars"),
                    ("editorial", "Edición Especial · Editorial"),
                    ("heritage", "Herencia de Grandes · Clásico dorado"),
                    ("regional", "Cornelio Vega · Regional moderno"),
                    ("noir", "Noir · Elegante oscuro"),
                ], default="stars", max_length=20, verbose_name="Diseño del cartel"
            ),
        ),
    ]
