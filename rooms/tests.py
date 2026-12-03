from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from .models import Plan, Subscription, Service, ServiceBooking


class SubscriptionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='tester', password='testpass123')
        self.plan = Plan.objects.create(
            name='Basic', price=499, duration_days=30,
            booking_limit=3, features='Priority support'
        )
        self.service = Service.objects.create(
            name='Cleaning', price=300, duration='1 hour',
            rating=5.0, status='Available'
        )

    def test_post_activation_creates_subscription(self):
        self.client.login(username='tester', password='testpass123')
        response = self.client.post(reverse('subscribe_plan', args=[self.plan.id]))

        self.assertRedirects(response, reverse('services'))
        subscription = Subscription.objects.get(user=self.user)
        self.assertTrue(subscription.is_active)
        self.assertEqual(subscription.remaining_bookings(), 3)

    def test_get_subscription_is_not_allowed(self):
        self.client.login(username='tester', password='testpass123')
        response = self.client.get(reverse('subscribe_plan', args=[self.plan.id]))
        self.assertEqual(response.status_code, 405)

    def test_expired_subscription_is_treated_as_free_plan(self):
        Subscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_date=timezone.now() - timedelta(days=31),
            end_date=timezone.now() - timedelta(days=1),
            booking_limit=3,
            bookings_used=2,
            is_active=True,
        )
        self.client.login(username='tester', password='testpass123')

        response = self.client.get(reverse('services'))
        self.assertEqual(response.context['limit'], 3)

        subscription = Subscription.objects.get(user=self.user)
        self.assertFalse(subscription.is_active)

    def test_service_booking_and_cancellation_restore_credit(self):
        subscription = Subscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_date=timezone.now(),
            end_date=timezone.now() + timedelta(days=30),
            booking_limit=3,
            bookings_used=0,
            is_active=True,
        )
        self.client.login(username='tester', password='testpass123')

        booking_response = self.client.post(reverse('services'), {
            'service': self.service.id,
            'name': 'Test User',
            'phone': '9876543210',
            'address': 'Test address',
            'date': timezone.now().date(),
            'time': '10:00 AM',
            'notes': '',
        })
        self.assertRedirects(booking_response, reverse('services'))

        subscription.refresh_from_db()
        booking = ServiceBooking.objects.get(user=self.user)
        self.assertEqual(booking.subscription, subscription)
        self.assertEqual(subscription.bookings_used, 1)

        cancel_response = self.client.post(reverse('cancel_service', args=[booking.id]))
        self.assertRedirects(cancel_response, reverse('userprofile'))

        subscription.refresh_from_db()
        self.assertEqual(subscription.bookings_used, 0)

    def test_subscription_can_be_cancelled_with_post(self):
        Subscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_date=timezone.now(),
            end_date=timezone.now() + timedelta(days=30),
            booking_limit=3,
            bookings_used=0,
            is_active=True,
        )
        self.client.login(username='tester', password='testpass123')

        response = self.client.post(reverse('cancel_subscription'))

        self.assertRedirects(response, reverse('plans'))
        subscription = Subscription.objects.get(user=self.user)
        self.assertFalse(subscription.is_active)

    def test_get_cancellation_is_not_allowed(self):
        Subscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_date=timezone.now(),
            end_date=timezone.now() + timedelta(days=30),
            booking_limit=3,
            bookings_used=0,
            is_active=True,
        )
        self.client.login(username='tester', password='testpass123')

        response = self.client.get(reverse('cancel_subscription'))
        self.assertEqual(response.status_code, 405)

    def test_usage_display_never_exceeds_limit(self):
        subscription = Subscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_date=timezone.now(),
            end_date=timezone.now() + timedelta(days=30),
            booking_limit=3,
            bookings_used=9,
            is_active=True,
        )
        self.client.login(username='tester', password='testpass123')

        response = self.client.get(reverse('services'))

        self.assertEqual(response.context['used'], 0)
        self.assertEqual(response.context['remaining'], 3)
        self.assertEqual(response.context['usage_percent'], 0)
