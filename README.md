# VolunteerConnect – Live Shift Planner (Starter)

A beginner-friendly Django starter application based on the assigned SRS.

## Included in this first build
- Login/logout using Django authentication
- Volunteer and organizer roles (stored in a profile)
- Event and shift listings
- Volunteer shift signup and withdrawal
- Server-side checks for shift capacity and overlapping shifts
- Organizer dashboard
- Attendance recording
- SQLite database
- Sample demo data

This is a local development starter, not a production deployment. The first version uses regular page refreshes; live polling/WebSockets, expanded audit history, automated tests, and a polished UI are planned for later development.

## Requirements
- Windows 10/11 (or macOS/Linux)
- Python 3.10 or newer
- Internet connection for the first installation (to install Django)

## Windows setup
1. Extract the ZIP file.
2. Open the extracted `volunteerconnect_starter` folder in VS Code.
3. Open Terminal → New Terminal.
4. Run these commands one at a time:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

5. Open this address in your browser: http://127.0.0.1:8000/

If `py` is not recognized, try replacing `py` with `python`.

## Demo accounts
- Organizer: `organizer` / `DemoPass123!`
- Volunteer: `volunteer` / `DemoPass123!`

Change these passwords before using the project beyond local demonstration.

## Useful pages
- Home / shift list: http://127.0.0.1:8000/
- Login: http://127.0.0.1:8000/accounts/login/
- Organizer dashboard: http://127.0.0.1:8000/organizer/
- Django admin: http://127.0.0.1:8000/admin/

The demo organizer can access the organizer dashboard. To use Django admin, create a superuser:
```powershell
py manage.py createsuperuser
```

## Stop the server
Press `Ctrl + C` in the terminal.

## Project structure
- `volunteerconnect/` – Django project configuration
- `planner/` – application models, views, URLs, and demo-data command
- `templates/` – HTML pages
- `static/` – CSS styling

## Important
The assigned SRS is broader than this first runnable version. We will build the remaining required features incrementally and explain the code after you run each stage. Do not upload real personal information into this demo.
