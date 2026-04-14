from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("praeferenzen/", views.preferences, name="preferences"),

]