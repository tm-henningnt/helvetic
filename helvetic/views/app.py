# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
app.py - the phone app: latest weigh-in, trend, goals, history and settings.
"""
from datetime import timedelta
from itertools import groupby

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import TemplateView, View

from .. import devices, guests, live, projection, trend
from ..forms import AppNameForm, GoalForm, ManualWeighInForm
from ..models import Goal, Measurement, Scale, ScaleAlertSetting, UserProfile
from .webui import user_points

HISTORY_PAGE = 60


def _profile(user):
  try:
    return user.userprofile
  except UserProfile.DoesNotExist:
    return None


def _display_name(user, profile):
  if profile is not None and profile.display_name:
    return profile.display_name
  return user.get_short_name() or user.get_username()


def _points(user):
  return user_points(user)


class AppLoginView(LoginView):
  template_name = 'helvetic/app/login.html'
  next_page = reverse_lazy('app')
  redirect_authenticated_user = True


class AppMixin(LoginRequiredMixin):
  login_url = reverse_lazy('app_login')


class AppView(AppMixin, TemplateView):
  template_name = 'helvetic/app/index.html'
  http_method_names = ['get', 'head']

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    user = self.request.user
    profile = _profile(user)
    tz = timezone.get_current_timezone()
    now = timezone.now()

    range_key = self.request.GET.get('range', trend.DEFAULT_RANGE)
    if range_key not in trend.RANGES:
      range_key = trend.DEFAULT_RANGE
    range_label, range_text, delta = trend.RANGES[range_key]

    points = _points(user)
    ctx.update({
      'name': _display_name(user, profile),
      'ranges': [(key, label, text) for key, (label, text, _) in trend.RANGES.items()],
      'range_key': range_key,
      'range_label': range_label,
      'range_text': range_text,
      'scale_alerts': [s for s in devices.scale_statuses(user, now) if s.show_alert],
    })
    ctx['guest_prompts'] = guests.prompt_candidates(
      user, now, points[-1].trend if points else None)
    ctx['live_stamp'] = live.stamp(user, now)
    ctx['live_last'] = live.latest_pk(user)
    if not points:
      return ctx

    latest = points[-1]
    start = points[0].when if delta is None else now - delta
    end = max(now, latest.when)
    change, change_from = trend.trend_change(points, start)
    in_range = [p for p in points if p.when >= start]

    goals = _goal_projections(user, profile, points, timezone.localdate())
    ctx.update({
      'latest': latest,
      'latest_local': timezone.localtime(latest.when, tz),
      'latest_day': _day_label(latest.when, now, tz),
      'change_text': _change_text(change),
      'change_since': _change_since(change_from, start, range_text, tz),
      'chart': trend.build_chart(points, start, end, tz, base_when=change_from,
                                 forecast=_weight_forecast(goals)),
      'in_range_count': len(in_range),
      'total_count': len(points),
      'goals': goals,
    })
    return ctx


def _goal_projections(user, profile, points, today):
  goals = {g.metric: g for g in Goal.objects.filter(user=user)}
  if not goals:
    return []
  fat = [(p.when, p.body_fat) for p in points if p.body_fat is not None]
  series = projection.build_series(points, fat, profile.height if profile else None)
  order = [m for m, _ in Goal.METRIC_CHOICES]
  return [
    _GoalView(projection.project(goals[m], series.get(m), today))
    for m in order if m in goals
  ]


def _weight_forecast(goals):
  """
  Return a trend.Forecast for the weight goal, or None without one.
  """
  g = next((g for g in goals if g.metric == Goal.WEIGHT), None)
  if g is None:
    return None
  slope = None
  if g.status in ('eta', 'never', 'far') and g.slope_per_week is not None:
    slope = g.slope_per_week / 7
  return trend.Forecast(
    target=g.target, slope_per_day=slope,
    target_date=g.target_date, eta=g.eta if g.status == 'eta' else None)


class _GoalView:
  """
  Text for one goal projection, ready for the template.
  """
  def __init__(self, proj):
    self.p = proj
    self.target_text = _fmt(proj.target, proj.unit)
    self.current_text = _fmt(proj.current, proj.unit) if proj.current is not None else None
    self.rate_text = None
    if proj.slope_per_week is not None:
      rate = _signed(proj.slope_per_week, 2)
      self.rate_text = f'{rate} {proj.unit} a week' if proj.unit else f'{rate} a week'
    self.offset_text = None
    if proj.eta_vs_target is not None:
      if abs(proj.eta_vs_target) <= 3:
        self.offset_text = 'On the target date'
      elif proj.eta_vs_target < 0:
        self.offset_text = f'{projection.describe_offset(proj.eta_vs_target)} before the target date'
      else:
        self.offset_text = f'{projection.describe_offset(proj.eta_vs_target)} after the target date'
    self.value_at_target_text = (
      _fmt(proj.value_at_target_date, proj.unit)
      if proj.value_at_target_date is not None else None)
    self.months = [
      {
        'day': row.day,
        'value': _fmt(row.value, proj.unit),
        'reached': row.reached,
        'is_target_date': row.is_target_date,
      }
      for row in proj.months
    ]

  def __getattr__(self, name):
    return getattr(self.p, name)


def _fmt(value, unit):
  text = f'{value:.1f}'
  return f'{text} {unit}' if unit else text


def _signed(value, places):
  text = f'{abs(value):.{places}f}'
  if float(text) == 0:
    return text
  return ('−' if value < 0 else '+') + text


class AppHistoryView(AppMixin, TemplateView):
  template_name = 'helvetic/app/history.html'
  http_method_names = ['get', 'head']

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    tz = timezone.get_current_timezone()
    history = list(Measurement.objects
                   .filter(user=self.request.user)
                   .order_by('-when', '-pk'))
    try:
      limit = max(HISTORY_PAGE, int(self.request.GET.get('limit', HISTORY_PAGE)))
    except ValueError:
      limit = HISTORY_PAGE
    shown = history[:limit]
    ctx.update({
      'months': [
        (month, list(group))
        for month, group in groupby(
          shown, key=lambda p: timezone.localtime(p.when, tz).strftime('%B %Y'))
      ],
      'total_count': len(history),
      'more': len(history) - len(shown),
      'next_limit': limit + HISTORY_PAGE * 2,
      'added': _own_measurement(self.request.user, self.request.GET.get('added')),
      'guest_count': guests.claimable_guests(self.request.user, timezone.now()).count(),
      'live_stamp': live.stamp(self.request.user, timezone.now()),
      'live_last': live.latest_pk(self.request.user),
    })
    return ctx


class AppAddWeighInView(AppMixin, View):
  template_name = 'helvetic/app/add.html'

  def _render(self, request, form, added=None):
    return render(request, self.template_name, {
      'form': form,
      'has_scale': form.fields['scale'].queryset.exists(),
      'added': added,
    })

  def get(self, request):
    when = timezone.localtime().replace(second=0, microsecond=0)
    added = _own_measurement(request.user, request.GET.get('added'))
    if added is not None:
      # Back-filling history: start one day before the last entry.
      when = timezone.localtime(added.when) - timedelta(days=1)
    form = ManualWeighInForm(user=request.user, initial={
      'when': when,
      'scale': added.scale_id if added is not None else None,
    })
    return self._render(request, form, added)

  def post(self, request):
    form = ManualWeighInForm(request.POST, user=request.user)
    if not form.is_valid():
      return self._render(request, form)
    d = form.cleaned_data
    m = Measurement.objects.create(
      user=request.user,
      scale=d['scale'],
      when=d['when'],
      weight=int(d['weight'] * 1000),
      body_fat=d['body_fat'],
      source=Measurement.MANUAL,
    )
    target = 'app_add' if 'another' in request.POST else 'app_history'
    return redirect(f'{reverse_lazy(target)}?added={m.pk}')


def _own_measurement(user, pk):
  """
  Return the user's measurement with this primary key, or None.
  """
  if not pk or not str(pk).isdigit():
    return None
  return Measurement.objects.filter(user=user, pk=pk).first()


class AppSettingsView(AppMixin, View):
  template_name = 'helvetic/app/settings.html'

  def _forms(self, request, data=None):
    user = request.user
    profile = _profile(user)
    goals = {g.metric: g for g in Goal.objects.filter(user=user)}
    name_form = AppNameForm(data, initial={
      'display_name': profile.display_name if profile else '',
    })
    goal_forms = []
    for metric, label in Goal.METRIC_CHOICES:
      g = goals.get(metric)
      form = GoalForm(
        data, prefix=metric, metric=metric,
        has_height=bool(profile and profile.height),
        initial={'target': g.target if g else None, 'target_date': g.target_date if g else None},
      )
      unit = projection.METRICS[metric][1]
      goal_forms.append((metric, label, unit, form))
    return profile, name_form, goal_forms

  def _render(self, request, profile, name_form, goal_forms, saved=False):
    return render(request, self.template_name, {
      'profile': profile,
      'name': _display_name(request.user, profile),
      'scales': devices.scale_statuses(request.user, timezone.now()),
      'name_form': name_form,
      'goal_forms': goal_forms,
      'saved': saved,
    })

  def get(self, request):
    profile, name_form, goal_forms = self._forms(request)
    return self._render(request, profile, name_form, goal_forms,
                        saved=request.GET.get('saved') == '1')

  def post(self, request):
    profile, name_form, goal_forms = self._forms(request, request.POST)
    valid = name_form.is_valid() & all([f.is_valid() for _, _, _, f in goal_forms])
    if not valid:
      return self._render(request, profile, name_form, goal_forms)
    with transaction.atomic():
      if profile is not None:
        profile.display_name = name_form.cleaned_data['display_name'].strip()
        profile.save(update_fields=['display_name'])
      for metric, _, _, form in goal_forms:
        target = form.cleaned_data['target']
        if target is None:
          Goal.objects.filter(user=request.user, metric=metric).delete()
        else:
          Goal.objects.update_or_create(
            user=request.user, metric=metric,
            defaults={'target': target, 'target_date': form.cleaned_data['target_date']},
          )
    return redirect(f'{reverse_lazy("app_settings")}?saved=1')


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
  sign = '−' if tenths < 0 else '+'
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


class ScaleAlertSettingView(LoginRequiredMixin, View):
  """
  Snooze, turn off, or turn on the warnings for one scale, for the
  signed-in user. Redirects to the page in "next".
  """
  http_method_names = ['post']
  ACTIONS = ('snooze', 'mute', 'unmute')

  def post(self, request, pk):
    scale = get_object_or_404(Scale, pk=pk)
    if not devices.can_use(request.user, scale):
      raise PermissionDenied
    action = request.POST.get('action')
    if action not in self.ACTIONS:
      return HttpResponseBadRequest('Unknown action')
    setting, _ = ScaleAlertSetting.objects.get_or_create(user=request.user, scale=scale)
    name = scale.ssid or scale.hw_address
    undo = f'undo-{scale.pk}'
    if action == 'snooze':
      setting.snoozed_until = timezone.now() + devices.SNOOZE_FOR
      until = timezone.localtime(setting.snoozed_until)
      messages.success(request, f'Warnings for {name} are snoozed until {until.day} {until:%b}.',
                       extra_tags=undo)
    elif action == 'mute':
      setting.muted = True
      text = f'Warnings for {name} are off.'
      if not request.POST.get('next', '').startswith(reverse('app_settings')):
        text += ' You can turn them on in Profile.'
      messages.success(request, text, extra_tags=undo)
    else:
      setting.muted = False
      setting.snoozed_until = None
      messages.success(request, f'Warnings for {name} are on.')
    setting.save()
    target = request.POST.get('next', '')
    if not url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()},
                                           require_https=request.is_secure()):
      target = reverse('app')
    return redirect(target)


class AppLiveView(View):
  """
  The current live token for the signed-in user, as JSON. The app pages
  poll this while they are visible.
  """
  http_method_names = ['get']

  def get(self, request):
    if not request.user.is_authenticated:
      return JsonResponse({'error': 'not signed in'}, status=403)
    response = JsonResponse({
      'stamp': live.stamp(request.user, timezone.now()),
      'last': live.latest_pk(request.user),
    })
    response['Cache-Control'] = 'no-store'
    return response
