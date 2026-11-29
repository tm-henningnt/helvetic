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

from django.db.models import Count, Max, Sum

from . import guests
from .models import Measurement


def stamp(user, now):
  # Imported here: views.webui imports this package's models at load time.
  from .views.webui import user_points
  agg = Measurement.objects.filter(user=user).aggregate(
    n=Count('pk'), last_pk=Max('pk'), last_when=Max('when'),
    weights=Sum('weight'), fats=Sum('body_fat'))
  points = user_points(user)
  trend_kg = points[-1].trend if points else None
  prompts = sorted(m.pk for m in guests.prompt_candidates(user, now, trend_kg))
  raw = '|'.join(str(v) for v in (*agg.values(), prompts))
  return hashlib.sha256(raw.encode()).hexdigest()[:16]


def latest_pk(user):
  """
  The pk of the user's newest reading. The app marks a reload as "new
  reading" only when this changes.
  """
  return (Measurement.objects.filter(user=user).order_by('-when', '-pk')
          .values_list('pk', flat=True).first())
