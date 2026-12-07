from decimal import Decimal
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Sum, Count, Q, F, Value
from django.db.models.functions import Coalesce
from django.views.decorators.http import require_POST
from django.utils.dateparse import parse_date
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import timezone

from .forms import RegisterForm, ConcertForm, PurchaseForm, CheckoutForm
from .models import Concert, TicketOrder, Cart, CartItem, Checkout


def staff_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return HttpResponseForbidden("No tienes permiso para acceder a esta sección.")
        return view_func(request, *args, **kwargs)
    return wrapper


def home(request):
    start_value = request.GET.get("desde", "").strip()
    end_value = request.GET.get("hasta", "").strip()
    search_value = request.GET.get("q", "").strip()
    category_value = request.GET.get("categoria", "").strip()
    concerts = Concert.objects.annotate(
        sold=Coalesce(Sum("orders__quantity"), Value(0))
    ).prefetch_related("orders")

    date_error = None
    if start_value or end_value:
        start_date = parse_date(start_value) if start_value else None
        end_date = parse_date(end_value) if end_value else None
        if not start_date or not end_date:
            date_error = "Selecciona una fecha de inicio y una fecha de finalización válidas."
            concerts = concerts.none()
        elif end_date < start_date:
            date_error = "La fecha final no puede ser anterior a la fecha inicial."
            concerts = concerts.none()
        else:
            concerts = concerts.filter(date__date__range=(start_date, end_date))
    else:
        concerts = concerts.filter(date__gte=timezone.now())

    if search_value:
        concerts = concerts.filter(Q(title__icontains=search_value) | Q(artist__icontains=search_value))
    if category_value:
        concerts = concerts.filter(visual_theme=category_value)

    concerts = concerts.order_by("date")
    paginator = Paginator(concerts, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "events/home.html", {
        "concerts": page_obj,
        "page_obj": page_obj,
        "categories": Concert.VisualTheme.choices,
        "search_value": search_value,
        "category_value": category_value,
        "start_date": start_value,
        "end_date": end_value,
        "date_error": date_error,
        "date_filtered": bool(start_value or end_value),
        "filters_active": bool(search_value or category_value or start_value or end_value),
    })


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
                order = TicketOrder.objects.create(user=request.user, concert=concert, quantity=quantity, total=total)
                messages.success(request, f"Compra simulada realizada. Tu folio es #{order.pk}.")
                return redirect("my_tickets")
    return render(request, "events/purchase.html", {"concert": concert, "form": form})


@login_required
def my_tickets(request):
    orders = TicketOrder.objects.filter(user=request.user).select_related("concert")
    return render(request, "events/my_tickets.html", {"orders": orders})


