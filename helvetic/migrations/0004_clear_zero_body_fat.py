from django.db import migrations


def clear_zero_body_fat(apps, schema_editor):
	"""
	The scale sends 0 when it cannot measure body fat. Store that as no value.
	"""
	Measurement = apps.get_model('helvetic', 'Measurement')
	Measurement.objects.filter(body_fat=0).update(body_fat=None)


class Migration(migrations.Migration):

	dependencies = [
		('helvetic', '0003_profile_display_name_goal'),
	]

	operations = [
		migrations.RunPython(clear_zero_body_fat, migrations.RunPython.noop),
	]
