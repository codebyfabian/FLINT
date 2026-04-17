from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Activity, Event, SavedActivity, CustomUser, UserPreference

# Register your models here.
admin.site.register(CustomUser, UserAdmin)
admin.site.register(UserPreference)
admin.site.register(Activity)
admin.site.register(Event)
admin.site.register(SavedActivity)