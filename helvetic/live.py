# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
live.py - a short token that changes when the data on the user's app
screens changes.

The app pages embed the token. While a page is visible, it fetches the
current token from /app/live.json and reloads when the token differs. The
token covers the user's weigh-ins (new, edited, deleted, claimed or sent to
Guest) and the guest weigh-ins that the app would ask the user about.
"""
import hashlib

from django.db.models import Count, Max

from . import guests
from .models import Measurement


def stamp(user, now):
  own = Measurement.objects.filter(user=user).aggregate(
    count=Count('pk'), newest=Max('pk'), revision=Max('modified_at'))
  # The history badge covers the full claim window. The prompt expires sooner.
  cutoff = now - guests.PROMPT_WINDOW
  eligible = guests.claimable_guests(user, now).order_by('pk').values_list('pk', 'modified_at', 'when')
  guest_state = [(pk, modified, when >= cutoff) for pk, modified, when in eligible]
  raw = repr((own, guest_state))
  return hashlib.sha256(raw.encode()).hexdigest()[:16]


def latest_pk(user):
  """
  The pk of the user's newest reading. The app marks a reload as "new
  reading" only when this changes.
  """
  return (Measurement.objects.filter(user=user).order_by('-when', '-pk')
          .values_list('pk', flat=True).first())
