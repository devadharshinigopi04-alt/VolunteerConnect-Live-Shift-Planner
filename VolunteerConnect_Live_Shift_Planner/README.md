# VolunteerConnect – Live Shift Planner

A Django mini-project built from the uploaded Cybernaut SRS. The assigned title and framework are retained: **VolunteerConnect - Live Shift Planner (Django)**.

## Features included
- Multi-role access: Volunteer, Organizer, Zone Lead and Administrator.
- User registration/login and server-side role checks.
- Events, zones and shifts with capacity/vacancy display.
- Shift signup with duplicate, capacity and overlapping-time checks.
- Withdraw signup and reuse the released vacancy.
- Live vacancy board using AJAX polling every 10 seconds; shows LIVE/DISCONNECTED state and last refresh.
- Zone/global announcements.
- Attendance toggle for coordinators.
- Audit history for key accepted actions.
- Django admin, demo seed data and automated tests.

## Requirements
- Python 3.10 or newer (Python 3.12 recommended).
- VS Code.
- Internet only for the first Django package installation.

## Run in VS Code (Windows)
1. Extract the ZIP.
2. Open the extracted `VolunteerConnect_Live_Shift_Planner` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Activate it:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, run this once in that terminal:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```
6. Install Django:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
7. Create database tables:
   ```powershell
   python manage.py migrate
   ```
8. Add demo data:
   ```powershell
   python manage.py seed_demo
   ```
9. Start the server:
   ```powershell
   python manage.py runserver
   ```
10. Open **http://127.0.0.1:8000/** in your browser.

## Demo logins
| Role | Username | Password |
|---|---|---|
| Volunteer | `volunteer` | `Volunteer@12345` |
| Second volunteer | `volunteer2` | `Volunteer2@12345` |
| Organizer | `organizer` | `Organizer@12345` |
| Zone Lead | `lead` | `Lead@12345` |
| Administrator | `admin` | `Admin@12345` |

All demo accounts are for local demonstration only. Change passwords before any real deployment.

## Run automated tests
```powershell
python manage.py test
```

## Useful admin setup
Create your own superuser:
```powershell
python manage.py createsuperuser
```
Admin page: http://127.0.0.1:8000/admin/

To change a user's role, sign in as a superuser and open **User profiles** in Django admin. Set role and zone.

## Important project notes
- The live board uses polling rather than WebSockets; this is one of the SRS-accepted options.
- SQLite is configured for simple local setup. The signup view uses a database transaction and row lock; SQLite serializes writes, but production multi-user concurrency should use PostgreSQL.
- No real personal or sensitive data is required. Use synthetic demo accounts.
- This is a runnable student implementation, not a security-reviewed production deployment. Set a strong `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, HTTPS and production database before deployment.

## Project structure
```
VolunteerConnect_Live_Shift_Planner/
├── manage.py
├── requirements.txt
├── README.md
├── volunteerconnect/
├── planner/
│   ├── management/commands/seed_demo.py
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── tests.py
└── templates/
```
