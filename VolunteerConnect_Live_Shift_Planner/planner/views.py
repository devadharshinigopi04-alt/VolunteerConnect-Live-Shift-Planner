from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .decorators import role_required
from .forms import RegisterForm, EventForm, ShiftForm, AnnouncementForm
from .models import Event, Shift, Signup, Announcement, AuditLog, UserProfile, Attendance

def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        AuditLog.objects.create(actor=user, action="REGISTER", object_type="User", object_id=user.id)
        messages.success(request, "Account created. Welcome to VolunteerConnect!")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})

@login_required
def dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    events = Event.objects.select_related("zone").prefetch_related("shifts").filter(ends_at__gte=timezone.now())

    if profile.role == "VOLUNTEER" and profile.zone_id:
        events = events.filter(zone=profile.zone)

    query = request.GET.get("q", "").strip()

    if query:
        events = events.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )

    signups = Signup.objects.filter(
        volunteer=request.user,
        status="CONFIRMED"
    ).select_related("shift__event")

    announcements = Announcement.objects.all().select_related("created_by").order_by("-id")[:6]

    return render(request, "planner/dashboard.html", {
        "events": events,
        "signups": signups,
        "announcements": announcements,
        "profile": profile,
        "query": query,
        "volunteer_count": UserProfile.objects.filter(role="VOLUNTEER").count(),
        "shift_count": Shift.objects.filter(ends_at__gte=timezone.now()).count(),
    })

@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event.objects.select_related("zone"), pk=pk)
    shifts = event.shifts.all()
    my_signups = {
        s.shift_id: s
        for s in Signup.objects.filter(volunteer=request.user, shift__event=event)
    }
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    return render(request, "planner/event_detail.html", {
        "event": event,
        "shifts": shifts,
        "my_signups": my_signups,
        "profile": profile,
    })
    
@login_required
def signup_shift(request, pk):
    if request.method != "POST":
        return redirect("dashboard")

    with transaction.atomic():
        shift = get_object_or_404(
            Shift.objects.select_for_update().select_related("event"),
            pk=pk
        )

        existing = Signup.objects.filter(
            shift=shift,
            volunteer=request.user
        ).first()

        if existing and existing.status == "CONFIRMED":
            messages.info(request, "You are already signed up for this shift.")
            return redirect("event_detail", pk=shift.event_id)

        if shift.ends_at <= timezone.now():
            messages.error(request, "This shift has already ended.")
            return redirect("event_detail", pk=shift.event_id)

        overlap = Signup.objects.filter(
            volunteer=request.user,
            status="CONFIRMED",
            shift__starts_at__lt=shift.ends_at,
            shift__ends_at__gt=shift.starts_at
        ).exclude(shift=shift).exists()

        if overlap:
            messages.error(request, "Schedule conflict: you already have an overlapping confirmed shift.")
            return redirect("event_detail", pk=shift.event_id)

        confirmed = Signup.objects.filter(
            shift=shift,
            status="CONFIRMED"
        ).count()

        if confirmed >= shift.capacity:
            messages.error(request, "Sorry, this shift is full. Please choose another vacancy.")
            return redirect("event_detail", pk=shift.event_id)

        try:
            if existing:
                existing.status = "CONFIRMED"
                existing.save(update_fields=["status", "updated_at"])
                signup = existing
            else:
                signup = Signup.objects.create(
                    shift=shift,
                    volunteer=request.user
                )

            AuditLog.objects.create(
                actor=request.user,
                action="SHIFT_SIGNUP",
                object_type="Signup",
                object_id=signup.id,
                new_state=f"shift={shift.id}; status=CONFIRMED"
            )

            Attendance.objects.get_or_create(signup=signup)
            messages.success(request, "Your shift signup is confirmed.")

        except IntegrityError:
            messages.error(request, "This signup was already processed. Refresh and try again.")

    return redirect("event_detail", pk=shift.event_id)



