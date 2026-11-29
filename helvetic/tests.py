import io
import struct
from datetime import date, timedelta, timezone, datetime
from decimal import Decimal

from django.contrib.auth.models import Permission, User
from django.test import TestCase, Client
from django.urls import reverse

from .importers.base import CsvParseError
from .importers.helvetic_csv import HelveticCsvImporter
from .importers.fitbit_csv import FitbitCsvImporter
from .importers.registry import registry
from .models import AuthorisationToken, Goal, Measurement, Scale, UserProfile, utcnow
from testserver.scaleclient import build_request, parse_response, _USER_SIZE, crc16xmodem as _crc16fn


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_user(username='testuser', password='testpass'):
    return User.objects.create_user(username=username, password=password)


def make_registrar():
    user = make_user()
    user.user_permissions.add(Permission.objects.get(codename='add_scale', content_type__app_label='helvetic'))
    return user


def make_profile(user, short_name='Alice', birth_date=None, height=1700,
                 gender=UserProfile.FEMALE):
    if birth_date is None:
        birth_date = date(1990, 6, 15)
    return UserProfile.objects.create(
        user=user,
        short_name=short_name,
        birth_date=birth_date,
        height=height,
        gender=gender,
    )


def make_scale(owner, hw_address='AABBCCDDEEFF', ssid='TestNet',
               auth_code=None):
    return Scale.objects.create(
        hw_address=hw_address,
        ssid=ssid,
        owner=owner,
        auth_code=auth_code,
    )


def build_upload_body(mac_hex, auth_hex, battery_pc=80, proto_ver=3,
                      measurements=(), fw_ver=1, scale_now=1000):
    """
    Construct a raw binary body for POST /scale/upload.

    mac_hex  : 12-char uppercase hex string (no colons)
    auth_hex : 32-char hex string
    measurements : iterable of dicts with keys
                   id2, imp, weight, ts, uid, fat1, covar, fat2
    """
    mac_bytes = bytes.fromhex(mac_hex)
    auth_bytes = bytes.fromhex(auth_hex)
    header = struct.pack('<LL6s16s', proto_ver, battery_pc, mac_bytes, auth_bytes)

    measurement_count = len(measurements)
    second_header = struct.pack('<LLLL', fw_ver, 0, scale_now, measurement_count)

    meas_data = b''
    for m in measurements:
        meas_data += struct.pack(
            '<LLLLLLLL',
            m.get('id2', 0),
            m.get('imp', 0),
            m.get('weight', 70000),
            m.get('ts', scale_now),
            m.get('uid', 0),
            m.get('fat1', 0),
            m.get('covar', 0),
            m.get('fat2', 0),
        )

    body = header + second_header + meas_data
    return body + struct.pack("<H", _crc16fn(body))


# ---------------------------------------------------------------------------
# Model tests
# ---------------------------------------------------------------------------

class AuthorisationTokenLookupTest(TestCase):

    def setUp(self):
        self.user = make_user()

    def test_valid_token_returned(self):
        token = AuthorisationToken.objects.create(user=self.user, key='VALIDKEY12')
        result = AuthorisationToken.lookup_token('VALIDKEY12')
        self.assertIsNotNone(result)
        self.assertEqual(result.pk, token.pk)

    def test_expired_token_returns_none(self):
        past = utcnow() - timedelta(hours=2)
        token = AuthorisationToken.objects.create(user=self.user, key='EXPIREDKEY1')
        # Force the expiry into the past
        AuthorisationToken.objects.filter(pk=token.pk).update(expires=past)
        result = AuthorisationToken.lookup_token('EXPIREDKEY1')
        self.assertIsNone(result)

    def test_wrong_key_returns_none(self):
        AuthorisationToken.objects.create(user=self.user, key='RIGHTKEY12')
        result = AuthorisationToken.lookup_token('WRONGKEY12')
        self.assertIsNone(result)

    def test_expired_tokens_deleted_as_side_effect(self):
        past = utcnow() - timedelta(hours=2)
        token = AuthorisationToken.objects.create(user=self.user, key='EXPIREDKEY1')
        AuthorisationToken.objects.filter(pk=token.pk).update(expires=past)

        self.assertEqual(AuthorisationToken.objects.count(), 1)
        AuthorisationToken.lookup_token('SOMEKEY')
        self.assertEqual(AuthorisationToken.objects.count(), 0)


class UserProfileAgeTest(TestCase):

    def setUp(self):
        self.user = make_user()

    def test_correct_age(self):
        profile = make_profile(self.user, birth_date=date(1990, 1, 1))
        age = profile.age(from_date=date(2026, 1, 1))
        self.assertEqual(age, 36)

    def test_age_day_before_birthday(self):
        profile = make_profile(self.user, birth_date=date(1990, 6, 15))
        age = profile.age(from_date=date(2026, 6, 14))
        self.assertEqual(age, 35)

    def test_age_on_birthday(self):
        profile = make_profile(self.user, birth_date=date(1990, 6, 15))
        age = profile.age(from_date=date(2026, 6, 15))
        self.assertEqual(age, 36)

    def test_age_day_after_birthday(self):
        profile = make_profile(self.user, birth_date=date(1990, 6, 15))
        age = profile.age(from_date=date(2026, 6, 16))
        self.assertEqual(age, 36)


class UserProfileShortNameFormattedTest(TestCase):

    def setUp(self):
        self.user = make_user()

    def test_short_name_padded_to_20_chars(self):
        profile = make_profile(self.user, short_name='Bob')
        result = profile.short_name_formatted()
        self.assertEqual(len(result), 20)
        self.assertEqual(result, 'BOB' + ' ' * 17)

    def test_short_name_exactly_20_chars(self):
        profile = make_profile(self.user, short_name='A' * 20)
        result = profile.short_name_formatted()
        self.assertEqual(len(result), 20)
        self.assertEqual(result, 'A' * 20)

    def test_short_name_truncated_at_20(self):
        # short_name field is max_length=20 so we test the slice in the method
        profile = make_profile(self.user, short_name='X' * 20)
        profile.short_name = 'Y' * 25  # bypass field validation
        result = profile.short_name_formatted()
        self.assertEqual(len(result), 20)
        self.assertEqual(result, 'Y' * 20)

    def test_short_name_uppercased(self):
        profile = make_profile(self.user, short_name='lowercase')
        result = profile.short_name_formatted()
        self.assertTrue(result.startswith('LOWERCASE'))


class UserProfileLatestMeasurementTest(TestCase):

    def setUp(self):
        self.user = make_user()
        self.profile = make_profile(self.user)
        self.scale_owner = make_user(username='owner')
        self.scale = make_scale(self.scale_owner)

    def test_returns_none_when_no_measurements(self):
        self.assertIsNone(self.profile.latest_measurement())

    def test_returns_most_recent_measurement(self):
        t1 = datetime(2026, 1, 1, tzinfo=timezone.utc)
        t2 = datetime(2026, 1, 2, tzinfo=timezone.utc)
        Measurement.objects.create(
            user=self.user, scale=self.scale, when=t1, weight=70000)
        m2 = Measurement.objects.create(
            user=self.user, scale=self.scale, when=t2, weight=72000)
        result = self.profile.latest_measurement()
        self.assertEqual(result.pk, m2.pk)
        self.assertEqual(result.weight, 72000)


# ---------------------------------------------------------------------------
# ScaleUploadView tests  (POST /scale/upload)
# ---------------------------------------------------------------------------

class ScaleUploadViewTest(TestCase):

    MAC = 'AABBCCDDEEFF'
    AUTH = 'A' * 32  # 32 hex chars = 16 bytes

    def setUp(self):
        self.client = Client()
        self.owner = make_user()
        self.scale = make_scale(self.owner, hw_address=self.MAC, auth_code=self.AUTH)
        self.url = reverse('scaleapi_upload')

    def _post(self, body):
        return self.client.post(
            self.url, data=body, content_type='application/octet-stream')

    def test_short_upload_returns_400(self):
        self.assertEqual(self._post(b'').status_code, 400)

    def test_truncated_batch_changes_nothing(self):
        Scale.objects.filter(pk=self.scale.pk).update(auth_code=None)
        body = build_upload_body(self.MAC, self.AUTH, measurements=[{}, {}])
        self.assertEqual(self._post(body[:78]).status_code, 400)
        self.scale.refresh_from_db()
        self.assertIsNone(self.scale.auth_code)
        self.assertIsNone(self.scale.battery_percent)
        self.assertFalse(Measurement.objects.exists())

    def test_incorrect_checksum_is_rejected(self):
        body = bytearray(build_upload_body(self.MAC, self.AUTH, measurements=[{}]))
        body[-1] ^= 1
        self.assertEqual(self._post(bytes(body)).status_code, 400)
        self.assertFalse(Measurement.objects.exists())

    def test_upload_only_assigns_active_users_configured_on_this_scale(self):
        self.scale.users.add(make_profile(self.owner))
        other = make_user(username='other')
        inactive = make_user(username='inactive')
        inactive.is_active = False
        inactive.save()
        self.scale.users.add(make_profile(inactive))
        body = build_upload_body(self.MAC, self.AUTH, measurements=[
            {'uid': self.owner.pk, 'weight': 70000},
            {'uid': other.pk, 'weight': 71000},
            {'uid': inactive.pk, 'weight': 72000},
            {'uid': 9999, 'weight': 73000},
        ])
        response = self._post(body)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(dict(Measurement.objects.values_list('weight', 'user_id')), {
            70000: self.owner.pk, 71000: None, 72000: None, 73000: None,
        })
        self.assertEqual([u['user_id'] for u in parse_response(response.content)['users']],
                         [self.owner.pk])

    def test_scale_sync_waits_until_assigned_profile_is_complete(self):
        member = make_user(username='member')
        profile = UserProfile.objects.create(user=member, short_name='Alex')
        self.scale.users.add(profile)
        body = build_upload_body(self.MAC, self.AUTH, measurements=[{'uid': member.pk, 'weight': 71000}])
        response = self._post(body)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(parse_response(response.content)['users'], [])
        self.assertIsNone(Measurement.objects.get().user_id)

        profile.birth_date = date(1990, 1, 1)
        profile.height = 1700
        profile.save(update_fields=['birth_date', 'height'])
        response = self._post(build_upload_body(self.MAC, self.AUTH, measurements=[]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([u['user_id'] for u in parse_response(response.content)['users']], [member.pk])

    def test_zero_body_fat_is_stored_as_none(self):
        body = build_upload_body(self.MAC, self.AUTH, measurements=[
            {'weight': 70000, 'fat1': 0},
            {'weight': 71000, 'fat1': 20500},
        ])
        self.assertEqual(self._post(body).status_code, 200)
        fats = dict(Measurement.objects.values_list('weight', 'body_fat'))
        self.assertIsNone(fats[70000])
        self.assertEqual(fats[71000], Decimal('20.5'))

    def test_unknown_scale_returns_400(self):
        body = build_upload_body('FFFFFFFFFFFF', self.AUTH)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 400)

    def test_wrong_auth_code_returns_403(self):
        body = build_upload_body(self.MAC, 'B' * 32)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 403)

    def test_valid_upload_no_measurements_returns_200(self):
        body = build_upload_body(self.MAC, self.AUTH)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 200)

    def test_valid_upload_response_structure(self):
        body = build_upload_body(self.MAC, self.AUTH)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 200)
        content = resp.content
        # struct.pack('<LBBBL', ...) = 10 bytes  (base)
        # struct.pack('<LLL',  ...) = 12 bytes  (trailer block)
        # struct.pack('<HH',   ...) =  4 bytes  (crc + length)
        self.assertGreaterEqual(len(content), 26)
        # Content-Length header must match actual content length
        self.assertEqual(int(resp['Content-Length']), len(content))

    def test_valid_upload_sets_auth_code_on_first_upload(self):
        # Scale with no auth_code yet
        scale2 = make_scale(self.owner, hw_address='112233445566', auth_code=None)
        new_auth = 'C' * 32
        body = build_upload_body('112233445566', new_auth)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 200)
        scale2.refresh_from_db()
        self.assertEqual(scale2.auth_code, new_auth.upper())

    def test_battery_percentage_out_of_range_returns_400(self):
        body = build_upload_body(self.MAC, self.AUTH, battery_pc=101)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 400)

    def test_wrong_protocol_version_returns_400(self):
        body = build_upload_body(self.MAC, self.AUTH, proto_ver=99)
        resp = self._post(body)
        self.assertEqual(resp.status_code, 400)


# ---------------------------------------------------------------------------
# ScaleRegisterView tests  (GET /scale/register)
# ---------------------------------------------------------------------------

class ScaleRegisterViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_registrar()
        self.url = reverse('scaleapi_register')

    def _make_token(self, key='VALIDKEY12'):
        return AuthorisationToken.objects.create(user=self.user, key=key)

    def test_missing_serial_number_returns_400(self):
        resp = self.client.get(self.url, {'token': 'VALIDKEY12', 'ssid': 'net'})
        self.assertEqual(resp.status_code, 400)

    def test_missing_token_returns_400(self):
        resp = self.client.get(
            self.url, {'serialNumber': 'AABBCCDDEEFF', 'ssid': 'net'})
        self.assertEqual(resp.status_code, 400)

    def test_invalid_token_returns_403(self):
        resp = self.client.get(
            self.url,
            {'serialNumber': 'AABBCCDDEEFF', 'token': 'BADTOKEN12', 'ssid': 'net'})
        self.assertEqual(resp.status_code, 403)

    def test_expired_token_returns_403(self):
        token = self._make_token(key='EXPKEY12AB')
        past = utcnow() - timedelta(hours=2)
        AuthorisationToken.objects.filter(pk=token.pk).update(expires=past)
        resp = self.client.get(
            self.url,
            {'serialNumber': 'AABBCCDDEEFF', 'token': 'EXPKEY12AB', 'ssid': 'net'})
        self.assertEqual(resp.status_code, 403)

    def test_registration_cannot_duplicate_another_users_scale(self):
        make_scale(make_user(username='other'))
        token = self._make_token()
        response = self.client.get(self.url, {
            'serialNumber': 'AABBCCDDEEFF', 'token': token.key, 'ssid': 'MyNet',
        })
        self.assertEqual(response.status_code, 409)
        self.assertEqual(Scale.objects.count(), 1)
        self.assertTrue(AuthorisationToken.objects.filter(pk=token.pk).exists())

    def test_head_does_not_consume_pairing_token(self):
        token = self._make_token()
        response = self.client.head(self.url, {
            'serialNumber': 'AABBCCDDEEFF', 'token': token.key, 'ssid': 'MyNet',
        })
        self.assertEqual(response.status_code, 405)
        self.assertTrue(AuthorisationToken.objects.filter(pk=token.pk).exists())

    def test_valid_registration_creates_scale_and_returns_200(self):
        token = self._make_token()
        resp = self.client.get(
            self.url,
            {'serialNumber': 'AABBCCDDEEFF', 'token': 'VALIDKEY12', 'ssid': 'MyNet'})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Scale.objects.filter(hw_address='AABBCCDDEEFF').exists())

    def test_valid_registration_deletes_token(self):
        token = self._make_token()
        self.client.get(
            self.url,
            {'serialNumber': 'AABBCCDDEEFF', 'token': 'VALIDKEY12', 'ssid': 'MyNet'})
        self.assertFalse(
            AuthorisationToken.objects.filter(pk=token.pk).exists())


# ---------------------------------------------------------------------------
# ScaleValidateView tests  (GET /scale/validate)
# ---------------------------------------------------------------------------

class ScaleValidateViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.url = reverse('scaleapi_validate')

    def test_always_returns_200_with_T(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.content, b'T')


# ---------------------------------------------------------------------------
# WebUI view tests  (login required)
# ---------------------------------------------------------------------------

class IndexViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.url = reverse('index')
        self.user = make_user()

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_authenticated_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)


class ScaleListViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.url = reverse('scale_list')
        self.user = make_user()

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_authenticated_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)


class RegistrationViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.url = reverse('register_index')
        self.user = make_registrar()

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_authenticated_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)


# ---------------------------------------------------------------------------
# Phase 1: Profile management
# ---------------------------------------------------------------------------

class ProfileViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.url = reverse('profile')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_no_profile_redirects_to_edit(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertRedirects(resp, reverse('profile_edit'))

    def test_with_profile_returns_200(self):
        make_profile(self.user)
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Alice')


class ProfileEditViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.url = reverse('profile_edit')
        self.valid_data = {
            'short_name': 'Alice',
            'birth_date': '1990-06-15',
            'height_cm': 170,
            'gender': UserProfile.FEMALE,
        }

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_get_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)

    def test_post_creates_profile(self):
        self.client.force_login(self.user)
        resp = self.client.post(self.url, self.valid_data)
        self.assertRedirects(resp, reverse('profile'))
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.short_name, 'Alice')
        self.assertEqual(profile.height, 1700)

    def test_post_updates_existing_profile(self):
        make_profile(self.user, short_name='OldName', height=1600)
        self.client.force_login(self.user)
        self.client.post(self.url, self.valid_data)
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.short_name, 'Alice')
        self.assertEqual(profile.height, 1700)
        self.assertEqual(UserProfile.objects.filter(user=self.user).count(), 1)

    def test_invalid_short_name_rerenders_form(self):
        self.client.force_login(self.user)
        data = {**self.valid_data, 'short_name': 'Alice!@#'}
        resp = self.client.post(self.url, data)
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(UserProfile.objects.filter(user=self.user).exists())


# ---------------------------------------------------------------------------
# Phase 1: CSV export
# ---------------------------------------------------------------------------

class MeasurementExportViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.owner = make_user(username='owner')
        self.scale = make_scale(self.owner)
        self.url = reverse('measurement_export')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_empty_export_returns_header_only(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'text/csv')
        lines = resp.content.decode().strip().splitlines()
        self.assertEqual(lines, ['date,weight_kg,body_fat_pct'])

    def test_export_with_data_contains_correct_values(self):
        when = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
        Measurement.objects.create(
            user=self.user, scale=self.scale,
            when=when, weight=70500, body_fat=Decimal('18.250'))
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        content = resp.content.decode()
        self.assertIn('70.5', content)
        self.assertIn('18.250', content)
        self.assertIn('2026-01-15', content)

    def test_export_only_includes_own_measurements(self):
        other = make_user(username='other')
        Measurement.objects.create(
            user=other, scale=self.scale,
            when=datetime(2026, 1, 1, tzinfo=timezone.utc),
            weight=80000)
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        lines = resp.content.decode().strip().splitlines()
        self.assertEqual(len(lines), 1)  # header only


# ---------------------------------------------------------------------------
# Phase 2: Measurement list + graph + data
# ---------------------------------------------------------------------------

class MeasurementListViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.url = reverse('measurement_list')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_authenticated_empty_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)


class MeasurementGraphViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.url = reverse('measurement_graph')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_authenticated_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)


class MeasurementDataViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.owner = make_user(username='owner')
        self.scale = make_scale(self.owner)
        self.url = reverse('measurement_data')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)

    def test_empty_returns_correct_json_structure(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('labels', data)
        self.assertIn('weight', data)
        self.assertIn('body_fat', data)
        self.assertEqual(data['labels'], [])

    def test_weight_converted_to_kg(self):
        Measurement.objects.create(
            user=self.user, scale=self.scale,
            when=datetime(2026, 1, 1, tzinfo=timezone.utc),
            weight=70500)
        self.client.force_login(self.user)
        data = self.client.get(self.url).json()
        self.assertEqual(data['weight'], [70.5])

    def test_null_body_fat_included_as_none(self):
        Measurement.objects.create(
            user=self.user, scale=self.scale,
            when=datetime(2026, 1, 1, tzinfo=timezone.utc),
            weight=70000, body_fat=None)
        self.client.force_login(self.user)
        data = self.client.get(self.url).json()
        self.assertIsNone(data['body_fat'][0])

    def test_only_own_measurements_returned(self):
        other = make_user(username='other')
        Measurement.objects.create(
            user=other, scale=self.scale,
            when=datetime(2026, 1, 1, tzinfo=timezone.utc),
            weight=80000)
        self.client.force_login(self.user)
        data = self.client.get(self.url).json()
        self.assertEqual(data['labels'], [])

    def test_graph_returns_latest_readings_in_chronological_order(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        Measurement.objects.bulk_create([
            Measurement(user=self.user, scale=self.scale, when=start + timedelta(days=day),
                        weight=70000 + day)
            for day in range(366)
        ])
        self.client.force_login(self.user)
        weights = self.client.get(self.url).json()['weight']
        self.assertEqual(len(weights), 365)
        self.assertEqual((weights[0], weights[-1]), (70.001, 70.365))


# ---------------------------------------------------------------------------
# Phase 2: Scale edit
# ---------------------------------------------------------------------------

class ScaleEditViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.owner = make_user(username='owner')
        self.other = make_user(username='other')
        self.scale = make_scale(self.owner)
        self.url = reverse('scale_edit', args=[self.scale.pk])

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_non_owner_gets_403(self):
        self.client.force_login(self.other)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 403)

    def test_owner_gets_200(self):
        self.client.force_login(self.owner)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)

    def test_edit_form_renders_the_current_units_choice(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertContains(response, f'<input type="radio" name="unit" value="{Scale.KILOGRAMS}"')

    def test_valid_post_updates_unit(self):
        self.client.force_login(self.owner)
        self.client.post(self.url, {'unit': Scale.POUNDS, 'users': []})
        self.scale.refresh_from_db()
        self.assertEqual(self.scale.unit, Scale.POUNDS)

    def test_owner_can_name_a_scale_in_settings(self):
        shared_profile = make_profile(self.other)
        self.scale.users.add(shared_profile)
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.url), 'Scale name')
        resp = self.client.post(self.url, {'name': 'Upstairs', 'unit': self.scale.unit,
                                          'users': [shared_profile.pk]})
        self.assertRedirects(resp, reverse('scale_list'))
        self.scale.refresh_from_db()
        self.assertEqual(self.scale.name, 'Upstairs')
        self.assertIn(shared_profile, self.scale.users.all())
        self.assertContains(self.client.get(reverse('scale_list')), 'Upstairs')
        self.assertContains(self.client.get(reverse('measurement_import')),
                            f'<option value="{self.scale.pk}">Upstairs</option>', html=True)

    def test_valid_post_assigns_user_profile(self):
        profile = make_profile(self.owner)
        self.client.force_login(self.owner)
        self.client.post(self.url, {'unit': Scale.KILOGRAMS, 'users': [profile.pk]})
        self.assertIn(profile, self.scale.users.all())

    def test_owner_can_assign_other_users_profile(self):
        other_profile = make_profile(self.other, short_name='Other')
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.url), self.other.username)
        resp = self.client.post(self.url, {'unit': Scale.KILOGRAMS, 'users': [other_profile.pk]})
        self.assertRedirects(resp, reverse('scale_list'))
        self.assertIn(other_profile, self.scale.users.all())

    def test_owner_can_assign_incomplete_profile_but_not_inactive_new_member(self):
        pending = UserProfile.objects.create(user=self.other, short_name='Other')
        inactive = make_user(username='inactive')
        inactive.is_active = False
        inactive.save(update_fields=['is_active'])
        inactive_profile = make_profile(inactive)
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.url), 'other (profile incomplete)')
        self.assertRedirects(self.client.post(self.url, {'unit': self.scale.unit, 'users': [pending.pk]}),
                             reverse('scale_list'))
        response = self.client.post(self.url, {'unit': self.scale.unit, 'users': [inactive_profile.pk]})
        self.assertTrue(response.context['form'].errors.get('users'))
        self.assertEqual(list(self.scale.users.all()), [pending])


# ---------------------------------------------------------------------------
# Phase 4: Registration status + curl UX
# ---------------------------------------------------------------------------

class RegistrationStatusViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_registrar()
        self.url = reverse('register_status')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_waiting_requires_a_current_attempt(self):
        self.client.force_login(self.user)
        self.assertContains(self.client.get(self.url), 'Registration ended')
        self.client.post(reverse('register_curl'))
        self.assertContains(self.client.get(self.url), 'Waiting for the scale')

    def test_registration_can_be_cancelled_without_consuming_another_attempt(self):
        self.client.force_login(self.user)
        self.client.post(reverse('register_curl'))
        old = self.client.session['registration_attempt']
        self.client.post(reverse('register_curl'))
        self.assertContains(self.client.post(f'{self.url}?attempt={old}'), 'Registration ended')
        self.assertContains(self.client.get(self.url), 'Waiting for the scale')
        self.assertContains(self.client.post(self.url), 'Registration ended')
        self.assertFalse(AuthorisationToken.objects.filter(user=self.user).exists())

    def test_unrelated_scale_does_not_finish_registration(self):
        self.client.force_login(self.user)
        self.client.post(reverse('register_curl'))
        make_scale(self.user)
        self.assertContains(self.client.get(self.url), 'Waiting for the scale')

    def test_expired_attempt_stops_polling(self):
        self.client.force_login(self.user)
        self.client.post(reverse('register_curl'))
        AuthorisationToken.objects.update(expires=utcnow() - timedelta(seconds=1))
        response = self.client.get(self.url)
        self.assertContains(response, 'Registration ended')
        self.assertNotContains(response, 'location.reload')


# ---------------------------------------------------------------------------
# Phase 3: User management
# ---------------------------------------------------------------------------

class UserListViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.staff = make_user(username='staff', password='pass')
        self.staff.is_staff = True
        self.staff.save()
        self.regular = make_user(username='regular', password='pass')
        self.url = reverse('user_list')

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login', resp['Location'])

    def test_non_staff_gets_403(self):
        self.client.force_login(self.regular)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 403)

    def test_staff_gets_200(self):
        self.client.force_login(self.staff)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)

    def test_lists_all_users(self):
        self.client.force_login(self.staff)
        resp = self.client.get(self.url)
        self.assertContains(resp, 'staff')
        self.assertContains(resp, 'regular')

    def test_staff_edits_existing_profile_names_without_access_to_goals(self):
        profile = make_profile(self.regular)
        goal = Goal.objects.create(user=self.regular, metric=Goal.WEIGHT, target=Decimal('73.1'))
        url = reverse('user_profile_names', args=[self.regular.pk])
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(self.url), f'href="{url}"')

        resp = self.client.get(url)
        self.assertEqual(set(resp.context['form'].fields), {'display_name', 'short_name'})
        self.assertNotContains(resp, '73.1')
        resp = self.client.post(url, {'display_name': 'Alex Martin', 'short_name': 'Alex',
                                      'height_cm': '190', 'weight-target': '60.0'})
        self.assertRedirects(resp, self.url)
        profile.refresh_from_db()
        goal.refresh_from_db()
        self.assertEqual(profile.display_name, 'Alex Martin')
        self.assertEqual(profile.short_name_formatted().strip(), 'ALEX')
        self.assertEqual(profile.height, 1700)
        self.assertEqual(goal.target, Decimal('73.1'))

    def test_only_staff_can_open_or_submit_the_names_editor(self):
        profile = make_profile(self.regular)
        url = reverse('user_profile_names', args=[self.regular.pk])
        self.client.force_login(self.regular)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, {'display_name': 'Blocked', 'short_name': 'Blocked'}).status_code,
                         403)
        profile.refresh_from_db()
        self.assertEqual(profile.short_name, 'Alice')

    def test_staff_can_set_names_before_user_completes_profile(self):
        url = reverse('user_profile_names', args=[self.regular.pk])
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(self.url), f'href="{url}"')
        self.assertContains(self.client.get(url), 'App display name')
        self.assertRedirects(self.client.post(url, {'display_name': 'Alex Martin', 'short_name': 'Alex',
                                                  'birth_date': '1990-01-01', 'height': '1900'}), self.url)
        profile = UserProfile.objects.get(user=self.regular)
        self.assertEqual(profile.display_name, 'Alex Martin')
        self.assertEqual(profile.short_name, 'Alex')
        self.assertIsNone(profile.birth_date)
        self.assertIsNone(profile.height)

        self.client.force_login(self.regular)
        self.assertContains(self.client.get(reverse('profile_edit')), 'Alex Martin')
        resp = self.client.post(reverse('profile_edit'), {
            'display_name': 'Alex Martin', 'short_name': 'Alex', 'birth_date': '1990-01-01',
            'height_cm': 170, 'gender': UserProfile.UNKNOWN,
        })
        self.assertRedirects(resp, reverse('profile'))
        profile.refresh_from_db()
        self.assertTrue(profile.ready_for_scale)


class UserCreateViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.staff = make_user(username='staff', password='pass')
        self.staff.is_staff = True
        self.staff.save()
        self.url = reverse('user_create')

    def test_non_staff_gets_403(self):
        regular = make_user(username='regular')
        self.client.force_login(regular)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 403)

    def test_get_returns_200(self):
        self.client.force_login(self.staff)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)

    def test_valid_post_creates_user(self):
        self.client.force_login(self.staff)
        resp = self.client.post(self.url, {
            'username': 'newuser',
            'password': 'secret123',
            'is_staff': '',
        })
        self.assertRedirects(resp, reverse('user_list'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_password_is_hashed(self):
        self.client.force_login(self.staff)
        self.client.post(self.url, {
            'username': 'newuser',
            'password': 'secret123',
            'is_staff': '',
        })
        user = User.objects.get(username='newuser')
        self.assertTrue(user.check_password('secret123'))
        self.assertNotEqual(user.password, 'secret123')

    def test_duplicate_username_rerenders_form(self):
        make_user(username='existing')
        self.client.force_login(self.staff)
        resp = self.client.post(self.url, {
            'username': 'existing',
            'password': 'secret123',
            'is_staff': '',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(User.objects.filter(username='existing').count(), 1)


class UserDeactivateViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.staff = make_user(username='staff', password='pass')
        self.staff.is_staff = True
        self.staff.save()
        self.target = make_user(username='target')

    def _url(self, pk):
        return reverse('user_deactivate', args=[pk])

    def test_non_staff_gets_403(self):
        regular = make_user(username='regular')
        self.client.force_login(regular)
        resp = self.client.post(self._url(self.target.pk))
        self.assertEqual(resp.status_code, 403)

    def test_staff_deactivates_user(self):
        self.client.force_login(self.staff)
        resp = self.client.post(self._url(self.target.pk))
        self.assertRedirects(resp, reverse('user_list'))
        self.target.refresh_from_db()
        self.assertFalse(self.target.is_active)

    def test_staff_cannot_deactivate_superuser(self):
        admin = User.objects.create_superuser(username='admin', password='testpass')
        self.client.force_login(self.staff)
        self.assertEqual(self.client.post(self._url(admin.pk)).status_code, 403)
        admin.refresh_from_db()
        self.assertTrue(admin.is_active)

    def test_cannot_deactivate_self(self):
        self.client.force_login(self.staff)
        resp = self.client.post(self._url(self.staff.pk))
        self.assertEqual(resp.status_code, 403)
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.is_active)

    def test_get_not_allowed(self):
        self.client.force_login(self.staff)
        resp = self.client.get(self._url(self.target.pk))
        self.assertEqual(resp.status_code, 405)


class CurlRegistrationViewSessionTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_registrar()
        self.url = reverse('register_curl')

    def test_post_tracks_the_specific_pairing_attempt(self):
        self.client.force_login(self.user)
        response = self.client.post(self.url)
        token = AuthorisationToken.objects.get(user=self.user)
        self.assertEqual(self.client.session['registration_attempt'], token.pk)
        self.assertContains(response, f'?attempt={token.pk}')

    def test_restarting_supersedes_the_previous_command(self):
        self.client.force_login(self.user)
        self.client.post(self.url)
        old = self.client.session['registration_attempt']
        self.client.post(self.url)
        self.assertNotEqual(self.client.session['registration_attempt'], old)
        self.assertFalse(AuthorisationToken.objects.filter(pk=old).exists())


# ---------------------------------------------------------------------------
# Data import: parser unit tests (no DB)
# ---------------------------------------------------------------------------

def make_csv_bytes(*lines):
    return io.BytesIO('\n'.join(lines).encode('utf-8'))


class HelveticCsvImporterTest(TestCase):

    def setUp(self):
        self.imp = HelveticCsvImporter()

    def test_valid_row_with_body_fat(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-15T10:00:00+00:00,70.500,18.250')
        rows = self.imp.parse(f)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['weight_grams'], 70500)
        self.assertEqual(rows[0]['body_fat'], Decimal('18.250'))

    def test_valid_row_without_body_fat(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-15T10:00:00+00:00,70.500,')
        rows = self.imp.parse(f)
        self.assertIsNone(rows[0]['body_fat'])

    def test_weight_grams_conversion(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-01T00:00:00+00:00,70.501,')
        rows = self.imp.parse(f)
        self.assertEqual(rows[0]['weight_grams'], 70501)

    def test_tz_naive_date_gets_utc(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-01 10:00:00,70.0,')
        rows = self.imp.parse(f)
        self.assertEqual(rows[0]['when'].tzinfo, timezone.utc)

    def test_tz_aware_date_preserved(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-01T10:00:00+00:00,70.0,')
        rows = self.imp.parse(f)
        self.assertIsNotNone(rows[0]['when'].tzinfo)

    def test_bad_date_raises(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', 'not-a-date,70.0,')
        with self.assertRaises(CsvParseError):
            self.imp.parse(f)

    def test_bad_weight_raises(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-01T00:00:00+00:00,notanumber,')
        with self.assertRaises(CsvParseError):
            self.imp.parse(f)

    def test_malformed_csv_and_nonfinite_values_raise_parse_errors(self):
        for row in ('2026-01-01,70,10,extra', '2026-01-01,Infinity,10',
                    '2026-01-01,70,NaN', '2026-01-01,70,-1'):
            with self.subTest(row=row), self.assertRaises(CsvParseError):
                self.imp.parse(make_csv_bytes('date,weight_kg,body_fat_pct', row))

    def test_empty_file_returns_empty_list(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct')
        rows = self.imp.parse(f)
        self.assertEqual(rows, [])

    def test_sniff_correct_headers(self):
        self.assertTrue(HelveticCsvImporter.sniff(['date', 'weight_kg', 'body_fat_pct']))

    def test_sniff_wrong_headers(self):
        self.assertFalse(HelveticCsvImporter.sniff(['Date', 'Weight', 'BMI', 'Fat']))


class FitbitCsvImporterTest(TestCase):

    def setUp(self):
        self.imp = FitbitCsvImporter()

    def test_valid_row_kg(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,70.5,22.1,18.0')
        rows = self.imp.parse(f, weight_unit='kg')
        self.assertEqual(rows[0]['weight_grams'], 70500)
        self.assertEqual(rows[0]['body_fat'], Decimal('18.0'))

    def test_valid_row_lbs(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,155.423,22.1,')
        rows = self.imp.parse(f, weight_unit='lbs')
        # 155.423 lbs * 0.453592 = 70500g (approx)
        self.assertAlmostEqual(rows[0]['weight_grams'], round(155.423 * 0.453592 * 1000), delta=1)

    def test_bmi_column_ignored(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,70.0,22.1,')
        rows = self.imp.parse(f, weight_unit='kg')
        self.assertNotIn('bmi', rows[0])

    def test_empty_fat_is_none(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,70.0,22.1,')
        rows = self.imp.parse(f, weight_unit='kg')
        self.assertIsNone(rows[0]['body_fat'])

    def test_iso_date_format(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,70.0,22.1,')
        rows = self.imp.parse(f, weight_unit='kg')
        self.assertEqual(rows[0]['when'].year, 2026)
        self.assertEqual(rows[0]['when'].month, 1)
        self.assertEqual(rows[0]['when'].day, 15)

    def test_us_date_format(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '01/15/2026,70.0,22.1,')
        rows = self.imp.parse(f, weight_unit='kg')
        self.assertEqual(rows[0]['when'].year, 2026)
        self.assertEqual(rows[0]['when'].month, 1)
        self.assertEqual(rows[0]['when'].day, 15)

    def test_bad_weight_unit_raises(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,70.0,22.1,')
        with self.assertRaises(CsvParseError):
            self.imp.parse(f, weight_unit='stone')

    def test_sniff_fitbit_headers(self):
        self.assertTrue(FitbitCsvImporter.sniff(['Date', 'Weight', 'BMI', 'Fat']))

    def test_sniff_does_not_match_helvetic(self):
        self.assertFalse(FitbitCsvImporter.sniff(['date', 'weight_kg', 'body_fat_pct']))


class RegistryAutodetectTest(TestCase):

    def test_autodetects_helvetic(self):
        f = make_csv_bytes('date,weight_kg,body_fat_pct', '2026-01-01T00:00:00+00:00,70.0,')
        self.assertEqual(registry.autodetect(f), 'HelveticCsvImporter')

    def test_autodetects_fitbit(self):
        f = make_csv_bytes('Date,Weight,BMI,Fat', '2026-01-15,70.0,22.1,')
        self.assertEqual(registry.autodetect(f), 'FitbitCsvImporter')

    def test_unknown_headers_returns_none(self):
        f = make_csv_bytes('foo,bar,baz', '1,2,3')
        self.assertIsNone(registry.autodetect(f))

    def test_empty_file_returns_none(self):
        f = io.BytesIO(b'')
        self.assertIsNone(registry.autodetect(f))

    def test_choices_includes_both_formats(self):
        slugs = [slug for slug, _ in registry.choices()]
        self.assertIn('HelveticCsvImporter', slugs)
        self.assertIn('FitbitCsvImporter', slugs)

    def test_get_unknown_slug_raises(self):
        with self.assertRaises(ValueError):
            registry.get('NonExistentImporter')


# ---------------------------------------------------------------------------
# Data import: view integration tests
# ---------------------------------------------------------------------------

def _csv_upload(content, filename='data.csv'):
    return io.BytesIO(content.encode('utf-8'))


class MeasurementImportViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.other = make_user(username='other')
        self.owner_scale = make_scale(self.user, hw_address='AABBCCDDEEFF')
        self.other_scale = make_scale(self.other, hw_address='112233445566')
        self.url = reverse('measurement_import')

    def _helvetic_csv(self, rows=(('2026-01-15T10:00:00+00:00', '70.5', '18.25'),)):
        lines = ['date,weight_kg,body_fat_pct']
        for when, weight, fat in rows:
            lines.append(f'{when},{weight},{fat}')
        return '\n'.join(lines).encode('utf-8')

    def _fitbit_csv(self, rows=(('2026-01-15', '70.5', '22.1', '18.0'),)):
        lines = ['Date,Weight,BMI,Fat']
        for when, weight, bmi, fat in rows:
            lines.append(f'{when},{weight},{bmi},{fat}')
        return '\n'.join(lines).encode('utf-8')

    def _post(self, csv_bytes, fmt='auto', scale=None, fitbit_unit=''):
        if scale is None:
            scale = self.owner_scale
        return self.client.post(self.url, {
            'scale': scale.pk,
            'format': fmt,
            'file': io.BytesIO(csv_bytes),
            'fitbit_weight_unit': fitbit_unit,
        })

    def test_unauthenticated_redirects_to_login(self):
        resp = self.client.get(self.url)
        self.assertIn('/accounts/login', resp['Location'])

    def test_get_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)

    def test_scale_dropdown_only_contains_own_scales(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, f'<option value="{self.owner_scale.pk}">Aria {self.owner_scale.pk}</option>',
                            html=True)
        self.assertNotContains(resp, f'Aria {self.other_scale.pk}')
        self.assertNotContains(resp, self.owner_scale.hw_address)

    def test_post_auto_helvetic_creates_measurement(self):
        self.client.force_login(self.user)
        resp = self._post(self._helvetic_csv(), fmt='auto')
        self.assertRedirects(resp, reverse('measurement_list'))
        self.assertEqual(Measurement.objects.filter(user=self.user).count(), 1)
        m = Measurement.objects.get(user=self.user)
        self.assertEqual(m.weight, 70500)

    def test_post_explicit_fitbit_kg(self):
        self.client.force_login(self.user)
        resp = self._post(self._fitbit_csv(), fmt='FitbitCsvImporter', fitbit_unit='kg')
        self.assertRedirects(resp, reverse('measurement_list'))
        m = Measurement.objects.get(user=self.user)
        self.assertEqual(m.weight, 70500)

    def test_post_explicit_fitbit_lbs(self):
        # 155.423 lbs ≈ 70500g
        csv_bytes = self._fitbit_csv(rows=(('2026-01-15', '155.423', '22.1', ''),))
        self.client.force_login(self.user)
        resp = self._post(csv_bytes, fmt='FitbitCsvImporter', fitbit_unit='lbs')
        self.assertRedirects(resp, reverse('measurement_list'))
        m = Measurement.objects.get(user=self.user)
        self.assertAlmostEqual(m.weight, round(155.423 * 453.592), delta=1)

    def test_fitbit_without_weight_unit_rerenders_with_error(self):
        self.client.force_login(self.user)
        resp = self._post(self._fitbit_csv(), fmt='FitbitCsvImporter', fitbit_unit='')
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Measurement.objects.filter(user=self.user).exists())

    def test_malformed_csv_rerenders_with_file_error(self):
        bad_csv = b'date,weight_kg,body_fat_pct\nnot-a-date,70.0,'
        self.client.force_login(self.user)
        resp = self._post(bad_csv, fmt='HelveticCsvImporter')
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Measurement.objects.filter(user=self.user).exists())

    def test_duplicate_row_skipped(self):
        when = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
        Measurement.objects.create(
            user=self.user, scale=self.owner_scale, when=when, weight=70500)
        self.client.force_login(self.user)
        self._post(self._helvetic_csv(), fmt='auto')
        self.assertEqual(Measurement.objects.filter(user=self.user).count(), 1)

    def test_duplicate_rows_within_the_same_file_are_skipped(self):
        original = self._helvetic_csv()
        duplicate = original + b'\n' + original.splitlines()[1]
        self.client.force_login(self.user)
        self._post(duplicate, fmt='auto')
        self.assertEqual(Measurement.objects.filter(user=self.user).count(), 1)

    def test_success_message_contains_counts(self):
        self.client.force_login(self.user)
        self._post(self._helvetic_csv(), fmt='auto')
        resp = self.client.get(reverse('measurement_list'))
        self.assertContains(resp, 'Imported 1')

    def test_cannot_import_to_other_users_scale(self):
        self.client.force_login(self.user)
        resp = self._post(self._helvetic_csv(), fmt='auto', scale=self.other_scale)
        self.assertEqual(resp.status_code, 200)  # form invalid
        self.assertFalse(Measurement.objects.filter(user=self.user).exists())


# ---------------------------------------------------------------------------
# ScaleListView: queryset / data-isolation tests
# ---------------------------------------------------------------------------

class ScaleListViewIsolationTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.alice = make_user(username='alice')
        self.bob = make_user(username='bob')
        self.alice_scale = make_scale(self.alice, hw_address='AABBCCDDEEFF', ssid='AliceNet')
        self.bob_scale = make_scale(self.bob, hw_address='112233445566', ssid='BobNet')
        self.url = reverse('scale_list')

    def test_owner_sees_own_scale(self):
        self.client.force_login(self.alice)
        resp = self.client.get(self.url)
        self.assertContains(resp, 'AABBCCDDEEFF')

    def test_owner_does_not_see_other_users_scale(self):
        self.client.force_login(self.alice)
        resp = self.client.get(self.url)
        self.assertNotContains(resp, '112233445566')

    def test_user_listed_on_scale_sees_it_without_owning(self):
        # Add alice's profile to bob's scale users M2M
        alice_profile = make_profile(self.alice)
        self.bob_scale.users.add(alice_profile)
        self.client.force_login(self.alice)
        resp = self.client.get(self.url)
        self.assertContains(resp, '112233445566')

    def test_no_duplicates_when_owner_is_also_listed_user(self):
        alice_profile = make_profile(self.alice)
        self.alice_scale.users.add(alice_profile)
        self.client.force_login(self.alice)
        resp = self.client.get(self.url)
        # Scale should appear exactly once
        self.assertEqual(resp.content.decode().count('AABBCCDDEEFF'), 1)


# ---------------------------------------------------------------------------
# MeasurementImportForm: clean() edge cases
# ---------------------------------------------------------------------------

class MeasurementImportFormCleanTest(TestCase):

    def setUp(self):
        self.user = make_user()
        self.scale = make_scale(self.user)

    def _make_form(self, csv_bytes, fmt='auto', fitbit_unit=''):
        from .forms import MeasurementImportForm
        from django.core.files.uploadedfile import SimpleUploadedFile
        f = SimpleUploadedFile('data.csv', csv_bytes, content_type='text/csv')
        data = {'scale': self.scale.pk, 'format': fmt, 'fitbit_weight_unit': fitbit_unit}
        files = {'file': f}
        return MeasurementImportForm(data, files, user=self.user)

    def test_auto_detect_unknown_format_raises_validation_error(self):
        form = self._make_form(b'foo,bar,baz\n1,2,3')
        self.assertFalse(form.is_valid())
        self.assertIn('Could not detect', str(form.errors))

    def test_explicit_unknown_slug_rejected_by_choice_field(self):
        # ChoiceField rejects unknown slugs before clean() is reached
        form = self._make_form(b'foo,bar\n1,2', fmt='NonExistentImporter')
        self.assertFalse(form.is_valid())
        self.assertIn('format', form.errors)

    def test_fitbit_format_without_weight_unit_is_invalid(self):
        csv_bytes = b'Date,Weight,BMI,Fat\n2026-01-15,70.0,22.1,18.0'
        form = self._make_form(csv_bytes, fmt='FitbitCsvImporter', fitbit_unit='')
        self.assertFalse(form.is_valid())
        self.assertIn('fitbit_weight_unit', form.errors)

    def test_fitbit_format_with_weight_unit_is_valid(self):
        csv_bytes = b'Date,Weight,BMI,Fat\n2026-01-15,70.0,22.1,18.0'
        form = self._make_form(csv_bytes, fmt='FitbitCsvImporter', fitbit_unit='kg')
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['resolved_format'], 'FitbitCsvImporter')

    def test_auto_detect_helvetic_resolves_format(self):
        csv_bytes = b'date,weight_kg,body_fat_pct\n2026-01-15T10:00:00+00:00,70.0,18.0'
        form = self._make_form(csv_bytes, fmt='auto')
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['resolved_format'], 'HelveticCsvImporter')


# ---------------------------------------------------------------------------
# Admin smoke tests
# ---------------------------------------------------------------------------

class AdminSmokeTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.superuser = User.objects.create_superuser(
            username='admin', password='adminpass', email='admin@example.com')
        self.client.force_login(self.superuser)

    def test_scale_changelist(self):
        resp = self.client.get('/admin/helvetic/scale/')
        self.assertEqual(resp.status_code, 200)

    def test_userprofile_changelist(self):
        resp = self.client.get('/admin/helvetic/userprofile/')
        self.assertEqual(resp.status_code, 200)

    def test_measurement_changelist(self):
        resp = self.client.get('/admin/helvetic/measurement/')
        self.assertEqual(resp.status_code, 200)

    def test_authorisationtoken_changelist(self):
        resp = self.client.get('/admin/helvetic/authorisationtoken/')
        self.assertEqual(resp.status_code, 200)


# ---------------------------------------------------------------------------
# Model __str__ tests
# ---------------------------------------------------------------------------

class ModelStrTest(TestCase):

    def test_unnamed_scales_have_distinct_labels_on_the_same_network(self):
        owner = make_user()
        scale = make_scale(owner, hw_address='AABBCCDDEEFF')
        other = make_scale(owner, hw_address='AABBCCDDEE00', ssid=scale.ssid)
        self.assertEqual(str(scale), f'Aria {scale.pk}')
        self.assertEqual(str(other), f'Aria {other.pk}')

    def test_userprofile_str_returns_username(self):
        user = make_user(username='alice')
        profile = make_profile(user)
        self.assertEqual(str(profile), 'alice')


# ---------------------------------------------------------------------------
# STONES unit: scale config and upload response
# ---------------------------------------------------------------------------

class StonesUnitTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.owner = make_user()
        self.scale = make_scale(self.owner)
        self.edit_url = reverse('scale_edit', args=[self.scale.pk])

    def test_stones_unit_saved_via_edit_view(self):
        self.client.force_login(self.owner)
        self.client.post(self.edit_url, {'unit': Scale.STONES, 'users': []})
        self.scale.refresh_from_db()
        self.assertEqual(self.scale.unit, Scale.STONES)

    def test_upload_response_reflects_stones_unit(self):
        MAC = 'CCDDEE001122'
        AUTH = 'D' * 32
        self.scale.hw_address = MAC
        self.scale.auth_code = AUTH
        self.scale.unit = Scale.STONES
        self.scale.save()
        body = build_upload_body(MAC, AUTH)
        resp = self.client.post(
            reverse('scaleapi_upload'), data=body,
            content_type='application/octet-stream')
        self.assertEqual(resp.status_code, 200)
        # Response is struct.pack('<LBBBL', timestamp, unit, 0x32, 0x01, user_count)
        # unit is at byte 4
        unit_byte = resp.content[4]
        self.assertEqual(unit_byte, Scale.STONES)


# ---------------------------------------------------------------------------
# Null-user measurements (uid=0 in upload)
# ---------------------------------------------------------------------------

class NullUserMeasurementTest(TestCase):

    MAC = 'FFEEDDCCBBAA'
    AUTH = 'E' * 32

    def setUp(self):
        self.client = Client()
        self.owner = make_user()
        self.scale = make_scale(self.owner, hw_address=self.MAC, auth_code=self.AUTH)

    def test_uid_zero_creates_measurement_with_null_user(self):
        m = {'id2': 1, 'imp': 0, 'weight': 75000, 'ts': 900,
             'uid': 0, 'fat1': 0, 'covar': 0, 'fat2': 0}
        body = build_upload_body(self.MAC, self.AUTH, measurements=[m], scale_now=1000)
        resp = self.client.post(
            reverse('scaleapi_upload'), data=body,
            content_type='application/octet-stream')
        self.assertEqual(resp.status_code, 200)
        measurement = Measurement.objects.get(scale=self.scale, weight=75000)
        self.assertIsNone(measurement.user)


# ---------------------------------------------------------------------------
# scaleclient unit tests
# ---------------------------------------------------------------------------

def _make_response(ts=1234567890, units=2, status=0x32, users=()):
    """Build a minimal valid Aria v3 upload response binary."""
    body = struct.pack('<LBBBL', ts, units, status, 0x01, len(users))
    for u in users:
        name_bytes = u['name'][:20].upper().encode('ascii').ljust(20)
        body += struct.pack(
            '<L16x20sLLLBLLLLLL',
            u['user_id'], name_bytes,
            u.get('min_w', 0), u.get('max_w', 0),
            u.get('age', 30), u.get('gender', 0x34),
            u.get('height', 1700),
            0, 0, 0, 0, 0,
        )
    body += struct.pack('<LLL', 0, 3, 0)
    trailer = 0x19 + len(users) * 0x4d
    return body + struct.pack('<HH', _crc16fn(body), trailer)


class ScaleClientRequestPackTest(TestCase):

    def test_correct_total_length(self):
        req = build_request('AABBCCDDEEFF', 'A' * 32, weight_g=80000)
        # header(30) + body(16) + measurement(32) + crc(2) = 80
        self.assertEqual(len(req), 80)

    def test_proto_version_is_3(self):
        req = build_request('AABBCCDDEEFF', 'A' * 32, weight_g=80000)
        proto_ver = struct.unpack('<L', req[:4])[0]
        self.assertEqual(proto_ver, 3)

    def test_measurement_count_is_1(self):
        req = build_request('AABBCCDDEEFF', 'A' * 32, weight_g=80000)
        # header=30, then body: fw_ver(4) + unknown2(4) + ts(4) + count(4)
        count = struct.unpack('<L', req[30 + 12:30 + 16])[0]
        self.assertEqual(count, 1)

    def test_crc_validates(self):
        req = build_request('AABBCCDDEEFF', 'A' * 32, weight_g=80000)
        body_and_meas = req[:-2]   # bytes covered by CRC per protocol.md
        stored_crc = struct.unpack('<H', req[-2:])[0]
        self.assertEqual(_crc16fn(body_and_meas), stored_crc)
        self.assertEqual(_crc16fn(b'123456789'), 0x31C3)

    def test_body_fat_encoding(self):
        req = build_request('AABBCCDDEEFF', 'A' * 32, weight_g=80000,
                            body_fat=20.5)
        # measurement starts at byte 46 (30 header + 16 body)
        _, _, _, _, _, fat1, covar, fat2 = struct.unpack('<LLLLLLLL', req[46:78])
        self.assertEqual(fat1, 20500)
        self.assertEqual(fat2, 20500)
        self.assertEqual(covar, 0)

    def test_unknown2_is_33(self):
        req = build_request('AABBCCDDEEFF', 'A' * 32, weight_g=80000)
        # body starts at 30; unknown2 is second field (offset +4)
        unknown2 = struct.unpack('<L', req[34:38])[0]
        self.assertEqual(unknown2, 33)


class ScaleClientResponseParseTest(TestCase):

    def test_parse_zero_users(self):
        data = _make_response(ts=1000, units=2, status=0x32, users=[])
        result = parse_response(data)
        self.assertEqual(result['ts'], 1000)
        self.assertEqual(result['units'], 'kilograms')
        self.assertEqual(result['status'], '0x32')
        self.assertEqual(result['users'], [])

    def test_parse_one_user(self):
        data = _make_response(ts=9999, units=1, status=0x32, users=[{
            'user_id': 7, 'name': 'Bob', 'min_w': 70000, 'max_w': 78000,
            'age': 40, 'gender': 0x02, 'height': 1800,
        }])
        result = parse_response(data)
        self.assertEqual(result['units'], 'stone')
        self.assertEqual(len(result['users']), 1)
        u = result['users'][0]
        self.assertEqual(u['user_id'], 7)
        self.assertEqual(u['name'], 'BOB')
        self.assertEqual(u['age'], 40)
        self.assertEqual(u['gender'], 'male')
        self.assertEqual(u['height_mm'], 1800)
        self.assertEqual(u['min_weight_g'], 70000)
        self.assertEqual(u['max_weight_g'], 78000)

    def test_crc_mismatch_raises(self):
        data = bytearray(_make_response())
        data[-4] ^= 0xFF  # corrupt the CRC byte
        with self.assertRaises(ValueError):
            parse_response(bytes(data))

    def test_too_short_raises(self):
        with self.assertRaises(ValueError):
            parse_response(b'\x00' * 10)

    def test_user_size_constant(self):
        self.assertEqual(_USER_SIZE, 77)


class ScaleClientIntegrationTest(TestCase):

    MAC = 'AABBCCDDEEFF'
    AUTH = 'D' * 32

    def setUp(self):
        self.client = Client()
        self.owner = make_user(username='scaleowner')
        self.scale = make_scale(self.owner, hw_address=self.MAC, auth_code=self.AUTH)
        self.profile = make_profile(self.owner)
        self.scale.users.add(self.profile)

    def test_build_request_posts_200_and_creates_measurement(self):
        payload = build_request(
            mac_hex=self.MAC,
            auth_hex=self.AUTH,
            weight_g=82500,
            user_id=self.owner.id,
            body_fat=18.0,
        )
        resp = self.client.post(
            reverse('scaleapi_upload'), data=payload,
            content_type='application/octet-stream')
        self.assertEqual(resp.status_code, 200)
        m = Measurement.objects.get(scale=self.scale, weight=82500)
        self.assertAlmostEqual(float(m.body_fat), 18.0)

    def test_parse_response_round_trip(self):
        # Build a response the same way the server would, using _make_response,
        # and verify parse_response recovers the expected fields.
        data = _make_response(ts=5000, units=2, status=0x32, users=[{
            'user_id': self.owner.id, 'name': self.profile.short_name,
            'min_w': 78000, 'max_w': 86000, 'age': 35,
            'gender': UserProfile.FEMALE, 'height': 1700,
        }])
        result = parse_response(data)
        self.assertEqual(result['units'], 'kilograms')
        self.assertEqual(len(result['users']), 1)
        self.assertEqual(result['users'][0]['name'], 'ALICE')


# ---------------------------------------------------------------------------
# Phone app: trend smoothing and /app/
# ---------------------------------------------------------------------------

from . import trend as trend_mod  # noqa: E402


class TrendSmoothingTest(TestCase):

    def _readings(self, weights, days_apart=1):
        start = datetime(2026, 1, 1, 7, 0, tzinfo=timezone.utc)
        return [(start + timedelta(days=i * days_apart), w, None)
                for i, w in enumerate(weights)]

    def test_first_point_trend_equals_weight(self):
        points = trend_mod.smooth(self._readings([80.0]))
        self.assertEqual(points[0].trend, 80.0)

    def test_trend_lags_a_sudden_jump(self):
        points = trend_mod.smooth(self._readings([80.0] * 10 + [82.0]))
        self.assertGreater(points[-1].trend, 80.0)
        self.assertLess(points[-1].trend, 81.0)

    def test_long_gap_moves_trend_further(self):
        short = trend_mod.smooth(self._readings([80.0, 82.0], days_apart=1))
        long = trend_mod.smooth(self._readings([80.0, 82.0], days_apart=30))
        self.assertGreater(long[-1].trend, short[-1].trend)

    def test_change_compares_trend_values(self):
        points = trend_mod.smooth(self._readings([80.0 - i * 0.1 for i in range(40)]))
        start = points[-1].when - timedelta(days=30)
        change, base_when = trend_mod.trend_change(points, start)
        self.assertLess(change, 0)
        self.assertLessEqual(base_when, start)

    def test_change_needs_two_points(self):
        points = trend_mod.smooth(self._readings([80.0]))
        self.assertEqual(trend_mod.trend_change(points, None), (None, None))

    def test_chart_breaks_line_on_long_gap(self):
        readings = self._readings([80.0, 80.2, 80.1]) + [
            (datetime(2026, 3, 1, 7, tzinfo=timezone.utc), 79.0, None),
            (datetime(2026, 3, 2, 7, tzinfo=timezone.utc), 79.1, None),
        ]
        points = trend_mod.smooth(readings)
        chart = trend_mod.build_chart(points, points[0].when, points[-1].when, timezone.utc)
        self.assertEqual(len(chart.paths), 2)
        self.assertEqual(len(chart.areas), 2)
        self.assertTrue(all(a.endswith('Z') for a in chart.areas))
        self.assertEqual(len(chart.dots), 5)

    def test_chart_body_fat_bars_only_for_readings_with_fat(self):
        start = datetime(2026, 1, 1, 7, tzinfo=timezone.utc)
        readings = [(start, 80.0, 24.0), (start + timedelta(days=1), 80.1, None),
                    (start + timedelta(days=2), 80.0, 24.4)]
        points = trend_mod.smooth(readings)
        chart = trend_mod.build_chart(points, start, start + timedelta(days=3), timezone.utc)
        self.assertEqual(len(chart.fat_bars), 2)
        self.assertEqual(chart.fat_range, (24.0, 24.4))

    def test_chart_points_stay_inside_canvas(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        readings = [(start + timedelta(days=i), 70 + (i % 7) * 0.3, 20.0) for i in range(400)]
        points = trend_mod.smooth(readings)
        chart = trend_mod.build_chart(points, points[0].when, points[-1].when, timezone.utc)
        for x, y in chart.dots:
            self.assertTrue(0 <= x <= trend_mod.WIDTH)
            self.assertTrue(trend_mod.PLOT_TOP <= y <= trend_mod.PLOT_BOTTOM)


class ChartForecastTest(TestCase):

    def _points(self, days=30, start=80.0, per_day=-0.1):
        end = datetime(2026, 11, 28, 7, tzinfo=timezone.utc)
        return trend_mod.smooth([
            (end - timedelta(days=days - i), start + per_day * i, None) for i in range(days + 1)
        ]), end

    def test_no_forecast_keeps_today_at_right_edge(self):
        points, end = self._points()
        chart = trend_mod.build_chart(points, end - timedelta(days=30), end, timezone.utc)
        self.assertIsNone(chart.forecast_path)
        self.assertGreater(chart.today[0], trend_mod.WIDTH - 12)

    def test_forecast_extends_past_today(self):
        points, end = self._points()
        f = trend_mod.Forecast(target=72.0, slope_per_day=-0.1,
                               target_date=date(2026, 12, 15), eta=date(2026, 12, 10))
        chart = trend_mod.build_chart(points, end - timedelta(days=30), end, timezone.utc, forecast=f)
        self.assertIsNotNone(chart.forecast_path)
        self.assertLess(chart.today[0], trend_mod.WIDTH - 40)
        self.assertAlmostEqual(chart.now_x, chart.today[0], delta=1)
        self.assertTrue(trend_mod.PLOT_TOP <= chart.goal_y <= trend_mod.PLOT_BOTTOM)
        self.assertIsNotNone(chart.target_x)
        self.assertGreater(chart.target_x, chart.now_x)
        self.assertIsNotNone(chart.eta_point)
        self.assertEqual(chart.eta_point[1], chart.goal_y)
        self.assertIn('Projected', chart.summary)

    def test_forecast_share_is_capped(self):
        points, end = self._points()
        f = trend_mod.Forecast(target=50.0, slope_per_day=-0.01, target_date=date(2030, 1, 1))
        chart = trend_mod.build_chart(points, end - timedelta(days=30), end, timezone.utc, forecast=f)
        # 30 days of history and at most 21 days of forecast.
        self.assertGreater(chart.now_x, 34 + (trend_mod.WIDTH - 30 - 12) * 0.55)
        self.assertIsNone(chart.target_x)
        self.assertTrue(chart.target_beyond)
        self.assertIn('1 Jan', chart.goal_label)
        self.assertTrue(chart.goal_chevron.startswith('M'))
        self.assertLess(chart.goal_label_x, chart.now_x)

    def test_goal_label_moves_left_of_target_line(self):
        points, end = self._points()
        f = trend_mod.Forecast(target=72.0, slope_per_day=-0.1, target_date=date(2026, 12, 18))
        chart = trend_mod.build_chart(points, end - timedelta(days=30), end, timezone.utc, forecast=f)
        self.assertIsNotNone(chart.target_x)
        self.assertLess(chart.goal_label_x, chart.target_x)

    def test_goal_line_without_slope(self):
        points, end = self._points()
        f = trend_mod.Forecast(target=70.0)
        chart = trend_mod.build_chart(points, end - timedelta(days=30), end, timezone.utc, forecast=f)
        self.assertIsNone(chart.forecast_path)
        self.assertIsNone(chart.now_x)
        self.assertIsNotNone(chart.goal_y)


class AppViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.other = make_user(username='other')
        self.scale = make_scale(self.user)
        self.url = reverse('app')

    def _measure(self, user, days_ago, grams, fat=None):
        return Measurement.objects.create(
            user=user, scale=self.scale,
            when=utcnow() - timedelta(days=days_ago),
            weight=grams, body_fat=fat,
        )

    def test_unauthenticated_redirects_to_app_login(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp['Location'].startswith(reverse('app_login')))

    def test_empty_state(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'No weigh-ins yet')
        self.assertContains(resp, 'Step on the scale')

    def test_shows_latest_weight_and_body_fat(self):
        self._measure(self.user, 3, 75200)
        self._measure(self.user, 0, 74600, Decimal('24.1'))
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, '<span class="kg">74.6</span>', html=True)
        self.assertContains(resp, '24.1&nbsp;%')
        self.assertContains(resp, 'Today')

    def test_change_figure_uses_unicode_minus(self):
        for i in range(20):
            self._measure(self.user, 20 - i, 80000 - i * 100)
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, '−')
        self.assertContains(resp, 'trend,')

    def test_only_own_measurements(self):
        self._measure(self.other, 0, 99900)
        self._measure(self.user, 0, 70000)
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertNotContains(resp, '<span class="kg">99.9</span>', html=True)
        self.assertContains(resp, '<span class="kg">70.0</span>', html=True)

    def test_range_filters_chart(self):
        self._measure(self.user, 0, 70000)
        self._measure(self.user, 200, 81200)
        self.client.force_login(self.user)
        resp = self.client.get(self.url, {'range': '1m'})
        self.assertEqual(resp.context['in_range_count'], 1)
        self.assertNotContains(resp, 'trend,')
        self.assertContains(resp, 'One weigh-in in this range')
        resp = self.client.get(self.url, {'range': '1y'})
        self.assertEqual(resp.context['in_range_count'], 2)

    def test_unknown_range_falls_back_to_default(self):
        self._measure(self.user, 0, 70000)
        self.client.force_login(self.user)
        resp = self.client.get(self.url, {'range': 'bogus', 'limit': 'x'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['range_key'], trend_mod.DEFAULT_RANGE)

    def test_no_readings_in_range_keeps_latest(self):
        self._measure(self.user, 60, 72000)
        self.client.force_login(self.user)
        resp = self.client.get(self.url, {'range': '1m'})
        self.assertContains(resp, '<span class="kg">72.0</span>', html=True)
        self.assertContains(resp, 'No weigh-ins in the last 30 days')

    def test_history_is_paged(self):
        for i in range(70):
            self._measure(self.user, i * 0.4, 70000 + i)
        self.client.force_login(self.user)
        resp = self.client.get(reverse('app_history'))
        self.assertContains(resp, 'Show 10 older weigh-ins')
        resp = self.client.get(reverse('app_history'), {'limit': '200'})
        self.assertNotContains(resp, 'older weigh-in')

    def test_history_only_own_measurements(self):
        self._measure(self.other, 0, 99900)
        self.client.force_login(self.user)
        resp = self.client.get(reverse('app_history'))
        self.assertNotContains(resp, '99.9')
        self.assertContains(resp, 'No weigh-ins yet')

    def test_display_name_in_header(self):
        profile = make_profile(self.user)
        profile.display_name = 'Anna'
        profile.save()
        self._measure(self.user, 0, 70000)
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, '<h1 class="who">Anna</h1>', html=True)

    def test_login_name_when_no_display_name(self):
        self._measure(self.user, 0, 70000)
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, '<h1 class="who">testuser</h1>', html=True)

    def test_shows_goal_projection(self):
        for i in range(30):
            self._measure(self.user, 29 - i, 80000 - i * 100)
        Goal.objects.create(user=self.user, metric=Goal.WEIGHT, target=Decimal('70.0'))
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, 'Reached around')
        self.assertContains(resp, 'class="forecast"')
        self.assertContains(resp, 'class="goal-line"')
        self.assertContains(resp, 'Projected at the end of each month')

    def test_tab_bar_on_every_app_page(self):
        self.client.force_login(self.user)
        for name in ('app', 'app_history', 'app_settings'):
            resp = self.client.get(reverse(name))
            self.assertContains(resp, 'class="tabbar"')

    def test_links_manifest_and_icon(self):
        self.client.force_login(self.user)
        resp = self.client.get(self.url)
        self.assertContains(resp, 'manifest.webmanifest')
        self.assertContains(resp, 'apple-touch-icon')

    def test_app_login_redirects_to_app(self):
        resp = self.client.post(reverse('app_login'), {
            'username': 'testuser', 'password': 'testpass', 'next': '/app/'})
        self.assertRedirects(resp, self.url, fetch_redirect_response=False)

    def test_app_login_error_message(self):
        resp = self.client.post(reverse('app_login'), {
            'username': 'testuser', 'password': 'wrong'})
        self.assertContains(resp, 'do not match')


from . import projection as proj_mod  # noqa: E402


class _G:
    def __init__(self, metric, target, target_date=None):
        self.metric = metric
        self.target = Decimal(str(target))
        self.target_date = target_date


class ProjectionTest(TestCase):

    today = date(2026, 11, 28)

    def _series(self, start_value, per_day, days=28):
        end = datetime(2026, 11, 28, 7, tzinfo=timezone.utc)
        return proj_mod.Series([
            (end - timedelta(days=days - i), start_value + per_day * i)
            for i in range(days + 1)
        ])

    def test_slope_is_least_squares(self):
        s = self._series(80.0, -0.1)
        self.assertAlmostEqual(s.slope_per_day(), -0.1, places=6)

    def test_slope_needs_a_week_of_span(self):
        end = datetime(2026, 11, 28, tzinfo=timezone.utc)
        s = proj_mod.Series([(end - timedelta(days=2), 80.0), (end, 79.9)])
        self.assertIsNone(s.slope_per_day())

    def test_slope_ignores_old_readings(self):
        end = datetime(2026, 11, 28, tzinfo=timezone.utc)
        values = [(end - timedelta(days=100 - i), 90.0 - i) for i in range(10)]
        values += [(end - timedelta(days=20 - i), 80.0) for i in range(21)]
        self.assertAlmostEqual(proj_mod.Series(values).slope_per_day(), 0.0, places=6)

    def test_eta_and_offset_from_target_date(self):
        # 82.8 now, -0.1 a day, target 80.0 -> 28 days.
        series = self._series(85.6, -0.1)
        p = proj_mod.project(_G('weight', 80.0, date(2027, 1, 1)), series, self.today)
        self.assertEqual(p.status, 'eta')
        self.assertEqual(p.eta, self.today + timedelta(days=28))
        self.assertEqual(p.eta_vs_target, (p.eta - date(2027, 1, 1)).days)

    def test_wrong_direction_gives_value_at_target_date(self):
        series = self._series(80.0, 0.05)
        p = proj_mod.project(_G('weight', 75.0, date(2027, 1, 7)), series, self.today)
        self.assertEqual(p.status, 'never')
        expected = series.latest[1] + 0.05 * (date(2027, 1, 7) - self.today).days
        self.assertAlmostEqual(p.value_at_target_date, expected, places=6)

    def test_flat_trend_never_reaches(self):
        series = self._series(80.0, 0.0)
        p = proj_mod.project(_G('weight', 75.0), series, self.today)
        self.assertEqual(p.status, 'never')
        self.assertIsNone(p.value_at_target_date)

    def test_reached_within_tolerance(self):
        series = self._series(80.0, 0.0)
        p = proj_mod.project(_G('weight', 80.05), series, self.today)
        self.assertEqual(p.status, 'reached')
        self.assertEqual(p.months, [])

    def test_no_target_date_gives_six_month_ends(self):
        series = self._series(85.0, -0.05)
        p = proj_mod.project(_G('weight', 70.0), series, self.today)
        self.assertEqual([r.day for r in p.months], [
            date(2026, 11, 30), date(2026, 12, 31), date(2027, 1, 31),
            date(2027, 2, 28), date(2027, 3, 31), date(2027, 4, 30)])

    def test_far_target_date_lists_months_then_target_date(self):
        series = self._series(85.0, -0.05)
        p = proj_mod.project(_G('weight', 70.0, date(2027, 2, 15)), series, self.today)
        self.assertEqual([r.day for r in p.months], [
            date(2026, 11, 30), date(2026, 12, 31), date(2027, 1, 31), date(2027, 2, 15)])
        self.assertTrue(p.months[-1].is_target_date)

    def test_near_target_date_has_no_month_rows(self):
        series = self._series(85.0, -0.05)
        p = proj_mod.project(_G('weight', 70.0, date(2026, 12, 20)), series, self.today)
        self.assertEqual(p.months, [])

    def test_month_rows_mark_reached(self):
        series = self._series(82.0, -0.1)
        p = proj_mod.project(_G('weight', 78.0), series, self.today)
        reached = [r.reached for r in p.months]
        self.assertFalse(reached[0])
        self.assertTrue(reached[-1])

    def test_far_horizon(self):
        series = self._series(80.0, -0.0025)
        p = proj_mod.project(_G('weight', 60.0), series, self.today)
        self.assertEqual(p.status, 'far')

    def test_no_trend(self):
        end = datetime(2026, 11, 28, tzinfo=timezone.utc)
        series = proj_mod.Series([(end, 80.0)])
        p = proj_mod.project(_G('weight', 75.0), series, self.today)
        self.assertEqual(p.status, 'no_trend')

    def test_no_data(self):
        p = proj_mod.project(_G('body_fat', 20.0), proj_mod.Series([]), self.today)
        self.assertEqual(p.status, 'no_data')

    def test_bmi_series_uses_height(self):
        start = datetime(2026, 11, 1, tzinfo=timezone.utc)
        points = trend_mod.smooth([(start, 81.0, None)])
        series = proj_mod.build_series(points, [], 1800)
        self.assertAlmostEqual(series['bmi'].latest[1], 25.0, places=6)

    def test_bmi_series_absent_without_height(self):
        series = proj_mod.build_series([], [], None)
        self.assertNotIn('bmi', series)

    def test_describe_offset(self):
        self.assertEqual(proj_mod.describe_offset(1), '1 day')
        self.assertEqual(proj_mod.describe_offset(-10), '10 days')
        self.assertEqual(proj_mod.describe_offset(21), '3 weeks')
        self.assertEqual(proj_mod.describe_offset(120), '4 months')


class AppSettingsViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.profile = make_profile(self.user)
        self.url = reverse('app_settings')
        self.client.force_login(self.user)

    def _post(self, **extra):
        data = {'display_name': ''}
        for metric in ('weight', 'body_fat', 'bmi'):
            data[f'{metric}-target'] = ''
            data[f'{metric}-target_date'] = ''
        data.update(extra)
        return self.client.post(self.url, data)

    def test_requires_login(self):
        self.client.logout()
        resp = self.client.get(self.url)
        self.assertTrue(resp['Location'].startswith(reverse('app_login')))

    def test_saves_display_name(self):
        resp = self._post(display_name='  Anna  ')
        self.assertRedirects(resp, self.url + '?saved=1')
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.display_name, 'Anna')

    def test_creates_updates_and_removes_goals(self):
        future = (date.today() + timedelta(days=90)).isoformat()
        self._post(**{'weight-target': '72.5', 'weight-target_date': future, 'bmi-target': '23'})
        goals = {g.metric: g for g in Goal.objects.filter(user=self.user)}
        self.assertEqual(goals['weight'].target, Decimal('72.5'))
        self.assertEqual(goals['weight'].target_date.isoformat(), future)
        self.assertIsNone(goals['bmi'].target_date)
        self._post(**{'weight-target': '71'})
        self.assertEqual(Goal.objects.get(user=self.user, metric='weight').target, Decimal('71.0'))
        self.assertFalse(Goal.objects.filter(user=self.user, metric='bmi').exists())

    def test_rejects_out_of_range_target(self):
        resp = self._post(**{'weight-target': '5'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Enter a value from 20 to 300.')
        self.assertFalse(Goal.objects.exists())

    def test_goal_inputs_have_metric_specific_labels_and_link_errors(self):
        resp = self._post(**{'weight-target': '5'})
        for metric, label in Goal.METRIC_CHOICES:
            self.assertContains(resp, f'for="id_{metric}-target">{label} target')
            self.assertContains(resp, f'for="id_{metric}-target_date">{label} target date (optional)')
        self.assertContains(resp, 'aria-describedby="weight-target-error"')
        self.assertContains(resp, 'id="weight-target-error"')

    def test_rejects_past_target_date(self):
        resp = self._post(**{'weight-target': '70', 'weight-target_date': '2000-01-01'})
        self.assertContains(resp, 'Enter a date after today.')

    def test_rejects_date_without_target(self):
        future = (date.today() + timedelta(days=30)).isoformat()
        resp = self._post(**{'body_fat-target_date': future})
        self.assertContains(resp, 'Enter a target, or clear the date.')

    def test_bmi_goal_needs_profile(self):
        self.profile.delete()
        resp = self._post(**{'bmi-target': '23'})
        self.assertContains(resp, 'Set your height in your profile first.')

    def test_goals_are_per_user(self):
        other = make_user(username='other')
        Goal.objects.create(user=other, metric='weight', target=Decimal('60'))
        self._post(**{'weight-target': '70'})
        self.assertEqual(Goal.objects.get(user=other).target, Decimal('60'))

    def test_has_sign_out(self):
        resp = self.client.get(self.url)
        self.assertContains(resp, 'Sign out')


class GuestMeasurementViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.staff = make_user(username='staff')
        self.staff.is_staff = True
        self.staff.save()
        self.member = make_user(username='member')
        make_profile(self.member)
        self.scale = make_scale(self.staff)
        self.url = reverse('guest_measurements')

    def _guest(self, grams):
        return Measurement.objects.create(user=None, scale=self.scale, when=utcnow(), weight=grams)

    def test_staff_only(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        guest = self._guest(71100)
        self.assertEqual(self.client.post(self.url, {'measurement': [guest.pk], 'user': self.member.pk}).status_code, 403)

    def test_staff_can_assign_to_active_account_without_a_scale_profile(self):
        member = make_user(username='no_scale_profile')
        guest = self._guest(71100)
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(self.url), member.username)
        resp = self.client.post(self.url, {'measurement': [guest.pk], 'user': member.pk})
        self.assertRedirects(resp, self.url)
        guest.refresh_from_db()
        self.assertEqual(guest.user, member)

    def test_lists_only_guest_measurements(self):
        self._guest(71100)
        Measurement.objects.create(user=self.member, scale=self.scale, when=utcnow(), weight=99900)
        self.client.force_login(self.staff)
        resp = self.client.get(self.url)
        self.assertContains(resp, '71.1')
        self.assertNotContains(resp, '99.9')

    def test_assigns_selected(self):
        a, b = self._guest(71100), self._guest(72200)
        self.client.force_login(self.staff)
        resp = self.client.post(self.url, {'measurement': [a.pk], 'user': self.member.pk})
        self.assertRedirects(resp, self.url)
        a.refresh_from_db(); b.refresh_from_db()
        self.assertEqual(a.user, self.member)
        self.assertIsNone(b.user)

    def test_does_not_reassign_owned_measurement(self):
        owned = Measurement.objects.create(user=self.staff, scale=self.scale, when=utcnow(), weight=80000)
        self.client.force_login(self.staff)
        self.client.post(self.url, {'measurement': [owned.pk], 'user': self.member.pk})
        owned.refresh_from_db()
        self.assertEqual(owned.user, self.staff)

    def test_requires_selection_and_active_user(self):
        g = self._guest(71100)
        self.client.force_login(self.staff)
        resp = self.client.post(self.url, {'user': self.member.pk})
        self.assertContains(resp, 'Select one or more weigh-ins.')
        self.member.is_active = False
        self.member.save(update_fields=['is_active'])
        resp = self.client.post(self.url, {'measurement': [g.pk], 'user': self.member.pk})
        self.assertContains(resp, 'Select a user.')
        g.refresh_from_db()
        self.assertIsNone(g.user_id)


class AppAddWeighInViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = make_user()
        self.owner = make_user(username='owner')
        self.scale = make_scale(self.owner)
        self.profile = make_profile(self.user)
        self.scale.users.add(self.profile)
        self.url = reverse('app_add')
        self.client.force_login(self.user)

    def test_scale_picker_uses_names_when_scales_share_a_network(self):
        self.scale.name = 'Upstairs'
        self.scale.save(update_fields=['name'])
        second = make_scale(self.user, hw_address='AABBCCDDEE00', ssid=self.scale.ssid)
        response = self.client.get(self.url)
        self.assertContains(response, 'Upstairs')
        self.assertContains(response, f'Aria {second.pk}')
        self.assertNotContains(response, self.scale.ssid)
        self.assertNotContains(response, self.scale.hw_address)

    def test_get_prefills_now(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'type="datetime-local"')
        self.assertContains(resp, f'value="{self.scale.pk}"')

    def test_adds_measurement_in_grams(self):
        resp = self.client.post(self.url, {
            'when': '2026-01-05T07:30', 'weight': '81.4', 'body_fat': '24.2', 'scale': self.scale.pk})
        m = Measurement.objects.get(user=self.user)
        self.assertRedirects(resp, reverse('app_history') + f'?added={m.pk}', fetch_redirect_response=False)
        self.assertEqual(m.weight, 81400)
        self.assertEqual(m.body_fat, Decimal('24.2'))
        self.assertEqual(m.scale, self.scale)

    def test_body_fat_optional(self):
        self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '81.4', 'scale': self.scale.pk})
        self.assertIsNone(Measurement.objects.get(user=self.user).body_fat)

    def test_rejects_future_and_duplicate(self):
        resp = self.client.post(self.url, {'when': '2099-01-01T07:00', 'weight': '80', 'scale': self.scale.pk})
        self.assertContains(resp, 'not in the future')
        self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '81.4', 'scale': self.scale.pk})
        resp = self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '81.0', 'scale': self.scale.pk})
        self.assertContains(resp, 'already have a weigh-in at this time')
        self.assertEqual(Measurement.objects.filter(user=self.user).count(), 1)

    def test_rejects_out_of_range_weight(self):
        resp = self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '5', 'scale': self.scale.pk})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Enter a weight from 20 to 300 kg.')
        resp = self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '80', 'body_fat': '90', 'scale': self.scale.pk})
        self.assertContains(resp, 'Enter a body fat from 2 to 70 %.')
        self.assertFalse(Measurement.objects.exists())

    def test_rejects_scale_user_cannot_use(self):
        stranger = make_scale(self.owner, hw_address='112233445566')
        resp = self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '80', 'scale': stranger.pk})
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Measurement.objects.exists())

    def test_no_scale_message(self):
        self.scale.users.remove(self.profile)
        resp = self.client.get(self.url)
        self.assertContains(resp, 'not assigned to a scale yet')

    def test_history_has_add_button(self):
        resp = self.client.get(reverse('app_history'))
        self.assertContains(resp, reverse('app_add'))
        self.assertNotContains(resp, 'Added ')

    def test_history_names_added_reading(self):
        self.client.post(self.url, {'when': '2026-01-05T07:30', 'weight': '81.4', 'scale': self.scale.pk})
        m = Measurement.objects.get(user=self.user)
        resp = self.client.get(reverse('app_history'), {'added': m.pk})
        self.assertContains(resp, 'Added 81.4&nbsp;kg on Mon 5 Jan 2026.')
        self.assertContains(resp, 'class="is-new"')

    def test_added_ignores_other_users_measurement(self):
        other = Measurement.objects.create(
            user=self.owner, scale=self.scale, when=utcnow(), weight=99900)
        resp = self.client.get(reverse('app_history'), {'added': other.pk})
        self.assertNotContains(resp, '99.9')
        resp = self.client.get(self.url, {'added': other.pk})
        self.assertNotContains(resp, '99.9')

    def test_add_another_reopens_one_day_earlier(self):
        resp = self.client.post(self.url, {
            'when': '2026-01-05T07:30', 'weight': '81.4', 'scale': self.scale.pk, 'another': '1'})
        m = Measurement.objects.get(user=self.user)
        self.assertRedirects(resp, self.url + f'?added={m.pk}', fetch_redirect_response=False)
        resp = self.client.get(self.url, {'added': m.pk})
        self.assertContains(resp, 'Added 81.4&nbsp;kg on Mon 5 Jan 2026.')
        self.assertContains(resp, 'value="2026-01-04T07:30"')


