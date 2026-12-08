from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import (
    Shift,
    Signup,
    Attendance,
    ActivityLog,
)


def get_user_role(user):
    return getattr(
        getattr(user, "profile", None),
        "role",
        "VOLUNTEER"
    )


def home(request):
    shifts = Shift.objects.select_related(
        "event", "zone"
    ).filter(event__is_active=True)

    my_signups = set()

    if request.user.is_authenticated:
        my_signups = set(
            Signup.objects.filter(
                volunteer=request.user,
                status="CONFIRMED"
            ).values_list("shift_id", flat=True)
        )

    return render(
        request,
        "planner/home.html",
        {
            "shifts": shifts,
            "my_signups": my_signups,
        }
    )


@login_required
def signup_for_shift(request, shift_id):
    if request.method != "POST":
        return redirect("home")

    shift = get_object_or_404(
        Shift.objects.select_related("event"),
        pk=shift_id
    )

    if shift.start_time <= timezone.now():
        messages.error(
            request,
            "This shift has already started or passed."
        )
        return redirect("home")

    with transaction.atomic():
        locked_shift = Shift.objects.select_for_update().get(
            pk=shift.pk
        )

        existing = Signup.objects.filter(
            shift=locked_shift,
            volunteer=request.user
        ).first()

        if existing and existing.status == "CONFIRMED":
            messages.info(
                request,
                "You are already registered for this shift."
            )
            return redirect("home")

        overlap = Signup.objects.filter(
            volunteer=request.user,
            status="CONFIRMED",
            shift__start_time__lt=locked_shift.end_time,
            shift__end_time__gt=locked_shift.start_time,
        ).exclude(shift=locked_shift).exists()

        if overlap:
            messages.error(
                request,
                "You already have another shift during this time."
            )
            return redirect("home")

        count = Signup.objects.filter(
            shift=locked_shift,
            status="CONFIRMED"
        ).count()

        if count >= locked_shift.capacity:
            messages.error(
                request,
                "Sorry, this shift is full."
            )
            return redirect("home")

        if existing:
            existing.status = "CONFIRMED"
            existing.save(update_fields=["status"])
        else:
            existing = Signup.objects.create(
                shift=locked_shift,
                volunteer=request.user
            )

        ActivityLog.objects.create(
            user=request.user,
            action="SIGNUP",
            description=(
                f"{request.user.username} registered for "
                f"{locked_shift.title}."
            ),
            shift=locked_shift,
        )

    messages.success(
        request,
        "Your shift signup is confirmed."
    )

    return redirect("home")


@login_required
def withdraw_from_shift(request, shift_id):
    if request.method == "POST":
        signup = get_object_or_404(
            Signup,
            shift_id=shift_id,
            volunteer=request.user,
            status="CONFIRMED"
        )

        signup.status = "WITHDRAWN"
        signup.save(update_fields=["status"])

        ActivityLog.objects.create(
            user=request.user,
            action="WITHDRAW",
            description=(
                f"{request.user.username} withdrew from "
                f"{signup.shift.title}."
            ),
            shift=signup.shift,
        )

        messages.success(
            request,
            "You have withdrawn from the shift."
        )

    return redirect("home")


@login_required
def organizer_dashboard(request):
    role = get_user_role(request.user)

    is_admin = role == "ADMIN" or request.user.is_superuser
    is_organizer = role == "ORGANIZER"
    is_zone_lead = role == "ZONE_LEAD"

    if not (is_admin or is_organizer or is_zone_lead):
        return HttpResponseForbidden(
            "Organizer or Zone Lead access only."
        )

    shifts = Shift.objects.select_related(
        "event", "zone"
    )
    if is_zone_lead:
        shifts = shifts.filter(
            zone__zone_lead=request.user
        )

    shifts = shifts.annotate(
        registered_count=Count(
            "signups",
            filter=Q(signups__status="CONFIRMED"),
            distinct=True
        ),
        present_count=Count(
            "signups__attendance",
            filter=Q(
                signups__status="CONFIRMED",
                signups__attendance__present=True
            ),
            distinct=True
        ),
        pending_count=Count(
            "signups",
            filter=(
                Q(signups__status="CONFIRMED")
                & (
                    Q(signups__attendance__present=False)
                    | Q(signups__attendance__isnull=True)
                )
            ),
            distinct=True
        )
    )

    return render(
        request,
        "planner/organizer.html",
        {"shifts": shifts}
    )


@login_required
def mark_attendance(request, signup_id):
    role = get_user_role(request.user)

    is_admin = role == "ADMIN" or request.user.is_superuser
    is_organizer = role == "ORGANIZER"
    is_zone_lead = role == "ZONE_LEAD"

    if not (is_admin or is_organizer or is_zone_lead):
        return HttpResponseForbidden(
            "Organizer or Zone Lead access only."
        )

    signup = get_object_or_404(
        Signup.objects.select_related("shift__zone"),
        pk=signup_id,
        status="CONFIRMED"
    )

    # Zone Leads can mark attendance only in their assigned zone.
    if is_zone_lead:
        if (
            signup.shift.zone is None
            or signup.shift.zone.zone_lead_id != request.user.id
        ):
            return HttpResponseForbidden(
                "You can only mark attendance for your assigned zone."
            )

    if request.method == "POST":
        Attendance.objects.update_or_create(
            signup=signup,
            defaults={
                "marked_by": request.user,
                "present": True,
            }
        )

        ActivityLog.objects.create(
            user=request.user,
            action="ATTENDANCE",
            description=(
                f"Attendance marked present for "
                f"{signup.volunteer.username} "
                f"in {signup.shift.title}."
            ),
            shift=signup.shift,
        )

        messages.success(
            request,
            f"Attendance marked for {signup.volunteer.username}."
        )

    return redirect("organizer_dashboard")
