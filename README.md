<p align="center">
  <img src="docs/screenshots/banner.webp" alt="helvetic — your Fitbit Aria scale, without the Fitbit cloud. Self-hosted, with the optim web and phone app." width="100%">
</p>

<p align="center">
  <a href="https://tm-henningnt.github.io/helvetic/">Website</a> ·
  <a href="#features">Features</a> ·
  <a href="#screenshots">Screenshots</a> ·
  <a href="#docker-on-synology">Docker on Synology</a> ·
  <a href="#local-development">Local development</a> ·
  <a href="#registering-a-scale">Registering a scale</a>
</p>

# helvetic

*helvetic* replaces the FitBit cloud service for the Aria Wi-Fi Smart Scale. It intercepts the scale's HTTP traffic locally, stores weight and body-fat measurements in a SQLite database, and provides a web UI for viewing data, managing users, and exporting/importing history.

The web UI and the phone app have their own name, *optim*. The name continues the font joke: the Aria scale is Arial without the last letter, helvetic is Helvetica without the last letter, and optim is Optima without the last letter. The repository, the Django app, and the Docker image keep the name `helvetic`.

The project website is at <https://tm-henningnt.github.io/helvetic/>. It also credits the people whose work helvetic builds on.

The server implements the original Wi-Fi Aria protocol v3. The project protocol notes record testing on firmware 35. Aria 2 and Aria Air compatibility has not been verified.

---

## Features

- **Scale integration** — receives measurements from the Aria, responds with user profiles and preferences
- **Device registration** — full WiFi setup flow with curl-based AP configuration and browser-based status polling
- **User profiles** — height, DOB, gender (used for BMI/body-fat calculations), and a display name for the app
- **Scale configuration** — assign users to a scale, choose display unit (kg / lbs / stones)
- **Weigh-in history** — a list with the trend per weigh-in and the source of each weigh-in (scale, manual, or imported), and a trend chart with goal forecasts
- **Phone app** — `/app/` shows the latest weigh-in, a smoothed weight trend, goals, and the history; add it to the iPhone home screen
- **Live updates** — a new weigh-in shows in the open app within about a minute, with the trend and the projections
- **Goals** — one goal each for weight, body fat, and BMI, with a projected date and month-end projections
- **Manual weigh-ins** — add, edit, and delete weigh-ins by hand
- **Guest weigh-ins** — staff can assign guest weigh-ins to active accounts, and eligible scale users can claim their own in the app
- **Scale status** — warnings for a low battery or a scale that has stopped uploading, which each user can snooze or turn off
- **CSV export** — download your data in helvetic format (`date`, `weight_kg`, `body_fat_pct`)
- **CSV import** — import history from helvetic exports or Fitbit weight exports (kg or lbs); duplicates skipped automatically
- **User management** — staff can create accounts, set profile names, reset member passwords, and deactivate or reactivate members

---

## Screenshots

The screenshots show synthetic demo data. The phone and Overview pictures follow your GitHub theme (light or dark).

### The phone app

Today, Weigh-ins, a weigh-in, and Profile.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/phone-dark.webp">
  <img src="docs/screenshots/phone-light.webp" alt="optim phone app: Today with the trend chart and goals, the Weigh-ins list, a manual weigh-in, and Profile with goals">
</picture>

### Features at work

The "Was this your weigh-in?" prompt and two scale warnings, the guest weigh-ins you can claim, the scale status on Profile, and a manual weigh-in.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/phone-features-dark.webp">
  <img src="docs/screenshots/phone-features-light.webp" alt="optim phone app: a guest weigh-in prompt with battery and upload warnings, the guest weigh-ins list, the Scales list with warning settings, and the Add weigh-in form">
</picture>

### The desktop pages

The Overview, with the trend, the goal forecast, devices, and the household.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/desktop-overview-dark.webp">
  <img src="docs/screenshots/desktop-overview.webp" alt="optim desktop Overview">
</picture>

<p>
  <img src="docs/screenshots/desktop-weighins.webp" alt="optim desktop Weigh-ins list with the source of each weigh-in" width="49%">
  <img src="docs/screenshots/desktop-graph.webp" alt="optim desktop trend graph with the goal forecast" width="49%">
</p>

### Sign-in

<p>
  <img src="docs/screenshots/phone-sign-in.webp" alt="optim sign-in on the phone" width="24%">
  <img src="docs/screenshots/desktop-sign-in.webp" alt="optim sign-in on the desktop" width="73%">
</p>

---

## Docker on Synology

Use DSM Container Manager and a private LAN. The Aria sends HTTP on port 80. Keep the browser UI on a separate HTTPS hostname.

1. Build an image for the NAS CPU from the repo. Use `linux/amd64` for x86-64 or `linux/arm64` for ARM64.

   ```sh
   docker buildx build --platform linux/amd64 --load -t helvetic:local .
   docker image save -o helvetic-image.tar helvetic:local
   ```

