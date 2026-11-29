# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
from django.utils.text import format_lazy
from django.urls import path, re_path, reverse_lazy
from .views import app, aria_api, measurements, readings, profile, registration, usermgmt, webui

urlpatterns = [
  path('users/<int:pk>/reactivate/', usermgmt.UserDeactivateView.as_view(active=True), name='user_reactivate'),
  path('users/<int:pk>/password/', usermgmt.StaffPasswordResetView.as_view(), name='user_password_reset'),
  path('app/settings/scale-profile/', profile.AppScaleProfileView.as_view(), name='app_scale_profile'),
  path('app/settings/password/', profile.HouseholdPasswordChangeView.as_view(
    template_name='helvetic/app/account_form.html', success_url=format_lazy('{}?saved=1', reverse_lazy('app_settings')),
    extra_context={'heading': 'Change password', 'cancel_url': reverse_lazy('app_settings')},
    login_url=reverse_lazy('app_login')), name='app_password_change'),
  path('accounts/password_change/', profile.HouseholdPasswordChangeView.as_view(
    template_name='helvetic/change_password.html', success_url=reverse_lazy('password_changed')), name='password_change'),
  path('accounts/password_change/done/', usermgmt.PasswordChangedView.as_view(), name='password_changed'),
  re_path(
    r'^scale/register$',
    aria_api.ScaleRegisterView.as_view(),
    name='scaleapi_register'
  ),

  re_path(
    r'^scale/upload$',
    aria_api.ScaleUploadView.as_view(),
    name='scaleapi_upload'
  ),

  re_path(
    r'^scale/validate$',
    aria_api.ScaleValidateView.as_view(),
    name='scaleapi_validate'
  ),

  re_path(
    r'^scales/$',
    webui.ScaleListView.as_view(),
    name='scale_list'
  ),

  re_path(
    r'^scales/(?P<pk>\d+)/edit/$',
    webui.ScaleEditView.as_view(),
    name='scale_edit'
  ),

  re_path(
    r'^scales/register/$',
    registration.RegistrationView.as_view(),
    name='register_index'
  ),

  re_path(
    r'^scales/register/curl$',
    registration.CurlRegistrationView.as_view(),
    name='register_curl'
  ),

  re_path(
    r'^scales/register/status/$',
    registration.RegistrationStatusView.as_view(),
    name='register_status'
  ),

  re_path(
    r'^profile/$',
    profile.ProfileView.as_view(),
    name='profile'
  ),

  re_path(
    r'^profile/edit/$',
    profile.ProfileEditView.as_view(),
    name='profile_edit'
  ),

  re_path(
    r'^measurements/$',
    measurements.MeasurementListView.as_view(),
    name='measurement_list'
  ),

  re_path(
    r'^measurements/graph/$',
    measurements.MeasurementGraphView.as_view(),
    name='measurement_graph'
  ),

  re_path(
    r'^measurements/data\.json$',
    measurements.MeasurementDataView.as_view(),
    name='measurement_data'
  ),

  re_path(
    r'^measurements/export\.csv$',
    webui.MeasurementExportView.as_view(),
    name='measurement_export'
  ),

  re_path(
    r'^measurements/import/$',
    webui.MeasurementImportView.as_view(),
    name='measurement_import'
  ),

  re_path(
    r'^measurements/guests/$',
    usermgmt.GuestMeasurementView.as_view(),
    name='guest_measurements'
  ),

  re_path(
    r'^users/$',
    usermgmt.UserListView.as_view(),
    name='user_list'
  ),

  re_path(
    r'^users/create/$',
    usermgmt.UserCreateView.as_view(),
    name='user_create'
  ),

  re_path(
    r'^users/(?P<pk>\d+)/deactivate/$',
    usermgmt.UserDeactivateView.as_view(),
    name='user_deactivate'
  ),

  re_path(
    r'^users/(?P<user_id>\d+)/profile/$',
    usermgmt.UserProfileNamesView.as_view(),
    name='user_profile_names'
  ),

  re_path(
    r'^app/$',
    app.AppView.as_view(),
    name='app'
  ),

  re_path(
    r'^app/history/$',
    app.AppHistoryView.as_view(),
    name='app_history'
  ),

  re_path(
    r'^app/history/(?P<pk>\d+)/$',
    readings.AppReadingView.as_view(),
    name='app_reading'
  ),

  re_path(
    r'^app/history/(?P<pk>\d+)/edit/$',
    readings.AppReadingEditView.as_view(),
    name='app_reading_edit'
  ),

  re_path(
    r'^app/history/(?P<pk>\d+)/delete/$',
    readings.AppReadingDeleteView.as_view(),
    name='app_reading_delete'
  ),

  re_path(
    r'^app/history/(?P<pk>\d+)/not-mine/$',
    readings.AppReadingDisownView.as_view(),
    name='app_reading_disown'
  ),

  re_path(
    r'^measurements/(?P<pk>\d+)/not-mine/$',
    readings.SiteReadingDisownView.as_view(),
    name='measurement_disown'
  ),

  re_path(
    r'^app/live\.json$',
    app.AppLiveView.as_view(),
    name='app_live'
  ),

  re_path(
    r'^app/guests/$',
    readings.AppGuestListView.as_view(),
    name='app_guests'
  ),

  re_path(
    r'^guests/(?P<pk>\d+)/claim/$',
    readings.GuestClaimView.as_view(),
    name='guest_claim'
  ),

  re_path(
    r'^measurements/(?P<pk>\d+)/edit/$',
    readings.SiteReadingEditView.as_view(),
    name='measurement_edit'
  ),

  re_path(
    r'^measurements/(?P<pk>\d+)/delete/$',
    readings.SiteReadingDeleteView.as_view(),
    name='measurement_delete'
  ),

  re_path(
    r'^app/history/add/$',
    app.AppAddWeighInView.as_view(),
    name='app_add'
  ),

  re_path(
    r'^app/settings/$',
    app.AppSettingsView.as_view(),
    name='app_settings'
  ),

  re_path(
    r'^scales/(?P<pk>\d+)/alerts/$',
    app.ScaleAlertSettingView.as_view(),
    name='scale_alert_setting'
  ),

  re_path(
    r'^app/login/$',
    app.AppLoginView.as_view(),
    name='app_login'
  ),

  re_path(
    r'^$',
    webui.IndexView.as_view(),
    name='index'
  ),
]
