# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.generic import View

from .. import projection
from ..forms import GoalForm
from ..models import Goal, UserProfile
from ..site_forms import SiteProfileForm, mark_invalid
from .webui import display_name


def _goal_rows(user):
  """
  Return (metric, label, unit, goal or None) for each metric.
  """
  goals = {g.metric: g for g in Goal.objects.filter(user=user)}
  return [
    (metric, label, projection.METRICS[metric][1], goals.get(metric))
    for metric, label in Goal.METRIC_CHOICES
  ]


class ProfileView(LoginRequiredMixin, View):
  def get(self, request):
    try:
      profile = request.user.userprofile
    except UserProfile.DoesNotExist:
      return redirect('profile_edit')
    return render(request, 'helvetic/profile.html', {
      'profile': profile,
      'name': display_name(request.user, profile),
      'goal_rows': _goal_rows(request.user),
      'scales': profile.used_scales.order_by('ssid', 'hw_address'),
      'measurement': profile.latest_measurement(),
    })


class ProfileEditView(LoginRequiredMixin, View):
  """
  Edit the profile, the display name and the goals on one form. An empty
  goal target removes that goal.
  """
  template_name = 'helvetic/profile_edit.html'

  def _get_profile(self, request):
    try:
      return request.user.userprofile
    except UserProfile.DoesNotExist:
      return None

  def _goal_forms(self, request, has_height, data=None):
    goal_forms = []
    for metric, label, unit, goal in _goal_rows(request.user):
      form = GoalForm(
        data, prefix=metric, metric=metric, has_height=has_height,
        initial={
          'target': goal.target if goal else None,
          'target_date': goal.target_date if goal else None,
        },
      )
      goal_forms.append((metric, label, unit, form))
    return goal_forms

  def _render(self, request, form, goal_forms, has_height):
    return render(request, self.template_name, {
      'form': form,
      'goal_forms': goal_forms,
      'has_height': has_height,
      'is_new': form.instance.pk is None,
    })

  def get(self, request):
    profile = self._get_profile(request)
    form = SiteProfileForm(instance=profile)
    has_height = bool(profile and profile.height)
    goal_forms = self._goal_forms(request, has_height)
    return self._render(request, form, goal_forms, has_height)

  def post(self, request):
    profile = self._get_profile(request)
    form = SiteProfileForm(request.POST, instance=profile)
    profile_valid = form.is_valid()
    # A BMI goal needs a height. The height on this form counts.
    if profile_valid:
      has_height = bool(form.cleaned_data.get('height_cm'))
    else:
      has_height = bool(profile and profile.height)
    goal_forms = self._goal_forms(request, has_height, request.POST)
    goals_valid = all([f.is_valid() for _, _, _, f in goal_forms])
    if not (profile_valid and goals_valid):
      mark_invalid(form)
      for _, _, _, f in goal_forms:
        mark_invalid(f)
      return self._render(request, form, goal_forms, has_height)
    with transaction.atomic():
      instance = form.save(commit=False)
      instance.user = request.user
      instance.save()
      for metric, _, _, f in goal_forms:
        target = f.cleaned_data['target']
        if target is None:
          Goal.objects.filter(user=request.user, metric=metric).delete()
        else:
          Goal.objects.update_or_create(
            user=request.user, metric=metric,
            defaults={'target': target, 'target_date': f.cleaned_data['target_date']},
          )
    return redirect('profile')
