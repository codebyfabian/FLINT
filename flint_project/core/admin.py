from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Activity, Event, SavedActivity, CustomUser, UserPreference, Hobby


admin.site.register(CustomUser, UserAdmin)
admin.site.register(Activity)
admin.site.register(Event)
admin.site.register(SavedActivity)


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'personality_type', 'location', 'budget_preference', 'time_preference')
    search_fields = ('user__username', 'location')


@admin.register(Hobby)
class HobbyAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'location', 'budget', 'time_per_week', 'personality_fit', 'goal', 'recurring_day')
    list_filter = ('category', 'budget', 'personality_fit', 'goal', 'recurring_day')
    search_fields = ('name', 'location')