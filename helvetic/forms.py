# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from datetime import timedelta

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.utils import timezone

from .models import Goal, Measurement, Scale, UserProfile

_ascii_validator = RegexValidator(
  r'^[A-Za-z0-9 ]+$',
  'Only letters, digits, and spaces are allowed (ASCII only).'
)

class ProfileNamesForm(forms.ModelForm):
  short_name = forms.CharField(
    max_length=20,
    validators=[_ascii_validator],
    help_text='Up to 20 characters, shown on the scale display.'
  )

  class Meta:
    model = UserProfile
    fields = ['display_name', 'short_name']
    labels = {'display_name': 'App display name'}


class UserProfileForm(ProfileNamesForm):
  height_cm = forms.IntegerField(
    label='Height (cm)',
    min_value=50,
    max_value=300,
  )
  birth_date = forms.DateField(
    widget=forms.DateInput(attrs={'type': 'date'}),
  )

  class Meta(ProfileNamesForm.Meta):
    fields = ['short_name', 'birth_date', 'gender']

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    if self.instance.pk:
      self.fields['height_cm'].initial = self.instance.height_cm

  def save(self, commit=True):
    instance = super().save(commit=False)
    instance.height = self.cleaned_data['height_cm'] * 10
    if commit:
      instance.save()
    return instance

  def clean_birth_date(self):
    birth_date = self.cleaned_data['birth_date']
    if birth_date > timezone.localdate():
      raise forms.ValidationError('Enter a date on or before today.')
    return birth_date


class ScaleConfigForm(forms.ModelForm):
  users = forms.ModelMultipleChoiceField(
    queryset=UserProfile.objects.none(),
    required=False,
    widget=forms.CheckboxSelectMultiple,
    label='Scale users',
  )

  class Meta:
    model = Scale
    fields = ['name', 'unit', 'users', 'members_can_claim']
    widgets = {'unit': forms.RadioSelect}

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    allowed = models.Q(user__is_active=True)
    if self.instance.pk is not None:
      allowed |= models.Q(used_scales=self.instance)
    field = self.fields['users']
    field.queryset = (UserProfile.objects.filter(allowed).select_related('user')
                      .order_by('user__username').distinct())
    field.label_from_instance = lambda p: str(p) if p.ready_for_scale else f'{p} (profile incomplete)'

  def clean_users(self):
    users = self.cleaned_data['users']
    if len(users) > Scale.PROFILE_LIMIT:
      raise forms.ValidationError(f'Choose at most {Scale.PROFILE_LIMIT} profiles, including pending profiles.')
    return users

  @transaction.atomic
  def save(self, commit=True):
    scale = super().save(commit=False)
    if commit:
      fields = None if scale._state.adding else ['name', 'unit', 'members_can_claim']
      scale.save(update_fields=fields)
      self.save_m2m()
      scale.profile_syncs.exclude(profile__in=self.cleaned_data['users']).delete()
    return scale


class GuestFilterForm(forms.Form):
  scale = forms.ModelChoiceField(queryset=Scale.objects.order_by('name', 'pk'), required=False, empty_label='All scales')
  date_from = forms.DateField(required=False, label='From', widget=forms.DateInput(attrs={'type': 'date'}))
  date_to = forms.DateField(required=False, label='Through', widget=forms.DateInput(attrs={'type': 'date'}))

  def clean(self):
    data = super().clean()
    if data.get('date_from') and data.get('date_to') and data['date_from'] > data['date_to']:
      self.add_error('date_to', 'Choose a date on or after the start date.')
    return data


class MeasurementImportForm(forms.Form):
  scale = forms.ModelChoiceField(queryset=Scale.objects.none(), label='Scale')
  format = forms.ChoiceField(choices=[], label='File format')
  file = forms.FileField(label='CSV file')
  fitbit_weight_unit = forms.ChoiceField(
    choices=[('kg', 'Kilograms (kg)'), ('lbs', 'Pounds (lbs)')],
    required=False,
    label='Fitbit weight unit',
  )

  def __init__(self, *args, user=None, **kwargs):
    from .importers.registry import registry
    super().__init__(*args, **kwargs)
    if user is not None:
      self.fields['scale'].queryset = Scale.objects.filter(owner=user).order_by('name', 'pk')
    self.fields['format'].choices = [('auto', 'Auto-detect')] + registry.choices()

  def clean_file(self):
    upload = self.cleaned_data['file']
    if upload.size > 5 * 1024 * 1024:
      raise forms.ValidationError('Choose a CSV file of 5 MiB or smaller.')
    return upload

  def clean(self):
    from .importers.registry import registry
    cleaned = super().clean()
    fmt = cleaned.get('format')
    f = cleaned.get('file')

    if fmt and f:
      if fmt == 'auto':
        detected = registry.autodetect(f)
        if detected is None:
          raise forms.ValidationError(
            'Could not detect file format. Please select it explicitly.')
        cleaned['resolved_format'] = detected
      else:
        try:
          registry.get(fmt)
        except ValueError:
          raise forms.ValidationError('Unknown format selected.')
        cleaned['resolved_format'] = fmt

      imp = registry.get(cleaned['resolved_format'])
      if getattr(imp, 'needs_weight_unit', False) and not cleaned.get('fitbit_weight_unit'):
        self.add_error('fitbit_weight_unit',
                       'Select the weight unit used in your Fitbit export.')

    return cleaned


