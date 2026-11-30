from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("events/create/", views.event_create, name="event_create"),
    path("events/<int:pk>/", views.event_detail, name="event_detail"),
    path("events/<int:event_pk>/shifts/create/", views.shift_create, name="shift_create"),
    path("shifts/<int:pk>/signup/", views.signup_shift, name="signup_shift"),
    path("signups/<int:pk>/withdraw/", views.withdraw_signup, name="withdraw_signup"),
    path("announcements/create/", views.announcement_create, name="announcement_create"),
    path("api/live-status/", views.live_status, name="live_status"),
    path("signups/<int:signup_pk>/attendance/", views.attendance_toggle, name="attendance_toggle"),
    path("audit/", views.audit_logs, name="audit_logs"),
]
