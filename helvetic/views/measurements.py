# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.utils import timezone
from django.views.generic import ListView, TemplateView, View

from .. import trend
from ..models import Measurement
from .webui import goal_summaries, trend_context, user_points, user_profile


class MeasurementListView(LoginRequiredMixin, ListView):
  template_name = 'helvetic/measurement_list.html'
  paginate_by = 25

  def get_queryset(self):
    return (Measurement.objects
            .filter(user=self.request.user)
            .select_related('scale')
            .order_by('-when', '-pk'))

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    # The trend of a reading depends on every reading before it.
    rows = list(Measurement.objects
                .filter(user=self.request.user)
                .order_by('when', 'pk')
                .values_list('pk', 'when', 'weight'))
    points = trend.smooth((when, weight / 1000, None) for _, when, weight in rows)
    trends = {pk: p.trend for (pk, _, _), p in zip(rows, points)}
    for m in ctx['object_list']:
      m.trend_kg = trends.get(m.pk)
    ctx['total_count'] = len(rows)
    return ctx


class MeasurementGraphView(LoginRequiredMixin, TemplateView):
  template_name = 'helvetic/measurement_graph.html'

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    user = self.request.user
    points = user_points(user)
    goals = goal_summaries(user, user_profile(user), points, timezone.localdate()) if points else []
    ctx.update(trend_context(self.request, points, goals))
    in_range = ctx.get('in_range') or []
    if in_range:
      fats = [p.body_fat for p in in_range if p.body_fat is not None]
      ctx['summary'] = {
        'first': in_range[0],
        'last': in_range[-1],
        'low': min(in_range, key=lambda p: p.weight),
        'high': max(in_range, key=lambda p: p.weight),
        'fat_low': min(fats) if fats else None,
        'fat_high': max(fats) if fats else None,
      }
    return ctx


class MeasurementDataView(LoginRequiredMixin, View):
  def get(self, request):
    qs = (Measurement.objects
          .filter(user=request.user)
          .order_by('-when', '-pk')
          .values('when', 'weight', 'body_fat')[:365])
    labels = []
    weight = []
    body_fat = []
    for m in reversed(list(qs)):
      labels.append(m['when'].strftime('%Y-%m-%d'))
      weight.append(round(m['weight'] / 1000, 3))
      body_fat.append(float(m['body_fat']) if m['body_fat'] is not None else None)
    return JsonResponse({'labels': labels, 'weight': weight, 'body_fat': body_fat})
