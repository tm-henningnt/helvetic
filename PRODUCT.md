# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

The primary users are the owner and the members of one household. The owner is the only administrator. The owner installs Helvetic, registers the scale, and creates an account for each household member.

A household member steps on the Aria scale, then opens the web UI on a phone. The member checks the latest reading and the weight trend over weeks and months.

Helvetic is built for one household. The code is public on GitHub, with a website in `site/` for other Aria owners who want to run it. It is shared as is, without support.

## Product Purpose

Helvetic replaces the Fitbit cloud service for the original Wi-Fi Aria scale. The scale uploads each measurement to Helvetic on the home network. Helvetic stores the weight and body fat in a local SQLite database.

Success means that each household member sees their own latest reading and trend on a phone, with no Fitbit account and no cloud service.

## Positioning

Helvetic keeps an unsupported Aria scale in use. It implements the Aria protocol v3 and answers the scale with the user profiles that the scale shows on its display. All data stays on hardware that the owner controls.

## Operating Context

- The server runs in Docker on the owner's Synology NAS, behind a reverse proxy on a private LAN.
- The browser UI uses a separate HTTPS hostname. The scale uses cleartext HTTP on port 80 through a DNS redirect of `aria.fitbit.com` and `www.fitbit.com`.
- Household members use the UI on a phone, shortly after a weighing.
- The owner uses the UI for setup and administration: scale registration, scale settings, user accounts, and CSV import and export.

## Capabilities and Constraints

Capabilities:

- Receive measurements from the scale and return user profiles and preferences.
- Register a scale through a curl command to the scale's temporary access point, then poll the registration status in the browser.
- Store a profile for each user: height, date of birth, gender, and a short name for the scale display.
- Assign users to a scale and set the scale display unit (kg, lbs, or stones).
- Show the measurement history as a paginated list and as a server-drawn trend chart with goal forecasts.
- Let each user add weigh-ins by hand in the phone app.
- Export CSV in the Helvetic format. Import CSV from Helvetic exports and Fitbit weight exports.
- Let staff users create, list, and deactivate accounts.
- Store readings from unassigned user IDs as guest measurements.
- Let staff users assign guest measurements to a profile.
- Let each user set a display name for the phone app.
- Let each user set one goal per metric (weight, body fat, BMI), each with an optional target date. The phone app projects each goal from the trend of the last 28 days.

Constraints:

- The only fixed technical requirement: Helvetic must continue to run in the owner's Docker deployment.
- Weight is stored in grams. Height is stored in millimetres. The web UI shows kg and cm.
- Google Fit integration is out of scope.
- The phone app is a tracker. It shows readings, the trend, and goal projections. It has no coaching, streaks, food logs, or other health-app features.
- The web UI uses self-hosted CSS and no CDN. It has no front-end build step.

## Brand Commitments

The project is called Helvetic, and the repository, the Django app, and the Docker image use `helvetic`. The web UI and the phone app show the name `optim`, written in lowercase. The name continues a font joke: the Aria scale is Arial without the last letter, helvetic is Helvetica without the last letter, and optim is Optima without the last letter. Optima is the typeface known for balance, and the name also points at goals. The home-screen icon is the generated scale-and-trend icon set in `helvetic/static/helvetic/app/icon-*.png`. DESIGN.md holds the palette. The README shows screenshots of the web UI in `docs/screenshots/`.

## Evidence on Hand

- `protocol.md` documents the Aria wire format. The project tested it on firmware 35.
- `README.md` documents the Synology deployment.
- No screenshots, user feedback, or usage data exist. Do not invent them.
- Aria 2 and Aria Air compatibility is not verified. Do not claim it.

## Product Principles

1. Put the phone check first. The latest reading and the trend are the main content for a household member.
2. Keep each member's data private to that member. Only the owner manages accounts and scales.
3. Keep all data local. Add no feature that sends data to an external service.
4. Keep the Docker deployment working. A UI change must not add a requirement that the NAS container cannot meet.