class UserCreateForm(forms.Form):
  username = forms.CharField(max_length=150)
  password = forms.CharField(widget=forms.PasswordInput)
  is_staff = forms.BooleanField(required=False, label='Staff (can manage users)')

  def clean_username(self):
    username = self.cleaned_data['username']
    if User.objects.filter(username=username).exists():
      raise forms.ValidationError('A user with that username already exists.')
    return username

  def clean(self):
    cleaned = super().clean()
    if cleaned.get('username') and cleaned.get('password'):
      try:
        validate_password(cleaned['password'], User(username=cleaned['username']))
      except forms.ValidationError as error:
        self.add_error('password', error)
    return cleaned

  def save(self):
    return User.objects.create_user(
      username=self.cleaned_data['username'],
      password=self.cleaned_data['password'],
      is_staff=self.cleaned_data['is_staff'],
    )


class AppNameForm(forms.Form):
  display_name = forms.CharField(
    max_length=40,
    required=False,
    label='Display name',
    help_text='Shown in the app. Leave empty to use your login name.',
  )


GOAL_LIMITS = {
  Goal.WEIGHT: (20, 300),
  Goal.BODY_FAT: (2, 70),
  Goal.BMI: (10, 60),
}


class GoalForm(forms.Form):
  """
  The goal for one metric. An empty target removes the goal.
  """
  target = forms.DecimalField(
    max_digits=5, decimal_places=1, required=False,
    widget=forms.NumberInput(attrs={'inputmode': 'decimal', 'step': '0.1'}),
  )
  target_date = forms.DateField(
    required=False,
    widget=forms.DateInput(attrs={'type': 'date'}),
  )

  def __init__(self, *args, metric, has_height=True, **kwargs):
    super().__init__(*args, **kwargs)
    self.metric = metric
    self.has_height = has_height

  def clean_target(self):
    target = self.cleaned_data['target']
    if target is None:
      return None
    lo, hi = GOAL_LIMITS[self.metric]
    if not lo <= target <= hi:
      raise forms.ValidationError(f'Enter a value from {lo} to {hi}.')
    if self.metric == Goal.BMI and not self.has_height:
      raise forms.ValidationError('Set your height in your profile first.')
    return target

  def clean_target_date(self):
    target_date = self.cleaned_data['target_date']
    if target_date == self.initial.get('target_date'):
      return target_date
    if target_date is not None and target_date <= timezone.localdate():
      raise forms.ValidationError('Enter a date after today.')
    return target_date

  def clean(self):
    cleaned = super().clean()
    if cleaned.get('target') is None and cleaned.get('target_date') is not None \
        and 'target' not in self.errors and not self.initial.get('target'):
      self.add_error('target', 'Enter a target, or clear the date.')
    return cleaned


class ManualWeighInForm(forms.Form):
  """
  A weigh-in that a user types in. The time is in the current time zone.
  """
  when = forms.DateTimeField(
    label='Date and time',
    input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S'],
    widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
  )
  weight = forms.DecimalField(
    label='Weight (kg)', max_digits=5, decimal_places=1, min_value=20, max_value=300,
    error_messages={'min_value': 'Enter a weight from 20 to 300 kg.',
                    'max_value': 'Enter a weight from 20 to 300 kg.'},
    widget=forms.NumberInput(attrs={'inputmode': 'decimal', 'step': '0.1'}),
  )
  body_fat = forms.DecimalField(
    label='Body fat (%)', max_digits=4, decimal_places=1, min_value=2, max_value=70,
    error_messages={'min_value': 'Enter a body fat from 2 to 70 %%.',
                    'max_value': 'Enter a body fat from 2 to 70 %%.'},
    required=False,
    widget=forms.NumberInput(attrs={'inputmode': 'decimal', 'step': '0.1'}),
  )
  scale = forms.ModelChoiceField(queryset=Scale.objects.none(), empty_label=None, label='Scale')

  def __init__(self, *args, user, instance=None, **kwargs):
    bound = bool(args and args[0] is not None) or kwargs.get('data') is not None
    if instance is not None and 'initial' not in kwargs and not bound:
      kwargs['initial'] = {
        'when': timezone.localtime(instance.when).replace(second=0, microsecond=0),
        'weight': round(instance.weight / 1000, 1),
        'body_fat': round(instance.body_fat, 1) if instance.body_fat else None,
        'scale': instance.scale_id,
      }
    super().__init__(*args, **kwargs)
    self.user = user
    self.instance = instance
    self.fields['scale'].queryset = (
      Scale.objects.filter(models.Q(owner=user) | models.Q(users__user=user))
      .distinct().order_by('pk'))

  def clean_when(self):
    when = self.cleaned_data['when']
    if when > timezone.now() + timedelta(minutes=5):
      raise forms.ValidationError('Enter a time that is not in the future.')
    others = Measurement.objects.filter(user=self.user, when=when)
    if self.instance is not None:
      others = others.exclude(pk=self.instance.pk)
    if others.exists():
      raise forms.ValidationError('You already have a weigh-in at this time.')
    return when
