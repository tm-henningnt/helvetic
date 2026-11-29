---
name: optim
description: A private weight tracker for one household. A phone app and a set of desktop pages show the weight of each member as a forecast graphic.
colors:
  forecast-navy: "#13243A"
  sky-top: "#0B1830"
  sky-horizon: "#284E8C"
  button-blue: "#2B4F86"
  warm-glow: "#F08A5D"
  navy-ink: "#0B1626"
  sky-text: "#FFFFFF"
  sky-soft: "#B9C8DB"
  sky-fat: "#9CC3F5"
  sky-rule: "rgba(185, 200, 219, 0.24)"
  ground: "#FFFFFF"
  ground-tint: "#F4F8FC"
  ink: "#13243A"
  ink-soft: "#52627A"
  pale-sky-band: "#EAF2F9"
  hairline: "#E3E9F0"
  temperature-red: "#D83B2D"
  trend-fill: "rgba(216, 59, 45, 0.22)"
  reading-dot: "rgba(19, 36, 58, 0.42)"
  rain-blue: "#3D7FD9"
  rain-blue-ink: "#2F6FC4"
  field-rule: "#6B84A6"
  input-rule: "#7D8FA8"
  control-rule: "#CBD6E3"
  tab-on: "#13243A"
  error: "#B3261E"
  warn: "#8F5400"
  warn-bg: "#FFF3DF"
  warn-rule: "#F0C27A"
  focus: "#3D7FD9"
  forecast-navy-dark: "#1D3656"
  sky-top-dark: "#0A1426"
  sky-mid-dark: "#182F50"
  sky-horizon-dark: "#2B4E86"
  button-blue-dark: "#3A64A6"
  ground-dark: "#080F1A"
  ground-tint-dark: "#0D1828"
  ink-dark: "#E6EDF5"
  ink-soft-dark: "#93A3B8"
  pale-sky-band-dark: "#101C2E"
  hairline-dark: "#1C2A3F"
  temperature-red-dark: "#FF6B5E"
  trend-fill-dark: "rgba(255, 107, 94, 0.26)"
  reading-dot-dark: "rgba(230, 237, 245, 0.45)"
  rain-blue-dark: "#5B9BEF"
  fat-bar-base-dark: "#2A4F86"
  rain-blue-ink-dark: "#6EA8F2"
  field-rule-dark: "#7890B0"
  input-rule-dark: "#4F6585"
  control-rule-dark: "#2A3C57"
  tab-on-dark: "#FFFFFF"
  error-dark: "#FF8A80"
  warn-dark: "#F5BC66"
  warn-bg-dark: "#2A2526"
  warn-rule-dark: "#6B5233"
typography:
  display:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "56px"
    fontWeight: 600
    lineHeight: 0.95
    letterSpacing: "-0.04em"
    fontFeature: "tnum"
  headline:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "44px"
    fontWeight: 600
    letterSpacing: "-0.03em"
  page-title:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "30px"
    fontWeight: 650
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  title:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 650
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  figure:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    fontFeature: "tnum"
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.4
    fontFeature: "tnum"
  secondary:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
  detail:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    fontFeature: "tnum"
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 650
    letterSpacing: "0.04em"
  axis:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "11.5px"
    fontWeight: 400
    fontFeature: "tnum"
  tab:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "10.5px"
    fontWeight: 600
  mono:
    fontFamily: "ui-monospace, \"SF Mono\", Menlo, Consolas, monospace"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
rounded:
  control: "10px"
  menu: "12px"
  segment: "9px"
  menu-item: "8px"
  row-band: "6px"
  focus: "4px"
  tab-rule: "3px"
  step: "50%"
spacing:
  pad: "20px"
  row: "12px"
  stack: "10px"
  section: "28px"
  section-wide: "36px"
  bar: "36px"
  gutter-wide: "32px"
  column-gap: "56px"
  content: "400px"
  wrap: "1120px"
components:
  sky-header:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
    padding: "12px 20px 16px"
  sky-action:
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  section-label:
    textColor: "{colors.ink-soft}"
    typography: "{typography.label}"
    height: "36px"
  range-button:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  range-menu:
    backgroundColor: "{colors.ground}"
    rounded: "{rounded.menu}"
    padding: "4px"
    width: "168px"
  range-menu-item:
    textColor: "{colors.ink}"
    typography: "{typography.secondary}"
    rounded: "{rounded.menu-item}"
    padding: "0 12px"
    height: "44px"
  range-menu-item-active:
    backgroundColor: "{colors.pale-sky-band}"
  range-menu-item-current:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
  tab:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink-soft}"
    typography: "{typography.tab}"
    height: "49px"
  tab-current:
    textColor: "{colors.tab-on}"
  button-primary:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    height: "50px"
  button-outline:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "50px"
  button-more:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "46px"
  button-sign-in:
    backgroundColor: "{colors.sky-text}"
    textColor: "{colors.forecast-navy}"
    rounded: "{rounded.control}"
    height: "52px"
  button-sign-in-active:
    backgroundColor: "{colors.sky-soft}"
  input:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "48px"
  input-sign-in:
    backgroundColor: "{colors.navy-ink}"
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "50px"
  notice:
    backgroundColor: "{colors.pale-sky-band}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "12px 14px"
  history-row:
    textColor: "{colors.ink}"
    typography: "{typography.figure}"
    padding: "12px 0"
    height: "46px"
  history-row-new:
    backgroundColor: "{colors.pale-sky-band}"
    rounded: "{rounded.row-band}"
    padding: "12px 10px"
  history-row-pressed:
    backgroundColor: "{colors.pale-sky-band}"
  source-icon:
    textColor: "{colors.ink-soft}"
    size: "14px"
  sky-back:
    textColor: "{colors.sky-text}"
    height: "44px"
  detail-list-row:
    textColor: "{colors.ink}"
    typography: "{typography.secondary}"
    padding: "12px 0"
  row-action:
    textColor: "{colors.ink-soft}"
    typography: "{typography.detail}"
    height: "32px"
  row-action-hover:
    textColor: "{colors.ink}"
  projection-row:
    textColor: "{colors.ink}"
    typography: "{typography.detail}"
    padding: "9px 10px"
  projection-row-band:
    backgroundColor: "{colors.pale-sky-band}"
  top-bar:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-soft}"
    height: "52px"
  nav-link:
    textColor: "{colors.sky-soft}"
    typography: "{typography.secondary}"
    padding: "0 10px"
  nav-link-current:
    textColor: "{colors.sky-text}"
  menu-row:
    textColor: "{colors.sky-soft}"
    height: "46px"
  page-heading:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
    typography: "{typography.page-title}"
    padding: "26px 32px"
  sky-button:
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "40px"
  sky-button-primary:
    backgroundColor: "{colors.sky-text}"
    textColor: "{colors.forecast-navy}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "40px"
  sky-button-primary-hover:
    backgroundColor: "{colors.sky-soft}"
  segment:
    textColor: "{colors.ink}"
    rounded: "{rounded.segment}"
    padding: "0 12px"
    height: "34px"
  segment-hover:
    backgroundColor: "{colors.pale-sky-band}"
  segment-current:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
  data-header:
    textColor: "{colors.ink-soft}"
    padding: "0 14px 8px"
  data-cell:
    textColor: "{colors.ink}"
    padding: "11px 14px"
  data-row-hover:
    backgroundColor: "{colors.pale-sky-band}"
  button:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 20px"
    height: "46px"
  button-hover:
    backgroundColor: "{colors.pale-sky-band}"
  button-primary-desktop:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    padding: "0 20px"
    height: "46px"
  button-small:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "34px"
  file-drop:
    textColor: "{colors.ink-soft}"
    rounded: "{rounded.control}"
    padding: "12px 14px"
    height: "64px"
  file-drop-hover:
    backgroundColor: "{colors.pale-sky-band}"
  file-button:
    textColor: "{colors.ink}"
    rounded: "{rounded.menu-item}"
    padding: "0 14px"
    height: "36px"
  input-desktop:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "46px"
  step-number:
    textColor: "{colors.ink}"
    rounded: "{rounded.step}"
    size: "30px"
  command:
    backgroundColor: "{colors.pale-sky-band}"
    textColor: "{colors.ink}"
    typography: "{typography.mono}"
    rounded: "{rounded.control}"
    padding: "14px 16px"
  alert:
    backgroundColor: "{colors.warn-bg}"
    textColor: "{colors.ink}"
    typography: "{typography.detail}"
    rounded: "{rounded.control}"
    padding: "0"
  alert-desktop:
    backgroundColor: "{colors.warn-bg}"
    textColor: "{colors.ink}"
    typography: "{typography.secondary}"
    rounded: "{rounded.control}"
    padding: "0"
  alert-main:
    textColor: "{colors.ink}"
    padding: "10px 12px 6px"
  alert-action:
    textColor: "{colors.warn}"
    typography: "{typography.label}"
    padding: "0"
    height: "36px"
  scale-alert-action:
    textColor: "{colors.ink-soft}"
    typography: "{typography.label}"
    padding: "0"
    height: "36px"
  battery-glyph:
    width: "22px"
    height: "12px"
  scale-row:
    textColor: "{colors.ink}"
    typography: "{typography.figure}"
    padding: "12px 0"
    height: "56px"
  scale-warn:
    textColor: "{colors.warn}"
    typography: "{typography.detail}"
  link-warn:
    textColor: "{colors.warn}"
    typography: "{typography.label}"
  guest-prompt:
    backgroundColor: "{colors.pale-sky-band}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "12px 14px 6px"
  prompt-yes:
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "44px"
  prompt-out:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "44px"
  prompt-no:
    textColor: "{colors.ink-soft}"
    padding: "0"
    height: "44px"
  guest-link:
    backgroundColor: "{colors.pale-sky-band}"
    textColor: "{colors.ink}"
    typography: "{typography.secondary}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "46px"
  guest-row:
    textColor: "{colors.ink}"
    typography: "{typography.figure}"
    padding: "12px 0 4px"
  confirm-line:
    textColor: "{colors.ink-soft}"
    typography: "{typography.detail}"
  confirm-undo:
    textColor: "{colors.ink}"
    height: "44px"
  source-legend:
    textColor: "{colors.ink-soft}"
