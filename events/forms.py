from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Sum
from django.utils import timezone
from .models import Concert, TicketOrder


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Correo electrónico")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Nombre de usuario"}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ConcertForm(forms.ModelForm):
    date = forms.DateTimeField(
        label="Fecha y hora",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
    )

    class Meta:
        model = Concert
        fields = ["title", "artist", "venue", "city", "date", "description", "price", "capacity", "visual_theme", "image_url"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "price": forms.NumberInput(attrs={"min": "0.01", "step": "0.01"}),
            "capacity": forms.NumberInput(attrs={"min": "1"}),
            "image_url": forms.URLInput(attrs={"placeholder": "https://..."}),
        }

    def clean_date(self):
        value = self.cleaned_data["date"]
        if value < timezone.now():
            raise forms.ValidationError("La fecha del concierto debe ser futura.")
        return value

    def clean_price(self):
        value = self.cleaned_data["price"]
        if value <= 0:
            raise forms.ValidationError("El precio debe ser mayor que cero.")
        return value

    def clean_capacity(self):
        value = self.cleaned_data["capacity"]
        if value < 1:
            raise forms.ValidationError("Debe existir al menos un boleto.")
        if self.instance and self.instance.pk:
            sold = TicketOrder.objects.filter(concert=self.instance).aggregate(
                total=Sum("quantity")
            )["total"] or 0
            if value < sold:
                raise forms.ValidationError(
                    f"No puedes reducir la capacidad por debajo de los {sold} boletos ya vendidos."
                )
        return value


class PurchaseForm(forms.Form):
    quantity = forms.IntegerField(
        label="Cantidad de boletos",
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={"min": "1", "max": "10", "value": "1"}),
    )


class CheckoutForm(forms.Form):
    buyer_name = forms.CharField(
        label="Nombre completo", max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Tu nombre completo", "autocomplete": "name"}),
    )
    buyer_email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com", "autocomplete": "email"}),
    )
    buyer_phone = forms.CharField(
        label="Teléfono (opcional)", required=False, max_length=30,
        widget=forms.TextInput(attrs={"placeholder": "Tu número de teléfono", "autocomplete": "tel"}),
    )
