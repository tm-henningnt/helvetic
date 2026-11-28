# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
site_forms.py - forms and form helpers for the desktop pages.
"""
from .forms import UserProfileForm


class SiteProfileForm(UserProfileForm):
  """
  The profile form on the desktop profile page. It adds the display name
  that the phone app shows.
  """
  class Meta(UserProfileForm.Meta):
    fields = ['display_name', 'short_name', 'birth_date', 'gender']

  field_order = ['display_name', 'short_name', 'birth_date', 'height_cm', 'gender']

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.fields['short_name'].label = 'Name on the scale'
    self.fields['birth_date'].label = 'Date of birth'
    self.fields['display_name'].help_text = (
      'Shown in the app. Leave it empty to use your login name.')
    self.fields['display_name'].widget.attrs.update({
      'autocomplete': 'nickname', 'maxlength': 40})

  def clean_display_name(self):
    return self.cleaned_data['display_name'].strip()


def mark_invalid(form):
  """
  Set aria-invalid and aria-describedby on the widget of each field that
  has errors. The templates render the error text with the id
  '<field id>-error'.
  """
  for name in form.errors:
    if name not in form.fields:
      continue
    bound = form[name]
    form.fields[name].widget.attrs.update({
      'aria-invalid': 'true',
      'aria-describedby': f'{bound.auto_id}-error',
    })
  return form