---

# Design System: optim

## Overview

**Creative North Star: "The Meteogram"**

The system shows weight as a weather forecast graphic. A sky field at the top holds the page name or the latest reading. Below it, a sheet holds the trend chart, the goals, and the data. The chart shows a smoothed trend curve through raw reading dots, with body-fat bars along its base. The curve runs from a warm orange to temperature red over a faint red area fill. Without a weight goal, today is at the right edge of the chart. With a weight goal, a forecast pane follows today.

The system has two surfaces in one world. The phone app at `/app/` is a fixed shell: a sky header at the top, a three-tab bar at the bottom, and a sheet between them that scrolls. Its screens are sign-in, Today, Weigh-ins, Guest weigh-ins, the weigh-in detail, Add weigh-in (also Edit weigh-in), Delete weigh-in, Not my weigh-in, and Profile. The desktop pages are all other pages except the Django admin: Overview, Weigh-ins, Edit weigh-in, Delete weigh-in, Not my weigh-in, the graph, CSV import, guest weigh-ins, Delete guest weigh-ins, My devices, the scale registration pages, My profile, Users, and sign-in. They use a sky field that holds the top bar and the page heading, over a wide sheet. The phone app uses `helvetic/static/helvetic/app/app.css`. The desktop pages use `helvetic/static/helvetic/site/site.css`. Both files declare the same colour tokens. The product name on screen is `optim`, in lowercase.

The system is dense and has no shadows. The sky field is a pre-dawn sky: a navy-to-blue gradient, a warm glow at the lower right, and an isobar texture. The ground is white with a faint pale-sky tint at the top. The chart, the primary actions, and the goal rules use gradients. All other surfaces are flat fills separated by hairline rules. The system has no stacked cards on a grey ground. Figures use tabular numerals so that columns of readings align. Generated illustrations in the sky palette fill the sign-in pages and the empty states.

**Key Characteristics:**
- A pre-dawn sky field over a white ground with a faint tint, in light mode and dark mode.
- One trend curve per chart, warm to red, with today marked by a red dot and a halo.
- A dotted red forecast and a dashed goal rule past today when a weight goal exists.
- Alternate time columns banded in pale sky. Projection tables repeat the band on alternate rows.
- Body fat in rain blue, always secondary to weight.
- Tabular figures in every number.
- Gradients in named places only. No shadows.

## Colors

The palette is a weather-chart palette: navy, blue, white, pale sky, a warm glow, temperature red, and rain blue. Amber is the one status hue. The frontmatter keys with the `-dark` suffix are the values under `prefers-color-scheme: dark`. The tokens that sit only on the sky field (`navy-ink`, `sky-text`, `sky-soft`, `sky-fat`, `sky-rule`), `warm-glow`, and `focus` have one value for both modes. In CSS, the gradients are the custom properties `--sky-grad`, `--btn-grad`, `--rule-grad`, and `--ground-grad`. The chart gradient stops are `--warm`, `--fill-top`, `--fat-top`, and `--fat-bottom`. Each property has a dark value.

### Primary
- **Forecast Navy** (`forecast-navy`): The middle stop of the sky gradient, the start of the button gradient, the flat current range segment on desktop, and the text of the Sign in button. It is also the light-mode text colour (`ink`) and the light-mode current tab (`tab-on`). In dark mode it lifts to `forecast-navy-dark` so that it separates from the near-black ground.
- **Sky Top** (`sky-top`) and **Sky Horizon** (`sky-horizon`): The first and last stops of the sky gradient. The gradient runs from Sky Top through Forecast Navy to Sky Horizon at 168° on the phone and 172° on desktop. In dark mode the stops are `sky-top-dark`, `sky-mid-dark`, and `sky-horizon-dark`.
- **Button Blue** (`button-blue`): The end of the button gradient. The gradient runs from Forecast Navy to Button Blue at 135°. In dark mode it runs from `forecast-navy-dark` to `button-blue-dark`.
- **Temperature Red** (`temperature-red`): The end of the trend stroke, the forecast dots, the today marker and its halo, the base-point ring, the goal ETA ring, the change figure, the input caret, the placeholder values in a command box, and the text selection. In dark mode it lightens to `temperature-red-dark`.
- **Trend Fill** (`trend-fill`): The top stop of the area fill under the trend curve. The fill fades to transparent Temperature Red. The desktop value uses 0.2 opacity.

### Secondary
- **Rain Blue** (`rain-blue`): The top stop of the body-fat bar gradient, the start of the current-tab rule, the end of the goal rule, the waiting dot on the registration status page, and the keyboard focus ring.
- **Rain Blue Ink** (`rain-blue-ink`): Body-fat values as text in history rows, data tables, and label/value lists, and the "At goal" mark in projection tables. It is darker than Rain Blue so that small text keeps its contrast.
- **Sky Fat** (`sky-fat`): The body-fat value in the header, the input caret on the sign-in page, the focus ring on the sky field, and the bottom stop of the body-fat bar gradient in light mode. In dark mode the bottom stop is `fat-bar-base-dark`.

### Tertiary
- **Warm Glow** (`warm-glow`): The start of the trend stroke and the centre of the horizon glow in the sky field. The glow is a radial gradient at the lower right: Warm Glow at 0.7 opacity, then Temperature Red at 0.28, then transparent at 64%.
- **Warn Amber** (`warn`): The text and glyph colour of a scale that needs attention: the alert glyph and chevron, the short message in the Scales list, a low battery level, and the desktop device-row mark. In dark mode it is `warn-dark`. The CSS property is `--warn`.
- **Warn Band** (`warn-bg`): The flat fill of the alert. In dark mode it is `warn-bg-dark`, a solid dark warm grey. The CSS property is `--warn-bg`.
- **Warn Rule** (`warn-rule`): The 1px border of the alert. In dark mode it is `warn-rule-dark`. The CSS property is `--warn-rule`.