@login_required
def cart_detail(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related("concert").all()
    return render(request, "events/cart.html", {"cart": cart, "items": items})


@login_required
@require_POST
def cart_add(request, pk):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    with transaction.atomic():
        concert = get_object_or_404(Concert.objects.select_for_update(), pk=pk)
        item = CartItem.objects.select_for_update().filter(cart=cart, concert=concert).first()
        if concert.date < timezone.now():
            messages.error(request, "Este concierto ya no está disponible.")
        else:
            sold = TicketOrder.objects.filter(concert=concert).aggregate(total=Sum("quantity"))["total"] or 0
            available = max(concert.capacity - sold, 0)
            current_quantity = item.quantity if item else 0
            if current_quantity + 1 > available:
                messages.error(request, f"No hay suficientes boletos. Disponibles: {max(available-current_quantity, 0)}.")
            elif item:
                item.quantity += 1
                item.save(update_fields=["quantity"])
                messages.success(request, "Se actualizó la cantidad en tu carrito.")
            else:
                CartItem.objects.create(cart=cart, concert=concert, quantity=1, unit_price=concert.price)
                messages.success(request, "El concierto se agregó a tu carrito.")
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("cart_detail")


@login_required
@require_POST
def cart_update(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    with transaction.atomic():
        item = get_object_or_404(CartItem.objects.select_for_update().select_related("concert"), pk=item_id, cart=cart)
        try:
            quantity = int(request.POST.get("quantity", ""))
        except (TypeError, ValueError):
            quantity = 0
        sold = TicketOrder.objects.filter(concert=item.concert).aggregate(total=Sum("quantity"))["total"] or 0
        available = max(item.concert.capacity - sold, 0)
        if quantity < 1:
            messages.error(request, "La cantidad debe ser mayor que cero.")
        elif quantity > available:
            messages.error(request, f"La cantidad supera las existencias disponibles ({available}).")
        elif item.concert.date < timezone.now():
            messages.error(request, "Este concierto ya no está disponible.")
        else:
            item.quantity = quantity
            item.save(update_fields=["quantity"])
            messages.success(request, "La cantidad se actualizó correctamente.")
    return redirect("cart_detail")


@login_required
@require_POST
def cart_remove(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    item.delete()
    messages.success(request, "El producto se eliminó del carrito.")
    return redirect("cart_detail")


@login_required
def cart_checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    items = list(cart.items.select_related("concert"))
    if not items:
        messages.info(request, "Tu carrito está vacío.")
        return redirect("cart_detail")
    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                locked_items = list(CartItem.objects.select_for_update().filter(cart=cart).select_related("concert"))
                if not locked_items:
                    messages.error(request, "Tu carrito está vacío.")
                    return redirect("cart_detail")
                for item in locked_items:
                    concert = Concert.objects.select_for_update().get(pk=item.concert_id)
                    sold = TicketOrder.objects.filter(concert=concert).aggregate(total=Sum("quantity"))["total"] or 0
                    available = max(concert.capacity - sold, 0)
                    if concert.date < timezone.now() or item.quantity > available:
                        raise ValidationError(f"No se pudo completar la compra de {concert.title}. Boletos disponibles: {available}.")
                checkout = Checkout.objects.create(
                    user=request.user,
                    buyer_name=form.cleaned_data["buyer_name"],
                    buyer_email=form.cleaned_data["buyer_email"],
                    buyer_phone=form.cleaned_data["buyer_phone"],
                )
                for item in locked_items:
                    TicketOrder.objects.create(
                        user=request.user, checkout=checkout, concert=item.concert,
                        quantity=item.quantity, total=item.unit_price * item.quantity,
                    )
                cart.items.all().delete()
            messages.success(request, "¡Tu compra simulada se registró correctamente!")
            return redirect("checkout_receipt", reference=checkout.reference)
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
            return redirect("cart_detail")
    items = cart.items.select_related("concert")
    return render(request, "events/checkout.html", {"cart": cart, "items": items, "form": form})


@login_required
def checkout_receipt(request, reference):
    checkout = get_object_or_404(
        Checkout.objects.prefetch_related("orders__concert"), reference=reference, user=request.user
    )
    return render(request, "events/receipt.html", {"checkout": checkout})


@staff_required
def dashboard(request):
    inventory = Concert.objects.annotate(
        sold=Coalesce(Sum("orders__quantity"), Value(0))
    )
    stock_rows = list(inventory.values("capacity", "sold"))
    available_tickets = sum(max(row["capacity"] - row["sold"], 0) for row in stock_rows)
    low_stock = sum(1 for row in stock_rows if max(row["capacity"] - row["sold"], 0) <= 5)
    context = {
        "concert_count": Concert.objects.count(),
        "category_count": Concert.objects.values("visual_theme").distinct().count(),
        "available_tickets": available_tickets,
        "low_stock": low_stock,
        "user_count": User.objects.count(),
        "order_count": TicketOrder.objects.count(),
        "tickets_sold": TicketOrder.objects.aggregate(total=Sum("quantity"))["total"] or 0,
        "recent_orders": TicketOrder.objects.select_related("user", "concert")[:6],
        "upcoming_count": Concert.objects.filter(date__gte=timezone.now()).count(),
    }
    return render(request, "events/dashboard.html", context)


@staff_required
def concert_list(request):
    concerts = Concert.objects.annotate(sold=Coalesce(Sum("orders__quantity"), Value(0))).order_by("date")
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
