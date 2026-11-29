from datetime import datetime, timedelta, timezone
from dateutil.relativedelta import relativedelta
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
import secrets
import string

def utcnow():
	return datetime.now(timezone.utc)

class Scale(models.Model):
	PROFILE_LIMIT = 8
	registered_at = models.DateTimeField(null=True, editable=False)
	last_reading_received_at = models.DateTimeField(null=True, editable=False)
	last_registration_id = models.PositiveBigIntegerField(null=True, editable=False)

	name = models.CharField(
		'Scale name',
		max_length=64,
		blank=True,
		help_text='For example, Upstairs. Leave blank to use the default name.'
	)

	hw_address = models.CharField(
		'Hardware address',
		max_length=12,
		help_text='Ethernet address of the Aria.'
	)

	ssid = models.CharField(
		'SSID',
		max_length=64,
		help_text='SSID of the WiFi network the Aria is connected to.'
	)

	fw_version = models.PositiveIntegerField(
		'Firmware version',
		null=True,
		blank=True,
	)

	battery_percent = models.PositiveIntegerField(
		'Battery percent remaining',
		null=True,
		blank=True
	)

	last_seen = models.DateTimeField(
		'Time of the last upload from the scale',
		null=True,
		blank=True
	)

	members_can_claim = models.BooleanField(
		'Scale users can claim guest weigh-ins',
		default=False,
		help_text='Users assigned to this scale can see its guest weigh-ins and claim their own.'
	)

	auth_code = models.CharField(
		'Authorisation code, in base16 encoding',
		max_length=32,
		null=True,
		blank=True
	)

	POUNDS = 0x00
	STONES = 0x01
	KILOGRAMS = 0x02
	UNIT_CHOICES = (
		(POUNDS, 'Pounds'),
		(STONES, 'Stones'),
		(KILOGRAMS, 'Kilograms')
	)

	unit = models.PositiveIntegerField(
		'Unit of measure',
		choices=UNIT_CHOICES,
		default=KILOGRAMS,
		help_text='Display units for the scale.'
	)

	owner = models.ForeignKey(
		User,
		on_delete=models.PROTECT,
		help_text='Owner of these scales.',
		related_name='owned_scales'
	)

	users = models.ManyToManyField(
		'UserProfile',
		help_text='UserProfiles for the users of this scale.',
		related_name='used_scales',
		blank=True
	)

	def response_profiles(self):
		return self.users.filter(user__is_active=True, birth_date__isnull=False, height__gt=0).select_related(
			'user').order_by('pk')[:self.PROFILE_LIMIT]

	def __str__(self):
		return self.name or (f'Aria {self.pk}' if self.pk is not None else 'Aria')

class UserProfile(models.Model):
	user = models.OneToOneField(
		User,
		on_delete=models.CASCADE,
	)

	short_name = models.CharField(
		max_length=20,
		help_text='Short name for the user, displayed on the scales'
	)

	display_name = models.CharField(
		max_length=40,
		blank=True,
		help_text='Name shown in the phone app. The login name is used when empty.'
	)

	birth_date = models.DateField(
		null=True,
		blank=True,
		help_text='Date when the user was born.'
	)

	height = models.PositiveIntegerField(
		null=True,
		blank=True,
		help_text='Height of the user, in millimetres. Used to calculate body fat.'
	)

	MALE = 0x02
	FEMALE = 0x00
	UNKNOWN = 0x34
	GENDER_CHOICES = (
		(MALE, 'Male'),
		(FEMALE, 'Female'),
		(UNKNOWN, 'Unknown')
	)

	gender = models.PositiveIntegerField(
		choices=GENDER_CHOICES,
		default=UNKNOWN,
		help_text='Biological gender of the user. Used to calculate body fat.'
	)

	def __str__(self):
		return str(self.user)

	def latest_measurement(self):
		"""
		Returns the last measurement for the user, or None if no measurement
		exists.
		"""
		return self.user.measurement.all().order_by('-when').first()

	def age(self, from_date=None):
		"""
		Returns the age of the user, in years.

		If no argument is specified, the age is calculated relative to today (in
		UTC).
		"""
		if self.birth_date is None:
			return None
		if from_date is None:
			from_date = utcnow().date()
		return relativedelta(from_date, self.birth_date).years

	@property
	def height_cm(self):
		return self.height // 10 if self.height is not None else None

	@property
	def ready_for_scale(self):
		return self.birth_date is not None and bool(self.height)

	def short_name_formatted(self):
		return str(self.short_name)[:20].upper().ljust(20)

class ScaleAlertSetting(models.Model):
	"""
	How one user wants warnings for one scale. A user can snooze the
	warnings until a time, or turn them off.
	"""
	user = models.ForeignKey(
		User,
		on_delete=models.CASCADE,
		related_name='scale_alert_settings',
	)

	scale = models.ForeignKey(
		'Scale',
		on_delete=models.CASCADE,
		related_name='alert_settings',
	)

	snoozed_until = models.DateTimeField(
		null=True,
		blank=True,
		help_text='No warnings for this scale until this time.'
	)

	muted = models.BooleanField(
		default=False,
		help_text='No warnings for this scale until the user turns them on again.'
	)

	class Meta:
		constraints = [
			models.UniqueConstraint(fields=['user', 'scale'], name='one_alert_setting_per_scale'),
		]