### Neutral
- **Ground** (`ground`): The sheet below the tint, the tab bar, the range menu, and the text fields.
- **Ground Tint** (`ground-tint`): The top of the ground gradient. It fades to Ground over 140px on the phone sheet and over 220px on desktop. In dark mode it is `ground-tint-dark`.
- **Ink** (`ink`) and **Ink Soft** (`ink-soft`): Primary text and secondary text (times, captions, field labels, axis labels, section labels, table headers, inactive tabs). Ink Soft is also the colour of the source icons in weigh-in rows, the row chevron, and the Edit and Delete links in the Weigh-ins table. Ink is also the start of the goal rule.
- **Sky Text** (`sky-text`) and **Sky Soft** (`sky-soft`): Primary and secondary text on the sky field. Inactive top-bar links, the display name, and the count lines use Sky Soft.
- **Sky Rule** (`sky-rule`): Hairlines on the sky field: the line under the desktop top bar, the rows of the narrow-screen menu, and the divider before the user name.
- **Pale Sky Band** (`pale-sky-band`): The alternate time columns in the chart, the alternate rows of projection tables, the pressed or hovered control, the pressed weigh-in row, the hovered data-table row, the hovered file control, the just-added history row, the notice, the command box, `code`, the guest prompt, the guest link row, and the start of the fade on a row that a live update brings in.
- **Hairline** (`hairline`): Grid lines, the chart baseline, row dividers, the top and bottom rules of projection tables, the goal fieldset rules, and the tab bar top rule.
- **Reading Dot** (`reading-dot`): The raw reading dots. It is ink at reduced opacity.
- **Control Rule** (`control-rule`): The 1px border of the range button, the range menu, the range segments, the "Show older readings" button, and the guest prompt. It is also the phone scrollbar thumb and the desktop WebKit scrollbar thumb.
- **Input Rule** (`input-rule`): The 1px border of text fields, selects, the file button, the outline buttons, and the outline "Mine" button, and the dashed border of the file control. It is the desktop scrollbar thumb.
- **Field Rule** (`field-rule`): The border of outline buttons and of text fields on the sky field.
- **Navy Ink** (`navy-ink`): The fill of text fields on the sign-in pages, the ground under the hero illustration, the fade from the left on the desktop sign-in page, and the pressed state of `.sky-action`.
- **Tab On** (`tab-on`): The label, the icon, and the end of the current-tab rule. It is navy in light mode and white in dark mode.
- **Error** (`error`): The border of an invalid field or file control, the field error text, and the error notice.

### Named Rules
**The Trend Owns Red Rule.** Temperature Red marks the trend and its forecast: the curve, the area fill, the forecast dots, the today marker and its halo, the ETA ring, and the change figure. The change figure is red for a loss and for a gain. Red does not mean good or bad. Form validation uses the separate Error token. A scale that needs attention uses the Warn tokens. The sign-in error box uses Temperature Red at 22% opacity with a Temperature Red border.

**The Amber Warns Rule.** Amber is the only warning hue. It marks a scale that needs attention: a low battery or a silent scale. Do not use amber for the trend, for validation, or for decoration. Do not use red or Error for a scale warning. A question to the user, such as the guest prompt, is not a warning: it uses Pale Sky Band.

**The Warm Lead Rule.** Warm Glow appears only where it leads into red: the start of the trend stroke and the horizon glow in the sky field. Do not use it as a flat fill, a text colour, or a state colour.

**The Weight Leads Rule.** Weight uses ink, navy, and red. Body fat uses the blue family (`rain-blue`, `rain-blue-ink`, `sky-fat`) and a smaller size than weight.

**The Validation Only Rule.** The Error token marks invalid input and error messages only. Destructive actions (Deactivate, Delete weigh-in) use the neutral outline button. A scale warning uses the Warn tokens.

## Typography

**Font:** the system UI stack (`-apple-system`, SF Pro Text, Segoe UI, Roboto, `system-ui`). The desktop pages add a monospace stack (`ui-monospace`, SF Mono, Menlo, Consolas) for commands, MAC addresses, and `code`. The system loads no web font. Both surfaces must run on the LAN with no CDN and no build step.

**Character:** One family carries every role. Size and weight make the hierarchy. All text uses tabular numerals (`font-variant-numeric: tabular-nums` on `body`).

### Hierarchy
- **Display** (600, 56px, line-height 0.95, -0.04em): The latest weight in the phone Today header and the desktop Overview heading. The unit "kg" follows at 19px in Sky Soft, on the same baseline. The phone weigh-in detail and Delete weigh-in screens show the weight at 48px with the same weight and tracking, in Ink on the ground, with "kg" at 19px in Ink Soft.
- **Headline** (600, 44px, -0.03em): The lowercase `optim` wordmark on the sign-in pages. The wordmark appears on no other page.
- **Page title** (650, 30px, line-height 1.1, -0.02em): The page name in the desktop page heading. It is 24px below 640px.
- **Title** (650, 22px, -0.01em): The page name in the compact phone header and the empty-state heading. A compact header with a back link centres its page name at 17px. The change figure uses 650 at 20px. The empty header reading ("No weigh-ins yet") uses 600, 28px, -0.02em.
- **Figure** (600, 17px): The weight in each history row, the link-row count, and the step heading (650). Goal names, fieldset legends, phone buttons, and phone text fields use 17px at weight 650 or 400.
- **Body** (400, 16px, line-height 1.4): Running text. Desktop text fields and buttons use 16px. The date in a history row uses 16px at weight 500.
- **Secondary** (400, 15px): The display name in the header (600), top-bar links (500), the change caption, the goal verdict, the range-menu items, the section-bar link (600), notices (600), data-table cells, the file name in the file control, the count line in the page heading, and the labels (400, Ink Soft) and values (600) in the phone weigh-in detail list.
- **Detail** (400, 14px): The time and body fat in the header, the goal trend line, projection tables, field labels (600), hints, history times, the phone count line, the file button (650), label names in label/value lists, and the Edit and Delete links in the Weigh-ins table (500). The source key in the phone count line uses 13px.
- **Label** (650, 13px, 0.04em, uppercase): The section labels: "Trend", "Goals", the Profile section headings, fieldset legends on desktop forms, and the month headings on Weigh-ins. Data-table headers and the projection table caption use the same style at 12px. The "At goal" mark and status tags use it at 11px.
- **Axis** (400, 11.5px): Chart axis labels. The Today and target-date labels use 10.5px. The goal label uses weight 650 in Ink. The legend uses 13px. Axis text has a 3px halo in the ground colour (`paint-order: stroke`) so that it reads over bands and dots.
- **Tab** (600, 10.5px): Phone tab labels. The current tab uses weight 700.
- **Mono** (400, 14px, line-height 1.55): The command box on the registration pages and MAC addresses in tables. Inline `code` uses the mono stack at 0.92em.

### Named Rules
**The Tabular Rule.** Every number uses tabular figures. Weight values show one decimal place.

**The One Label Rule.** Every section label uses the Label style in Ink Soft. Do not make a second label style for a new section.

## Layout

### Phone app
The app is a single column for a phone. The content width is 400px maximum and centres on wider screens. The side gutter is 20px (`pad`).

The shell (`body.shell`) is fixed to the screen edges (`position: fixed; inset: 0`). It is a flex column with `overflow: hidden`. Do not size the shell with `100dvh`: on an iPhone home-screen app with a translucent status bar, `100dvh` leaves out the status bar height. The shell has three parts: the header, the sheet, and the tab bar. The header and the tab bar do not scroll. The sheet scrolls with `overscroll-behavior: contain` and carries the ground gradient. The header top padding adds `env(safe-area-inset-top)`. The tab bar bottom padding is `max(env(safe-area-inset-bottom) - 12px, 4px)`, so that the labels sit partly in the home-indicator area.

The Today header has two lines: the display name, then a row with the weight on the left and the time and body fat stacked and right-aligned on the right. The Weigh-ins, Add weigh-in, Delete weigh-in, and Profile headers are compact: the page name on the left and an optional `.sky-action` button on the right, on one baseline. A screen pushed from a list uses a compact header with a back link (`.sky-back`) instead. This header is a three-column grid (1fr auto 1fr): the back link on the left, the page name in the centre at 17px, and an empty spacer on the right. The weigh-in detail uses this header.

The order on Today is: header, the confirmation lines (after an action), the guest prompts (only for a recent guest weigh-in near the trend of the user), the scale alerts (only when a scale needs attention), the "Trend" section bar with the range button in its right corner, the meteogram, the change figure and the legend below the chart, then the "Goals" section bar with an "Edit" link and the goal blocks. Weigh-ins holds a count line with the source key, the guest link row (only when the user can claim a guest weigh-in), then the history grouped by month. Guest weigh-ins holds a hint, then the guest list. Not my weigh-in holds the question, the 48px weight, a quiet line with the date and the scale, a hint, and two buttons. Each row opens the weigh-in detail. The weigh-in detail holds the 48px weight, the detail list, an optional hint, and the action buttons, 14px apart. Add weigh-in holds the date-and-time field, the weight and body-fat pair, an optional "Assigned to" select, and two buttons. In editing mode the same screen has the title "Edit weigh-in", one "Save changes" button, and a Cancel action that returns to the detail. Delete weigh-in holds the caution, the 48px weight, a quiet line with the date and the source, and two buttons. Profile holds the display-name field, the goal fieldsets, the Save button, the Scales section (32px below the form), and the Sign out button below a hairline.

