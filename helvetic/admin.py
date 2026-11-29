from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .forms import ScaleConfigForm
from .models import Scale, UserProfile, Measurement, AuthorisationToken

admin.site.unregister(User)

@admin.register(User)
class HouseholdUserAdmin(UserAdmin):
	def has_delete_permission(self, request, obj=None):
		return False


class ScaleAdmin(admin.ModelAdmin):
	form = ScaleConfigForm
	readonly_fields = ('auth_code', 'last_seen', 'battery_percent', 'fw_version')

	def save_related(self, request, form, formsets, change):
		super().save_related(request, form, formsets, change)
		form.instance.profile_syncs.exclude(profile__in=form.instance.users.all()).delete()

	def save_model(self, request, obj, form, change):
		if change:
			fields = set(form.changed_data) - {'users'}
			if fields:
				obj.save(update_fields=fields)
		else:
			super().save_model(request, obj, form, change)

	list_display = ('__str__', 'hw_address', 'ssid', 'owner')


class UserProfileAdmin(admin.ModelAdmin):
	list_display = ('user', 'short_name', 'birth_date', 'height', 'gender')


class MeasurementAdmin(admin.ModelAdmin):
	list_display = ('user', 'scale', 'when', 'weight', 'body_fat')
	list_filter = ('user', 'scale')


class AuthorisationTokenAdmin(admin.ModelAdmin):
	list_display = ('user', 'expires')


for x in (
	(Scale, ScaleAdmin),
	(UserProfile, UserProfileAdmin),
	(Measurement, MeasurementAdmin),
	(AuthorisationToken, AuthorisationTokenAdmin),
):
	admin.site.register(*x)