@login_required
def withdraw_signup(request, pk):
    if request.method != "POST":
        return redirect("dashboard")

    signup = get_object_or_404(
        Signup.objects.select_related("shift__event"),
        pk=pk,
        volunteer=request.user
    )

    if signup.status == "CONFIRMED":
        signup.status = "WITHDRAWN"
        signup.save(update_fields=["status", "updated_at"])
        AuditLog.objects.create(
            actor=request.user,
            action="SHIFT_WITHDRAW",
            object_type="Signup",
            object_id=signup.id
        )
        messages.success(request, "Your shift signup has been withdrawn.")

    return redirect("event_detail", pk=signup.shift.event_id)

@login_required
@role_required("ORGANIZER", "ZONE_LEAD", "ADMIN")
def event_create(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.created_by = request.user
        event.save()
        AuditLog.objects.create(actor=request.user, action="CREATE_EVENT", object_type="Event", object_id=event.id)
        messages.success(request, "Event created. Add shifts from its event page.")
        return redirect("event_detail", pk=event.id)
    return render(request, "planner/form.html", {"form": form, "heading": "Create event"})

@login_required
@role_required("ORGANIZER", "ZONE_LEAD", "ADMIN")
def shift_create(request, event_pk):
    event = get_object_or_404(Event, pk=event_pk)
    form = ShiftForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        shift = form.save(commit=False)
        shift.event = event
        if shift.starts_at < event.starts_at or shift.ends_at > event.ends_at:
            form.add_error(None, "Shift must be within the event start and end times.")
        else:
            shift.save()
            AuditLog.objects.create(actor=request.user, action="CREATE_SHIFT", object_type="Shift", object_id=shift.id)
            messages.success(request, "Shift added.")
            return redirect("event_detail", pk=event.id)
    return render(request, "planner/form.html", {"form": form, "heading": "Add shift", "cancel_url": event.get_absolute_url() if hasattr(event, "get_absolute_url") else f"/events/{event.id}/"})

@login_required
@role_required("ORGANIZER", "ZONE_LEAD", "ADMIN")
def announcement_create(request):
    form = AnnouncementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.created_by = request.user
        item.save()
        AuditLog.objects.create(actor=request.user, action="CREATE_ANNOUNCEMENT", object_type="Announcement", object_id=item.id)
        messages.success(request, "Announcement published.")
        return redirect("dashboard")
    return render(request, "planner/form.html", {"form": form, "heading": "Publish announcement"})

@login_required
def live_status(request):
    shifts = Shift.objects.filter(ends_at__gte=timezone.now()).select_related("event").order_by("starts_at")[:50]
    data = [{
        "id": s.id, "event": s.event.title, "title": s.title,
        "starts": timezone.localtime(s.starts_at).strftime("%d %b %Y, %I:%M %p"),
        "capacity": s.capacity, "confirmed": s.confirmed_count, "vacancies": s.vacancies
    } for s in shifts]
    latest = AuditLog.objects.first()
    return JsonResponse({"shifts": data, "last_update": timezone.localtime(latest.created_at).isoformat() if latest else None})

@login_required
@role_required("ORGANIZER", "ZONE_LEAD", "ADMIN")
def attendance_toggle(request, signup_pk):
    if request.method != "POST":
        return redirect("dashboard")
    signup = get_object_or_404(Signup.objects.select_related("shift__event"), pk=signup_pk)
    attendance, _ = Attendance.objects.get_or_create(signup=signup)
    attendance.checked_in = not attendance.checked_in
    attendance.checked_at = timezone.now() if attendance.checked_in else None
    attendance.save()
    AuditLog.objects.create(actor=request.user, action="ATTENDANCE_UPDATE", object_type="Attendance",
                            object_id=attendance.id, new_state=f"checked_in={attendance.checked_in}")
    messages.success(request, "Attendance updated.")
    return redirect("event_detail", pk=signup.shift.event_id)

@login_required
@role_required("ADMIN", "ZONE_LEAD")
def audit_logs(request):
    logs = AuditLog.objects.select_related("actor")[:100]
    return render(request, "planner/audit.html", {"logs": logs})
