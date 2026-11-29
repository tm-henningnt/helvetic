# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
webui.py - misc web functionality
"""
import csv
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView, View
from django.views.generic.edit import UpdateView
from django.views.generic.list import ListView

from .. import devices, projection, trend
from ..forms import MeasurementImportForm, ScaleConfigForm
from ..importers.base import CsvParseError
from ..importers.registry import registry
from ..models import Goal, Measurement, Scale, UserProfile
from ..site_forms import mark_invalid

# The desktop pages show a longer range than the phone by default.
SITE_DEFAULT_RANGE = '3m'


def user_profile(user):
  try:
    return user.userprofile
  except UserProfile.DoesNotExist:
    return None


def display_name(user, profile):
  if profile is not None and profile.display_name:
    return profile.display_name
  return user.get_short_name() or user.get_username()


def user_points(user):
  """
  Return the user's readings as trend.Points, oldest first.
  """
  rows = (Measurement.objects
          .filter(user=user)
          .order_by('when', 'pk')
          .values_list('when', 'weight', 'body_fat'))
  return trend.smooth(
    # A stored 0 means that the scale did not measure body fat.
    (when, weight / 1000, float(fat) if fat else None)
    for when, weight, fat in rows
  )


def change_text(change):
  if change is None:
    return None
  tenths = round(change * 10)
  if tenths == 0:
    return 'No change'
  sign = '\u2212' if tenths < 0 else '+'
  return f'{sign}{abs(tenths) / 10:.1f} kg'


def change_since(change_from, start, range_text, tz):
  """
  Name the span that the change covers. When the data starts inside the
  range, name the first date instead of the range.
  """
  if change_from is None:
    return None
  if change_from >= start + timedelta(days=2):
    day = timezone.localtime(change_from, tz)
    return f'since {day.day} {day.strftime("%b %Y")}'
  return range_text


def day_label(when, now, tz):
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


def _fmt(value, unit):
  text = f'{value:.1f}'
  return f'{text} {unit}' if unit else text


def _offset_text(days):
  if days is None:
    return None
  if abs(days) <= 3:
    return 'On the target date'
  when = 'before' if days < 0 else 'after'
  return f'{projection.describe_offset(days)} {when} the target date'


def goal_summaries(user, profile, points, today):
  """
  Return one dict per goal of the user, in metric order, with the
  projection and the text that the templates show.
  """
  goals = {g.metric: g for g in Goal.objects.filter(user=user)}
  if not goals:
    return []
  fat = [(p.when, p.body_fat) for p in points if p.body_fat is not None]
  series = projection.build_series(points, fat, profile.height if profile else None)
  out = []
  for metric, _ in Goal.METRIC_CHOICES:
    if metric not in goals:
      continue
    proj = projection.project(goals[metric], series.get(metric), today)
    rate = None
    if proj.slope_per_week is not None:
      value = f'{abs(proj.slope_per_week):.2f}'
      if float(value) != 0:
        value = ('\u2212' if proj.slope_per_week < 0 else '+') + value
      rate = f'{value} {proj.unit} a week' if proj.unit else f'{value} a week'
    out.append({
      'metric': metric,
      'label': proj.label,
      'status': proj.status,
      'target': proj.target,
      'target_text': _fmt(proj.target, proj.unit),
      'target_date': proj.target_date,
      'current_text': _fmt(proj.current, proj.unit) if proj.current is not None else None,
      'rate_text': rate,
      'eta': proj.eta,
      'offset_text': _offset_text(proj.eta_vs_target),
      'slope_per_week': proj.slope_per_week,
      'value_at_target_text': (
        _fmt(proj.value_at_target_date, proj.unit)
        if proj.value_at_target_date is not None else None),
      'months': [
        {'day': row.day, 'value': _fmt(row.value, proj.unit),
         'reached': row.reached, 'is_target_date': row.is_target_date}
        for row in proj.months
      ],
    })
  return out


def _weight_forecast(goals):
  g = next((g for g in goals if g['metric'] == Goal.WEIGHT), None)
  if g is None:
    return None
  slope = None
  if g['status'] in ('eta', 'never', 'far') and g['slope_per_week'] is not None:
    slope = g['slope_per_week'] / 7
  return trend.Forecast(
    target=g['target'], slope_per_day=slope,
    target_date=g['target_date'], eta=g['eta'] if g['status'] == 'eta' else None)


def trend_context(request, points, goals=None):
  """
  Return the template context for the meteogram, the range segments and
  the latest reading.
  """
  tz = timezone.get_current_timezone()
  now = timezone.now()
  range_key = request.GET.get('range', SITE_DEFAULT_RANGE)
  if range_key not in trend.RANGES:
    range_key = SITE_DEFAULT_RANGE
  range_label, range_text, delta = trend.RANGES[range_key]
  ctx = {
    'ranges': [(key, label, text) for key, (label, text, _) in trend.RANGES.items()],
    'range_key': range_key,
    'range_label': range_label,
    'range_text': range_text,
  }
  if not points:
    return ctx
  latest = points[-1]
  start = points[0].when if delta is None else now - delta
  end = max(now, latest.when)
  change, change_from = trend.trend_change(points, start)
  in_range = [p for p in points if p.when >= start]
  ctx.update({
    'latest': latest,
    'latest_local': timezone.localtime(latest.when, tz),
    'latest_day': day_label(latest.when, now, tz),
    'change_text': change_text(change),
    'change_since': change_since(change_from, start, range_text, tz),
    'chart': trend.build_chart(points, start, end, tz, base_when=change_from,
                               forecast=_weight_forecast(goals or [])),
    'in_range': in_range,
    'in_range_count': len(in_range),
    'total_count': len(points),
  })
  return ctx


class IndexView(LoginRequiredMixin, TemplateView):
  template_name = 'helvetic/index.html'
  http_method_names = ['get', 'head']

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    user = self.request.user
    profile = user_profile(user)
    points = user_points(user)
    goals = goal_summaries(user, profile, points, timezone.localdate()) if points else []
    ctx.update(trend_context(self.request, points, goals))
    now = timezone.now()
    scales = list(devices.user_scales(user))
    statuses = devices.apply_settings([devices.scale_status(s, now) for s in scales], user, now)
    for s, st in zip(scales, statuses):
      s.status = st
    ctx.update({
      'scale_alerts': [st for st in statuses if st.show_alert],
      'name': display_name(user, profile),
      'profile': profile,
      'goals': goals,
      'scales': scales,
      'assigned': profile is not None and profile.used_scales.exists(),
    })
    if user.is_staff:
      ctx['guest_count'] = Measurement.objects.filter(user__isnull=True, source=Measurement.SCALE).count()
      ctx['user_count'] = User.objects.filter(is_active=True).count()
    return ctx


class ScaleListView(LoginRequiredMixin, ListView):
  def get_queryset(self):
    return devices.user_scales(self.request.user).prefetch_related('users__user')


class ScaleEditView(LoginRequiredMixin, UpdateView):
  model = Scale
  form_class = ScaleConfigForm
  template_name = 'helvetic/scale_edit.html'
  success_url = reverse_lazy('scale_list')

  def get_object(self):
    obj = super().get_object()
    if obj.owner_id != self.request.user.pk:
      raise PermissionDenied
    return obj

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    members = list(self.object.users.select_related('user').order_by('user__username'))
    sent = dict(self.object.profile_syncs.values_list('profile_id', 'last_sent'))
    response_ids = set(self.object.response_profiles().values_list('pk', flat=True))
    for profile in members:
      profile.has_slot = profile.pk in response_ids
      profile.last_sent = sent.get(profile.pk)
    ctx.update(members=members, profile_limit=Scale.PROFILE_LIMIT)
    return ctx

  def form_invalid(self, form):
    mark_invalid(form)
    return super().form_invalid(form)


class MeasurementExportView(LoginRequiredMixin, View):
  def get(self, request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="measurements.csv"'
    writer = csv.writer(response)
    writer.writerow(['date', 'weight_kg', 'body_fat_pct'])
    for m in Measurement.objects.filter(user=request.user).order_by('when'):
      writer.writerow([
        m.when.isoformat(),
        round(m.weight / 1000, 3),
        m.body_fat,
      ])
    return response


def _import_form(*args, user):
  form = MeasurementImportForm(*args, user=user)
  form.fields['scale'].empty_label = 'Select a scale'
  return form


class MeasurementImportView(LoginRequiredMixin, View):
  def get(self, request):
    form = _import_form(user=request.user)
    return render(request, 'helvetic/measurement_import.html', {'form': form})

  def post(self, request):
    form = _import_form(request.POST, request.FILES, user=request.user)
    if not form.is_valid():
      mark_invalid(form)
      return render(request, 'helvetic/measurement_import.html', {'form': form})

    fmt = form.cleaned_data['resolved_format']
    imp = registry.get(fmt)
    scale = form.cleaned_data['scale']
    f = form.cleaned_data['file']
    kwargs = {}
    if getattr(imp, 'needs_weight_unit', False):
      kwargs['weight_unit'] = form.cleaned_data.get('fitbit_weight_unit', 'kg')

    try:
      rows = imp.parse(f, **kwargs)
    except CsvParseError as e:
      form.add_error('file', str(e))
      mark_invalid(form)
      return render(request, 'helvetic/measurement_import.html', {'form': form})

    with transaction.atomic():
      existing = set(
        Measurement.objects.filter(user=request.user, scale=scale).values_list('when', flat=True)
      )
      new_objs = []
      for row in rows:
        if row['when'] in existing:
          continue
        existing.add(row['when'])
        new_objs.append(Measurement(
          user=request.user,
          scale=scale,
          when=row['when'],
          weight=row['weight_grams'],
          body_fat=row['body_fat'],
          source=Measurement.IMPORT,
        ))
      Measurement.objects.bulk_create(new_objs)
    skipped = len(rows) - len(new_objs)
    messages.success(
      request,
      f'Imported {len(new_objs)} weigh-in(s), skipped {skipped} duplicate(s).'
    )
    return redirect(reverse_lazy('measurement_list'))
