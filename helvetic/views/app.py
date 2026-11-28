# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
app.py - the phone app: latest weigh-in, trend and history.
"""
from datetime import timedelta
from itertools import groupby

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView

from .. import trend
from ..models import Measurement

HISTORY_PAGE = 60


class AppLoginView(LoginView):
  template_name = 'helvetic/app/login.html'
  next_page = reverse_lazy('app')
  redirect_authenticated_user = True


class AppView(LoginRequiredMixin, TemplateView):
  template_name = 'helvetic/app/index.html'
  http_method_names = ['get', 'head']
  login_url = reverse_lazy('app_login')

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    user = self.request.user
    tz = timezone.get_current_timezone()
    now = timezone.now()

    range_key = self.request.GET.get('range', trend.DEFAULT_RANGE)
    if range_key not in trend.RANGES:
      range_key = trend.DEFAULT_RANGE
    _, range_text, delta = trend.RANGES[range_key]

    rows = (Measurement.objects
            .filter(user=user)
            .order_by('when', 'pk')
            .values_list('when', 'weight', 'body_fat'))
    points = trend.smooth(
      (when, weight / 1000, float(fat) if fat is not None else None)
      for when, weight, fat in rows
    )

    ctx.update({
      'name': user.get_short_name() or user.get_username(),
      'ranges': [(key, label) for key, (label, _, _) in trend.RANGES.items()],
      'range_key': range_key,
      'range_text': range_text,
      'points_total': len(points),
    })
    if not points:
      return ctx

    latest = points[-1]
    if delta is None:
      start, end = points[0].when, max(now, latest.when)
    else:
      start, end = now - delta, max(now, latest.when)

    change, change_from = trend.trend_change(points, start)
    in_range = [p for p in points if p.when >= start]

    try:
      limit = max(HISTORY_PAGE, int(self.request.GET.get('limit', HISTORY_PAGE)))
    except ValueError:
      limit = HISTORY_PAGE
    history = list(reversed(in_range))
    shown = history[:limit]
    months = [
      (month, list(group))
      for month, group in groupby(shown, key=lambda p: timezone.localtime(p.when, tz).strftime('%B %Y'))
    ]

    ctx.update({
      'latest': latest,
      'latest_local': timezone.localtime(latest.when, tz),
      'latest_day': _day_label(latest.when, now, tz),
      'change': change,
      'change_from': change_from,
      'change_text': _change_text(change),
      'change_since': _change_since(change_from, start, range_text, tz),
      'chart': trend.build_chart(points, start, end, tz, base_when=change_from),
      'in_range_count': len(in_range),
      'months': months,
      'more': len(history) - len(shown),
      'next_limit': limit + HISTORY_PAGE * 2,
    })
    return ctx


def _day_label(when, now, tz):
  day = timezone.localtime(when, tz).date()
  today = timezone.localtime(now, tz).date()
  if day == today:
    return 'Today'
  if (today - day).days == 1:
    return 'Yesterday'
  if (today - day).days < 7:
    return day.strftime('%A')
  if day.year == today.year:
    return f'{day.strftime("%a")} {day.day} {day.strftime("%b")}'
  return f'{day.day} {day.strftime("%b %Y")}'


def _change_text(change):
  if change is None:
    return None
  tenths = round(change * 10)
  if tenths == 0:
    return 'No change'
  sign = '\u2212' if tenths < 0 else '+'
  return f'{sign}{abs(tenths) / 10:.1f} kg'


def _change_since(change_from, start, range_text, tz):
  """
  Name the span the change covers. When the data starts inside the range,
  name the first date instead of the range.
  """
  if change_from is None:
    return None
  if change_from >= start + timedelta(days=2):
    day = timezone.localtime(change_from, tz)
    return f'since {day.day} {day.strftime("%b %Y")}'
  return range_text
