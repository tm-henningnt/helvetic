# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, FormView, View

from ..forms import UserCreateForm
from ..models import Measurement, UserProfile
from ..site_forms import mark_invalid


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
  def test_func(self):
    return self.request.user.is_staff


class UserListView(StaffRequiredMixin, ListView):
  model = User
  template_name = 'helvetic/user_list.html'
  context_object_name = 'users'

  def get_queryset(self):
    return User.objects.select_related('userprofile').order_by('username')


class UserCreateView(StaffRequiredMixin, FormView):
  template_name = 'helvetic/user_create.html'
  form_class = UserCreateForm
  success_url = reverse_lazy('user_list')

  def form_valid(self, form):
    form.save()
    return super().form_valid(form)

  def form_invalid(self, form):
    mark_invalid(form)
    return super().form_invalid(form)


class UserDeactivateView(StaffRequiredMixin, View):
  http_method_names = ['post']

  def post(self, request, pk):
    target = get_object_or_404(User, pk=pk)
    if target == request.user or (target.is_superuser and not request.user.is_superuser):
      raise PermissionDenied
    target.is_active = False
    target.save()
    return redirect('user_list')


class GuestMeasurementView(StaffRequiredMixin, View):
  """
  Lists measurements that have no user, and assigns selected ones to a user
  with a profile.
  """
  template_name = 'helvetic/guest_measurements.html'
  page_size = 200

  def _context(self, error=None):
    qs = Measurement.objects.filter(user__isnull=True).select_related('scale').order_by('-when', '-pk')
    return {
      'measurements': qs[:self.page_size],
      'total': qs.count(),
      'page_size': self.page_size,
      'profiles': UserProfile.objects.filter(user__is_active=True).select_related('user').order_by('user__username'),
      'error': error,
    }

  def get(self, request):
    return render(request, self.template_name, self._context())

  def post(self, request):
    ids = [i for i in request.POST.getlist('measurement') if i.isdigit()]
    profile_id = request.POST.get('profile', '')
    profile = None
    if profile_id.isdigit():
      profile = UserProfile.objects.filter(pk=profile_id, user__is_active=True).select_related('user').first()
    if not ids:
      return render(request, self.template_name, self._context('Select one or more weigh-ins.'))
    action = request.POST.get('action')
    if action == 'delete':
      # Show a confirm page that lists the selected weigh-ins.
      selected = Measurement.objects.filter(pk__in=ids, user__isnull=True).select_related('scale').order_by('-when')
      return render(request, 'helvetic/guest_delete.html', {'selected': selected})
    if action == 'delete-confirmed':
      count, _ = Measurement.objects.filter(pk__in=ids, user__isnull=True).delete()
      noun = 'weigh-in' if count == 1 else 'weigh-ins'
      messages.success(request, f'Deleted {count} guest {noun}.')
      return redirect('guest_measurements')
    if profile is None:
      return render(request, self.template_name, self._context('Select a profile.'))
    count = Measurement.objects.filter(pk__in=ids, user__isnull=True).update(user=profile.user)
    messages.success(request, f'Assigned {count} weigh-in(s) to {profile.user.get_username()}.')
    return redirect('guest_measurements')
