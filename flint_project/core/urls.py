from django.urls import path
from .import views
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', views.home, name='home'),
    path('calender/', views.calender, name='calender'),
    path("praeferenzen/", views.preferences, name="preferences"),
    path("activities/", views.activities, name="activities"),
    path("settings/", views.settings, name="settings"),
    

    path('register', views.register, name='register'),
    path('login', LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout', LogoutView.as_view(), name='logout'),
]