class GuestDismissal(models.Model):
	"""
	A user said that a guest weigh-in is not theirs. The app does not ask
	that user about it again.
	"""
	NOT_ME = 'not_me'
	SENT_BACK = 'sent_back'
	KIND_CHOICES = (
		(NOT_ME, 'Not me'),
		(SENT_BACK, 'Sent back to Guest'),
	)

	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guest_dismissals')
	measurement = models.ForeignKey('Measurement', on_delete=models.CASCADE, related_name='dismissals')
	kind = models.CharField(
		max_length=9,
		choices=KIND_CHOICES,
		default=NOT_ME,
		help_text='"Not me" on a guest weigh-in, or "Not mine" on the user\'s own scale weigh-in.'
	)

	class Meta:
		constraints = [
			models.UniqueConstraint(fields=['user', 'measurement'], name='one_dismissal_per_reading'),
		]

class Goal(models.Model):
	"""
	A target for one metric. A user has at most one goal per metric.
	"""
	WEIGHT = 'weight'
	BODY_FAT = 'body_fat'
	BMI = 'bmi'
	METRIC_CHOICES = (
		(WEIGHT, 'Weight'),
		(BODY_FAT, 'Body fat'),
		(BMI, 'BMI'),
	)

	user = models.ForeignKey(
		User,
		on_delete=models.CASCADE,
		related_name='goals',
	)

	metric = models.CharField(
		max_length=10,
		choices=METRIC_CHOICES,
	)

	target = models.DecimalField(
		max_digits=5, decimal_places=1,
		help_text='Target value: kg for weight, percent for body fat, kg/m2 for BMI.'
	)

	target_date = models.DateField(
		blank=True,
		null=True,
		help_text='Date to reach the target by. Optional.'
	)

	class Meta:
		constraints = [
			models.UniqueConstraint(fields=['user', 'metric'], name='one_goal_per_metric'),
		]

	def __str__(self):
		return f'{self.user} {self.metric} {self.target}'

class DeviceObservation(models.Model):
	"""A receipt survives claiming or deleting the associated reading."""
	scale = models.ForeignKey(Scale, on_delete=models.CASCADE)
	fingerprint = models.CharField(max_length=64)

	class Meta:
		constraints = [models.UniqueConstraint(fields=['scale', 'fingerprint'], name='unique_device_observation')]


class ProfileSync(models.Model):
	scale = models.ForeignKey(Scale, on_delete=models.CASCADE, related_name='profile_syncs')
	profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
	last_sent = models.DateTimeField()

	class Meta:
		constraints = [models.UniqueConstraint(fields=['scale', 'profile'], name='unique_profile_sync')]


class Measurement(models.Model):
	modified_at = models.DateTimeField(auto_now=True, null=True)
	user = models.ForeignKey(
		User,
		on_delete=models.PROTECT,
		blank=True,
		null=True,
		related_name='measurement'
	)

	scale = models.ForeignKey(
		Scale,
		on_delete=models.CASCADE,
	)

	when = models.DateTimeField()

	SCALE = 'scale'
	MANUAL = 'manual'
	IMPORT = 'import'
	SOURCE_CHOICES = (
		(SCALE, 'Scale'),
		(MANUAL, 'Manual'),
		(IMPORT, 'Imported'),
	)

	source = models.CharField(
		max_length=6,
		choices=SOURCE_CHOICES,
		default=SCALE,
		help_text='Where the reading came from. Only manual readings can be edited.'
	)

	weight = models.PositiveIntegerField(
		help_text='Weight measured, in grams.'
	)

	body_fat = models.DecimalField(
		max_digits=6, decimal_places=3,
		help_text='Body fat, measured as a percentage.',
		blank=True,
		null=True
	)

	@property
	def weight_kg(self):
		return round(self.weight / 1000, 3)

	@property
	def editable(self):
		return self.source == self.MANUAL

def _generate_auth_expiry():
	"""
	Generate an expiry time for an authorisation token (T + 1 hour)
	"""
	return utcnow() + timedelta(hours=1)

def _generate_auth_key():
	"""
	Generates a pseudorandom key for setting up the scales.
	"""
	return ''.join(secrets.choice(string.ascii_letters) for _ in range(10))


class AuthorisationToken(models.Model):
	"""
	Used during the setup of scales.
	"""
	user = models.OneToOneField(
		User,
		on_delete=models.CASCADE,
	)

	expires = models.DateTimeField(default=_generate_auth_expiry)
	key = models.CharField(
		max_length=10,
		default=_generate_auth_key
	)

	@classmethod
	def lookup_token(cls, key):
		"""
		Looks up the given key to see if there is a token that matches.

		Cleans up any expired tokens in the process.

		Returns None if no token is valid.
		"""
		now = utcnow()
		cls.objects.filter(expires__lte=now).delete()

		try:
			# Also sanity-check tokens here, in case delete fails or is not yet
			# consistent.
			return cls.objects.get(expires__gt=now, key=key)
		except (cls.DoesNotExist, cls.MultipleObjectsReturned):
			return
