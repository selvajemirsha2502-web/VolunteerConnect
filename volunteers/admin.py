
from django.contrib import admin
from .models import Volunteer, Zone, Event, Shift, Signup, Attendance, Announcement, ActivityLog

admin.site.register(Volunteer)
admin.site.register(Zone)
admin.site.register(Event)
admin.site.register(Shift)
admin.site.register(Signup)
admin.site.register(Attendance)
admin.site.register(Announcement)
admin.site.register(ActivityLog)