class ZeroBodyFatTest(TestCase):

    def test_importer_treats_zero_as_missing(self):
        from .importers.base import CsvImporter
        self.assertIsNone(CsvImporter._body_fat('0', 1))
        self.assertIsNone(CsvImporter._body_fat('0.0', 1))
        self.assertEqual(CsvImporter._body_fat('21.5', 1), Decimal('21.500'))

    def test_points_treat_stored_zero_as_missing(self):
        from .views.webui import user_points
        user = make_user()
        scale = make_scale(user)
        Measurement.objects.create(user=user, scale=scale, when=utcnow(), weight=70000, body_fat=Decimal('0'))
        self.assertIsNone(user_points(user)[0].body_fat)


class ScaleStatusTest(TestCase):

    def setUp(self):
        from . import devices
        self.devices = devices
        self.user = make_user()
        self.scale = make_scale(self.user)
        self.now = utcnow()

    def _status(self):
        s = self.devices.user_scales(self.user).get(pk=self.scale.pk)
        return self.devices.scale_status(s, self.now)

    def test_new_scale_needs_no_attention(self):
        st = self._status()
        self.assertEqual(st.state, self.devices.NEW)
        self.assertFalse(st.needs_attention)

    def test_ok(self):
        self.scale.last_seen = self.now - timedelta(days=1)
        self.scale.battery_percent = 80
        self.scale.save()
        self.assertEqual(self._status().state, self.devices.OK)

    def test_low_battery(self):
        self.scale.last_seen = self.now - timedelta(hours=2)
        self.scale.battery_percent = 15
        self.scale.save()
        st = self._status()
        self.assertEqual(st.state, self.devices.LOW)
        self.assertIn('15\u00a0%', st.message)

    def test_silent_after_a_week_uses_newest_contact(self):
        self.scale.last_seen = self.now - timedelta(days=9)
        self.scale.battery_percent = 8
        self.scale.save()
        st = self._status()
        self.assertEqual(st.state, self.devices.SILENT)
        self.assertIn('9 days', st.message)
        self.assertIn('8\u00a0%', st.message)
        self.assertFalse(st.battery_current)
        self.assertEqual(st.battery_fill, 0)
        self.assertTrue(st.short.startswith('No upload for 9 days'))
        # Reading time is a fallback only for a legacy scale without last_seen.
        Measurement.objects.create(user=self.user, scale=self.scale,
                                   when=self.now - timedelta(days=1), weight=70000)
        self.assertEqual(self._status().state, self.devices.SILENT)
        self.scale.last_seen = None
        self.scale.save()
        self.assertEqual(self._status().state, self.devices.LOW)

    def test_battery_fill_is_bounded(self):
        self.scale.last_seen = self.now
        for pct, width in ((100, 16.0), (0, 1.5), (50, 8.0)):
            self.scale.battery_percent = pct
            self.scale.save()
            self.assertEqual(self._status().battery_fill, width)

    def test_upload_sets_last_seen(self):
        self.assertIsNone(self.scale.last_seen)
        self.scale.auth_code = 'A' * 32
        self.scale.save()
        body = build_upload_body(self.scale.hw_address, 'A' * 32, battery_pc=40)
        resp = self.client.post(reverse('scaleapi_upload'), body,
                                content_type='application/octet-stream', HTTP_HOST='aria.fitbit.com')
        self.assertEqual(resp.status_code, 200)
        self.scale.refresh_from_db()
        self.assertIsNotNone(self.scale.last_seen)
        self.assertEqual(self.scale.battery_percent, 40)

    def test_app_shows_alert_and_scale_list(self):
        self.scale.last_seen = self.now - timedelta(hours=1)
        self.scale.battery_percent = 12
        self.scale.save()
        self.client.force_login(self.user)
        resp = self.client.get(reverse('app'))
        self.assertContains(resp, 'class="alert is-low"')
        self.assertContains(resp, 'battery is at 12\u00a0%')
        resp = self.client.get(reverse('app_settings'))
        self.assertContains(resp, 'id="scales"')
        self.assertContains(resp, 'Battery at 12\u00a0%. Replace the batteries soon.')

    def test_app_no_alert_when_ok(self):
        self.scale.last_seen = self.now
        self.scale.battery_percent = 90
        self.scale.save()
        self.client.force_login(self.user)
        self.assertNotContains(self.client.get(reverse('app')), 'class="alert')

    def test_overview_marks_silent_scale(self):
        self.scale.last_seen = self.now - timedelta(days=12)
        self.scale.save()
        self.client.force_login(self.user)
        resp = self.client.get(reverse('index'))
        self.assertContains(resp, 'Not uploading')
        self.assertContains(resp, 'has not uploaded for 12 days')


