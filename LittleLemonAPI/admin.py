from django.contrib import admin
from .models import Category, MenuItem, Cart, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'slug', 'title']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'slug']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'price', 'category', 'featured']
    list_filter = ['featured', 'category']
    search_fields = ['title']
    list_editable = ['featured']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'menuitem', 'quantity', 'unit_price', 'price']
    list_filter = ['user']
    search_fields = ['user__username', 'menuitem__title']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['menuitem', 'quantity', 'unit_price', 'price']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'delivery_crew', 'status', 'total', 'date']
    list_filter = ['status', 'date', 'delivery_crew']
    search_fields = ['user__username']
    inlines = [OrderItemInline]
    readonly_fields = ['total', 'date']


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'menuitem', 'quantity', 'unit_price', 'price']
    list_filter = ['order']
    search_fields = ['order__id', 'menuitem__title']
