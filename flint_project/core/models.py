from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser
class CustomUser(AbstractUser):
    age = models.IntegerField(default=0)
    country = models.CharField(max_length=100, default='')
    city = models.CharField(max_length=100, default='')