class ScaleAlertSettingTest(TestCase):

    def setUp(self):
        from .models import ScaleAlertSetting
        self.Setting = ScaleAlertSetting
        self.user = make_user()
        self.other = make_user(username='other')
        self.scale = make_scale(self.user)
        self.scale.users.add(make_profile(self.other))
        self.scale.last_seen = utcnow() - timedelta(hours=1)
        self.scale.battery_percent = 10
        self.scale.save()
        self.url = reverse('scale_alert_setting', args=[self.scale.pk])
        self.client.force_login(self.user)

    def _banner(self):
        return 'class="alert is-low"' in self.client.get(reverse('app')).content.decode()

    def test_banner_has_actions(self):
        resp = self.client.get(reverse('app'))
        self.assertContains(resp, 'Snooze 1 week')
        self.assertContains(resp, 'Turn off warnings')

    def test_confirmation_with_undo(self):
        resp = self.client.post(self.url, {'action': 'mute', 'next': '/app/'}, follow=True)
        self.assertContains(resp, f'Warnings for Aria {self.scale.pk} are off.')
        self.assertContains(resp, '>Undo</button>')
        self.client.post(self.url, {'action': 'unmute', 'next': '/app/'})
        self.assertTrue(self._banner())
        resp = self.client.post(self.url, {'action': 'snooze', 'next': '/app/'}, follow=True)
        self.assertContains(resp, f'Warnings for Aria {self.scale.pk} are snoozed until')

    def test_confirmation_on_profile_sits_in_scales(self):
        nxt = reverse('app_settings') + '#scales'
        resp = self.client.post(self.url, {'action': 'mute', 'next': nxt}, follow=True)
        html = resp.content.decode()
        self.assertIn(f'Warnings for Aria {self.scale.pk} are off.', html)
        self.assertNotIn('turn them on in Profile', html)
        self.assertLess(html.index('id="scales-heading"'), html.index('class="confirm"'))

    def test_snooze_hides_banner_for_a_week(self):
        resp = self.client.post(self.url, {'action': 'snooze', 'next': '/app/'})
        self.assertRedirects(resp, '/app/', fetch_redirect_response=False)
        self.assertFalse(self._banner())
        setting = self.Setting.objects.get(user=self.user, scale=self.scale)
        self.assertGreater(setting.snoozed_until, utcnow() + timedelta(days=6))
        resp = self.client.get(reverse('app_settings'))
        self.assertContains(resp, 'Snoozed until')

    def test_expired_snooze_shows_banner_again(self):
        self.Setting.objects.create(user=self.user, scale=self.scale,
                                    snoozed_until=utcnow() - timedelta(minutes=1))
        self.assertTrue(self._banner())

    def test_mute_and_unmute(self):
        self.client.post(self.url, {'action': 'mute'})
        self.assertFalse(self._banner())
        self.assertContains(self.client.get(reverse('app_settings')), 'Warnings off')
        self.assertNotContains(self.client.get(reverse('index')), 'class="alert')
        self.client.post(self.url, {'action': 'unmute'})
        self.assertTrue(self._banner())

    def test_setting_is_per_user(self):
        self.client.post(self.url, {'action': 'mute'})
        self.client.force_login(self.other)
        self.assertTrue(self._banner())

    def test_unknown_action_and_foreign_scale(self):
        self.assertEqual(self.client.post(self.url, {'action': 'nope'}).status_code, 400)
        stranger = make_user(username='stranger')
        self.client.force_login(stranger)
        self.assertEqual(self.client.post(self.url, {'action': 'mute'}).status_code, 403)
        self.assertFalse(self.Setting.objects.filter(user=stranger).exists())

    def test_unsafe_next_falls_back_to_app(self):
        resp = self.client.post(self.url, {'action': 'snooze', 'next': 'https://evil.example/'})
        self.assertRedirects(resp, reverse('app'), fetch_redirect_response=False)

    def test_get_not_allowed(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)


