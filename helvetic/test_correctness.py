from datetime import timedelta

from django.contrib.auth.models import Permission
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import ScaleConfigForm
from .models import AuthorisationToken, Measurement
from .tests import build_upload_body, make_profile, make_scale, make_user


class DeviceCorrectnessTests(TestCase):
    def setUp(self):
        self.owner = make_user()
        self.member = make_user('member')
        self.scale = make_scale(self.owner)
        self.client.force_login(self.owner)

    def upload(self, *timestamps):
        body = build_upload_body(self.scale.hw_address, 'ab' * 16,
                                 measurements=[{'ts': t, 'weight': 70000} for t in timestamps])
        response = self.client.post(reverse('scaleapi_upload'), body,
                                    content_type='application/octet-stream')
        self.assertEqual(response.status_code, 200)
        return response

    def test_retry_overlapping_batch_after_guest_claim_and_deletion(self):
        self.upload(910, 920)
        claimed, deleted = Measurement.objects.order_by('pk')
        claimed.user = self.member
        claimed.save()
        deleted.delete()
        self.upload(910, 920, 930)
        self.assertEqual(Measurement.objects.count(), 2)
        self.assertEqual(Measurement.objects.get(pk=claimed.pk).user_id, self.member.pk)

    def test_contact_without_new_readings_preserves_last_receipt_time(self):
        self.upload(900)
        self.scale.refresh_from_db()
        received = self.scale.last_reading_received_at
        self.assertIsNotNone(received)
        for timestamps in [(), (900,)]:
            self.upload(*timestamps)
            self.scale.refresh_from_db()
            self.assertEqual(self.scale.last_reading_received_at, received)
            self.assertGreaterEqual(self.scale.last_seen, received)

    def test_settings_save_preserves_concurrent_device_contact(self):
        form = ScaleConfigForm({'name': 'Upstairs', 'unit': 2}, instance=self.scale)
        self.assertTrue(form.is_valid())
        self.upload()
        form.save()
        self.scale.refresh_from_db()
        self.assertIsNotNone(self.scale.last_seen)
        self.assertTrue(self.scale.auth_code)
        self.assertEqual(self.scale.name, 'Upstairs')

    def test_cannot_delete_owner_or_member_with_records(self):
        Measurement.objects.create(user=self.member, scale=self.scale, when=timezone.now(), weight=70000)
        for account in (self.member, self.owner):
            with self.assertRaises(ProtectedError):
                account.delete()
        self.assertEqual(Measurement.objects.get().user, self.member)

    def test_only_authorized_registrar_can_pair(self):
        self.assertEqual(self.client.post(reverse('register_curl')).status_code, 403)
        token = AuthorisationToken.objects.create(user=self.owner)
        args = dict(serialNumber=self.scale.hw_address, token=token.key, ssid='Changed')
        self.assertEqual(self.client.get(reverse('scaleapi_register'), args).status_code, 403)
        self.owner.user_permissions.add(Permission.objects.get(codename='add_scale'))
        self.client.post(reverse('register_curl'))
        args['token'] = AuthorisationToken.objects.get(user=self.owner).key
        self.assertEqual(self.client.get(reverse('scaleapi_register'), args).status_code, 200)
        response = self.client.get(reverse('register_status'), follow=True)
        self.assertRedirects(response, reverse('scale_list'))
        self.assertContains(response, str(self.scale))

    def test_ninth_slot_rejected_including_pending(self):
        profiles = [make_profile(make_user('p%d' % i)) for i in range(9)]
        profiles[-1].height = None
        profiles[-1].save()
        form = ScaleConfigForm({'unit': 2, 'users': [p.pk for p in profiles]}, instance=self.scale)
        self.assertFalse(form.is_valid())
        self.assertIn('users', form.errors)

    def test_manual_entry_cannot_refresh_contact(self):
        from .devices import scale_statuses
        self.scale.last_seen = timezone.now() - timedelta(days=10)
        self.scale.save()
        Measurement.objects.create(user=self.owner, scale=self.scale, when=timezone.now(),
                                   weight=70000, source=Measurement.MANUAL)
        self.assertEqual(scale_statuses(self.owner, timezone.now())[0].state, 'silent')

    def test_sync_status_follows_membership_and_settings_only_uploads(self):
        profile = make_profile(self.member, short_name='Sam')
        self.scale.users.add(profile)
        url = reverse('scale_edit', args=[self.scale.pk])
        self.assertContains(self.client.get(url), 'No recorded sync')
        self.upload()
        response = self.client.get(url)
        for text in ('1 of 8', 'Sam', 'Last sent'):
            self.assertContains(response, text)
        self.assertContains(self.client.get(reverse('scale_list')), 'Last contact')
        self.client.post(url, {'unit': 2, 'users': []})
        self.assertFalse(self.scale.profile_syncs.exists())

    def test_multi_profile_response_has_independently_decodable_slots(self):
        import struct
        from binascii import crc_hqx
        from testserver.scaleclient import parse_response
        profiles = [make_profile(self.owner, short_name='ONE'), make_profile(self.member, short_name='TWO')]
        self.scale.users.add(*profiles)
        data = self.upload().content
        self.assertEqual(len(data), 11 + 2 * 77 + 12 + 4)
        for n, profile in enumerate(profiles):
            offset = 11 + n * 77
            self.assertEqual(struct.unpack_from('<I', data, offset)[0], profile.user_id)
            self.assertEqual(data[offset + 20:offset + 40].rstrip(), profile.short_name.encode())
        self.assertEqual([u['name'] for u in parse_response(data)['users']], ['ONE', 'TWO'])
        truncated = data[:-81]
        with self.assertRaisesRegex(ValueError, 'fewer profiles'):
            parse_response(truncated + struct.pack('<HH', crc_hqx(truncated, 0), len(truncated) + 2))

    def test_legacy_overcapacity_and_incomplete_member_are_visible(self):
        profiles = [make_profile(make_user('legacy%d' % i)) for i in range(9)]
        profiles[-1].height = None
        profiles[-1].save()
        self.scale.users.add(*profiles)
        response = self.client.get(reverse('scale_edit', args=[self.scale.pk]))
        self.assertContains(response, '9 of 8')
        self.assertContains(response, 'Missing height')
        self.assertContains(response, 'more assignments than slots')

    def test_app_hides_registration_links_from_members(self):
        for name in ('index', 'scale_list', 'measurement_import'):
            self.assertNotContains(self.client.get(reverse(name)), 'href="%s"' % reverse('register_index'))
        self.assertEqual(self.client.get(reverse('scale_edit', args=[self.scale.pk])).status_code, 200)