2. Import the tar from **Container Manager → Image → Add → Add from file**. Create a project using `compose.yaml` with the following variable in the project’s `.env` file. Substitute the hostname that your browser will use. The image tag defaults to `helvetic:local`. For a prebuilt archive tagged `helvetic:amd64` or `helvetic:arm64`, set `HELVETIC_IMAGE` to that exact tag.

   ```dotenv
   HELVETIC_UI_HOST=helvetic.example.lan
   HELVETIC_TIME_ZONE=Europe/Oslo
   ```

   `HELVETIC_TIME_ZONE` is optional. It sets the IANA time zone for the times in the web UI. The default is `UTC`.

3. Point your trusted reverse proxy at `http://127.0.0.1:18080`. Keep this backend port unreachable from the LAN, including on older Docker engines. Preserve the incoming `Host` header (or set it to the exact rule hostname) and overwrite `X-Forwarded-Proto` with the frontend scheme. Apply these rules.

   | Frontend | Proxy policy |
   |---|---|
   | Browser hostname, HTTPS | Use a certificate trusted by your browser. Restrict access to your LAN. |
   | `aria.fitbit.com` and `www.fitbit.com`, HTTP port 80 | Limit access to the Aria or its isolated network. Forward the matching hostname. Disable access logs for device routes or omit query strings, which can contain the pairing token. |

   The backend responds to only `/scale/register`, `/scale/upload`, and `/scale/validate` on the Fitbit hostnames. If DSM already owns port 80 and cannot route the device traffic using a supported configuration, place the HTTP frontend on a separate LAN IP. Use a private link between that frontend and the backend proxy.

4. Create the first admin from the project directory on the NAS, then sign in through the HTTPS hostname.

   ```sh
   docker compose exec helvetic python manage.py createsuperuser
   ```

5. Configure DNS for the Aria. Send `aria.fitbit.com` to the HTTP frontend. The activation request documented in [protocol.md](protocol.md) uses `www.fitbit.com`, and some units also use that hostname to upload and download settings. Route `www.fitbit.com` to the same frontend **for the scale only**, using a device-scoped resolver or isolated IoT network. Keep these routes off your public internet connection. The legacy protocol transmits the pairing token, device authenticator, weight and profile data over cleartext HTTP.

The container runs as a non-root user and keeps SQLite and its generated signing key in the `helvetic_data` volume. Back up the volume with the service stopped. Reuse the same Compose project name across updates to retain the volume.

### Portainer

In the Docker environment for the NAS, import the archive via **Images → Import**. Then create a stack named `helvetic` via **Stacks → Add stack → Web editor** and paste the contents of `compose.yaml`. Set `HELVETIC_IMAGE` to the imported tag and `HELVETIC_UI_HOST` to the browser hostname in the stack environment variables. Deploy the stack and verify it is healthy. Use the same DSM proxy and scale DNS configuration described above.

## Local development

```sh
python3.13 -m venv env
env/bin/pip install -r requirements.txt
cd helv_test
PYTHONPATH=.. ../env/bin/python manage.py migrate
PYTHONPATH=.. ../env/bin/python manage.py createsuperuser
HELVETIC_DEBUG=1 PYTHONPATH=.. ../env/bin/python manage.py runserver 127.0.0.1:8000
```

## Registering a Scale

1. Sign in as the household administrator and open **My devices → Register an Aria**. Registration requires the Django permission `helvetic.add_scale`, which the superuser already has.
2. Follow the curl instructions — they give you the exact command to send to the scale's temporary AP (`192.168.240.1`).
3. After running the curl command, reconnect your computer to your home network and click **I ran the command**.
4. Set up profiles under **My profile**, or have staff set names under **Users → Edit names**. As the scale owner, open its settings to assign up to eight profiles. Pending profiles reserve a slot. Settings show missing fields and when the server last included each profile in a response. The Aria learns each assigned profile on its next successful upload after that user fills in their height and date of birth. Readings from user IDs without a complete, active, assigned profile are stored as guest measurements.

---

## Using the Web UI

| URL | What it does |
|-----|-------------|
| `/` | Dashboard |
| `/app/` | Phone app: latest weigh-in, trend, and history |
| `/app/login/` | Sign-in page for the phone app |
| `/app/history/` | Phone app: all weigh-ins |
| `/app/settings/` | Phone app: display name, goals, sign out |
| `/measurements/guests/` | Assign guest weigh-ins to an active user (staff only) |
| `/profile/` | View your profile |
| `/profile/edit/` | Set height, DOB, gender, display name |
| `/scales/` | List scales you own or are assigned to |
| `/scales/<id>/edit/` | Name a scale, set its units, and manage its profiles |
| `/scales/register/` | Register a new scale |
| `/measurements/` | Paginated measurement history |
| `/measurements/graph/` | Weight and body-fat chart |
| `/measurements/export.csv` | Download your data as CSV |
| `/measurements/import/` | Import from helvetic or Fitbit CSV |
| `/users/` | Staff account management, password resets and reactivation |
| `/app/settings/scale-profile/` | Edit your own scale profile and return to the app |
| `/app/settings/password/` or `/accounts/password_change/` | Change your own password |
| `/users/create/` | Create a user (staff only) |
| `/users/<id>/profile/` | Set a user's app display name and scale short name (staff only) |
| `/admin/` | Django admin |

