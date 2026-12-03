from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings
from .views import contact_view
from django.urls import path
from . import views

urlpatterns = [
    path('rooms/', views.room_list, name='room_list'),
    path('book/<int:room_id>/', views.book_room, name='book_room'),
    path('room/<int:id>/', views.room_details, name='room_detail'),
    path('save/<int:room_id>/', views.save_room, name='save_room'),
    path('remove-save/<int:save_id>/', views.remove_save, name='remove_save'),
    path('contact/', contact_view, name='contact'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('services/', views.services_page, name='services'),
    path('cancel-service/<int:id>/', views.cancel_service, name='cancel_service'),
        path('plans/', views.plans_page, name='plans'),
    path('subscribe/<int:plan_id>/', views.subscribe_plan, name='subscribe_plan'),
    path('subscription/cancel/', views.cancel_subscription, name='cancel_subscription'),
]

