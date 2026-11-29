# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, FormView, UpdateView, View

from ..forms import ProfileNamesForm, UserCreateForm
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


class UserProfileNamesView(StaffRequiredMixin, UpdateView):
  form_class = ProfileNamesForm
  template_name = 'helvetic/user_profile_names.html'
  success_url = reverse_lazy('user_list')

  def get_object(self, queryset=None):
    user = get_object_or_404(User.objects.select_related('userprofile'), pk=self.kwargs['user_id'])
    return getattr(user, 'userprofile', None) or UserProfile(user=user)

  def form_valid(self, form):
    UserProfile.objects.update_or_create(user_id=self.object.user_id, defaults=form.cleaned_data)
    return redirect(self.success_url)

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
  Lists guest weigh-ins and assigns them to active user accounts.
  """
  template_name = 'helvetic/guest_measurements.html'
  page_size = 200

  def _context(self, error=None):
    qs = Measurement.objects.filter(user__isnull=True).select_related('scale').order_by('-when', '-pk')
    return {
      'measurements': qs[:self.page_size],
      'total': qs.count(),
      'page_size': self.page_size,
      'recipients': User.objects.filter(is_active=True).select_related('userprofile').order_by('username'),
      'error': error,
    }

  def get(self, request):
    return render(request, self.template_name, self._context())

  def post(self, request):
    ids = [i for i in request.POST.getlist('measurement') if i.isdigit()]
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
    user_id = request.POST.get('user', '')
    target = User.objects.filter(pk=user_id, is_active=True).first() if user_id.isdigit() else None
    if target is None:
      return render(request, self.template_name, self._context('Select a user.'))
    count = Measurement.objects.filter(pk__in=ids, user__isnull=True).update(user=target)
    messages.success(request, f'Assigned {count} weigh-in(s) to {target.get_username()}.')
    return redirect('guest_measurements')
