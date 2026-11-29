# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
guests.py - guest weigh-ins that users can claim, and the "Was this you?"
prompt.

The Aria stores a reading as a guest reading when it cannot match it to a
profile. It can also match the wrong profile when two people weigh about
the same. A user can send a scale reading back to Guest ("Not mine"), and
a user can claim a guest reading from a scale where claims are allowed.
"""
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .devices import accessible_scales
from .models import GuestDismissal, Measurement

# The app asks about guest readings this recent.
PROMPT_WINDOW = timedelta(minutes=30)
# The app asks only when the guest weight is this close to the user's trend.
CLOSE_KG = 3.0
# The claim list shows guest readings this recent.
LIST_WINDOW = timedelta(days=60)


def claimable_scales(user):
  """
  Scales whose guest readings the user can claim: the scales the user owns,
  and the scales the user is assigned to that allow claims.
  """
  return accessible_scales(user).filter(Q(owner=user) | Q(members_can_claim=True))


def claimable_guests(user, now, since=LIST_WINDOW):
  """
  Guest readings the user can claim and has not dismissed, newest first.
  """
  return (Measurement.objects
          .filter(source=Measurement.SCALE, user__isnull=True, scale__in=claimable_scales(user), when__gte=now - since)
          .exclude(dismissals__user=user)
          .select_related('scale')
          .order_by('-when', '-pk'))


def distance(m, trend_kg):
  """
  Kilograms between a reading and the trend, or None without a trend.
  """
  if trend_kg is None:
    return None
  return abs(m.weight / 1000 - trend_kg)


def prompt_candidates(user, now, trend_kg):
  """
  Recent guest readings to ask the user about. Without a trend, every
  recent claimable reading counts.
  """
  out = []
  for m in claimable_guests(user, now, PROMPT_WINDOW):
    d = distance(m, trend_kg)
    if d is None or d <= CLOSE_KG:
      m.distance = d
      out.append(m)
  return out


def claim(user, m, now):
  """
  Give a guest reading to the user. Returns False when the user cannot
  claim it, or when someone else claimed it first.
  """
  allowed = claimable_guests(user, now, since=timedelta(days=36500)).filter(pk=m.pk)
  return allowed.update(user=user, modified_at=now) == 1


def dismiss(user, m):
  GuestDismissal.objects.get_or_create(user=user, measurement=m,
                                       defaults={'kind': GuestDismissal.NOT_ME})


def undismiss(user, m):
  return GuestDismissal.objects.filter(user=user, measurement=m, kind=GuestDismissal.NOT_ME).delete()[0] > 0


def unclaim(user, m):
  """
  Undo a claim: send the user's scale reading back to Guest without hiding it.
  """
  if m.source != Measurement.SCALE:
    return False
  return Measurement.objects.filter(pk=m.pk, user=user).update(user=None, modified_at=timezone.now()) == 1


def reclaim(user, m):
  """
  Undo "Not mine": allowed only for a reading this user sent back to Guest.
  """
  sent = GuestDismissal.objects.filter(user=user, measurement=m, kind=GuestDismissal.SENT_BACK)
  if not sent.exists():
    return False
  with transaction.atomic():
    if not Measurement.objects.filter(pk=m.pk, user__isnull=True).update(user=user, modified_at=timezone.now()):
      return False
    sent.delete()
  return True


def disown(user, m):
  """
  Send the user's scale reading back to Guest. The app does not ask this
  user about it again.
  """
  if m.user_id != user.pk or m.source != Measurement.SCALE:
    return False
  with transaction.atomic():
    if not Measurement.objects.filter(pk=m.pk, user=user).update(user=None, modified_at=timezone.now()):
      return False
    GuestDismissal.objects.update_or_create(user=user, measurement=m,
                                            defaults={'kind': GuestDismissal.SENT_BACK})
  return True
