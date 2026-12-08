
from django.db import models
from django.conf import settings


class Volunteer(models.Model):
    ROLE_CHOICES = [
        ('volunteer', 'Volunteer'),
        ('organizer', 'Organizer'),
        ('zone_lead', 'Zone Lead'),
        ('admin', 'Administrator'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='volunteer'
    )
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class Zone(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=200)
    zone = models.ForeignKey(
        Zone,
        on_delete=models.PROTECT,
        related_name='events'
    )
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Shift(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='shifts'
    )
    title = models.CharField(max_length=150)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title


class Signup(models.Model):
    volunteer = models.ForeignKey(
        Volunteer,
        on_delete=models.CASCADE
    )
    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name='signups'
    )
    signed_up_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['volunteer', 'shift'],
                name='unique_volunteer_shift'
            )
        ]

    def __str__(self):
        return f"{self.volunteer} - {self.shift}"


class Attendance(models.Model):
    signup = models.OneToOneField(
        Signup,
        on_delete=models.CASCADE
    )
    present = models.BooleanField(default=False)
    marked_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.signup)


class Announcement(models.Model):
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    
class ActivityLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_logs'
    )

    action = models.CharField(max_length=100)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} - {self.user}"