The sheet padding is 18px at the top and 28px at the bottom. Sections start 28px apart (`section`). Section bars are 36px minimum (`bar`). The chart, the change figure, and the projection table sit 10px below the element above them (`stack`). Rows use 12px vertical padding (`row`). History rows are 46px minimum in a five-column grid (1fr 18px 64px 56px 10px: time, source icon, body fat, weight, chevron) with a 12px gap. Touch targets are 36px minimum for the range button, `.sky-action`, and the section-bar link, 44px for range-menu items and the back link, 46px to 52px for buttons, and 49px for tabs.

### Desktop pages
The content sits in a `.wrap` of 1120px maximum (`wrap`) with 32px side padding (`gutter-wide`). Below 640px the side padding is 20px. The sky field (`header.top`) holds the top bar (52px) and the page heading (26px top and bottom padding, 18px and 20px below 640px). The sheet (`.page`) has 32px top padding and 64px bottom padding. On Overview, the scale alerts sit at the top of the main column above the Trend section, 18px apart.

The ground tint runs the full window width under the sky field. A `main::before` layer is 100vw wide and 260px tall and carries the ground gradient. The body clips sideways overflow (`overflow-x: clip`) because 100vw includes a classic scrollbar. The sign-in page has no tint layer.

Pages with a side column use `.split`: a main column and a 280px to 340px side column, with a 56px gap (`column-gap`). `.split-even` uses two equal columns. Both stack to one column at 900px with a 36px gap. Sections in a column are 36px apart (`section-wide`). Running text has a 64ch maximum. Forms are 560px wide, or 880px for `.form-wide`. Notices are 720px wide maximum. The wide meteogram is 860px maximum. Projection tables are 520px maximum.

Below 1040px the top-bar links move into a `<details>` menu. Below 640px, data tables hide the `.hide-narrow` columns, field pairs stack, and the action buttons fill the row.

Below 640px, the Weigh-ins table keeps its row actions in view:
- A source legend line (`.source-legend`) shows above the table. It is hidden at 641px and wider.
- The Source column shows the icon only. The label stays in visually hidden text.
- The headers shorten from "Weight (kg)" and "Body fat (%)" to "kg" and "Fat %" (`.wide-label` and `.narrow-label`).
- The date cell drops the year and stacks the date over the time, with no wrap inside the date.
- The row actions are 10px apart.

### Sign-in pages
The phone sign-in page and the desktop sign-in page below 900px show the hero illustration (`art/hero.jpg`, 2:3) at `cover`, anchored at the bottom, over Navy Ink. The form sits in the sky area above the scale. At 900px and wider, the illustration sits on the right at full window height. A Navy Ink gradient from the left covers the area outside the image and fades out a third of the way into it. The form starts at `max(8vw, 40px)` from the left and 18vh from the top.

### Meteogram geometry
The chart is an SVG with a 360 × 226 viewBox that scales to the column width. A 30-unit gutter on the left holds the weight labels. The weight plot spans y 14 to 168. The body-fat band spans y 176 to 204. Time labels sit at y 222. Bands alternate by week for ranges up to 120 days, by month up to three years, and by year above that. The trend curve breaks when two readings are more than 21 days apart. Each curve segment has a closed area path (`areas` in `trend.py`) from the curve down to the plot bottom.

With a weight goal and a trend slope, the chart extends past today into a forecast pane. The pane runs to the later of the target date and the ETA, plus 7 days. When neither date exists, the pane runs 182 days. The pane is at most the larger of half the history span and 21 days, and at least 14 days.

On desktop, the meteogram is a size container. Container queries at 480px, 640px, and 800px reduce the SVG font size, the halo, the curve width, and the dot scale. This keeps chart text near 12px on screen. Grid lines and the Today and target-date rules use `vector-effect: non-scaling-stroke`.

## Elevation & Depth

The system uses no `box-shadow`. Depth comes from two tonal planes: the sky field over the ground. The sky field has three layers: the linear navy-to-blue gradient, the radial warm glow at the lower right, and the isobar texture (`art/texture.webp`, white lines with alpha) at 0.16 opacity on the phone and 0.14 on desktop. The texture sits on an `::after` layer behind the content (`isolation: isolate`, `z-index: -1`). Inside the chart, the pale sky bands and the trend area fill give the only tonal layering. The open range menu sits above the chart with a ground fill and a 1px Control Rule border only.

### Named Rules
**The Named Gradients Rule.** Gradients appear only in these places: the sky field, the ground tint, the trend stroke, the trend area fill, the body-fat bars, the phone primary button (with "Yes, it's mine" and the filled "Mine"), the desktop primary button, the current range-menu item, the goal rule, the current-tab rule, and the phone notice. Every other surface is a flat fill. Do not add a gradient to a new surface without a new rule.

**The No Shadow Rule.** Do not use `box-shadow` or `drop-shadow` to show elevation. This includes the range menu. The today halo is a filled circle in Temperature Red, not a shadow.

## Shapes

Controls use a 10px radius: buttons, text fields, selects, the file control, the range button, `.sky-action`, the segment group, notices, the alert, the guest prompt and its buttons, the guest link row, the command box, and the sign-in error box. The range menu uses 12px. Range-menu items and the file button use 8px. Segment buttons use 9px inside the 10px group. The just-added history row uses 6px. The scrollbar thumb on desktop uses 6px. The focus ring and `code` use 4px. The current-tab and current-link rules have a 3px radius on the corners away from the edge. The sky field, the tab bar, the rows, the goal blocks, and the chart have square edges. Step numbers are 30px circles.

Borders are 1px. The goal blocks have a 2px gradient rule on top (`--rule-grad`, Ink to Rain Blue, left to right). The month headings on Weigh-ins, the Scales list, data-table headers, label/value lists, link-row lists, and the first registration step use a 1.5px ink rule. The step-number ring is 1.5px. The file control has a 1.5px dashed Input Rule border. The current phone tab has a 3px rule across the top of its cell, inset 22% from each side, with a gradient from Rain Blue to Tab On. The current desktop link and the current section tab have a 3px Sky Text rule along the bottom.

Chart marks are round. Reading dots have a 2.6 radius. The base point is a 4-radius ring. The today marker is a 5-radius red dot with a 2px ground-colour stroke, over an 11-radius halo. The ETA mark is a 4.5-radius ring with a 2.5 red stroke and a ground fill. The curve is 3 units wide with round caps and joins. The forecast is a row of round red dots (dash `0.1 6`, round caps, 0.75 opacity). The goal line is a dashed ink rule (`5 4`, 1.5 wide, 0.7 opacity). The Today and target-date rules are dotted (`2 3`, 1 wide).

Icons are line drawings in inline SVG: `currentColor` stroke at 1.8, round caps and joins, no fill. The phone tab icons use a 24-unit viewBox, and the current tab icon uses stroke 2.4. The range chevron, the menu icons, the goal chevron, and the select chevron use the same stroke style. The `.sky-action` plus uses stroke 2. The alert chevron uses stroke 1.8 in Warn Amber. The back-link chevron uses stroke 2. The source icons (14px) and the weigh-in row chevron (7 × 12) are smaller, so they use stroke 1.4. The battery glyph is the one status glyph with filled parts: see Components. The home-screen icon is a generated raster set (`icon-32.png`, `icon-180.png`, `icon-192.png`, `icon-512.png`): a white scale with a red trend curve on a sky gradient.

### Generated art
The illustrations are in `helvetic/static/helvetic/art/`. They are generated with Codex image generation, and each file carries its prompt. Use them in these places only:
- **`hero.jpg`** (1024 × 1536): the sign-in pages. A scale under a pre-dawn sky with isobar lines and a red trend line.
- **`empty.png`** and **`empty-dark.png`** (440 × 440, alpha): the empty state on Today and on Overview. Each scheme shows its own file. The image is 220px wide on the phone (60% maximum) and 200px on desktop, 18px above the heading. It has empty `alt` text.
- **`texture.webp`**: the isobar texture on the sky field. Its prompt is in `texture.webp.json`.

## Components

