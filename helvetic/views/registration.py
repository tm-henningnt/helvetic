# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
registration.py - implements device registration
"""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.utils import timezone
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.generic import TemplateView, View

from ..models import AuthorisationToken, Scale


class RegistrarMixin(PermissionRequiredMixin):
  permission_required = 'helvetic.add_scale'


class RegistrationView(RegistrarMixin, TemplateView):
  template_name = 'helvetic/registration/register.html'
  http_method_names = ['get', 'head']


class CurlRegistrationView(RegistrarMixin, TemplateView):
  template_name = 'helvetic/registration/register_curl.html'
  http_method_names = ['post']

  @method_decorator(never_cache)
  @transaction.atomic
  def post(self, request):
    # Delete existing tokens for the user.
    AuthorisationToken.objects.filter(user=request.user).delete()

    # Create a new token
    auth_token, _ = AuthorisationToken.objects.get_or_create(user=request.user)

    request.session['registration_attempt'] = auth_token.pk
    return self.render_to_response(dict(auth_token=auth_token))


class RegistrationStatusView(RegistrarMixin, View):
  def _attempt(self, request):
    value = str(request.GET.get('attempt', request.session.get('registration_attempt', '')))
    return int(value) if value.isascii() and value.isdigit() and len(value) <= 10 else None

  def get(self, request):
    attempt = self._attempt(request)
    scale = Scale.objects.filter(owner=request.user, last_registration_id=attempt).first() if attempt else None
    if scale is not None:
      if request.session.get('registration_attempt') == attempt:
        request.session.pop('registration_attempt')
      messages.success(request, f'Registered {scale}.')
      return redirect('scale_list')
    pending = AuthorisationToken.objects.filter(pk=attempt, user=request.user, expires__gt=timezone.now()).exists()
    return render(request, 'helvetic/registration/register_status.html', {'pending': pending})

  @transaction.atomic
  def post(self, request):
    attempt = self._attempt(request)
    AuthorisationToken.objects.filter(pk=attempt, user=request.user).delete()
    return self.get(request)
