from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("concierto/<int:pk>/", views.concert_detail, name="concert_detail"),
    path("registro/", views.register, name="register"),
    path("iniciar-sesion/", views.login_view, name="login"),
    path("cerrar-sesion/", views.logout_view, name="logout"),
    path("concierto/<int:pk>/comprar/", views.purchase, name="purchase"),
    path("mis-boletos/", views.my_tickets, name="my_tickets"),
    path("carrito/", views.cart_detail, name="cart_detail"),
    path("carrito/finalizar/", views.cart_checkout, name="cart_checkout"),
    path("compra/<uuid:reference>/comprobante/", views.checkout_receipt, name="checkout_receipt"),
    path("carrito/agregar/<int:pk>/", views.cart_add, name="cart_add"),
    path("carrito/actualizar/<int:item_id>/", views.cart_update, name="cart_update"),
    path("carrito/eliminar/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/conciertos/", views.concert_list, name="concert_list"),
    path("dashboard/conciertos/nuevo/", views.concert_create, name="concert_create"),
    path("dashboard/conciertos/<int:pk>/editar/", views.concert_update, name="concert_update"),
    path("dashboard/conciertos/<int:pk>/eliminar/", views.concert_delete, name="concert_delete"),
]
