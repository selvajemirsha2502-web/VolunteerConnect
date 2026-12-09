
from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('volunteers/', views.volunteers_list, name='volunteers'),
    path('events/', views.events_list, name='events'),
    path('shifts/', views.shifts_list, name='shifts'),
    path('attendance/', views.attendance_list, name='attendance'),
    path('announcements/', views.announcements_list, name='announcements'),
    path('activity-history/', views.activity_history, name='activity_history'),
    path('signup/', views.shift_signup, name='shift_signup'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('events/create/', views.create_event, name='create_event'),
    path('shifts/create/', views.create_shift, name='create_shift'),
]
