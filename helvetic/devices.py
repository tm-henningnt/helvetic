# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
devices.py - scale status for the web UI: battery level and upload age.

Uploads can contain readings or just a settings request. A scale that has not uploaded for SILENT_AFTER is
therefore reported as silent: its batteries may be empty, or it may be
off the network.
"""
from dataclasses import dataclass
from datetime import timedelta

from django.db.models import Max, Q
from django.db.models.functions import Coalesce

from .models import Scale, ScaleAlertSetting

LOW_BATTERY = 20
SILENT_AFTER = timedelta(days=7)
SNOOZE_FOR = timedelta(days=7)

# States, from good to bad.
NEW = 'new'
OK = 'ok'
LOW = 'low'
SILENT = 'silent'


def accessible_scales(user):
  return Scale.objects.filter(Q(owner=user) | Q(users__user=user)).distinct()


def user_scales(user):
  """
  Return the scales that the user owns or is assigned to, with the time
  of the latest scale reading and last device contact.
  """
  return (accessible_scales(user)
          .annotate(last_reading=Max('measurement__when', filter=Q(measurement__source='scale')))
          .annotate(last_upload=Coalesce('last_seen', 'last_reading'))
          .order_by('name', 'pk'))


@dataclass
class ScaleStatus:
  scale: Scale
  name: str
  state: str
  last_contact: object
  battery: int | None
  # The message names the scale. The short form is for lists that already
  # show the name.
  message: str
  short: str = ''
  # The user's setting for this scale.
  muted: bool = False
  snoozed_until: object = None

  @property
  def needs_attention(self):
    return self.state in (LOW, SILENT)

  @property
  def show_alert(self):
    """
    True when the scale needs attention and the user has not snoozed or
    turned off its warnings.
    """
    return self.needs_attention and not self.muted and self.snoozed_until is None

  @property
  def battery_current(self):
    """
    False when the battery level is from a scale that has gone silent.
    """
    return self.state != SILENT

  @property
  def battery_fill(self):
    """
    Width of the fill in the 16-unit battery glyph.
    """
    if self.battery is None or not self.battery_current:
      return 0
    return round(max(1.5, 16 * min(self.battery, 100) / 100), 1)


def scale_status(scale, now):
  """
  Return the ScaleStatus of a scale. The scale may carry a last_upload
  annotation from user_scales().
  """
  name = str(scale)
  last = scale.last_seen or getattr(scale, 'last_upload', None)
  battery = scale.battery_percent

  if last is None:
    return ScaleStatus(scale, name, NEW, None, battery, f'{name} has not uploaded yet.')

  if now - last >= SILENT_AFTER:
    days = (now - last).days
    reason = 'Its batteries may be empty, or it may be off the Wi‑Fi.'
    message = f'{name} has not uploaded for {days} days. {reason}'
    short = (f'No upload for {days} days. '
             'The batteries may be empty, or the scale may be off the Wi‑Fi.')
    if battery is not None and battery <= LOW_BATTERY:
      message += f' The last battery level was {battery} %.'
    return ScaleStatus(scale, name, SILENT, last, battery, message, short)

  if battery is not None and battery <= LOW_BATTERY:
    return ScaleStatus(scale, name, LOW, last, battery,
                       f'{name} battery is at {battery} %. Replace the batteries soon.',
                       f'Battery at {battery} %. Replace the batteries soon.')

  return ScaleStatus(scale, name, OK, last, battery, '')


def apply_settings(statuses, user, now):
  """
  Copy the user's snooze and off settings onto the statuses. A snooze
  that has run out counts as no snooze.
  """
  settings = {
    a.scale_id: a
    for a in ScaleAlertSetting.objects.filter(user=user, scale__in=[s.scale for s in statuses])
  }
  for st in statuses:
    a = settings.get(st.scale.pk)
    if a is None:
      continue
    st.muted = a.muted
    st.snoozed_until = a.snoozed_until if a.snoozed_until and a.snoozed_until > now else None
  return statuses


def scale_statuses(user, now):
  return apply_settings([scale_status(s, now) for s in user_scales(user)], user, now)


def can_use(user, scale):
  return accessible_scales(user).filter(pk=scale.pk).exists()
