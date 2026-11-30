from datetime import timedelta
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Zone, UserProfile, Event, Shift, Signup

class SignupRulesTests(TestCase):
    def setUp(self):
        self.zone = Zone.objects.create(name="Test Zone")
        self.user = User.objects.create_user(username="tester", password="TestPass123!")
        UserProfile.objects.filter(user=self.user).update(role="VOLUNTEER", zone=self.zone)
        self.organizer = User.objects.create_user(username="organizer", password="TestPass123!")
        UserProfile.objects.filter(user=self.organizer).update(role="ORGANIZER", zone=self.zone)
        start = timezone.now() + timedelta(days=2)
        self.event = Event.objects.create(title="Test event", zone=self.zone, location="Test place",
            starts_at=start, ends_at=start + timedelta(hours=4), created_by=self.organizer)
        self.shift = Shift.objects.create(event=self.event, title="Test shift",
            starts_at=start, ends_at=start + timedelta(hours=2), capacity=1)
    def test_signup_confirmed(self):
        self.client.login(username="tester", password="TestPass123!")
        response = self.client.post(f"/shifts/{self.shift.id}/signup/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Signup.objects.filter(shift=self.shift, status="CONFIRMED").count(), 1)
    def test_capacity_blocks_second_signup(self):
        other = User.objects.create_user(username="other", password="TestPass123!")
        self.client.login(username="tester", password="TestPass123!")
        self.client.post(f"/shifts/{self.shift.id}/signup/")
        self.client.logout()
        self.client.login(username="other", password="TestPass123!")
        self.client.post(f"/shifts/{self.shift.id}/signup/")
        self.assertEqual(Signup.objects.filter(shift=self.shift, status="CONFIRMED").count(), 1)