### Buttons
- **Shape:** 10px radius (`control`).
- **Phone primary:** Full width. The button gradient fill (`--btn-grad`), white text, 17px at weight 650, 50px tall, no border. Pressed: 0.85 opacity. Save on Profile, "Add weigh-in" and "Save changes" on Add weigh-in, "Edit weigh-in" on the weigh-in detail, and "Keep it" on Delete weigh-in. A link styled as a button (`.btn-link`) centres its text.
- **Phone outline:** Full width. Transparent fill, ink text, 17px at weight 650, 1px Input Rule border, 50px tall. Sign out on Profile, "Add and enter another" on Add weigh-in (12px below the primary), and "Delete weigh-in" on the weigh-in detail and on Delete weigh-in.
- **More:** The "Show older readings" link on Weigh-ins. Ground fill, ink text at 15px weight 600, 1px Control Rule border, 46px tall.
- **Sky action:** An outline button in the compact phone header ("+ Add", "Cancel"). Sky Text at 15px weight 650, 1px Field Rule border, 36px tall, 12px side padding. Pressed: Navy Ink fill.
- **Back link (`.sky-back`):** In the compact phone header of a screen pushed from a list. A left chevron (8 × 14, stroke 2) and the list name ("Weigh-ins") in Sky Text at 16px weight 600, 6px apart, 44px tall. It has no border and no underline.
- **Desktop button (`.btn`):** Transparent fill, ink text, 16px at weight 650, 1px Input Rule border, 46px tall, 20px side padding. Hover: Ink Soft border and Pale Sky Band fill. `.is-primary` uses the button gradient fill, a transparent border, and white text; hover sets 0.9 opacity. `.is-small` is 34px tall with 12px side padding at 14px. Disabled: 0.55 opacity.
- **Heading buttons (`.sky-btn`):** In the desktop page heading. Transparent fill, Sky Text at 15px weight 650, 1px Field Rule border, 40px tall, 16px side padding. Hover: Sky Soft border. `.is-primary` uses a white fill and navy text; hover sets a Sky Soft fill.
- **Sign in:** White fill, navy text, 17px at weight 650, 52px tall, no border. It appears only on the sign-in pages. Pressed: Sky Soft fill.
- **Sign out (desktop):** In the top bar. Transparent fill, Sky Text at 14px weight 600, 1px Field Rule border, 32px tall.

### Range controls
- **Phone range menu:** A `<details class="range">` summary in the right corner of the "Trend" section bar. It shows the current range (1M, 3M, 1Y, All) and a chevron at 14px weight 650 in Ink, in a 1px Control Rule border, 36px tall. The chevron turns 180° in 160ms ease-out when the menu opens. The menu is a list below the button, aligned right, 168px minimum width, 4px padding, ground fill, 1px Control Rule border, 12px radius. Items are 44px tall, 15px in Ink, with an 8px radius. The current item has the button gradient fill with white text at weight 600 and `aria-current="page"`. Pressed: Pale Sky Band fill. An inline script closes the menu on a tap outside it or on Escape. Escape returns focus to the button.
- **Desktop range segments:** A row of four links (1M, 3M, 1Y, All) in one 1px Control Rule group with a 10px radius. Each segment is 34px tall, 14px at weight 650, with a 9px radius. Hover: Pale Sky Band fill. Current: flat navy fill, white text, `aria-current="page"`.

### Inputs / Fields
- **Phone field:** Ground fill, 1px Input Rule border, 10px radius, 48px tall, 12px side padding, 17px text in Ink, Temperature Red caret. The label sits above at 14px weight 600 in Ink Soft. A hint sits below at 14px in Ink Soft. Selects use the native menulist appearance.
- **Desktop field:** Ground fill, 1px Input Rule border, 10px radius, 46px tall, 12px side padding, 16px text in Ink, Temperature Red caret. Hover: Ink Soft border. Selects have 36px right padding and the stroked chevron image (`--chevron`) 14px from the right. Fields stack 18px apart.
- **File control (desktop):** A drawn control on Import (`.file-drop`). It is 64px minimum, with 12px by 14px padding, a 1.5px dashed Input Rule border, and a 10px radius. It holds a file button (`.file-button`: 36px, 14px at weight 650, 1px Input Rule border, 8px radius) and the file name (15px in Ink Soft, one line with an ellipsis). The real file input covers the whole control at zero opacity, so a click, a tap, or a dropped file reaches it. Hover: Pale Sky Band fill. Focus: the focus ring on the whole control. Error: an Error border.
- **Number and date fields:** Number fields hide their spin buttons. Date and datetime fields align their text to the left.
- **Field pair:** A goal fieldset puts the target and the target date side by side (1 : 1.25 columns, 12px gap). The legend is 17px at weight 650 over a 1px Hairline rule. On Add weigh-in, `.add-pair` puts weight and body fat side by side (1.25 : 1 columns, 12px gap), with weight wider. On desktop, field pairs stack below 640px.
- **Choices:** Checkbox and radio lists on desktop. Each row is 46px, 16px text, with 1px Hairline rules. The checkbox is 18px with `accent-color` Ink.
- **Error:** An invalid field gets `aria-invalid="true"` and an Error border. The error text sits below at 14px weight 600 in Error.
- **Sign-in field:** Navy Ink fill, 1px Field Rule border, 10px radius, 50px tall, 14px side padding, 17px text in Sky Text. On focus the border and the outline change to Sky Fat.
- **Sign-in error:** A box above the fields with a 1px red border, red fill at 22% opacity, and white 15px text.

### Notices
A notice has 12px by 14px padding, a 10px radius, and 15px text at weight 600. On the phone, the fill is a gradient from Pale Sky Band to transparent, left to right. On desktop, the fill is flat Pale Sky Band. A notice names the saved or added item, for example "Added 75.6 kg on Sat 28 Nov 2026." The desktop `.is-error` notice has a transparent fill, Error text, and a 1px Error border.

### Navigation
- **Phone tab bar:** Three equal cells: Today, Weigh-ins, and Profile. Each cell is 49px tall with a 24px line icon over a 10.5px label in Ink Soft. The current tab uses Tab On for the icon and the label, weight 700, a 2.4 icon stroke, and a 3px gradient rule across the top of the cell. The tab bar has a ground fill and a 1px Hairline top rule. The focus ring sits inside the cell (offset -4px).
- **Desktop top bar:** 52px tall on the sky field, with a 1px Sky Rule line below it. The links are 15px at weight 500 in Sky Soft. Hover: Sky Text. The current link is Sky Text at weight 650 with a 3px Sky Text rule along the bottom. The right group holds the Phone app link, the Admin link for staff, the user name after a Sky Rule divider, and the Sign out button. The focus ring on the sky field is Sky Fat, offset -4px.
- **Narrow-screen menu:** Below 1040px, a `<details class="menu">` replaces the top bar. The summary is 52px tall with a line icon that changes from three bars to a cross. Rows are 46px tall, 17px in Sky Soft, separated by Sky Rule lines. The current row is Sky Text at weight 650.
- **Section tabs:** Inside the desktop page heading, for views of one section (Weigh-ins: list, graph, import). The tabs are 42px tall, 15px in Sky Soft, 24px apart. The current tab is Sky Text at weight 650 with a 3px Sky Text rule along the bottom edge of the sky field.
- **Links:** Links use the parent text colour with a 1px underline at a 3px offset. A skip link at the top of each desktop page shows on focus.
- **Page transitions:** Both surfaces use cross-document view transitions (`@view-transition { navigation: auto; }`). The phone header has the transition name `sky`. The desktop sky field has the transition name `top`. Reduced motion turns the transitions off.
- **Scrollbars:** Scrollbars use the world colours on a Ground track. On the phone, `scrollbar-color` sets a Control Rule thumb. On desktop, `scrollbar-color` sets an Input Rule thumb. The desktop `::-webkit-scrollbar` is 12px, with a Control Rule thumb in a 3px Ground border and an Input Rule thumb on hover.

### Page heading (desktop)
The page heading sits on the sky field below the top bar. It holds the page title (Page title style), an optional count line at 15px in Sky Soft with the figure in Sky Text, and the heading buttons on the right. On Overview, the heading holds the display name and the latest reading in the Display style, with the time and body fat stacked beside it.

### Meteogram (signature component)
The chart shows, from back to front: pale sky bands on alternate time columns, the baseline and grid lines in Hairline, the Today rule, the target-date rule, the goal line, body-fat bars along the base, raw reading dots, the trend area fill, the trend curve, the forecast dots, the ETA ring, the base-point ring, the today halo, the today marker, and the labels. The figcaption below the chart holds the change figure with its caption, then a legend with keys for Trend, Weigh-ins, Forecast, Goal, and the body-fat range. The Forecast and Goal keys show only when the chart draws them.

