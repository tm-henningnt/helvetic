#!/usr/bin/env python3

from wsgiref.simple_server import WSGIRequestHandler, make_server
from binascii import crc_hqx
from time import time
from datetime import datetime
import struct
from os import environ
from sys import argv

# user details
GENDERS = {'f': 0, 'm': 2}

name = environ.get('HEL_USER', 'EXAMPLE')
min_tolerance = int(environ.get('HEL_MIN_TOLERANCE', 89000)) # grams
max_tolerance = int(environ.get('HEL_MAX_TOLERANCE', 97000)) # grams
age = datetime.now().year - int(environ.get('HEL_BIRTHYEAR', 1970)) # birthyear
gender = GENDERS.get(environ.get('HEL_GENDER', '')[:1].lower(), 0x34)
height = int(environ.get('HEL_HEIGHT', 1900)) # millimetres

name = name[:20].upper().ljust(20)
age = 1 if age < 1 else age

def get_config():
	return 'name: %s\ntolerance: %d - %d grams\nage: %d years\ngender: 0x%02x\nheight: %d millimetres' % (
		name, min_tolerance, max_tolerance, age, gender, height)


def upload(body):
	if not 48 <= len(body) <= 48 + 17 * 32:
		raise ValueError('Invalid upload size')
	version, battery, _, _, firmware, _, _, count = struct.unpack_from('<LL6s16sLLLL', body)
	checksum, = struct.unpack_from('<H', body, len(body) - 2)
	if version != 3 or len(body) != 48 + count * 32 or crc_hqx(body[:-2], 0) != checksum:
		raise ValueError('Invalid upload')
	print('Upload: firmware %d, battery %d%%, %d readings' % (firmware, battery, count))
	for _, _, weight, ts, uid, fat, _, _ in struct.iter_unpack('<8L', body[46:-2]):
		print('user %d, %.3f kg, %.3f%%, timestamp %d' % (uid, weight / 1000, fat / 1000, ts))

	d = struct.pack('<LBBBLL16x20sLLLBLLLLLLLLL',
		int(time()), # timestamp

		0x02, # units, 0x02 = KG
		0x32, # status (configured)
		0x01, # unknown
		1, # user count
		
		1, # userid = 1
		#'ABC' + (' '*17), # Initials of user
		name.encode("ascii", errors="replace"),
		
		min_tolerance, # min tolerance (weight, g)
		max_tolerance, # max tolerance (weight, g)
		
		age,   # age, years
		gender, # gender, male=0x02, female=0x00, unknown=0x34
		height, # height, mm
		
		0,    # some weight
		0,    # body fat
		0,    # covariance
		0,    # some other weight
		0,    # timestamp
		
		0,    # unknown
		3,    # unknown (always 3)
		0,    # unknown
	)

	return struct.pack('<100sHH',
		d,
		crc_hqx(d, 0), # checksum
		(0x19 + (1 * 0x4d)), # size of message
	)


def application(environ, start_response):
	method, path = environ['REQUEST_METHOD'], environ['PATH_INFO']
	status, content_type = '200 OK', 'text/plain'
	if method == 'GET' and path == '/scale/register':
		body = b''
	elif method == 'GET' and path == '/scale/validate':
		body = b'T'
	elif method == 'GET' and path == '/':
		body = b'Helvetic diagnostic server is running. Readings are available in the local console.\n'
	elif method == 'POST' and path == '/scale/upload':
		try:
			size = int(environ.get('CONTENT_LENGTH') or 0)
			if not 48 <= size <= 48 + 17 * 32:
				raise ValueError('Invalid upload size')
			body = upload(environ['wsgi.input'].read(size))
			content_type = 'application/octet-stream'
		except ValueError:
			status, body = '400 Bad Request', b'Invalid Aria upload'
	else:
		status, body = '404 Not Found', b''
	start_response(status, [('Content-Type', content_type), ('Content-Length', str(len(body)))])
	return [body]


class DiagnosticRequestHandler(WSGIRequestHandler):
	def log_request(self, code='-', size='-'):
		# Registration query strings contain pairing credentials.
		self.log_message('%s %s %s', self.command, self.path.partition('?')[0], code)


if __name__ == '__main__':
	print(get_config())
	with make_server(argv[1], int(argv[2]), application, handler_class=DiagnosticRequestHandler) as server:
		server.serve_forever()
