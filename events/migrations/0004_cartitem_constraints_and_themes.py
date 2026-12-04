from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("events", "0003_cart_cartitem"),
    ]

    operations = [
        migrations.AlterField(
            model_name="concert",
            name="visual_theme",
            field=models.CharField(
                choices=[
                    ("stars", "TOMBOCHIO · Stars"),
                    ("editorial", "Edición Especial · Editorial"),
                    ("heritage", "Herencia de Grandes · Clásico dorado"),
                    ("regional", "Cornelio Vega · Regional moderno"),
                    ("noir", "Noir · Elegante oscuro"),
                    ("rebelde", "Rebeldes · Norteño contemporáneo"),
                    ("sierreno", "Sierreño · Acústico"),
                    ("feroz", "Feroz · Neón norteño"),
                    ("panter", "Panter · Urbano regional"),
                    ("barron", "Barrón · Tradición sinaloense"),
                    ("personal", "Clase Personal · Minimalista"),
                    ("sinaloa", "Perdidos de Sinaloa · Sierra"),
                    ("olivas", "Olivas · Vino y oro"),
                    ("komander", "Komander · Negro y plata"),
                    ("cardenales", "Cardenales · Clásico regional"),
                    ("tercer", "Tercer Elemento · Horizonte"),
                ],
                default="stars",
                max_length=20,
                verbose_name="Diseño del cartel",
            ),
        ),
        migrations.AddConstraint(
            model_name="cartitem",
            constraint=models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="cart_item_quantity_gte_1",
            ),
        ),
        migrations.AddConstraint(
            model_name="cartitem",
            constraint=models.CheckConstraint(
                condition=models.Q(unit_price__gt=0),
                name="cart_item_price_gt_0",
            ),
        ),
    ]