Each chart defines three SVG gradients in its `<defs>`: `trend-stroke`, `trend-fill`, and `fat-fill`. The phone chart is in `helvetic/templates/helvetic/app/index.html`. The desktop chart is in `helvetic/templates/helvetic/_meteogram.html`. The gradient stops get their colours from CSS classes (`.stop-warm`, `.stop-curve`, `.stop-fill-top`, `.stop-fill-bottom`, `.stop-fat-top`, `.stop-fat-bottom`), so the dark values apply.
- **Trend stroke** (`#trend-stroke`): Warm Glow to Temperature Red, left to right. It uses `userSpaceOnUse` from x 30 to x 360, so every curve segment shares one gradient across the plot.
- **Trend area fill** (`#trend-fill`): Trend Fill to transparent Temperature Red, top to bottom. It uses the bounding box of each area and fades out by 40% of its depth.
- **Body-fat bars** (`#fat-fill`): Rain Blue at the top to Sky Fat at the base (to `fat-bar-base-dark` in dark mode), at full opacity.

With a weight goal, the forecast elements are:
- **Forecast** (`.forecast`): red round dots that continue the trend from the today marker.
- **Goal line** (`.goal-line`): a dashed ink rule across the chart at the target weight. The goal label ("Goal 72.0") sits above its right end in the Axis style at weight 650 in Ink.
- **Today rule** (`.now`): a dotted Ink Soft rule at today, with a "Today" label at the top.
- **Target-date rule** (`.target-date`): a dotted Ink rule with a date label at the top, when the target date is inside the pane. When this rule is near the right edge, the goal label moves to the left of it.
- **Target past the pane:** the goal label reads "Goal 72.0 · 28 Mar" and sits to the left of the Today rule. A drawn chevron (`.goal-chevron`) sits at the right end of the goal line.
- **ETA** (`.eta`): a hollow red ring on the goal line where the forecast reaches it.

With motion allowed, the curve draws from left to right in 900ms (`cubic-bezier(0.16, 1, 0.3, 1)`). The area fill fades in over 900ms with the same easing. The today and base markers scale in over 420ms after a 620ms delay. The today halo (Temperature Red at 0.18 opacity) pulses twice over 2.4s each after a 1s delay, then rests. With `prefers-reduced-motion: reduce`, the chart shows at once and the halo does not pulse.

### Goal block
Each goal starts with the 2px goal-rule gradient. The goal name (17px, 650) sits on the left and the target with its optional date (15px, 500, Ink Soft) on the right. A trend line follows at 14px in Ink Soft, then a verdict sentence at 15px with the key date in weight 650. On desktop, an unset goal shows its name at weight 500 in Ink Soft.

### Projection table
The projection table follows the verdict. The caption "Projected at the end of each month" uses the 12px Label style. Alternate rows have the Pale Sky Band fill. The rows have no rules between them. A 1px Hairline rule sits at the top and the bottom of the body. Cells have 10px side padding. Each row has the month on the left in Ink Soft and the value on the right at weight 600. The target-date row uses Ink at weight 600 for its date, with "target date" after it in Ink Soft. A row that reaches the goal shows "At goal" at 11px uppercase in Rain Blue Ink before the value.

### Weigh-in source
Each weigh-in has a source (`Measurement.source`): how the reading was made.
- **Values:** `scale`, `manual`, and `import`. The labels are "Scale", "Manual", and "Imported".
- **Default:** A reading without a recorded source counts as Scale.
- **Edit:** Only a manual weigh-in can be edited (`Measurement.editable`).
- **Delete:** A manual or imported weigh-in can be deleted.
- **Not my weigh-in:** A scale weigh-in cannot be deleted. The user moves it to Guest instead.

**The One Term Rule.** Each concept has one term. "Weigh-in" is the user-facing noun for one measurement. Do not use "reading" or "measurement" in copy. "Source" is how a weigh-in was made. "Assigned to" is the scale that a weigh-in belongs to. The phone detail, the desktop table header, and both edit forms use these terms. The Not-my-weigh-in confirmation labels the device "Scale". The desktop section that lists them is also called Weigh-ins.

### Source icon
The source icon (`helvetic/templates/helvetic/_source_icon.html`) is a 14 × 14 inline SVG with `aria-hidden="true"`. It uses a `currentColor` stroke at 1.4, round caps and joins, and no fill.
- **Scale:** A wide platform with a dial arc, a needle, and two feet.
- **Manual:** A pencil.
- **Import:** An arrow down into a tray.

The icon appears in four places:
- **Weigh-ins rows:** In Ink Soft, centred in its 18px column, with the label in `.sr-only` text and in a `title`.
- **Source key:** In the count line on Weigh-ins ("245 readings · Scale · Manual · Imported"). Each key is the icon and the label at 13px, 5px apart.
- **Weigh-in detail:** Before the label in the Source row, 6px apart, in the row text colour.
- **Weigh-ins table:** In the Source column, before the label, in Ink Soft. Below 640px the column shows the icon only.
- **Source legend (desktop, below 640px):** A line above the Weigh-ins table: each icon and its label at 13px in Ink Soft, 6px apart, with 8px before each icon after the first.

### History rows (phone)
Weigh-ins opens with a count line ("245 readings") at 14px in Ink Soft, followed by the source key. Each month starts with a Label heading on a 1.5px ink rule. Each row is a link to the weigh-in detail. The row grid has five columns (1fr 18px 64px 56px 10px): the date and time, the source icon, the body fat in Rain Blue Ink (right-aligned), the weight (right-aligned), and a chevron. The chevron is a 7 × 12 line in Ink Soft at stroke 1.4. Pressed: the row gets a Pale Sky Band fill. 1px Hairline rules separate the rows. After an add, the new row (`li.is-new`) has a Pale Sky Band fill with a 6px radius, extended 10px past the column on each side. It shows once.

### Weigh-in detail (phone)
The detail screen (`app/reading.html`) shows one weigh-in. It uses the compact header with the back link "‹ Weigh-ins" and the title "Weigh-in".
- **Figure:** The weight at 48px weight 600 in Ink, with "kg" at 19px in Ink Soft.
- **Detail list (`.detail-list`):** A 1.5px ink rule on top. Each row has 12px vertical padding and a 1px Hairline rule below. The label is on the left at 15px in Ink Soft. The value is on the right at 15px weight 600. The rows are Date and time, Body fat, Source, and Assigned to. A reading with no body fat shows "Not measured".
- **Hint:** A reading that cannot be edited shows a hint at 14px in Ink Soft. A scale weigh-in reads "Readings from the scale cannot be edited. If this is someone else's weigh-in, move it to Guest." An imported weigh-in reads "Imported readings cannot be edited. You can delete this weigh-in."
- **Actions:** The primary button "Edit weigh-in" (manual weigh-ins only), then one outline button, 12px apart. A scale weigh-in has "Not my weigh-in". Other weigh-ins have "Delete weigh-in".

### Delete confirmation
Both surfaces confirm a delete on a separate page (`app/delete.html`, `measurement_delete.html`).
- **Caution first:** The page starts with "Delete this weigh-in? You cannot undo this." On the phone it is 17px at weight 600. On desktop it is a notice with `role="alert"`.
- **Reading:** The phone shows the 48px weight and a quiet line with the date and the source. Desktop shows a label/value list: Date and time, Weight, Body fat, and Source.
- **Actions:** The safe action "Keep it" is the primary button. "Delete weigh-in" is the neutral outline button (see The Validation Only Rule). The phone header also has a Cancel action.
- **Result:** After the delete, a notice names the deleted reading, for example "Deleted the weigh-in: 75.7 kg on 27 Nov 2026, 07:46."

### Not-my-weigh-in confirmation
Both surfaces confirm the move on a separate page (`app/disown.html`, `measurement_disown.html`). The page title is "Not my weigh-in".
- **Caution first:** The page starts with the question "Move this weigh-in to Guest?". On the phone it is 17px at weight 600, and a hint follows the facts: "It leaves your weigh-ins and your trend. The person it belongs to can then claim it." On desktop the question and the hint are one notice.
- **Facts:** The phone shows the 48px weight and a quiet line with the date and "<name> scale". Desktop shows a label/value list: Date and time, Weight, and Scale.
- **Actions:** "Keep it" is the primary button. "Move to Guest" is the neutral outline button. The phone header also has a Cancel action.
- **Result:** A confirmation line "Moved to Guest: <weigh-in>." with an Undo button.

### Guest delete confirmation (desktop, staff)
The guest weigh-ins page has two toolbar rows: the "Assign to" select with "Assign selected" (primary), then "Delete selected" (outline) in its own row (`.toolbar-end`). "Delete selected" opens `guest_delete.html`.
- **Caution first:** A notice: "Delete 3 guest weigh-ins? You cannot undo this."
- **Facts:** A label/value list with one row for each selected weigh-in: the date and the scale as the label, the weight as the value.
- **Actions:** "Keep them" is the primary button. "Delete 3 weigh-ins" is the neutral outline button. With no selection, the page shows a quiet line and a Back button.