class AccountWorkflowTests(TestCase):
    def setUp(self):
        self.staff = make_user('staff')
        self.staff.is_staff = True
        self.staff.save()
        self.member = make_user('member')
        self.client.force_login(self.staff)

    def test_staff_reset_and_reactivation(self):
        reset = reverse('user_password_reset', args=[self.member.pk])
        self.assertContains(self.client.get(reset), 'Reset password for member')
        data = {'new_password1': 'new-local-pass', 'new_password2': 'different'}
        self.assertEqual(self.client.post(reset, data).status_code, 200)
        data['new_password2'] = data['new_password1']
        self.assertRedirects(self.client.post(reset, data), reverse('user_list'))
        self.member.refresh_from_db()
        self.assertTrue(self.member.check_password('new-local-pass'))
        self.client.post(reverse('user_deactivate', args=[self.member.pk]))
        self.assertContains(self.client.get(reverse('user_list')), 'Reactivate')
        self.assertRedirects(self.client.post(reverse('user_reactivate', args=[self.member.pk])), reverse('user_list'))
        self.member.refresh_from_db()
        self.assertTrue(self.member.is_active)

    def test_staff_cannot_take_over_another_privileged_account(self):
        self.member.user_permissions.add(Permission.objects.get(codename='add_scale'))
        for name in ('user_password_reset', 'user_reactivate', 'user_deactivate'):
            self.assertEqual(self.client.post(reverse(name, args=[self.member.pk])).status_code, 403)
            self.assertEqual(self.client.post(reverse(name, args=[self.staff.pk])).status_code, 403)
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse('user_password_reset', args=[self.staff.pk])).status_code, 403)

    def test_superuser_admin_cannot_delete_accounts(self):
        self.staff.is_superuser = True
        self.staff.save()
        self.assertEqual(self.client.get(reverse('admin:auth_user_delete', args=[self.member.pk])).status_code, 403)
        self.assertNotContains(self.client.get(reverse('admin:auth_user_changelist')), 'value="delete_selected"')

    def test_member_password_change_both_surfaces_preserve_session(self):
        self.client.force_login(self.member)
        old_password = 'testpass'
        for name, destination in [('app_password_change', reverse('app_settings') + '?saved=1'),
                                  ('password_change', reverse('password_changed'))]:
            url = reverse(name)
            self.assertContains(self.client.get(url), 'Change password')
            new_password = old_password + '-changed'
            response = self.client.post(url, {'old_password': old_password,
                'new_password1': new_password, 'new_password2': new_password}, follow=True)
            self.assertRedirects(response, destination)
            self.assertEqual(response.wsgi_request.user, self.member)
            old_password = new_password

    def test_phone_scale_profile_creates_updates_and_returns_to_app(self):
        self.client.force_login(self.member)
        url = reverse('app_scale_profile')
        self.assertContains(self.client.get(reverse('app_settings')), url)
        self.assertNotContains(self.client.get(url), 'weight-target')
        data = {'short_name': 'NEW', 'height_cm': 177, 'birth_date': '1980-01-02', 'gender': 0}
        self.assertRedirects(self.client.post(url, data), reverse('app_settings'))
        self.assertEqual(self.member.userprofile.height, 1770)
        self.assertContains(self.client.get(reverse('app_settings')), 'Edit scale profile')
        self.member.userprofile.display_name = 'Keep'
        self.member.userprofile.save()
        self.client.post(url, dict(data, short_name='SAM'))
        self.member.userprofile.refresh_from_db()
        self.assertEqual((self.member.userprofile.short_name, self.member.userprofile.display_name), ('SAM', 'Keep'))

    def test_login_shows_and_links_required_errors(self):
        self.client.logout()
        response = self.client.post(reverse('app_login'), {})
        for field in ('username', 'password'):
            self.assertContains(response, f'aria-describedby="{field}-error"')
            self.assertContains(response, f'id="{field}-error"')
        self.assertContains(response, ' autofocus', count=1)


class GoalGuestAndLiveTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.scale = make_scale(self.user)
        self.client.force_login(self.user)

    def reading(self, **kwargs):
        data = dict(user=self.user, scale=self.scale, when=timezone.now(), weight=70000)
        return Measurement.objects.create(**dict(data, **kwargs))

    def test_existing_expired_goal_survives_profile_edit_and_can_be_removed(self):
        from .models import Goal
        make_profile(self.user)
        past = timezone.localdate() - timedelta(days=2)
        goal = Goal.objects.create(user=self.user, metric='weight', target=70, target_date=past)
        url = reverse('app_settings')
        data = {'weight-target': '70', 'weight-target_date': past.isoformat(), 'display_name': 'Sam'}
        self.assertEqual(self.client.post(url, data).status_code, 302)
        goal.refresh_from_db()
        self.assertEqual(goal.target_date, past)
        self.assertEqual(self.client.post(url, dict(data, **{'weight-target': ''})).status_code, 302)
        self.assertFalse(Goal.objects.exists())

    def test_forecast_uses_observation_date_and_recent_window(self):
        from .models import Goal
        from .projection import Series, project
        end = timezone.now() - timedelta(days=5)
        series = Series([(end - timedelta(days=10), 81), (end, 80)])
        goal = Goal(metric='weight', target=79)
        self.assertEqual(project(goal, series, timezone.localdate()).eta,
                         timezone.localdate(end) + timedelta(days=10))
        late = project(goal, series, timezone.localdate() + timedelta(days=100))
        self.assertEqual(late.status, 'no_trend')
        self.assertIsNone(late.eta)

    def test_live_changes_for_time_only_edit_without_recomputing_trend(self):
        from unittest.mock import patch
        old = self.reading(source=Measurement.MANUAL, when=timezone.now() - timedelta(days=5))
        self.reading()
        with patch('helvetic.views.webui.user_points', side_effect=AssertionError('full history read')):
            before = self.client.get(reverse('app_live')).json()
            response = self.client.post(reverse('app_reading_edit', args=[old.pk]), {
                'scale': self.scale.pk, 'when': timezone.localtime(old.when - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
                'weight': '70', 'body_fat': ''})
            self.assertEqual(response.status_code, 302)
            after = self.client.get(reverse('app_live')).json()
        self.assertNotEqual(before['stamp'], after['stamp'])
        self.assertEqual(before['last'], after['last'])

    def test_guest_queue_filters_paginates_and_counts_lost_claims(self):
        from unittest.mock import patch
        from .views.usermgmt import GuestMeasurementView
        self.user.is_staff = True
        self.user.save()
        old = self.reading(user=None, when=timezone.now() - timedelta(days=2))
        current = self.reading(user=None)
        other = make_scale(self.user, hw_address='000000000099')
        self.reading(user=None, scale=other)
        url = reverse('guest_measurements')
        with patch.object(GuestMeasurementView, 'page_size', 1):
            response = self.client.get(url, {'scale': self.scale.pk, 'page': 2})
            self.assertEqual(list(response.context['measurements']), [old])
            self.assertContains(response, 'Page 2 of 2')
        filtered = self.client.get(url, {'scale': self.scale.pk, 'date_from': timezone.localdate()})
        self.assertEqual(list(filtered.context['measurements']), [current])
        old.user = self.user
        old.save()
        response = self.client.post(url, {'measurement': [old.pk, current.pk], 'user': self.user.pk}, follow=True)
        self.assertContains(response, 'Skipped 1 no longer available')
        self.assertContains(response, 'Assigned 1 weigh-in')

    def test_delete_count_excludes_related_dismissals(self):
        from .models import GuestDismissal
        self.user.is_staff = True
        self.user.save()
        guest = self.reading(user=None)
        GuestDismissal.objects.create(user=self.user, measurement=guest)
        response = self.client.post(reverse('guest_measurements'), {'measurement': guest.pk,
                                    'action': 'delete-confirmed'}, follow=True)
        self.assertContains(response, 'Deleted 1 guest weigh-in.')


class DiagnosticServerTests(TestCase):
    def test_python3_response_and_private_console(self):
        import io
        from contextlib import redirect_stdout
        from testserver.scaleclient import parse_response
        from testserver.testserver import application
        log = io.StringIO()
        statuses = []
        def request(path, method='GET', payload=b''):
            return b''.join(application({
                'REQUEST_METHOD': method, 'PATH_INFO': path, 'QUERY_STRING': 'token=private-test-token',
                'wsgi.input': io.BytesIO(payload), 'CONTENT_LENGTH': str(len(payload)),
            }, lambda status, headers: statuses.append(status)))
        with redirect_stdout(log):
            self.assertEqual(request('/scale/register'), b'')
            body = build_upload_body('000000000001', 'ab' * 16, measurements=[{}])
            profile = parse_response(request('/scale/upload', 'POST', body))['users'][0]
            self.assertTrue(profile['name'])
            self.assertNotIn(b'kg', request('/'))
        self.assertEqual(statuses, ['200 OK'] * 3)
        self.assertNotIn('private-test-token', log.getvalue())
        self.assertNotIn('ab' * 16, log.getvalue())
