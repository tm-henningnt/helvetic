# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

Helvetic is a Django app that replaces the FitBit Aria scale's cloud service. It intercepts scale communication (requires local DNS spoofing to redirect `aria.fitbit.com` and `www.fitbit.com` for the scale) and stores weight/body-fat measurements locally. Implements the FitBit Aria protocol v3 (binary, CRC-16-CCITT/xmodem).

## Development Rules

- **Tests are part of done.** Every feature implementation must include tests. Write them in the same step, run them before shipping. Never ship a feature and add tests later.
- Always use the `env/` virtualenv — never system Python.

## Commands

All Django commands run from `helv_test/` using the venv:

```bash
# First-time setup
python3 -m venv env
env/bin/pip install -r requirements.txt

# Run the server (must be on port 80 for the scale to reach it)
cd helv_test
PYTHONPATH=.. ../env/bin/python manage.py runserver 0.0.0.0:80

# Database / admin
PYTHONPATH=.. ../env/bin/python manage.py migrate
PYTHONPATH=.. ../env/bin/python manage.py createsuperuser

# Tests
PYTHONPATH=.. ../env/bin/python manage.py test helvetic
```

Test server (lightweight stand-in for the FitBit cloud API — point a real Aria scale at it via DNS spoof to observe raw protocol traffic):
```bash
# Must listen on port 80 so the scale can reach it
# e.g.: env/bin/python testserver/testserver.py 0.0.0.0 80
# or via Docker:
docker build -t helvetictest testserver/
docker run -p 80:8000 -it helvetictest
```

Decoded measurements are logged to stdout. The HTTP root reports availability.

Scale client (Aria scale simulator — sends one upload to validate DNS spoof end-to-end; scale must exist in DB):
```bash
env/bin/python testserver/scaleclient.py --mac AABBCCDDEEFF --auth <32-hex> --weight 80000
# Override target (skip DNS spoof):
env/bin/python testserver/scaleclient.py --host localhost --port 8000 --mac ... --auth ...
```

## Deployment / DNS Spoofing

For setup, re-pairing, missing profiles or missing uploads, check the scale’s DNS for both `aria.fitbit.com` and `www.fitbit.com`. Both names should reach the private HTTP frontend on port 80. Use the device-scoped DNS and proxy configuration in [Docker on Synology](README.md#docker-on-synology).

### nginx reverse proxy (recommended over running Django on port 80 directly)

```nginx
server {
    listen 80;
    server_name aria.fitbit.com www.fitbit.com;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
}
```

Then run Django on the default port 8000 without root.

## Architecture

### Request Flow

Scale → DNS spoof → `POST /scale/upload` (aria.fitbit.com) → `ScaleUploadView`

The scale sends binary-packed structs; responses are also binary. See `protocol.md` for the full wire format.

### Key Components

**`helvetic/views/aria_api.py`** — Scale-facing API endpoints:
- `ScaleUploadView` — receives measurements, returns user profiles/preferences. Atomic transaction. CSRF-exempt.
- `ScaleRegisterView` — handles device registration flow
- `ScaleValidateView` — validates auth tokens during setup

**`helvetic/models.py`** — Core models:
- `Scale` — hardware record (MAC, SSID, firmware, auth_code, owner, users M2M)
- `UserProfile` — body data for BMI calculations (height, DOB, gender)
- `Measurement` — weight (grams) + body fat (%) per user per scale
- `AuthorisationToken` — 1-hour expiring tokens for device pairing
- `DeviceObservation` records device observation fingerprints for retry handling. `ProfileSync` records when the server last returned each profile to a scale.

**`helvetic/views/webui.py`** — Human-facing views (all login-required): index, scale settings and measurement import/export. Registration screens live in `helvetic/views/registration.py`.

**`testserver/testserver.py`** — Standalone Python 3 WSGI server implementing the same FitBit cloud API as Helvetic. Useful for protocol exploration: point a real Aria scale at it (via DNS spoof) to observe decoded measurements without the full Django stack. Logs to stdout; status page at `/`. Configurable via env vars (`HEL_USER`, `HEL_HEIGHT`, etc.).

### Protocol Notes

- Binary format, little-endian structs, CRC-16-CCITT (xmodem) validation
- Version 3 uses `binascii.crc_hqx(data, 0)` for checksums
- `protocol.md` documents the full message structures
- Auth: scale's `auth_code` (base16) checked on every upload; tokens expire after 1 hour

### Settings

`helv_test/helv_test/settings.py` — SQLite3. Set `HELVETIC_DEBUG=1` to enable debug mode. The `helvetic` app is in `INSTALLED_APPS`. Static files served from `helvetic/static/`.
