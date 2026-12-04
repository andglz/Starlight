from django.contrib import admin
from .models import Concert, TicketOrder, Cart, CartItem, Checkout

@admin.register(Concert)
class ConcertAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "venue", "date", "price", "capacity", "visual_theme")
    search_fields = ("title", "artist", "venue", "city")
    list_filter = ("city", "date", "visual_theme")
    list_editable = ("visual_theme", "capacity")
    date_hierarchy = "date"
    ordering = ("date",)

@admin.register(TicketOrder)
class TicketOrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "concert", "quantity", "total", "created_at")
    search_fields = ("user__username", "concert__title", "concert__artist")
    list_filter = ("created_at",)


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "updated_at")
    search_fields = ("user__username", "user__email")
    inlines = [CartItemInline]
    readonly_fields = ("created_at", "updated_at")

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("cart", "concert", "quantity", "unit_price", "added_at")
    search_fields = ("cart__user__username", "concert__title", "concert__artist")


@admin.register(Checkout)
class CheckoutAdmin(admin.ModelAdmin):
    list_display = ("reference", "buyer_name", "buyer_email", "user", "created_at")
    search_fields = ("reference", "buyer_name", "buyer_email", "user__username")
    readonly_fields = ("reference", "created_at")