### Guest prompt (phone)
The guest prompt (`app/_guest_prompt.html`) asks about a recent guest weigh-in near the trend of the user. It sits on Today above the scale alerts, one for each weigh-in.
- **Shape:** Flat Pale Sky Band fill, 1px Control Rule border, 10px radius, 12px 14px 6px padding, 12px below each prompt.
- **Question:** "Was this your weigh-in?" at 15px weight 650 in Ink.
- **Line:** 14px in Ink Soft, 2px below the question: "<kg> on the <scale> scale at <time>. That is 1.2 kg from your trend." The weight is in Ink at weight 650.
- **Actions:** A row 6px below the line, 18px apart. "Yes, it's mine" is 44px tall with the button gradient fill (`--btn-grad`), white 15px text at weight 650, and 16px side padding. "Not me" is a 44px text button at 15px weight 600 in Ink Soft with a 1px underline at a 3px offset.
- **Not amber:** The prompt is a question, not a warning. It uses the band, not the Warn tokens (see The Amber Warns Rule).

### Guest weigh-ins (phone)
- **Link row (`.guest-link`):** On Weigh-ins, above the history. A Pale Sky Band fill, 10px radius, 46px minimum, 14px side padding, 15px text at weight 600 in Ink, and the row chevron on the right: "3 guest weigh-ins you can claim".
- **Screen (`app/guests.html`):** A compact header with the back link "‹ Weigh-ins" and the title "Guest weigh-ins". A hint follows: "The scale could not match these weigh-ins to a person. Claim the ones that are yours."
- **List (`.guest-list`):** A 1.5px ink rule on top. Each row has 12px top and 4px bottom padding and a 1px Hairline rule below. The weight is 17px at weight 600. The note below it is 14px in Ink Soft: the date, the scale, and the distance from the trend. The actions follow: "Mine" and "Not me".
- **Near and far:** Rows within 3 kg of the trend (`guests.CLOSE_KG`) come first. Their "Mine" is the filled gradient button. A far row (`li.is-far`) shows its weight in Ink Soft, and its "Mine" is the outline button (`.prompt-out`: transparent fill, 1px Input Rule border, Ink text, 44px).

### Confirmation line
A confirmation (`app/_messages.html`, `.confirm`) follows an action on the phone. It is one quiet line at 14px in Ink Soft with `role="status"`, 12px above the next element. It names the result, for example "Added to your weigh-ins: 75.6 kg on 28 Nov 2026, 07:41."
- **Undo:** A text button at weight 650 in Ink, 44px tall, with a 1px underline at a 3px offset, 14px after the text.
- **Undo applies to:** "Snooze 1 week" and "Turn off warnings" (Undo turns the scale warnings back on), Not my weigh-in, "Yes, it's mine" and "Mine", and "Not me".
- **Live hold:** While a line with Undo shows, a live reload waits, for at most 60 s after the page loads.

### Live updates (phone)
Today and Weigh-ins reload when their data changes. The page carries a short token (`helvetic/live.py`) and polls `GET /app/live.json`.
- **Polling:** Every 8 s for the first 10 minutes, then every 30 s. The page does not poll when it is hidden. When it shows again, it checks at once and starts the 10 minutes again.
- **Reload:** The page reloads when the token changes and keeps the sheet scroll position.
- **Wait:** The reload waits while a menu is open, while a field has focus, or while an Undo is less than 60 s old.
- **New weigh-in:** When the newest weigh-in changed, the page gets `.is-fresh`. The today marker replays its landing (520ms, `cubic-bezier(0.16, 1, 0.3, 1)`, 200ms delay). The today halo pulses three times (1.2s ease-out, 400ms delay, fill mode `backwards`), so the halo returns to rest. The first Weigh-ins row fades from Pale Sky Band to transparent over 1.6s.
- **No glow:** The header weight changes with no animation and no `text-shadow`.
- **Reduced motion:** All of this motion is off under `prefers-reduced-motion: reduce`.

### Scale settings (desktop)
The scale edit page has a "Guest weigh-ins" fieldset with a hint and one switch: "Scale users can claim guest weigh-ins". When the switch is on, the users of the scale see its guest weigh-ins and get the guest prompt. The owner of the scale can always claim them.

### Edit weigh-in
On the phone, the Add weigh-in screen has an editing mode: the title "Edit weigh-in", one "Save changes" button, and a Cancel action that returns to the detail. On desktop, `measurement_edit.html` uses the shared field partial (`_field.html`) for Date and time, Weight, Body fat, and Assigned to. The page heading has a line in Sky Soft: "A manual weigh-in from <date>". The actions are "Save changes" (primary) and Cancel. After a save, a notice names the saved reading.

### Empty state
The empty state on Today and on Overview shows the empty-state illustration, then a Title heading ("Step on the scale"), Ink Soft text, and two links (My profile, My devices) at weight 600, 20px apart. The other desktop empty states have no illustration.

### Data tables (desktop)
Headers use the 12px Label style in Ink Soft over a 1.5px ink rule. Cells are 15px with 11px by 14px padding and a 1px Hairline rule below. The first and last cells have no outer padding. Hover: the row gets a Pale Sky Band fill. Numbers align right and do not wrap. The weight cell is 16px at weight 600. Body fat uses Rain Blue Ink. Status tags use the 11px Label style in Ink Soft, or Ink when on. The Weigh-ins table has a Source column (the source icon and the label in Ink Soft, no wrap) and an "Assigned to" column. Its last column (`.data .row-actions`) is right-aligned and holds the row actions: Edit (manual weigh-ins only), then "Not mine" for a scale weigh-in or Delete for other weigh-ins. Each action is a link at 14px weight 500 in Ink Soft, 32px tall, 14px apart. Hover and focus change it to Ink. Each link has `.sr-only` text that names the weigh-in, and the column header is `.sr-only` "Actions". Below 640px, `.hide-narrow` columns are hidden and side padding drops to 8px. A pager below the table holds the previous and next buttons and the page count.

### Label/value lists and link rows (desktop)
- **Label/value list (`.facts`):** A 1.5px ink rule on top, then rows with 11px vertical padding and a 1px Hairline rule below. The label is 14px in Ink Soft. The value is 16px at weight 600.
- **Link rows (`.links`):** A 1.5px ink rule on top, then rows with 12px vertical padding and a 1px Hairline rule below. Each row has a name (16px, 600), a note below it (14px, Ink Soft), and an optional count on the right (17px, 600; a zero count is 400 in Ink Soft). Hover underlines the name. The Overview device rows use the note for "Last upload … · Battery 72 %". When the scale is silent, the note says "Last battery 72 %". A device row for a scale that needs attention adds a mark (`.link-warn`) that spans the full row grid: "Battery low" or "Not uploading", 13px at weight 650 in Warn Amber.

### Scale alert
An alert tells the user that a scale needs attention. It sits at the top of the phone Today sheet and at the top of the desktop Overview main column. There is one alert for each scale that shows an alert (see Scale status). Both surfaces render the alert from `helvetic/templates/helvetic/_scale_alert.html`. The alert is a `div` with no ARIA role. It holds a message link and an action row.
- **Shape:** Flat Warn Band fill, 1px Warn Rule border, 10px radius (`control`). The alert is a column with no padding.
- **Phone:** 14px text, line-height 1.35, 10px below each alert.
- **Desktop:** 15px text, line-height 1.35, 18px below each alert.
- **Message link (`.alert-main`):** A flex row with a 12px gap and 10px 12px 6px padding on both surfaces. On the phone it opens Profile at `#scales`. On desktop it opens My devices. The battery glyph comes first in Warn Amber, 3px from the top. The message follows in Ink and fills the row. A drawn chevron (8 × 14) ends the row, centred, with a Warn Amber stroke at 1.8 and round caps and joins.
- **Actions (`.alert-actions`):** A form row below the message link, with 0 12px 4px 46px padding and an 18px gap. The 46px left padding aligns the buttons with the message. It holds two text buttons: "Snooze 1 week" and "Turn off warnings". The Profile list uses the same "Turn off warnings" label. On the phone each text button is 44px tall. After either action, a one-line confirmation in Ink Soft names the result, with an Undo button.
- **Text button:** 13px at weight 650 in Warn Amber, 36px tall, no padding, no fill, and no border. It has a 1px underline at a 3px offset. The Scales list uses the same button in Ink Soft at weight 600.
- **Message:** The message names the scale. A low scale reads "<name> battery is at 15 %. Replace the batteries soon." A silent scale reads "<name> has not uploaded for 9 days. Its batteries may be empty, or it may be off the Wi‑Fi." When the last known level is low, the silent message adds "The last battery level was 15 %."

