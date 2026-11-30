from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Event, Shift, Announcement, Zone

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["title", "description", "zone", "location", "starts_at", "ends_at"]
        widgets = {
            "starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "ends_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
    def clean(self):
        data = super().clean()
        start, end = data.get("starts_at"), data.get("ends_at")
        if start and end and end <= start:
            raise forms.ValidationError("Event end time must be after its start time.")
        return data

class ShiftForm(forms.ModelForm):
    class Meta:
        model = Shift
        fields = ["title", "starts_at", "ends_at", "capacity"]
        widgets = {
            "starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "ends_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
    def clean(self):
        data = super().clean()
        start, end = data.get("starts_at"), data.get("ends_at")
        if start and end and end <= start:
            raise forms.ValidationError("Shift end time must be after its start time.")
        if data.get("capacity") is not None and data["capacity"] < 1:
            raise forms.ValidationError("Capacity must be at least 1.")
        return data

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["zone", "title", "message"]
