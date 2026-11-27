from django.contrib import admin
from .models import Concert, TicketOrder

@admin.register(Concert)
class ConcertAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "venue", "date", "price", "capacity", "visual_theme")
    search_fields = ("title", "artist", "venue", "city")
    list_filter = ("city", "date", "visual_theme")

@admin.register(TicketOrder)
class TicketOrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "concert", "quantity", "total", "created_at")
    search_fields = ("user__username", "concert__title", "concert__artist")
    list_filter = ("created_at",)