### Battery glyph
The battery glyph (`helvetic/templates/helvetic/app/_battery.html`) is a 22 × 12 inline SVG in `currentColor`, with `aria-hidden="true"`. Both surfaces use it.
- **Case:** An 18 × 10.5 rectangle with a 2.5 corner radius, a 1.5 stroke, no fill, at 0.7 opacity.
- **Cap:** A filled 2 × 4.5 rectangle on the right, at 0.7 opacity.
- **Fill:** A filled rectangle, 7 tall, with a 1.2 corner radius. Its width is 16 × the level, with a minimum of 1.5. A scale with no level has no fill.
- **Stale (`.is-stale`):** A silent scale draws a dashed case (`2.5 2`) and no fill. The level is the last one known, not the current one.

### Scales list (phone)
The Scales section on the Profile tab (`.scales`) lists the scales of the user. It starts 32px below the form.
- **Heading:** "Scales" in the Label style, 10px above the list.
- **List (`.scale-list`):** A 1.5px ink rule on top. Each row is 56px minimum with 12px vertical padding and a 1px Hairline rule below.
- **Left:** The scale name at 17px weight 600, then "Last upload <date>" at 14px in Ink Soft. A scale with no contact shows "No uploads yet". A scale that needs attention adds the short message (`.scale-warn`) at 14px weight 600 in Warn Amber, 4px below.
- **Warning setting (`.scale-alert-form`):** A form row below the note, 2px down, with a 12px gap. It always shows the warning state of the scale. On: a "Turn off warnings" button. Muted: "Warnings off" and a "Turn on warnings" button. Snoozed: "Snoozed until <date>" and a "Turn on now" button. The state label is 13px at weight 600 in Ink Soft. The buttons use the text-button style in Ink Soft at weight 600.
- **Right:** The battery glyph and the level at 15px weight 600 in Ink, 8px apart. A low row (`li.is-low`) shows both in Warn Amber. A scale with no level shows a dash.
- **Silent:** The right side shows the last known level in Ink Soft at weight 500, with "on <date>" at 12px stacked under it, aligned right.
- **No scale:** A quiet line with a link to My devices.

### Scale status
`helvetic/devices.py` sets the state of each scale. The templates show only this state.
- **Contact:** The later of `Scale.last_seen` and the newest reading. Every upload sets `last_seen`.
- **New:** The scale has no contact. It gets no alert.
- **Silent:** The last contact is 7 days ago or more. The Aria sends no signal when its batteries are empty. Thus a silent scale may have empty batteries, or it may be off the Wi‑Fi.
- **Low:** The battery level is 20 % or less, and the scale is not silent.
- **Warning setting:** Each user has a setting for each scale (`ScaleAlertSetting`: `snoozed_until`, `muted`). A snooze lasts 7 days (`devices.SNOOZE_FOR`). A mute holds until the user turns warnings on again. "Turn on" clears the mute and the snooze.
- **Alert:** A scale shows an alert only when it needs attention and is not muted or snoozed. The Profile Scales list always shows the warning state.
- **Endpoint:** `POST /scales/<pk>/alerts/` with `action` set to `snooze`, `mute`, or `unmute`. The view returns to the `next` URL.
- **Text:** Messages use a non-breaking space before "%" and a non-breaking hyphen in "Wi‑Fi". Templates write `&nbsp;` before every "%".

### Registration steps (desktop)
The steps are a numbered list. Each step has a 1px Hairline rule on top (1.5px ink on the first step) and a 48px left indent. The number sits in a 30px circle with a 1.5px ink ring, 15px at weight 650. The step heading is 17px at weight 650. The text is Ink Soft at 64ch maximum. The command box (`.command`) is mono 14px on a Pale Sky Band fill with 14px by 16px padding and a 10px radius; values to replace are Temperature Red. Inline `code` is mono on Pale Sky Band with a 4px radius and does not wrap. The status page shows a 10px Rain Blue waiting dot that pulses over 1.6s. The pulse is off under reduced motion.

## Do's and Don'ts

### Do:
- **Do** put the latest weight in the sky field at 56px, weight 600, with "kg" at 19px in Sky Soft, and the time and body fat beside it.
- **Do** keep the phone header and the phone tab bar fixed and scroll only the sheet.
- **Do** pin the phone shell with `position: fixed; inset: 0`, not with `100dvh`.
- **Do** paint the sky field with `--sky-grad` and the isobar texture at 0.14 to 0.16 opacity.
- **Do** run the trend stroke from Warm Glow to Temperature Red across the whole plot (`userSpaceOnUse`).
- **Do** use Temperature Red for the trend curve, the forecast, the today marker, and the change figure in both directions of change.
- **Do** use the Error token for form validation and error messages only.
- **Do** use the neutral outline button for destructive actions.
- **Do** put the caution first on a delete confirmation, and make the safe action ("Keep it") the primary button.
- **Do** name the deleted or saved reading in the confirmation notice.
- **Do** show the source of every weigh-in with its 14px source icon and its label: Scale, Manual, or Imported.
- **Do** offer Edit only for manual weigh-ins. Offer Delete for manual and imported weigh-ins, and "Not my weigh-in" for scale weigh-ins.
- **Do** use "Assigned to" for the scale that a reading belongs to, and "Source" for how the reading was made.
- **Do** use "weigh-in" as the user-facing noun. Use a non-breaking hyphen (U+2011) in "weigh‑in" where a line break would split the word.
- **Do** show the guest prompt as a question on Pale Sky Band with a 1px Control Rule border, above the scale alerts on Today.
- **Do** put guest weigh-ins within 3 kg of the trend first, with a filled "Mine". Give far rows the outline "Mine" and a weight in Ink Soft.
- **Do** put the caution first on a Not-my-weigh-in confirmation, and make "Keep it" the primary button and "Move to Guest" the outline button.
- **Do** give a reversible action a one-line confirmation in Ink Soft with an Undo text button.
- **Do** poll for live updates only while the page is visible, and hold a reload while a menu is open, a field has focus, or an Undo is less than 60 s old.
- **Do** mark a new weigh-in from a live update with the today-pin landing, three halo pulses with fill mode `backwards`, and a band fade on the first Weigh-ins row.
- **Do** keep the Weigh-ins row actions in view below 640px: show the source legend, icon-only sources, short headers, and a stacked date without the year.
- **Do** give a phone screen pushed from a list a back link (`.sky-back`) with the list name.
- **Do** use the Warn tokens only for a scale that needs attention: a battery at 20 % or less, or no contact for 7 days or more.
- **Do** put a non-breaking space before every "%".
- **Do** give every scale alert the Snooze and Don't-warn actions, and show the warning state of every scale in the Profile Scales list.
- **Do** show body fat in the blue family and at a smaller size than weight.
- **Do** use tabular numerals for every number.
- **Do** use the 13px uppercase Label style in Ink Soft for every section label.
- **Do** band alternate projection-table rows in Pale Sky Band, with rules only at the top and bottom of the body.
- **Do** separate flat surfaces with 1px hairlines.
- **Do** give every gradient custom property and every token on the ground a value in the `prefers-color-scheme: dark` block of both stylesheets.
- **Do** draw icons as inline SVG lines with a `currentColor` stroke.
- **Do** respect `prefers-reduced-motion` for the chart animation, the today halo, the page transitions, the waiting dot, and the live-update marks.
- **Do** add the safe-area insets to the phone header top padding and the tab bar bottom padding.
- **Do** keep chart text near 12px on screen on desktop with container queries.
- **Do** keep the prompt with every generated image in `art/`.

### Don't:
- **Don't** use `box-shadow` on any surface, the range menu included.
- **Don't** add a gradient outside the places that the Named Gradients Rule lists.
- **Don't** use Warm Glow as a flat fill, a text colour, or a state colour.
- **Don't** stack content in cards on a grey ground.
- **Don't** use red to mean a bad result. Red belongs to the trend.
- **Don't** use red or Error for a scale warning. A scale warning uses amber.
- **Don't** use amber for a question to the user, such as the guest prompt.
- **Don't** add a `text-shadow` or a glow to the weight after a live update.
- **Don't** add an accent hue outside the palette. The palette is navy, blue, warm glow, red, and rain blue on neutral grounds, with amber for scale warnings only.
- **Don't** put the wordmark in a header. The wordmark appears only on the sign-in pages.
- **Don't** load fonts, stylesheets, or scripts from a CDN. Both surfaces must run offline on the LAN with no build step.
