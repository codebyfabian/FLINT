from django.urls import path
from .import views
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', views.home, name='home'),
    path('calender/', views.calender, name='calender'),
    path('api/calendar-events/', views.calendar_events_api, name='calendar_events_api'),
    path("praeferenzen/", views.preferences, name="preferences"),
    path("activities/", views.activities, name="activities"),
    path("activities/toggle/", views.toggle_activity, name="toggle_activity"),
    path("karte/", views.hobby_map, name="hobby_map"),
    path("settings/", views.settings, name="settings"),
    

    path('register', views.register, name='register'),
    path('login', LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout', LogoutView.as_view(), name='logout'),
]