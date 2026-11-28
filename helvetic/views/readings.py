# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
readings.py - show, edit and delete one weigh-in.

A user can delete any of their own weigh-ins. Only manual weigh-ins can be
edited: a reading from the scale or from an import is a record of what was
measured.
"""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import View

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
    m.save(update_fields=['when', 'weight', 'body_fat', 'scale'])
    messages.success(request, f'Saved the weigh-in: {_label(m)}.')
    return redirect(self._done_url(m))


class ReadingDeleteView(View):
  template_name = None
  detail_name = None

  def get(self, request, pk):
    m = self.get_reading(pk)
    cancel = reverse(self.detail_name, args=[m.pk]) if self.detail_name else self.list_url
    return render(request, self.template_name, {'m': m, 'cancel_url': cancel})

  def post(self, request, pk):
    m = self.get_reading(pk)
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
