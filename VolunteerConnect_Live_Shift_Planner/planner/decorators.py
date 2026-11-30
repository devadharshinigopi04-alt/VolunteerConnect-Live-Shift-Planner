from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect
from .models import UserProfile

def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            profile, _ = UserProfile.objects.get_or_create(user=request.user)
            if profile.role not in roles and not request.user.is_superuser:
                messages.error(request, "You do not have permission to perform that action.")
                return redirect("dashboard")
            return view(request, *args, **kwargs)
        return wrapped
    return decorator
