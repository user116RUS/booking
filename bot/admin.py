from django.contrib import admin
from .models import (
    Booking,
    Customer,
    Doer,
    Goods,
    Offer,
    Room,
    Service,
    ServiceCategory,
)


class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'customer',
        'room',
        'doer',
        'date_time_start',
        'date_time_end',
    ]
    filter_horizontal = ['service']
    list_display_links = ['customer']
    search_fields = ['customer', 'room', 'doer']
    ordering = ['adding_time']


class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'telegram_id',
        'phone_number',
    ]
    list_display_links = ['name',]
    search_fields = ['name', 'telegram_id']
    filter_horizontal = ['order']
    ordering = ['update_date']


class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    ordering = ['update_date']


class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price']
    list_display_links = ['name',]
    list_filter = ['category']
    search_fields = ['name',]
    ordering = ['update_date']


class DoerAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'telegram_id',
    ]
    list_display_links = ['name',]
    list_filter = ['services']
    search_fields = ['name',]
    filter_horizontal = ['services']


class GoodsAdmin(admin.ModelAdmin):
    list_display = ['name', 'price']
    list_display_links = ['name',]
    search_fields = ['name', 'info']
    ordering = ['update_date']


class RoomAdmin(admin.ModelAdmin):
    list_display = [
        'name',
    ]
    list_display_links = [
        'name',
    ]
    search_fields = [
        'name',
        'info',
    ]


class OfferAdmin(admin.ModelAdmin):
    list_display = [
        'date',
    ]

admin.site.register(Booking, BookingAdmin)
admin.site.register(Customer, CustomerAdmin)
admin.site.register(Goods, GoodsAdmin)
admin.site.register(Doer, DoerAdmin)
admin.site.register(Service, ServiceAdmin)
admin.site.register(ServiceCategory, ServiceCategoryAdmin)
admin.site.register(Room, RoomAdmin)
admin.site.register(Offer, OfferAdmin)
