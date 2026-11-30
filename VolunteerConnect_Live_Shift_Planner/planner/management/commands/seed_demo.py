from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from planner.models import Zone, UserProfile, Event, Shift, Announcement

class Command(BaseCommand):
    help = "Create demo zones, users, events and shifts."
    def handle(self, *args, **options):
        zone, _ = Zone.objects.get_or_create(name="Central Zone", defaults={"description": "Demo volunteer area"})
        accounts = [
            ("admin", "Admin@12345", "ADMIN"),
            ("organizer", "Organizer@12345", "ORGANIZER"),
            ("lead", "Lead@12345", "ZONE_LEAD"),
            ("volunteer", "Volunteer@12345", "VOLUNTEER"),
            ("volunteer2", "Volunteer2@12345", "VOLUNTEER"),
        ]
        users = {}
        for username, password, role in accounts:
            user, created = User.objects.get_or_create(username=username, defaults={"email": f"{username}@example.com"})
            if created:
                user.set_password(password)
                user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role, profile.zone = role, zone
            profile.save()
            users[username] = user
        start = timezone.now() + timedelta(days=1)
        event, _ = Event.objects.get_or_create(
            title="Community Clean-up Drive",
            defaults={"description": "Help clean and improve our neighbourhood.", "zone": zone,
                      "location": "Central Community Park", "starts_at": start,
                      "ends_at": start + timedelta(hours=5), "created_by": users["organizer"]}
        )
        Shift.objects.get_or_create(event=event, title="Morning Team",
            defaults={"starts_at": start, "ends_at": start + timedelta(hours=2), "capacity": 3})
        Shift.objects.get_or_create(event=event, title="Afternoon Team",
            defaults={"starts_at": start + timedelta(hours=2), "ends_at": start + timedelta(hours=3),
                      "capacity": 2})
        Announcement.objects.get_or_create(title="Welcome volunteers",
            defaults={"zone": zone, "message": "Thank you for joining VolunteerConnect!", "created_by": users["organizer"]})
        self.stdout.write(self.style.SUCCESS("Demo data ready. Login: volunteer / Volunteer@12345"))
