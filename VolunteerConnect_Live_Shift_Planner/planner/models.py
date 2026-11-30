from django.conf import settings
from django.db import models
from django.utils import timezone

class Zone(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=250, blank=True)
    def __str__(self):
        return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("VOLUNTEER", "Volunteer"),
        ("ORGANIZER", "Organizer"),
        ("ZONE_LEAD", "Zone Lead"),
        ("ADMIN", "Administrator"),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="VOLUNTEER")
    zone = models.ForeignKey(Zone, null=True, blank=True, on_delete=models.SET_NULL)
    def __str__(self):
        return f"{self.user.username} ({self.role})"

class Event(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    zone = models.ForeignKey(Zone, on_delete=models.PROTECT, related_name="events")
    location = models.CharField(max_length=180)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_events")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["starts_at"]
    def __str__(self):
        return self.title
    @property
    def upcoming(self):
        return self.ends_at >= timezone.now()

class Shift(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="shifts")
    title = models.CharField(max_length=120)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ["starts_at"]
    def __str__(self):
        return f"{self.event.title} - {self.title}"
    @property
    def confirmed_count(self):
        return self.signups.filter(status="CONFIRMED").count()
    @property
    def vacancies(self):
        return max(0, self.capacity - self.confirmed_count)

class Signup(models.Model):
    STATUS_CHOICES = [("CONFIRMED", "Confirmed"), ("WITHDRAWN", "Withdrawn")]
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="signups")
    volunteer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shift_signups")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="CONFIRMED")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["shift", "volunteer"], name="unique_volunteer_shift")]
        ordering = ["created_at"]
    def __str__(self):
        return f"{self.volunteer.username}: {self.shift}"

class Attendance(models.Model):
    signup = models.OneToOneField(Signup, on_delete=models.CASCADE, related_name="attendance")
    checked_in = models.BooleanField(default=False)
    checked_at = models.DateTimeField(null=True, blank=True)

class Announcement(models.Model):
    zone = models.ForeignKey(Zone, null=True, blank=True, on_delete=models.CASCADE, help_text="Leave blank to announce to all zones.")
    title = models.CharField(max_length=150)
    message = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]

class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=100)
    object_type = models.CharField(max_length=80)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    old_state = models.TextField(blank=True)
    new_state = models.TextField(blank=True)
    result = models.CharField(max_length=30, default="SUCCESS")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