class ReadingSourceEditDeleteTest(TestCase):

    def setUp(self):
        self.user = make_user()
        self.other = make_user(username='other')
        self.scale = make_scale(self.user)
        self.client.force_login(self.user)

    def _m(self, source, user=None, grams=70000):
        return Measurement.objects.create(user=user or self.user, scale=self.scale, when=utcnow(),
                                          weight=grams, source=source)

    def test_sources_are_set(self):
        self.client.post(reverse('app_add'), {'when': '2026-01-05T07:30', 'weight': '80', 'scale': self.scale.pk})
        self.assertEqual(Measurement.objects.get().source, Measurement.MANUAL)
        body = build_upload_body(self.scale.hw_address, 'A' * 32, measurements=[{'weight': 71000}])
        self.scale.auth_code = 'A' * 32
        self.scale.save()
        self.client.post(reverse('scaleapi_upload'), body, content_type='application/octet-stream',
                         HTTP_HOST='aria.fitbit.com')
        self.assertEqual(Measurement.objects.get(weight=71000).source, Measurement.SCALE)

    def test_history_shows_source_and_links(self):
        m = self._m(Measurement.MANUAL)
        resp = self.client.get(reverse('app_history'))
        self.assertContains(resp, reverse('app_reading', args=[m.pk]))
        self.assertContains(resp, '<span class="sr-only">Manual</span>', html=True)

    def test_detail_offers_edit_only_for_manual(self):
        manual, scale = self._m(Measurement.MANUAL), self._m(Measurement.SCALE, grams=71000)
        resp = self.client.get(reverse('app_reading', args=[manual.pk]))
        self.assertContains(resp, 'Edit weigh-in')
        resp = self.client.get(reverse('app_reading', args=[scale.pk]))
        self.assertNotContains(resp, 'Edit weigh-in')
        self.assertContains(resp, 'cannot be edited')
        self.assertEqual(self.client.get(reverse('app_reading_edit', args=[scale.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('measurement_edit', args=[scale.pk])).status_code, 404)

    def test_edit_form_is_prefilled(self):
        m = self._m(Measurement.MANUAL, grams=72400)
        m.body_fat = Decimal('24.100')
        m.save()
        for name in ('app_reading_edit', 'measurement_edit'):
            resp = self.client.get(reverse(name, args=[m.pk]))
            self.assertContains(resp, 'value="72.4"', msg_prefix=name)
            self.assertContains(resp, 'value="24.1"', msg_prefix=name)

    def test_edit_manual(self):
        m = self._m(Measurement.MANUAL)
        resp = self.client.post(reverse('app_reading_edit', args=[m.pk]), {
            'when': '2026-02-01T08:00', 'weight': '72.4', 'body_fat': '21.0', 'scale': self.scale.pk})
        self.assertRedirects(resp, reverse('app_reading', args=[m.pk]), fetch_redirect_response=False)
        m.refresh_from_db()
        self.assertEqual(m.weight, 72400)
        self.assertEqual(m.body_fat, Decimal('21.0'))

    def test_edit_allows_keeping_own_time(self):
        m = self._m(Measurement.MANUAL)
        from django.utils import timezone as dj_tz
        when = dj_tz.localtime(m.when).strftime('%Y-%m-%dT%H:%M')
        m.when = m.when.replace(second=0, microsecond=0)
        m.save()
        resp = self.client.post(reverse('measurement_edit', args=[m.pk]), {
            'when': when, 'weight': '71', 'scale': self.scale.pk})
        self.assertEqual(resp.status_code, 302)

    def test_scale_reading_cannot_be_deleted(self):
        m = self._m(Measurement.SCALE)
        for name in ('app_reading_delete', 'measurement_delete'):
            self.assertEqual(self.client.get(reverse(name, args=[m.pk])).status_code, 404)
            self.assertEqual(self.client.post(reverse(name, args=[m.pk])).status_code, 404)
        self.assertTrue(Measurement.objects.filter(pk=m.pk).exists())

    def test_delete_manual_and_import_with_confirm(self):
        for source in (Measurement.MANUAL, Measurement.IMPORT):
            m = self._m(source)
            resp = self.client.get(reverse('app_reading_delete', args=[m.pk]))
            self.assertContains(resp, 'You cannot undo this')
            self.assertTrue(Measurement.objects.filter(pk=m.pk).exists())
            resp = self.client.post(reverse('app_reading_delete', args=[m.pk]), follow=True)
            self.assertFalse(Measurement.objects.filter(pk=m.pk).exists())
            self.assertContains(resp, 'Deleted the weigh-in')

    def test_desktop_delete_and_list(self):
        m = self._m(Measurement.IMPORT)
        resp = self.client.get(reverse('measurement_list'))
        self.assertContains(resp, 'Imported')
        self.assertContains(resp, reverse('measurement_delete', args=[m.pk]))
        self.assertNotContains(resp, reverse('measurement_edit', args=[m.pk]))
        self.client.post(reverse('measurement_delete', args=[m.pk]))
        self.assertFalse(Measurement.objects.filter(pk=m.pk).exists())

    def test_other_users_reading_is_404(self):
        m = self._m(Measurement.MANUAL, user=self.other)
        for name in ('app_reading', 'app_reading_edit', 'app_reading_delete', 'measurement_edit', 'measurement_delete'):
            self.assertEqual(self.client.get(reverse(name, args=[m.pk])).status_code, 404, name)
        self.client.post(reverse('app_reading_delete', args=[m.pk]))
        self.assertTrue(Measurement.objects.filter(pk=m.pk).exists())

    def test_import_marks_source(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        csv = b'date,weight_kg,body_fat_pct\n2026-01-01T07:00:00+00:00,80.0,\n'
        f = SimpleUploadedFile('d.csv', csv, content_type='text/csv')
        self.client.post(reverse('measurement_import'), {'scale': self.scale.pk, 'format': 'auto', 'file': f})
        self.assertEqual(Measurement.objects.get().source, Measurement.IMPORT)



class GuestClaimTest(TestCase):

    def setUp(self):
        from .models import GuestDismissal
        from . import guests
        self.guests = guests
        self.Dismissal = GuestDismissal
        self.owner = make_user(username='owner')
        self.user = make_user()
        self.other = make_user(username='other')
        self.scale = make_scale(self.owner)
        for u in (self.user, self.other):
            self.scale.users.add(make_profile(u))
        self.scale.members_can_claim = True
        self.scale.save()
        # self.user weighs about 80 kg, other about 60 kg.
        for i in range(10):
            Measurement.objects.create(user=self.user, scale=self.scale,
                                       when=utcnow() - timedelta(days=10 - i), weight=80000)
            Measurement.objects.create(user=self.other, scale=self.scale,
                                       when=utcnow() - timedelta(days=10 - i), weight=60000)
        self.guest = Measurement.objects.create(user=None, scale=self.scale,
                                                when=utcnow() - timedelta(minutes=5), weight=80500)
        self.client.force_login(self.user)

    def _claim(self, action, m=None, nxt='/app/'):
        return self.client.post(reverse('guest_claim', args=[(m or self.guest).pk]),
                                {'action': action, 'next': nxt})

    def test_prompt_only_for_close_user(self):
        self.assertContains(self.client.get(reverse('app')), 'Was this your weigh-in?')
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(reverse('app')), 'Was this your weigh-in?')

    def test_prompt_needs_recent_reading(self):
        self.guest.when = utcnow() - timedelta(hours=2)
        self.guest.save()
        self.assertNotContains(self.client.get(reverse('app')), 'Was this your weigh-in?')

    def test_prompt_needs_claims_allowed(self):
        self.scale.members_can_claim = False
        self.scale.save()
        self.assertNotContains(self.client.get(reverse('app')), 'Was this your weigh-in?')
        self.assertEqual(self._claim('claim').status_code, 302)
        self.guest.refresh_from_db()
        self.assertIsNone(self.guest.user)

    def test_owner_can_always_claim(self):
        self.scale.members_can_claim = False
        self.scale.save()
        self.client.force_login(self.owner)
        self._claim('claim')
        self.guest.refresh_from_db()
        self.assertEqual(self.guest.user, self.owner)

    def test_staff_app_actions_are_always_for_the_signed_in_user(self):
        self.owner.is_staff = True
        self.owner.save(update_fields=['is_staff'])
        self.client.force_login(self.owner)
        url = reverse('guest_claim', args=[self.guest.pk])
        self.client.post(url, {'action': 'claim', 'user': self.other.pk})
        self.guest.refresh_from_db()
        self.assertEqual(self.guest.user, self.owner)

        other_reading = Measurement.objects.filter(user=self.other).first()
        self.assertEqual(self._claim('unclaim', m=other_reading).status_code, 404)
        self.assertEqual(self.client.post(reverse('app_reading_disown',
                                                   args=[other_reading.pk])).status_code, 404)
        other_reading.refresh_from_db()
        self.assertEqual(other_reading.user, self.other)
        self._claim('unclaim')
        self.guest.refresh_from_db()
        self.assertIsNone(self.guest.user_id)

    def test_claim_first_wins(self):
        resp = self.client.post(reverse('guest_claim', args=[self.guest.pk]),
                                {'action': 'claim', 'next': '/app/'}, follow=True)
        self.assertContains(resp, 'Added to your weigh-ins')
        self.guest.refresh_from_db()
        self.assertEqual(self.guest.user, self.user)
        self.client.force_login(self.other)
        resp = self.client.post(reverse('guest_claim', args=[self.guest.pk]),
                                {'action': 'claim', 'next': '/app/'}, follow=True)
        self.assertContains(resp, 'no longer available')
        self.guest.refresh_from_db()
        self.assertEqual(self.guest.user, self.user)

    def test_not_me_stops_asking(self):
        self._claim('dismiss')
        self.assertNotContains(self.client.get(reverse('app')), 'Was this your weigh-in?')
        self.assertNotContains(self.client.get(reverse('app_guests')), '80.5')
        self.guest.refresh_from_db()
        self.assertIsNone(self.guest.user)

    def test_guest_list_puts_close_readings_first(self):
        far = Measurement.objects.create(user=None, scale=self.scale, when=utcnow(), weight=95000)
        html = self.client.get(reverse('app_guests')).content.decode()
        self.assertLess(html.index('80.5'), html.index('95.0'))
        self.assertIn('class="is-far"', html)

    def test_guest_list_and_link(self):
        self.assertContains(self.client.get(reverse('app_history')), '1 guest weigh-in you can claim')
        resp = self.client.get(reverse('app_guests'))
        self.assertContains(resp, '80.5')
        self.assertContains(resp, 'from your trend')

    def test_not_mine_moves_scale_reading_to_guest_with_undo(self):
        mine = Measurement.objects.filter(user=self.user).latest('when')
        resp = self.client.get(reverse('app_reading_disown', args=[mine.pk]))
        self.assertContains(resp, 'Move this weigh-in to Guest?')
        resp = self.client.post(reverse('app_reading_disown', args=[mine.pk]), follow=True)
        self.assertContains(resp, 'Moved to Guest')
        mine.refresh_from_db()
        self.assertIsNone(mine.user)
        # Undo takes it back.
        self._claim('reclaim', m=mine)
        mine.refresh_from_db()
        self.assertEqual(mine.user, self.user)

    def test_not_mine_only_for_scale_readings(self):
        manual = Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow(),
                                            weight=80000, source=Measurement.MANUAL)
        self.assertEqual(self.client.get(reverse('app_reading_disown', args=[manual.pk])).status_code, 404)

    def test_reclaim_needs_own_disown(self):
        resp = self._claim('reclaim')
        self.assertEqual(resp.status_code, 404)
        self.guest.refresh_from_db()
        self.assertIsNone(self.guest.user)

    def test_detail_offers_not_mine_for_scale(self):
        mine = Measurement.objects.filter(user=self.user).latest('when')
        resp = self.client.get(reverse('app_reading', args=[mine.pk]))
        self.assertContains(resp, 'Not my weigh-in')
        self.assertNotContains(resp, 'Delete weigh-in')

    def test_staff_can_delete_guests(self):
        self.owner.is_staff = True
        self.owner.save()
        self.client.force_login(self.owner)
        resp = self.client.post(reverse('guest_measurements'), {'measurement': [self.guest.pk], 'action': 'delete'})
        self.assertContains(resp, 'You cannot undo this.')
        self.assertTrue(Measurement.objects.filter(pk=self.guest.pk).exists())
        resp = self.client.post(reverse('guest_measurements'),
                                {'measurement': [self.guest.pk], 'action': 'delete-confirmed'}, follow=True)
        self.assertContains(resp, 'Deleted 1 guest weigh-in.')
        self.assertFalse(Measurement.objects.filter(pk=self.guest.pk).exists())

    def test_not_me_can_be_undone(self):
        resp = self.client.post(reverse('guest_claim', args=[self.guest.pk]),
                                {'action': 'dismiss', 'next': '/app/'}, follow=True)
        self.assertContains(resp, 'Hidden:')
        self.assertContains(resp, 'value="undismiss"')
        self._claim('undismiss')
        self.assertContains(self.client.get(reverse('app')), 'Was this your weigh-in?')

    def test_claim_can_be_undone(self):
        resp = self.client.post(reverse('guest_claim', args=[self.guest.pk]),
                                {'action': 'claim', 'next': '/app/'}, follow=True)
        self.assertContains(resp, 'value="unclaim"')
        self._claim('unclaim')
        self.guest.refresh_from_db()
        self.assertIsNone(self.guest.user)
        # It is not hidden, so the prompt can ask again.
        self.assertContains(self.client.get(reverse('app')), 'Was this your weigh-in?')

    def test_not_me_does_not_allow_reclaim(self):
        self._claim('dismiss')
        self.scale.members_can_claim = False
        self.scale.save()
        self.assertEqual(self._claim('reclaim').status_code, 404)
        self.guest.refresh_from_db()
        self.assertIsNone(self.guest.user)

    def test_unclaim_only_own_scale_reading(self):
        other_reading = Measurement.objects.filter(user=self.other).first()
        self.assertEqual(self._claim('unclaim', m=other_reading).status_code, 404)
        other_reading.refresh_from_db()
        self.assertEqual(other_reading.user, self.other)

    def test_scale_setting_saves_claim_switch(self):
        self.scale.members_can_claim = False
        self.scale.save()
        self.client.force_login(self.owner)
        self.client.post(reverse('scale_edit', args=[self.scale.pk]),
                         {'unit': self.scale.unit, 'members_can_claim': 'on'})
        self.scale.refresh_from_db()
        self.assertTrue(self.scale.members_can_claim)


class LiveUpdateTest(TestCase):

    def setUp(self):
        self.user = make_user()
        self.scale = make_scale(self.user)
        self.client.force_login(self.user)
        self.url = reverse('app_live')

    def _stamp(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Cache-Control'], 'no-store')
        self.last = resp.json()['last']
        return resp.json()['stamp']

    def test_last_changes_only_with_a_new_newest_reading(self):
        Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow() - timedelta(days=1), weight=70000)
        self._stamp()
        first = self.last
        old = Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow() - timedelta(days=5),
                                         weight=71000)
        self._stamp()
        self.assertEqual(first, self.last)
        new = Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow(), weight=69000)
        self._stamp()
        self.assertEqual(self.last, new.pk)
        self.assertContains(self.client.get(reverse('app')), f'data-live-last="{new.pk}"')

    def test_requires_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_page_embeds_the_same_stamp(self):
        stamp = self._stamp()
        for name in ('app', 'app_history'):
            self.assertContains(self.client.get(reverse(name)), f'data-live-stamp="{stamp}"')

    def test_stamp_changes_on_new_edited_and_deleted_reading(self):
        s0 = self._stamp()
        m = Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow() - timedelta(days=3),
                                       weight=70000, source=Measurement.MANUAL)
        s1 = self._stamp()
        self.assertNotEqual(s0, s1)
        Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow(), weight=70500)
        s2 = self._stamp()
        self.assertNotEqual(s1, s2)
        # Editing an older reading changes it too.
        m.weight = 69000
        m.save()
        s3 = self._stamp()
        self.assertNotEqual(s2, s3)
        m.delete()
        self.assertNotEqual(s3, self._stamp())

    def test_stamp_is_stable_without_changes(self):
        Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow(), weight=70000)
        self.assertEqual(self._stamp(), self._stamp())

    def test_stamp_changes_when_a_guest_prompt_appears(self):
        Measurement.objects.create(user=self.user, scale=self.scale, when=utcnow() - timedelta(days=2), weight=70000)
        s0 = self._stamp()
        Measurement.objects.create(user=None, scale=self.scale, when=utcnow(), weight=70300)
        self.assertNotEqual(s0, self._stamp())

    def test_other_users_readings_do_not_change_it(self):
        other = make_user(username='other')
        s0 = self._stamp()
        Measurement.objects.create(user=other, scale=self.scale, when=utcnow(), weight=60000)
        self.assertEqual(s0, self._stamp())


class TemplateHygieneTest(TestCase):

    def test_no_template_comment_leaks(self):
        user = make_user()
        scale = make_scale(user)
        g = Measurement.objects.create(user=None, scale=scale, when=utcnow(), weight=70000)
        self.client.force_login(user)
        resp = self.client.post(reverse('guest_claim', args=[g.pk]), {'action': 'claim', 'next': '/app/'}, follow=True)
        for name in ('app', 'app_history', 'app_settings', 'app_guests', 'index', 'measurement_list'):
            html = self.client.get(reverse(name)).content.decode()
            self.assertNotIn('{#', html, name)
            self.assertNotIn('{%', html, name)
        self.assertNotIn('{#', resp.content.decode())
