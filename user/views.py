from django.shortcuts import render
from rooms.models import Save, Booking
# Create your views here.
def index(request):
    return render(request, 'index.html')

# registration
from django.shortcuts import render, redirect
from .forms import RegisterForm
from rooms.models import ServiceBooking

def register(request):
    form = RegisterForm()

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')

    return render(request, 'register.html', {'form': form})


    # registration end
# login logout
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages

def login_view(request):
    next_url = request.GET.get('next')  # from URL

    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # 🔥 MUST check POST first, then fallback to GET
            next_url = request.POST.get('next') or request.GET.get('next')

            if next_url:
                return redirect(next_url)

            return redirect('/')  # fallback

    return render(request, 'login.html', {'next': next_url})


def logout_view(request):
    logout(request)
    return redirect('index')


from django.contrib.auth.decorators import login_required

@login_required
def userprofile(request):
    saves = Save.objects.filter(user=request.user).select_related('room')

    bookings = Booking.objects.filter(user=request.user).select_related('room')  
    
    service_bookings = ServiceBooking.objects.filter(user=request.user)

    return render(request, 'userprofile.html', {
        'saves': saves,
        'bookings': bookings,
        'service_bookings': service_bookings  
    })





# def contact_view(request):
#     if request.method == "POST":
#         name = request.POST.get("name")
#         email = request.POST.get("email")
#         message = request.POST.get("message")

#         # You can save to DB or send email here
#         print(name, email, message)

#         messages.success(request, "Message sent successfully!")
#         return redirect("contact")

#     return render(request, "contact.html")