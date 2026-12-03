from django.shortcuts import render, get_object_or_404, redirect
from .models import Room, Category, Booking
from django.contrib.auth.decorators import login_required
from .models import Save
from .models import Notification
from django.contrib import messages
from .models import Contact
from .models import ServiceBooking
from django.shortcuts import redirect, get_object_or_404
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from datetime import timedelta
from django.views.decorators.http import require_POST

def room_list(request):
    gender = request.GET.get('gender')
    category_id = request.GET.get('category')

    categories = Category.objects.all()

    rooms = Room.objects.all() 

    if gender:
        rooms = Room.objects.filter(gender=gender, available=True)

        if category_id:
            rooms = rooms.filter(category_id=category_id)

    return render(request, 'rooms_list.html', {
        'rooms': rooms,
        'categories': categories,
        'selected_gender': gender,
        'selected_category': category_id,
    })


# @login_required
# def book_room(request, room_id):
#     room = get_object_or_404(Room, id=room_id)

#     Booking.objects.create(user=request.user, room=room)

#     return redirect('rooms')


def room_details(request, id):
    room = get_object_or_404(Room, id=id)

    is_booked = False
    if request.user.is_authenticated:
        is_booked = Booking.objects.filter(
            user=request.user,
            room=room
        ).exists()

    return render(request, 'room_details.html', {
        'room': room,
        'is_booked': is_booked
    })

@login_required
def save_room(request, room_id):
    room=get_object_or_404(Room, id=room_id)

    Save.objects.get_or_create(user=request.user, room=room)
    return redirect('room_detail', id=room.id)


def remove_save(request, save_id):
    save = get_object_or_404(Save, id=save_id, user=request.user)
    save.delete()
    return redirect('userprofile')  # change if your page name is different


def home(request):
    notifications = Notification.objects.filter(is_active=True).order_by('-created_at')[:5]
    
    return render(request, 'index.html', {
        'notifications': notifications
    })




# for contact us mesage
def contact_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        message = request.POST.get("message")

        # ✅ SAVE TO DATABASE
        Contact.objects.create(
            name=name,
            email=email,
            message=message
        )

        messages.success(request, "Message sent successfully!")
        return redirect("contact")

    return render(request, "contact.html")

@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    if request.method == "POST":
        Booking.objects.create(
            user=request.user,
            room=room
        )

    return redirect('room_detail', room.id)  # o



from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Booking

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    booking.delete()
    return redirect('userprofile')   # make sure this name matches your URL




# service section


from .models import Service, ServiceBooking

from django.contrib import messages


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import Service, ServiceBooking, Subscription




from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Service, ServiceBooking, Subscription

def services_page(request):

    remaining = None
    used = 0
    limit = 0

    subscription = None
    if request.user.is_authenticated:
        subscription = Subscription.objects.filter(
            user=request.user,
            is_active=True,
            end_date__gte=timezone.now(),
        ).first()

        if subscription:
            used = ServiceBooking.objects.filter(
                user=request.user,
                subscription=subscription,
            ).count()
            subscription.bookings_used = used
            subscription.save(update_fields=['bookings_used'])
            limit = subscription.booking_limit
            used = min(max(0, used), max(0, limit))
            remaining = subscription.remaining_bookings()
            usage_percent = min(100, max(0, int((used * 100) / max(limit, 1))))
        else:
            Subscription.objects.filter(
                user=request.user,
                is_active=True,
            ).update(is_active=False)
            limit = 3
            used = ServiceBooking.objects.filter(
                user=request.user,
                subscription__isnull=True,
            ).count()
            used = min(max(0, used), limit)
            remaining = max(0, limit - used)

    usage_percent = 0
    if limit:
        usage_percent = min(100, max(0, int((used * 100) / limit)))

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect('login')

        service = get_object_or_404(Service, id=request.POST.get("service"))

        with transaction.atomic():
            subscription = Subscription.objects.select_for_update().filter(
                user=request.user,
                is_active=True,
                end_date__gte=timezone.now(),
            ).first()

            if subscription:
                if subscription.remaining_bookings() <= 0:
                    messages.error(request, "Booking limit reached 🚫")
                    return redirect("plans")
            else:
                used_free = ServiceBooking.objects.filter(
                    user=request.user,
                    subscription__isnull=True,
                ).count()
                if used_free >= 3:
                    messages.error(request, "Free limit reached! Upgrade 🚀")
                    return redirect("plans")

            booking = ServiceBooking.objects.create(
                user=request.user,
                subscription=subscription,
                name=request.POST.get("name"),
                phone=request.POST.get("phone"),
                address=request.POST.get("address"),
                service=service,
                date=request.POST.get("date"),
                time_slot=request.POST.get("time"),
                notes=request.POST.get("notes"),
            )

            if subscription:
                Subscription.objects.filter(pk=subscription.pk).update(
                    bookings_used=F('bookings_used') + 1
                )

        messages.success(
            request,
            f"{booking.booking_id} | {booking.date} | {booking.time_slot}"
        )
        return redirect("services")

    services = Service.objects.all()

    return render(request, "services.html", {
        "services": services,
        "remaining": remaining,
        "used": used,
        "limit": limit,
        "usage_percent": usage_percent,
    })

def cancel_service(request, id):
    if request.method != 'POST':
        return redirect('userprofile')

    booking = get_object_or_404(ServiceBooking, id=id, user=request.user)

    with transaction.atomic():
        subscription = booking.subscription
        booking.delete()

        if subscription:
            Subscription.objects.filter(
                pk=subscription.pk,
                bookings_used__gt=0,
            ).update(bookings_used=F('bookings_used') - 1)

    messages.success(request, 'Service booking cancelled.')
    return redirect('userprofile')


    # plans
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from datetime import timedelta
from .models import Plan, Subscription

from django.utils import timezone

def plans_page(request):
    plans = Plan.objects.all()   # ⭐ ADD THIS

    active_plan = None
    if request.user.is_authenticated:
        active_plan = Subscription.objects.filter(
            user=request.user,
            is_active=True,
            end_date__gte=timezone.now()
        ).first()

    return render(request, 'plans.html', {
        'plans': plans,
        'active_plan': active_plan
    })


from django.utils import timezone
from datetime import timedelta
from django.views.decorators.http import require_POST

@require_POST
@login_required
def subscribe_plan(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id)

    start = timezone.now()
    end = start + timedelta(days=plan.duration_days)

    with transaction.atomic():
        Subscription.objects.select_for_update().filter(
            user=request.user,
            is_active=True,
        ).update(is_active=False)

        subscription = Subscription.objects.create(
            user=request.user,
            plan=plan,
            start_date=start,
            end_date=end,
            booking_limit=plan.booking_limit,
            bookings_used=0,
            is_active=True,
        )

    messages.success(request, f'{subscription.plan.name} activated successfully.')
    return redirect('services')

@require_POST
@login_required
def cancel_subscription(request):
    subscription = get_object_or_404(
        Subscription,
        user=request.user,
        is_active=True,
    )

    subscription.is_active = False
    subscription.save(update_fields=['is_active'])

    messages.success(request, 'Your subscription was cancelled.')
    return redirect('plans')

