
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Volunteer, Event, Shift, Attendance, Announcement, Signup, ActivityLog, Zone
from django.http import HttpResponseForbidden
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from datetime import datetime


def login_view(request):
    error = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            error = "Invalid username or password."

    return render(
        request,
        "volunteers/login.html",
        {"error": error}
    )


def register_view(request):
    error = None

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        phone = request.POST.get("phone", "").strip()

        if not username or not password:
            error = "Please fill all required fields."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif User.objects.filter(username=username).exists():
            error = "Username already exists."

        else:
            try:
                validate_password(password)

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

                Volunteer.objects.create(
                    user=user,
                    phone=phone
                )

                login(request, user)
                return redirect("dashboard")

            except ValidationError as exc:
                error = " ".join(exc.messages)

    return render(
        request,
        "volunteers/register.html",
        {"error": error}
    )




@login_required
def dashboard(request):
    context = {
        'total_volunteers': Volunteer.objects.count(),
        'upcoming_events': Event.objects.count(),
        'available_shifts': Shift.objects.count(),
        'username': request.user.username,
        'upcoming_activities': Event.objects.filter(
            start_date__gte=timezone.now()
        ).order_by('start_date')[:5],
    }

    return render(
        request,
        "volunteers/dashboard.html",
        context
    )



@login_required
def volunteers_list(request):
    volunteers = Volunteer.objects.select_related('user').all()

    return render(
        request,
        "volunteers/volunteers.html",
        {"volunteers": volunteers}
    )


@login_required
def events_list(request):
    events = Event.objects.select_related('zone').all().order_by('start_date')

    return render(
        request,
        "volunteers/events.html",
        {"events": events}
    )

@login_required
def shifts_list(request):
    shifts = Shift.objects.select_related('event').all()

    return render(
        request,
        "volunteers/shifts.html",
        {"shifts": shifts}
    )




@login_required
def attendance_list(request):
    volunteer_profile = getattr(request.user, "volunteer", None)

    can_mark_attendance = request.user.is_superuser or (
        volunteer_profile is not None
        and volunteer_profile.role in ["organizer", "admin"]
    )

    signups = Signup.objects.select_related(
        'volunteer__user',
        'shift__event'
    ).all()

    if request.method == "POST":

        if not can_mark_attendance:
            return HttpResponseForbidden(
                "Only organizers and administrators can mark attendance."
            )

        signup_id = request.POST.get("signup_id")
        signup = Signup.objects.get(id=signup_id)

        Attendance.objects.update_or_create(
            signup=signup,
            defaults={'present': True}
        )

        ActivityLog.objects.create(
    user=request.user,
    action="Attendance Marked",
    details=f"Marked {signup.volunteer.user.username} present for {signup.shift.title}"
)

        return redirect("attendance")

    return render(
        request,
        "volunteers/attendance.html",
        {
            "signups": signups,
            "can_mark_attendance": can_mark_attendance
        }
    )




@login_required
def shift_signup(request):
    volunteer = request.user.volunteer
    shifts = Shift.objects.select_related('event').all()

    message = None

    if request.method == "POST":
        shift_id = request.POST.get("shift_id")
        shift = Shift.objects.get(id=shift_id)

        if Signup.objects.filter(
            volunteer=volunteer,
            shift=shift
        ).exists():
            message = "You have already signed up for this shift."

        elif Signup.objects.filter(
            volunteer=volunteer,
            shift__start_time__lt=shift.end_time,
            shift__end_time__gt=shift.start_time
        ).exclude(shift=shift).exists():
            message = "You already have another shift during this time."

        elif Signup.objects.filter(
            shift=shift
        ).count() >= shift.capacity:
            message = "Sorry, this shift is already full."

        else:
            Signup.objects.create(
                volunteer=volunteer,
                shift=shift
            )

            ActivityLog.objects.create(
                user=request.user,
                action="Shift Signup",
                details=f"Signed up for {shift.title}"
            )

            message = "Successfully signed up for the shift!"

    for shift in shifts:
        shift.signup_count = Signup.objects.filter(
            shift=shift
        ).count()

        shift.available_seats = (
            shift.capacity - shift.signup_count
        )

        shift.is_signed_up = Signup.objects.filter(
            volunteer=volunteer,
            shift=shift
        ).exists()

    return render(
        request,
        "volunteers/signup.html",
        {
            "shifts": shifts,
            "message": message
        }
    )




@login_required
def activity_history(request):
    volunteer_profile = getattr(request.user, "volunteer", None)

    can_view_history = request.user.is_superuser or (
        volunteer_profile is not None
        and volunteer_profile.role in ["organizer", "admin"]
    )

    if not can_view_history:
        return HttpResponseForbidden(
            "Only organizers and administrators can view activity history."
        )

    activities = ActivityLog.objects.select_related('user').all()

    return render(
        request,
        "volunteers/activity_history.html",
        {"activities": activities}
    )



@login_required
def announcements_list(request):
    announcements = Announcement.objects.all().order_by('-created_at')

    return render(
        request,
        "volunteers/announcements.html",
        {"announcements": announcements}
    )


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def create_event(request):
    error = None

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        location = request.POST.get("location", "").strip()
        zone_name = request.POST.get("zone", "").strip()
        start_date = request.POST.get("start_date", "")
        end_date = request.POST.get("end_date", "")

        if not all([title, description, location, zone_name,
                    start_date, end_date]):
            error = "Please fill all fields."

        else:
            try:
                start = datetime.fromisoformat(start_date)
                end = datetime.fromisoformat(end_date)

                if timezone.is_naive(start):
                    start = timezone.make_aware(start)

                if timezone.is_naive(end):
                    end = timezone.make_aware(end)

                if end <= start:
                    raise ValueError("End date must be after start date.")

                zone, created = Zone.objects.get_or_create(
                    name=zone_name
                )

                Event.objects.create(
                    title=title,
                    description=description,
                    location=location,
                    zone=zone,
                    start_date=start,
                    end_date=end
                )

                return redirect("/events/")

            except ValueError as exc:
                error = str(exc) or "Invalid date or time."

    return render(
        request,
        "volunteers/create_event.html",
        {"error": error}
    )

@login_required
def create_shift(request):
    error = None
    events = Event.objects.all()

    if request.method == "POST":
        event_id = request.POST.get("event")
        title = request.POST.get("title", "").strip()
        start_time = request.POST.get("start_time", "")
        end_time = request.POST.get("end_time", "")
        capacity = request.POST.get("capacity", "1")

        try:
            event = Event.objects.get(id=event_id)
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            capacity = int(capacity)

            if end <= start:
                raise ValueError("End time must be after start time.")

            if capacity < 1:
                raise ValueError("Capacity must be at least 1.")

            if not title:
                raise ValueError("Please enter a shift name.")

            if timezone.is_naive(start):
                start = timezone.make_aware(start)

            if timezone.is_naive(end):
                end = timezone.make_aware(end)

            Shift.objects.create(
                event=event,
                title=title,
                start_time=start,
                end_time=end,
                capacity=capacity
            )

            return redirect("/shifts/")

        except (ValueError, Event.DoesNotExist):
            error = "Please enter valid shift details."

    return render(
        request,
        "volunteers/create_shift.html",
        {"events": events, "error": error}
    )

