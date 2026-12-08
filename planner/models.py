from django.conf import settings
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    ROLE_CHOICES = [
        ("VOLUNTEER", "Volunteer"),
        ("ZONE_LEAD", "Zone Lead"),
        ("ORGANIZER", "Organizer"),
        ("ADMIN", "Administrator")
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default="VOLUNTEER")

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

class Event(models.Model):
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    event_date = models.DateField()
    location = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_events")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["event_date", "name"]

    def __str__(self):
        return self.name

class Zone(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="zones"
    )
    name = models.CharField(max_length=100)

    zone_lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="led_zones"
    )

    class Meta:
        unique_together = [("event", "name")]

    def __str__(self):
        return f"{self.event.name} – {self.name}"
    
class Shift(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="shifts")
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="shifts")
    title = models.CharField(max_length=120)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=1)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return f"{self.title} – {self.start_time:%d %b %H:%M}"

    @property
    def confirmed_count(self):
        return self.signups.filter(status="CONFIRMED").count()

    @property
    def vacancies(self):
        return max(self.capacity - self.confirmed_count, 0)

class Signup(models.Model):
    STATUS_CHOICES = [("CONFIRMED", "Confirmed"), ("WITHDRAWN", "Withdrawn")]
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="signups")
    volunteer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shift_signups")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="CONFIRMED")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["shift", "volunteer"], name="unique_volunteer_shift")]

    def __str__(self):
        return f"{self.volunteer.username} – {self.shift.title}"

class Attendance(models.Model):
    signup = models.OneToOneField(Signup, on_delete=models.CASCADE, related_name="attendance")
    marked_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    present = models.BooleanField(default=False)
    marked_at = models.DateTimeField(auto_now=True)

class Announcement(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="announcements")
    message = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ("SIGNUP", "Volunteer Registered"),
        ("WITHDRAW", "Volunteer Withdrew"),
        ("ATTENDANCE", "Attendance Marked"),
        ("EVENT", "Event Created or Updated"),
        ("SHIFT", "Shift Created or Updated"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES
    )

    description = models.TextField()

    shift = models.ForeignKey(
        Shift,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_action_display()} - {self.created_at}"