### Phone app

The phone app shows the data for the signed-in user only. It shows weight in kg.

1. Open `https://<HELVETIC_UI_HOST>/app/` in Safari on the iPhone.
2. Sign in.
3. Tap **Share**, then tap **Add to Home Screen**.

The app opens without browser controls. The header and the tab bar stay in place. Only the area between them scrolls. The app has three tabs:

- **Today** shows the latest reading, the trend chart, and the goals. Use the menu in the corner of the chart to set the time range.
- **Weigh-ins** shows all readings, grouped by month. Tap **Add** to type in a reading. **Add and enter another** saves it and opens the form again with the date one day earlier, so you can enter past readings one after another.
- **Profile** lets you edit your app name, goals, scale profile, and password.

The red line is the trend. It is an exponential moving average with a 10-day time constant. The trend changes slowly, so day-to-day changes in water and food have less effect. The change figure compares the trend at the start of the range with the trend now. The grey dots are the readings from the scale. The blue bars show body fat when the scale measured it. The trend line has a break where there are no readings for more than 21 days.

### Goals

Each user can set one goal for weight (kg), one for body fat (%), and one for BMI. Each goal has an optional target date. A BMI goal needs the height in **My profile**. To remove a goal, clear its target and save.

The app projects each goal from the date and trend value of the latest observation. The slope is the least-squares slope of the trend over the last 28 days. A projection needs readings that span at least 7 days in that period.

- If the trend moves toward the target, the app shows the projected date. If the goal has a target date, it also shows how many days, weeks, or months before or after the target date that is.
- If the trend moves away from the target, or is flat, the goal is not reached. If the goal has a target date, the app shows the projected value on that date.
- If the target date is more than 1 month away, the app shows the projected value at the end of each month until the target date, and on the target date. With no target date, it shows the next 6 month-ends.

### Guest weigh-ins

The scale stores a reading as a guest reading when it cannot match the reading to an assigned profile. Staff users can assign guest readings to any active user on the web:

1. Open **Guest weigh-ins** in the navigation bar.
2. Filter by scale or date if needed, then select the readings.
3. Select the user in **Assign to**.
4. Click **Assign selected**.

---

## Development

**Run tests:**
```bash
cd helv_test
PYTHONPATH=.. ../env/bin/python manage.py test helvetic --settings=helv_test.test_settings
```

**Test server** (lightweight stand-in for the FitBit cloud API, for protocol exploration):

Point a real Aria scale at it via DNS spoof (same setup as Helvetic). It decodes and logs measurements to stdout without the full Django stack. The HTTP status page reports availability. The local console holds diagnostic measurements.

```bash
# Must listen on port 80 so the scale can reach it
env/bin/python testserver/testserver.py 0.0.0.0 80

# or via Docker:
docker build -t helvetictest testserver/
docker run -p 80:8000 -it helvetictest
```

Configure via env vars: `HEL_USER`, `HEL_HEIGHT`, `HEL_BIRTHYEAR`, `HEL_GENDER`, `HEL_MIN_TOLERANCE`, `HEL_MAX_TOLERANCE`.

**Scale client** (Aria scale simulator — validates DNS spoof end-to-end without a physical scale):

Sends one valid Aria v3 upload to `aria.fitbit.com` (or a specified host). With DNS correctly spoofed, the request reaches your local Helvetic instance. The scale must already exist in the database.

```bash
env/bin/python testserver/scaleclient.py \
    --mac AABBCCDDEEFF \
    --auth <32-hex-auth-code> \
    --weight 80000

# Override target for local testing (bypasses DNS spoof):
env/bin/python testserver/scaleclient.py \
    --host localhost --port 8000 \
    --mac AABBCCDDEEFF --auth <32-hex> --weight 80000
```

| Option | Env var | Default | Description |
|--------|---------|---------|-------------|
| `--host` | `HEL_HOST` | `aria.fitbit.com` | Target hostname |
| `--port` | `HEL_PORT` | `80` | Target port |
| `--mac` | `HEL_MAC` | *(required)* | Scale MAC, 12 hex chars, no colons |
| `--auth` | `HEL_AUTH_CODE` | *(required)* | Auth code, 32 hex chars |
| `--weight` | `HEL_WEIGHT` | `80000` | Weight in grams |
| `--user-id` | `HEL_USER_ID` | `1` | Configured Django user ID, or 0 for a guest |
| `--body-fat` | `HEL_BODY_FAT` | `0.0` | Body fat % |
| `--battery` | `HEL_BATTERY` | `80` | Battery % |
| `--firmware` | `HEL_FIRMWARE` | `0` | Firmware version |

---

## See also

- `protocol.md` — FitBit Aria protocol v3 wire format
- `firmware.md` — firmware notes
- `docs/plans/` — feature plans and implementation notes
