from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100)

    def _str_(self):
        return self.name


class Room(models.Model):

    GENDER_CHOICES = [
        ('gents', 'Gents'),
        ('ladies', 'Ladies'),
    ]

    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)  # 👈 ADD THIS
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    phone = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    address = models.TextField()
    image = models.ImageField(upload_to='rooms/')
    available = models.BooleanField(default=True)

    def _str_(self):
        return self.title

class RoomImage(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='rooms/')
    def _str_(self):
        return self.room.title




class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Booked')

    def _str_(self):
        return f"{self.user} - {self.room}"


class Save(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='saved_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user','room')

    def __str__(self):
        return f"{self.user.username} saved {self.room.titile}"



class Notification(models.Model):
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


# for contacut us message

class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# service section




class Service(models.Model):
    name = models.CharField(max_length=100)
    price = models.IntegerField()
    duration = models.CharField(max_length=100)
    rating = models.FloatField()
    image = models.ImageField(upload_to='services/')

    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Busy', 'Busy'),
        ('Offline', 'Offline'),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Available')  # ✅ ADD THIS

    def __str__(self):
        return self.name


import uuid

class ServiceBooking(models.Model):
    booking_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subscription = models.ForeignKey(
        'Subscription',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='service_bookings',
    )

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()

    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    date = models.DateField()
    time_slot = models.CharField(max_length=50)
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.service.name}"


# plans
from django.db import models


from django.contrib.auth.models import User
from django.utils import timezone

class Plan(models.Model):
    name = models.CharField(max_length=20)
    price = models.IntegerField()
    duration_days = models.IntegerField()
    booking_limit = models.IntegerField()
    features = models.TextField(blank=True)  # ⭐ ADD THIS

    def feature_list(self):
        return [f.strip() for f in self.features.split(',') if f.strip()]

    def __str__(self):
        return self.name


class Subscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    booking_limit = models.IntegerField(default=0)
    bookings_used = models.IntegerField(default=0)

    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                condition=models.Q(is_active=True),
                name='unique_active_subscription_per_user',
            )
        ]

    def is_current(self):
        return self.is_active and self.end_date >= timezone.now()

    def remaining_bookings(self):
        return max(0, self.booking_limit - self.bookings_used)

    def __str__(self):
        return f'{self.user.username} - {self.plan.name}'