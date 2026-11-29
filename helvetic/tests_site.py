# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
tests_site.py - tests for the desktop pages.
"""
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Goal, Measurement, Scale, UserProfile


def _user(username='anna', **kwargs):
  return User.objects.create_user(username=username, password='pw', **kwargs)


def _profile(user, **kwargs):
  defaults = dict(short_name='ANNA', birth_date=date(1990, 1, 1), height=1700,
                  gender=UserProfile.FEMALE)
  defaults.update(kwargs)
  return UserProfile.objects.create(user=user, **defaults)


def _readings(user, scale, weights, fat=Decimal('24.0')):
  """
  Create one reading a day for the weights, the last one today.
  """
  now = timezone.now().replace(hour=7, minute=0, second=0, microsecond=0)
  n = len(weights)
  for i, w in enumerate(weights):
    Measurement.objects.create(
      user=user, scale=scale, when=now - timedelta(days=n - 1 - i),
      weight=int(w * 1000), body_fat=fat)


class SiteBaseTest(TestCase):
  def setUp(self):
    self.user = _user()
    self.client.force_login(self.user)

  def test_loads_no_cdn_and_the_site_stylesheet(self):
    resp = self.client.get(reverse('index'))
    self.assertContains(resp, 'helvetic/site/site.css')
    for host in ('cdn.jsdelivr.net', 'code.jquery.com', 'bootstrap'):
      self.assertNotContains(resp, host)

  def test_marks_the_current_section(self):
    resp = self.client.get(reverse('measurement_graph'))
    self.assertContains(
      resp, f'<a href="{reverse("measurement_list")}" aria-current="page">Weigh-ins</a>', html=True)

  def test_staff_links_hidden_for_members(self):
    resp = self.client.get(reverse('index'))
    self.assertNotContains(resp, reverse('user_list'))
    self.assertNotContains(resp, reverse('guest_measurements'))
    self.assertNotContains(resp, reverse('admin:index'))

  def test_staff_links_shown_for_staff(self):
    self.user.is_staff = True
    self.user.save()
    resp = self.client.get(reverse('index'))
    self.assertContains(resp, reverse('user_list'))
    self.assertContains(resp, reverse('guest_measurements'))
    self.assertContains(resp, reverse('admin:index'))

  def test_sign_out_is_a_post_form(self):
    resp = self.client.get(reverse('index'))
    self.assertContains(resp, f'action="{reverse("logout")}" method="post"')

  def test_shows_messages(self):
    scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user)
    csv = 'date,weight_kg,body_fat_pct\n2026-01-15T10:00:00+00:00,70.5,18.25\n'
    upload = SimpleUploadedFile('m.csv', csv.encode(), content_type='text/csv')
    resp = self.client.post(reverse('measurement_import'), {
      'scale': scale.pk, 'format': 'auto', 'file': upload}, follow=True)
    self.assertContains(resp, 'class="notice"')
    self.assertContains(resp, 'Imported 1')


class SiteLoginTest(TestCase):
  def test_login_page_renders_the_sign_in_form(self):
    resp = self.client.get(reverse('login') + '?next=/profile/')
    self.assertContains(resp, 'class="login-form"')
    self.assertContains(resp, 'name="next" value="/profile/"')

  def test_bad_password_shows_error(self):
    _user()
    resp = self.client.post(reverse('login'), {'username': 'anna', 'password': 'nope'})
    self.assertContains(resp, 'do not match')


class OverviewTest(TestCase):
  def setUp(self):
    self.user = _user(first_name='Anna')
    self.client.force_login(self.user)
    self.url = reverse('index')

  def test_empty_without_profile_asks_for_a_profile(self):
    resp = self.client.get(self.url)
    self.assertContains(resp, 'No weigh-ins yet')
    self.assertContains(resp, 'Step on the scale')
    self.assertContains(resp, reverse('profile_edit'))

  def test_empty_with_unassigned_profile_says_so(self):
    _profile(self.user)
    Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user)
    resp = self.client.get(self.url)
    self.assertContains(resp, 'not assigned to a scale yet')

  def test_shows_latest_reading_and_trend(self):
    scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user)
    _readings(self.user, scale, [76.0, 75.8, 75.6, 75.2])
    resp = self.client.get(self.url)
    self.assertContains(resp, '<span class="kg">75.2</span>', html=True)
    self.assertContains(resp, '24.0&nbsp;%')
    self.assertContains(resp, 'class="meteogram')
    self.assertContains(resp, 'trend,')
    self.assertContains(resp, 'aria-current="page">3M')

  def test_range_parameter_selects_the_range(self):
    scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user)
    _readings(self.user, scale, [76.0, 75.2])
    resp = self.client.get(self.url + '?range=1y')
    self.assertContains(resp, 'aria-current="page">1Y')
    resp = self.client.get(self.url + '?range=bogus')
    self.assertContains(resp, 'aria-current="page">3M')

  def test_uses_display_name(self):
    _profile(self.user, display_name='Anna H.')
    resp = self.client.get(self.url)
    self.assertContains(resp, '<h1 class="who-line">Anna H.</h1>', html=True)

  def test_shows_goal_projection(self):
    profile = _profile(self.user)
    scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user)
    scale.users.add(profile)
    _readings(self.user, scale, [80 - i * 0.1 for i in range(30)])
    Goal.objects.create(user=self.user, metric=Goal.WEIGHT, target=Decimal('75.0'))
    resp = self.client.get(self.url)
    self.assertContains(resp, '75.0 kg')
    self.assertContains(resp, 'Reached around')
    self.assertContains(resp, 'class="goal-line"')

  def test_lists_devices_with_last_upload(self):
    scale = Scale.objects.create(name='Upstairs', hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user,
                                 battery_percent=64)
    _readings(self.user, scale, [75.0])
    resp = self.client.get(self.url)
    self.assertContains(resp, 'Upstairs')
    self.assertContains(resp, '64&nbsp;%')
    self.assertContains(resp, 'Last upload')

  def test_household_section_only_for_staff(self):
    resp = self.client.get(self.url)
    self.assertNotContains(resp, 'Household')
    self.user.is_staff = True
    self.user.save()
    owner = _user('owner')
    scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=owner)
    Measurement.objects.create(user=None, scale=scale, when=timezone.now(), weight=80000)
    resp = self.client.get(self.url)
    self.assertContains(resp, 'Household')
    self.assertContains(resp, 'Weigh-ins to assign to a profile')


class SiteProfileTest(TestCase):
  def setUp(self):
    self.user = _user()
    self.client.force_login(self.user)

  def test_profile_shows_display_name_and_goals(self):
    _profile(self.user, display_name='Anna H.')
    Goal.objects.create(user=self.user, metric=Goal.WEIGHT, target=Decimal('72.0'),
                        target_date=date(2030, 3, 1))
    resp = self.client.get(reverse('profile'))
    self.assertContains(resp, 'Anna H.')
    self.assertContains(resp, '72.0 kg by 1 Mar 2030')
    self.assertContains(resp, 'No goal')

  def test_profile_without_display_name_names_the_fallback(self):
    _profile(self.user)
    resp = self.client.get(reverse('profile'))
    self.assertContains(resp, 'Not set. The app shows anna.')

  def test_edit_form_has_display_name_and_goal_fields(self):
    _profile(self.user, display_name='Anna H.')
    resp = self.client.get(reverse('profile_edit'))
    self.assertContains(resp, 'name="display_name"')
    self.assertContains(resp, 'value="Anna H."')
    for metric in ('weight', 'body_fat', 'bmi'):
      self.assertContains(resp, f'name="{metric}-target"')
      self.assertContains(resp, f'name="{metric}-target_date"')


class SiteProfileEditTest(TestCase):
  def setUp(self):
    self.user = _user()
    self.client.force_login(self.user)
    self.url = reverse('profile_edit')
    self.data = {
      'display_name': '  Anna H.  ',
      'short_name': 'Anna',
      'birth_date': '1990-06-15',
      'height_cm': 170,
      'gender': UserProfile.FEMALE,
    }

  def test_saves_display_name(self):
    resp = self.client.post(self.url, self.data)
    self.assertRedirects(resp, reverse('profile'))
    self.assertEqual(UserProfile.objects.get(user=self.user).display_name, 'Anna H.')

  def test_saves_and_removes_goals(self):
    later = (timezone.localdate() + timedelta(days=90)).isoformat()
    self.client.post(self.url, {**self.data, 'weight-target': '72.5', 'weight-target_date': later})
    goal = Goal.objects.get(user=self.user, metric=Goal.WEIGHT)
    self.assertEqual(goal.target, Decimal('72.5'))
    self.assertEqual(goal.target_date.isoformat(), later)
    self.client.post(self.url, {**self.data, 'weight-target': ''})
    self.assertFalse(Goal.objects.filter(user=self.user).exists())

  def test_bmi_goal_uses_the_height_on_the_same_form(self):
    resp = self.client.post(self.url, {**self.data, 'bmi-target': '23'})
    self.assertRedirects(resp, reverse('profile'))
    self.assertTrue(Goal.objects.filter(user=self.user, metric=Goal.BMI).exists())

  def test_invalid_goal_saves_nothing_and_marks_the_field(self):
    resp = self.client.post(self.url, {**self.data, 'weight-target': '5'})
    self.assertEqual(resp.status_code, 200)
    self.assertContains(resp, 'Enter a value from 20 to 300.')
    self.assertContains(resp, 'aria-invalid="true"')
    self.assertFalse(UserProfile.objects.filter(user=self.user).exists())
    self.assertFalse(Goal.objects.filter(user=self.user).exists())

  def test_invalid_profile_saves_no_goal(self):
    resp = self.client.post(self.url, {**self.data, 'short_name': 'Anna!', 'weight-target': '70'})
    self.assertEqual(resp.status_code, 200)
    self.assertContains(resp, 'id="id_short_name-error"')
    self.assertFalse(Goal.objects.filter(user=self.user).exists())


class SiteMeasurementsTest(TestCase):
  def setUp(self):
    self.user = _user()
    self.client.force_login(self.user)
    self.scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user)

  def test_list_shows_weight_trend_and_body_fat(self):
    _readings(self.user, self.scale, [80.0, 70.0])
    resp = self.client.get(reverse('measurement_list'))
    self.assertContains(resp, '<td class="num kg-cell">70.0</td>', html=True)
    # The trend of the newer reading lies between the two readings.
    trend = resp.context['object_list'][0].trend_kg
    self.assertTrue(70.0 < trend < 80.0)
    self.assertContains(resp, '2 weigh-ins')

  def test_list_empty_state(self):
    resp = self.client.get(reverse('measurement_list'))
    self.assertContains(resp, 'No weigh-ins yet')

  def test_graph_is_server_side_svg(self):
    _readings(self.user, self.scale, [76.0, 75.5, 75.0])
    resp = self.client.get(reverse('measurement_graph'))
    self.assertContains(resp, 'class="meteogram meteogram-wide"')
    self.assertContains(resp, 'class="curve"')
    self.assertNotContains(resp, 'chart.js')
    self.assertEqual(resp.context['summary']['low'].weight, 75.0)

  def test_import_form_names_the_empty_scale_choice(self):
    resp = self.client.get(reverse('measurement_import'))
    self.assertContains(resp, 'Select a scale')
    self.assertContains(resp, 'id="fitbit-unit-group"')


class SiteUserCreateTest(TestCase):
  def test_invalid_field_is_marked(self):
    staff = _user('staff', is_staff=True)
    self.client.force_login(staff)
    resp = self.client.post(reverse('user_create'), {'username': 'staff', 'password': 'x'})
    self.assertEqual(resp.status_code, 200)
    self.assertContains(resp, 'aria-describedby="id_username-error"')
    self.assertContains(resp, 'id="id_username-error"')


class SiteReviewFixesTest(TestCase):
    """The graph page draws goals, the overview shows projection tables."""

    def setUp(self):
        self.user = User.objects.create_user('g', password='x')
        UserProfile.objects.create(user=self.user, short_name='G', birth_date=date(1990, 1, 1), height=1700)
        scale = Scale.objects.create(hw_address='AABBCCDDEEFF', ssid='Home', owner=self.user, battery_percent=72)
        for i in range(30):
            Measurement.objects.create(user=self.user, scale=scale, when=timezone.now() - timedelta(days=29 - i),
                                       weight=80000 - i * 100)
        Goal.objects.create(user=self.user, metric='weight', target=Decimal('70.0'))
        self.client.force_login(self.user)

    def test_graph_page_draws_goal_and_forecast(self):
        resp = self.client.get(reverse('measurement_graph'))
        self.assertContains(resp, 'class="goal-line"')
        self.assertContains(resp, 'class="forecast"')

    def test_overview_has_projection_table(self):
        resp = self.client.get(reverse('index'))
        self.assertContains(resp, 'Projected at the end of each month')

    def test_overview_labels_battery(self):
        resp = self.client.get(reverse('index'))
        self.assertContains(resp, 'Battery 72&nbsp;%')
