from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from planner.models import Profile, Event, Zone, Shift

class Command(BaseCommand):
    help = "Create sample VolunteerConnect users, event, zones and shifts."

    def handle(self, *args, **options):
        organizer, _ = User.objects.get_or_create(username="organizer", defaults={"email": "organizer@example.test"})
        organizer.set_password("DemoPass123!")
        organizer.save()
        Profile.objects.update_or_create(user=organizer, defaults={"role": "ORGANIZER"})

        volunteer, _ = User.objects.get_or_create(username="volunteer", defaults={"email": "volunteer@example.test"})
        volunteer.set_password("DemoPass123!")
        volunteer.save()
        Profile.objects.update_or_create(user=volunteer, defaults={"role": "VOLUNTEER"})

        event, created = Event.objects.get_or_create(
            name="Community Clean-Up Day",
            defaults={
                "description": "A sample community event for demonstrating volunteer scheduling.",
                "event_date": timezone.localdate() + timedelta(days=7),
                "location": "Community Park",
                "created_by": organizer,
            },
        )
        zone, _ = Zone.objects.get_or_create(event=event, name="Park Area")
        if not event.shifts.exists():
            start = timezone.now() + timedelta(days=7)
            start = start.replace(hour=9, minute=0, second=0, microsecond=0)
            for title, offset, capacity in [
                ("Morning Clean-up", 0, 5),
                ("Midday Water Station", 2, 8),
                ("Afternoon Sorting Team", 4, 6),
            ]:
                Shift.objects.create(
                    event=event, zone=zone, title=title,
                    start_time=start + timedelta(hours=offset),
                    end_time=start + timedelta(hours=offset + 2),
                    capacity=capacity,
                    description="Help the team complete this event activity.",
                )
        self.stdout.write(self.style.SUCCESS("Demo data ready. Organizer and volunteer accounts created."))
