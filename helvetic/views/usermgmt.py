# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, FormView, UpdateView, View, TemplateView

from ..forms import GuestFilterForm, ProfileNamesForm, UserCreateForm
from ..models import Measurement, UserProfile
from ..site_forms import mark_invalid


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
  def test_func(self):
    return self.request.user.is_staff


class UserListView(StaffRequiredMixin, ListView):
  model = User
  template_name = 'helvetic/user_list.html'
  context_object_name = 'users'

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    for member in ctx['users']:
      member.can_manage_account = can_manage_account(self.request.user, member)
    return ctx

  def get_queryset(self):
    return User.objects.select_related('userprofile').prefetch_related('groups', 'user_permissions', 'owned_scales').order_by('username')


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


def can_manage_account(actor, target):
  if actor == target:
    return False
  return actor.is_superuser or not (
    target.is_staff or target.is_superuser or target.owned_scales.exists()
    or target.groups.exists() or target.user_permissions.exists()
  )


def managed_account(request, pk):
  target = get_object_or_404(User, pk=pk)
  if not can_manage_account(request.user, target):
    raise PermissionDenied
  return target


class UserDeactivateView(StaffRequiredMixin, View):
  http_method_names = ['post']
  active = False

  @transaction.atomic
  def post(self, request, pk):
    target = managed_account(request, pk)
    target.is_active = self.active
    target.save(update_fields=['is_active'])
    state = 'Reactivated' if self.active else 'Deactivated'
    messages.success(request, f'{state} {target.get_username()}.')
    return redirect('user_list')


@method_decorator([sensitive_post_parameters(), never_cache], name='dispatch')
class StaffPasswordResetView(StaffRequiredMixin, FormView):
  template_name = 'helvetic/reset_password.html'
  form_class = SetPasswordForm
  success_url = reverse_lazy('user_list')

  def get_form_kwargs(self):
    kwargs = super().get_form_kwargs()
    self.target = managed_account(self.request, self.kwargs['pk'])
    kwargs['user'] = self.target
    return kwargs

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    ctx['target'] = self.target
    return ctx

  @transaction.atomic
  def post(self, request, *args, **kwargs):
    return super().post(request, *args, **kwargs)

  def form_valid(self, form):
    user = form.save(commit=False)
    user.save(update_fields=['password'])
    messages.success(self.request, f'Password reset for {user.get_username()}.')
    return super().form_valid(form)

  def form_invalid(self, form):
    return super().form_invalid(mark_invalid(form))


class GuestMeasurementView(StaffRequiredMixin, View):
  """
  Lists guest weigh-ins and assigns them to active user accounts.
  """
  template_name = 'helvetic/guest_measurements.html'
  page_size = 200

  def _context(self, error=None):
    filters = GuestFilterForm(self.request.GET)
    qs = Measurement.objects.filter(user__isnull=True, source=Measurement.SCALE).select_related('scale')
    if filters.is_valid():
      data = filters.cleaned_data
      if data['scale']:
        qs = qs.filter(scale=data['scale'])
      if data['date_from']:
        qs = qs.filter(when__date__gte=data['date_from'])
      if data['date_to']:
        qs = qs.filter(when__date__lte=data['date_to'])
    else:
      qs = qs.none()
      mark_invalid(filters)
    page = Paginator(qs.order_by('-when', '-pk'), self.page_size).get_page(self.request.GET.get('page'))
    return {
      'filters': filters,
      'page_obj': page,
      'measurements': page.object_list,
      'total': page.paginator.count,
      'recipients': User.objects.filter(is_active=True).select_related('userprofile').order_by('username'),
      'error': error,
    }

  def get(self, request):
    return render(request, self.template_name, self._context())

  @transaction.atomic
  def post(self, request):
    ids = {int(i) for i in request.POST.getlist('measurement') if i.isascii() and i.isdigit() and len(i) <= 10}
    selected = Measurement.objects.filter(pk__in=ids, user__isnull=True, source=Measurement.SCALE)
    if not ids:
      return render(request, self.template_name, self._context('Select one or more weigh-ins.'))
    action = request.POST.get('action')
    if action == 'delete':
      # Show a confirm page that lists the selected weigh-ins.
      selected = selected.select_related('scale').order_by('-when')
      self._report_skipped(request, ids, selected.count())
      return render(request, 'helvetic/guest_delete.html', {'selected': selected})
    if action == 'delete-confirmed':
      _, deleted = selected.delete()
      count = deleted.get(Measurement._meta.label, 0)
      self._report_skipped(request, ids, count)
      noun = 'weigh-in' if count == 1 else 'weigh-ins'
      messages.success(request, f'Deleted {count} guest {noun}.')
      return redirect(request.get_full_path())
    user_id = request.POST.get('user', '')
    target = None
    if user_id.isascii() and user_id.isdigit() and len(user_id) <= 10:
      target = User.objects.filter(pk=user_id, is_active=True).first()
    if target is None:
      return render(request, self.template_name, self._context('Select a user.'))
    count = selected.update(user=target, modified_at=timezone.now())
    self._report_skipped(request, ids, count)
    messages.success(request, f'Assigned {count} weigh-in(s) to {target.get_username()}.')
    return redirect(request.get_full_path())

  def _report_skipped(self, request, ids, count):
    skipped = len(ids) - count
    if skipped:
      messages.info(request, f'Skipped {skipped} no longer available.')

class PasswordChangedView(LoginRequiredMixin, TemplateView):
  template_name = 'helvetic/password_changed.html'
