# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
readings.py - show, edit, delete and reassign weigh-ins.

Only manual weigh-ins can be edited, and only manual and imported weigh-ins
can be deleted. A scale reading is a record of what was measured: if it
belongs to someone else, the user sends it back to Guest ("Not mine").
Users can also claim guest weigh-ins from scales that allow it.
"""
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import View

from .. import guests
from ..forms import ManualWeighInForm
from ..models import Measurement


def _label(m):
  when = timezone.localtime(m.when)
  return f'{m.weight / 1000:.1f} kg on {when.day} {when:%b %Y}, {when:%H:%M}'


class ReadingMixin(LoginRequiredMixin):
  """
  Finds the signed-in user's weigh-in. Another user's weigh-in is a 404.
  """
  # Set per surface.
  list_url = None

  def get_reading(self, pk):
    return get_object_or_404(Measurement.objects.select_related('scale'), pk=pk, user=self.request.user)


class AppReadingMixin(ReadingMixin):
  login_url = reverse_lazy('app_login')
  list_url = reverse_lazy('app_history')


class SiteReadingMixin(ReadingMixin):
  list_url = reverse_lazy('measurement_list')


class AppReadingView(AppReadingMixin, View):
  http_method_names = ['get', 'head']

  def get(self, request, pk):
    return render(request, 'helvetic/app/reading.html', {'m': self.get_reading(pk)})


class ReadingEditView(View):
  template_name = None
  detail_name = None

  def _done_url(self, m):
    return reverse(self.detail_name, args=[m.pk]) if self.detail_name else self.list_url

  def _form_or_404(self, request, pk, data=None):
    m = self.get_reading(pk)
    if not m.editable:
      # Scale and imported readings are records. They cannot be edited.
      raise Http404('This weigh-in cannot be edited.')
    return m, ManualWeighInForm(data, user=request.user, instance=m)

  def _render(self, request, m, form):
    return render(request, self.template_name, {
      'm': m, 'form': form, 'editing': True,
      'has_scale': form.fields['scale'].queryset.exists(),
      'cancel_url': self._done_url(m),
    })

  def get(self, request, pk):
    m, form = self._form_or_404(request, pk)
    return self._render(request, m, form)

  def post(self, request, pk):
    m, form = self._form_or_404(request, pk, request.POST)
    if not form.is_valid():
      return self._render(request, m, form)
    d = form.cleaned_data
    m.when = d['when']
    m.weight = int(d['weight'] * 1000)
    m.body_fat = d['body_fat']
    m.scale = d['scale']
    m.save(update_fields=['when', 'weight', 'body_fat', 'scale', 'modified_at'])
    messages.success(request, f'Saved the weigh-in: {_label(m)}.')
    return redirect(self._done_url(m))


class ReadingDeleteView(View):
  template_name = None
  detail_name = None

  def _reading_or_404(self, pk):
    m = self.get_reading(pk)
    if m.source == Measurement.SCALE:
      # A scale reading goes back to Guest instead. Staff delete guest readings.
      raise Http404('Scale weigh-ins cannot be deleted. Send them to Guest.')
    return m

  def get(self, request, pk):
    m = self._reading_or_404(pk)
    cancel = reverse(self.detail_name, args=[m.pk]) if self.detail_name else self.list_url
    return render(request, self.template_name, {'m': m, 'cancel_url': cancel})

  def post(self, request, pk):
    m = self._reading_or_404(pk)
    label = _label(m)
    m.delete()
    messages.success(request, f'Deleted the weigh-in: {label}.')
    return redirect(self.list_url)


class AppReadingEditView(AppReadingMixin, ReadingEditView):
  template_name = 'helvetic/app/add.html'
  detail_name = 'app_reading'


class AppReadingDeleteView(AppReadingMixin, ReadingDeleteView):
  template_name = 'helvetic/app/delete.html'
  detail_name = 'app_reading'


class SiteReadingEditView(SiteReadingMixin, ReadingEditView):
  template_name = 'helvetic/measurement_edit.html'


class SiteReadingDeleteView(SiteReadingMixin, ReadingDeleteView):
  template_name = 'helvetic/measurement_delete.html'


class ReadingDisownView(View):
  """
  "Not my weigh-in": send a scale reading back to Guest, after a confirm step.
  """
  template_name = None
  detail_name = None

  def _reading_or_404(self, pk):
    m = self.get_reading(pk)
    if m.source != Measurement.SCALE:
      raise Http404('Only scale weigh-ins can be sent to Guest.')
    return m

  def get(self, request, pk):
    m = self._reading_or_404(pk)
    cancel = reverse(self.detail_name, args=[m.pk]) if self.detail_name else self.list_url
    return render(request, self.template_name, {'m': m, 'cancel_url': cancel})

  def post(self, request, pk):
    m = self._reading_or_404(pk)
    if not guests.disown(request.user, m):
      messages.info(request, 'That weigh-in has already moved.')
      return redirect(self.list_url)
    messages.success(request, f'Moved to Guest: {_label(m)}.', extra_tags=f'reclaim-{m.pk}')
    return redirect(self.list_url)


class AppReadingDisownView(AppReadingMixin, ReadingDisownView):
  template_name = 'helvetic/app/disown.html'
  detail_name = 'app_reading'


class SiteReadingDisownView(SiteReadingMixin, ReadingDisownView):
  template_name = 'helvetic/measurement_disown.html'


class GuestClaimView(LoginRequiredMixin, View):
  """
  Claim a guest weigh-in, say it is not yours, or take back a reading you
  just sent to Guest.
  """
  http_method_names = ['post']

  def post(self, request, pk):
    m = get_object_or_404(Measurement, pk=pk)
    action = request.POST.get('action')
    now = timezone.now()
    if action == 'claim':
      if guests.claim(request.user, m, now):
        messages.success(request, f'Added to your weigh-ins: {_label(m)}.', extra_tags=f'unclaim-{m.pk}')
      else:
        messages.info(request, 'That weigh-in is no longer available. Someone else may have claimed it.')
    elif action == 'unclaim':
      # Undo for a claim.
      if not guests.unclaim(request.user, m):
        raise Http404
      messages.success(request, f'Moved back to Guest: {_label(m)}.')
    elif action == 'dismiss':
      if not guests.claimable_guests(request.user, now, since=timedelta(days=36500)).filter(pk=m.pk).exists():
        raise Http404
      guests.dismiss(request.user, m)
      messages.success(request, f'Hidden: {_label(m)}.', extra_tags=f'undismiss-{m.pk}')
    elif action == 'undismiss':
      # Undo for "Not me".
      if not guests.undismiss(request.user, m):
        raise Http404
      messages.success(request, f'Shown again: {_label(m)}.')
    elif action == 'reclaim':
      # Undo for "Not mine": only for a reading this user sent back to Guest.
      if not guests.reclaim(request.user, m):
        raise Http404
      messages.success(request, f'Moved back to your weigh-ins: {_label(m)}.')
    else:
      return HttpResponseBadRequest('Unknown action')
    target = request.POST.get('next', '')
    if not url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()},
                                           require_https=request.is_secure()):
      target = reverse('app')
    return redirect(target)


class AppGuestListView(AppReadingMixin, View):
  http_method_names = ['get', 'head']

  def get(self, request):
    from .webui import user_points
    now = timezone.now()
    points = user_points(request.user)
    trend_kg = points[-1].trend if points else None
    readings = list(guests.claimable_guests(request.user, now))
    for m in readings:
      m.distance = guests.distance(m, trend_kg)
      m.close = m.distance is None or m.distance <= guests.CLOSE_KG
    # Readings close to the user's trend first, then by time.
    readings.sort(key=lambda m: not m.close)
    return render(request, 'helvetic/app/guests.html', {
      'readings': readings, 'has_trend': trend_kg is not None,
    })
