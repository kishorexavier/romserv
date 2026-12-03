# from django.contrib import admin
# from .models import Room, Category, Booking, RoomImage
# from .models import Notification
# from .models import Contact

# class RoomImageInline(admin.TabularInline):
#     model = RoomImage
#     extra = 3

# class RoomAdmin(admin.ModelAdmin):
#     inlines = [RoomImageInline]


# admin.site.register(Room,RoomAdmin)
# admin.site.register(Category)
# admin.site.register(Booking)
# admin.site.register(Notification)
# admin.site.register(Contact)
from django.contrib import admin
from .models import Room, Category, Booking, RoomImage, Notification, Contact
from .models import ServiceBooking,Service
from .models import Plan, Subscription


class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 3


class RoomAdmin(admin.ModelAdmin):
    inlines = [RoomImageInline]


admin.site.register(Room, RoomAdmin)
admin.site.register(Category)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'room', 'date', 'status')
    search_fields = ('user__username', 'room__title')
    list_filter = ('status', 'date')


admin.site.register(Notification)
admin.site.register(Contact)
admin.site.register(Service)
admin.site.register(ServiceBooking)
admin.site.register(Plan)
admin.site.register(Subscription)


