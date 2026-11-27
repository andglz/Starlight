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
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/conciertos/", views.concert_list, name="concert_list"),
    path("dashboard/conciertos/nuevo/", views.concert_create, name="concert_create"),
    path("dashboard/conciertos/<int:pk>/editar/", views.concert_update, name="concert_update"),
    path("dashboard/conciertos/<int:pk>/eliminar/", views.concert_delete, name="concert_delete"),
]
