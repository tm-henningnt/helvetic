# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
aria_api.py - implements handlers which are for the Aria to talk to helvetic.
"""
from __future__ import absolute_import

from hashlib import sha256
from base64 import b16encode
from binascii import crc_hqx
from secrets import compare_digest
from datetime import timedelta
from decimal import Decimal
from django.db import transaction
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseBadRequest
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import View
from string import hexdigits
import struct
from time import time

from ..models import AuthorisationToken, DeviceObservation, Measurement, ProfileSync, Scale, utcnow


class ScaleValidateView(View):
  def get(self, request):
    # Context: https://github.com/micolous/helvetic/issues/1
    #
    # Sometimes the scale is trying to verify that it authenticated with the
    # correct token. We don't really care about these requests (it is handled
    # by /scale/register aka ScaleRegisterView), so we can just always return
    # "T" (OK).
    #
    # The real service returns "F" on error.
    return HttpResponse('T')


class ScaleRegisterView(View):
	http_method_names = ["get"]

	@transaction.atomic
	def get(self, request):
		if 'serialNumber' not in request.GET:
			return HttpResponseBadRequest('serialNumber missing')
		if 'token' not in request.GET:
			return HttpResponseBadRequest('token missing')
		if 'ssid' not in request.GET:
			return HttpResponseBadRequest('ssid missing')

		serial = request.GET['serialNumber'].upper()
		token = request.GET['token']
		ssid = request.GET['ssid']
		
		if len(serial) != 12:
			return HttpResponseBadRequest('serialNumber must be 12 bytes')
		if any(((x not in hexdigits) for x in serial)):
			return HttpResponseBadRequest('serial must only contain hex')

		if not ssid or len(ssid) > Scale._meta.get_field("ssid").max_length:
			return HttpResponseBadRequest("Invalid SSID")

		auth_token = AuthorisationToken.lookup_token(token)
		if auth_token is None or not auth_token.user.has_perm("helvetic.add_scale") or not auth_token.user.is_active:
			return HttpResponseForbidden("Bad auth token")

		try:
			scale, _ = Scale.objects.get_or_create(hw_address=serial, defaults={
				"ssid": ssid,
				"owner": auth_token.user,
			})
		except Scale.MultipleObjectsReturned:
			return HttpResponse(status=409)
		if scale.owner_id != auth_token.user_id:
			return HttpResponse(status=409)
		scale.ssid = ssid
		scale.registered_at = utcnow()
		scale.last_registration_id = auth_token.pk
		scale.save(update_fields=["ssid", "registered_at", "last_registration_id"])
		auth_token.delete()
		return HttpResponse("")


class ScaleUploadView(View):
	@method_decorator(csrf_exempt)
	def dispatch(self, *args, **kwargs):
		return super(ScaleUploadView, self).dispatch(*args, **kwargs)

	def post(self, request):
		# A v3 upload has a 46-byte header, up to 17 readings and a 2-byte CRC.
		max_size = 48 + 17 * 32
		body = request.read(max_size + 1)
		if not 48 <= len(body) <= max_size:
			return HttpResponseBadRequest("Invalid upload size")

		proto_ver, battery_pc, mac, auth_code, fw_ver, _, scale_now, count = (
			struct.unpack_from("<LL6s16sLLLL", body)
		)
		if proto_ver != 3 or battery_pc > 100:
			return HttpResponseBadRequest("Invalid protocol version or battery percentage")
		if len(body) != 48 + count * 32:
			return HttpResponseBadRequest("Invalid measurement count")
		if crc_hqx(body[:-2], 0) != struct.unpack_from("<H", body, len(body) - 2)[0]:
			return HttpResponseBadRequest("Invalid upload checksum")
		readings = list(struct.iter_unpack("<8L", body[46:-2]))
		if any(weight > 2147483647 or fat > 100000
		       for _, _, weight, _, _, fat, _, _ in readings):
			return HttpResponseBadRequest("Invalid weight or body fat")

		return self.record_upload(mac, auth_code, battery_pc, fw_ver, scale_now, readings)

	@transaction.atomic
	def record_upload(self, mac, auth_code, battery_pc, fw_ver, scale_now, readings):
		mac, auth_code = [b16encode(value).decode("ascii") for value in (mac, auth_code)]
		try:
			scale = Scale.objects.get(hw_address=mac)
		except Scale.DoesNotExist:
			return HttpResponseBadRequest("Unknown scale")
		except Scale.MultipleObjectsReturned:
			return HttpResponse(status=409)
		if scale.auth_code and not compare_digest(scale.auth_code, auth_code):
			return HttpResponseForbidden("Invalid auth code")

		scale.auth_code = auth_code
		scale.battery_percent = battery_pc
		scale.fw_version = fw_ver
		now = utcnow()
		scale.last_seen = now

		scale_users = list(scale.response_profiles())
		user_ids = {profile.user_id for profile in scale_users}
		new_measurements = []
		for reading in readings:
			# Fingerprint the device record before clock correction or user assignment.
			fingerprint = sha256(struct.pack("<8L", *reading)).hexdigest()
			_, created = DeviceObservation.objects.get_or_create(scale=scale, fingerprint=fingerprint)
			if not created:
				continue
			_, _, weight, ts, uid, fat, _, _ = reading
			new_measurements.append(Measurement(
				user_id=uid if uid in user_ids else None,
				scale=scale,
				when=now - timedelta(seconds=scale_now - ts),
				weight=weight,
				# The scale sends 0 when it cannot measure body fat.
				body_fat=Decimal(fat) / 1000 if fat else None,
			))
		device_fields = ["auth_code", "battery_percent", "fw_version", "last_seen"]
		if new_measurements:
			Measurement.objects.bulk_create(new_measurements)
			scale.last_reading_received_at = now
			device_fields.append("last_reading_received_at")
		scale.save(update_fields=device_fields)

		response = struct.pack('<LBBBL',
			int(time()), # Fill with current time, to account for processing delay
			scale.unit,
			0x32, # status = configured
			0x01, # unknown
			len(scale_users)
		)
		
		# Insert user info
		for profile in scale_users:
			last_weight = min_var = max_var = 0
			last_measurement = profile.latest_measurement()
			if last_measurement is not None:
				last_weight = ((last_measurement.weight) // 1000) * 1000
				min_var = last_weight - 4000
				if min_var < 0:
					min_var = 0
				max_var = last_weight + 4000
			response += struct.pack('<L16x20sLLLBLLLLLL',
				profile.user.id,
				profile.short_name_formatted().encode('ascii', errors='replace'),
				min_var,
				max_var,
				max(profile.age(), 0),
				profile.gender,
				profile.height,

				0, # some weight
				0, # body fat
				0, # covariance
				0, # another weight
				0, # timestamp
			)

		response = response + struct.pack('<LLL',
			0, # always 0
			3, # update status: no
			0, # unknown
		)

		trailer = 0x19 + (len(scale_users) * 0x4d)
		response = response + struct.pack('<HH',
			crc_hqx(response, 0), # checksum
			trailer, 
		)

		ProfileSync.objects.bulk_create(
			[ProfileSync(scale=scale, profile=profile, last_sent=now) for profile in scale_users],
			update_conflicts=True, update_fields=["last_sent"], unique_fields=["scale", "profile"],
		)
		hr = HttpResponse(response, content_type='application/octet-stream')
		# Content-Length is a required element
		hr['Content-Length'] = str(len(response))
		return hr

