from decimal import Decimal
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Sum, Count
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import RegisterForm, ConcertForm, PurchaseForm
from .models import Concert, TicketOrder


def staff_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return HttpResponseForbidden("No tienes permiso para acceder a esta sección.")
        return view_func(request, *args, **kwargs)
    return wrapper


def home(request):
    concerts = Concert.objects.filter(date__gte=timezone.now()).order_by("date")
    return render(request, "events/home.html", {"concerts": concerts})


def concert_detail(request, pk):
    concert = get_object_or_404(Concert, pk=pk)
    return render(request, "events/concert_detail.html", {"concert": concert})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "¡Tu cuenta se creó correctamente!")
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Bienvenido, {user.username}.")
            return redirect("dashboard" if user.is_staff else "home")
        error = "Usuario o contraseña incorrectos."
    return render(request, "registration/login.html", {"error": error})


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.info(request, "Has cerrado sesión.")
    return redirect("home")


@login_required
def purchase(request, pk):
    concert = get_object_or_404(Concert, pk=pk)
    form = PurchaseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        quantity = form.cleaned_data["quantity"]
        with transaction.atomic():
            concert = Concert.objects.select_for_update().get(pk=pk)
            sold = TicketOrder.objects.filter(concert=concert).aggregate(total=Sum("quantity"))["total"] or 0
            available = concert.capacity - sold
            if concert.date < timezone.now():
                messages.error(request, "Este concierto ya no está disponible.")
            elif quantity > available:
                messages.error(request, f"Solo quedan {available} boletos disponibles.")
            else:
                total = concert.price * quantity
                order = TicketOrder.objects.create(
                    user=request.user, concert=concert, quantity=quantity, total=total
                )
                messages.success(request, f"Compra simulada realizada. Tu folio es #{order.pk}.")
                return redirect("my_tickets")
    return render(request, "events/purchase.html", {"concert": concert, "form": form})


@login_required
def my_tickets(request):
    orders = TicketOrder.objects.filter(user=request.user).select_related("concert")
    return render(request, "events/my_tickets.html", {"orders": orders})


@staff_required
def dashboard(request):
    context = {
        "concert_count": Concert.objects.count(),
        "user_count": User.objects.count(),
        "order_count": TicketOrder.objects.count(),
        "tickets_sold": TicketOrder.objects.aggregate(total=Sum("quantity"))["total"] or 0,
        "recent_orders": TicketOrder.objects.select_related("user", "concert")[:6],
        "upcoming_count": Concert.objects.filter(date__gte=timezone.now()).count(),
    }
    return render(request, "events/dashboard.html", context)


@staff_required
def concert_list(request):
    concerts = Concert.objects.annotate(sold=Sum("orders__quantity")).order_by("date")
    return render(request, "events/concert_list.html", {"concerts": concerts})


@staff_required
def concert_create(request):
    form = ConcertForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "El concierto se registró correctamente.")
        return redirect("concert_list")
    return render(request, "events/concert_form.html", {"form": form, "heading": "Agregar concierto"})


@staff_required
def concert_update(request, pk):
    concert = get_object_or_404(Concert, pk=pk)
    form = ConcertForm(request.POST or None, instance=concert)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Los cambios se guardaron correctamente.")
        return redirect("concert_list")
    return render(request, "events/concert_form.html", {"form": form, "heading": "Editar concierto"})


@staff_required
def concert_delete(request, pk):
    concert = get_object_or_404(Concert, pk=pk)
    if request.method == "POST":
        concert.delete()
        messages.success(request, "El concierto se eliminó correctamente.")
        return redirect("concert_list")
    return render(request, "events/concert_confirm_delete.html", {"concert": concert})
