from django.contrib import admin
from .models import (
    Profile,
    Event,
    Zone,
    Shift,
    Signup,
    Attendance,
    Announcement,
    ActivityLog,
)


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = (
        "action",
        "user",
        "shift",
        "created_at",
    )
    list_filter = ("action", "created_at")
    search_fields = ("user__username", "description")
    readonly_fields = (
        "user",
        "action",
        "description",
        "shift",
        "created_at",
    )


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "zone_lead")
    list_filter = ("event",)
    search_fields = ("name", "zone_lead__username")


admin.site.register(Profile)
admin.site.register(Event)
admin.site.register(Shift)
admin.site.register(Signup)
admin.site.register(Attendance)
admin.site.register(Announcement)