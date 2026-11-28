---
name: helvetic
description: A private weight tracker for one household. A phone app and a set of desktop pages show each member's weight as a forecast graphic.
colors:
  forecast-navy: "#13243A"
  navy-ink: "#0B1626"
  sky-text: "#FFFFFF"
  sky-soft: "#B9C8DB"
  sky-fat: "#9CC3F5"
  sky-rule: "rgba(185, 200, 219, 0.24)"
  ground: "#FFFFFF"
  ink: "#13243A"
  ink-soft: "#52627A"
  pale-sky-band: "#EAF2F9"
  hairline: "#E3E9F0"
  temperature-red: "#D83B2D"
  reading-dot: "rgba(19, 36, 58, 0.42)"
  rain-blue: "#3D7FD9"
  rain-blue-ink: "#2F6FC4"
  field-rule: "#6B84A6"
  input-rule: "#7D8FA8"
  control-rule: "#CBD6E3"
  tab-on: "#13243A"
  error: "#B3261E"
  focus: "#3D7FD9"
  forecast-navy-dark: "#1D3656"
  ground-dark: "#080F1A"
  ink-dark: "#E6EDF5"
  ink-soft-dark: "#93A3B8"
  pale-sky-band-dark: "#101C2E"
  hairline-dark: "#1C2A3F"
  temperature-red-dark: "#FF6B5E"
  reading-dot-dark: "rgba(230, 237, 245, 0.45)"
  rain-blue-dark: "#5B9BEF"
  rain-blue-ink-dark: "#6EA8F2"
  field-rule-dark: "#7890B0"
  input-rule-dark: "#4F6585"
  control-rule-dark: "#2A3C57"
  tab-on-dark: "#FFFFFF"
  error-dark: "#FF8A80"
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
    fontSize: "11px"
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
    height: "54px"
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
---

# Design System: helvetic

## Overview

**Creative North Star: "The Meteogram"**

The system shows weight as a weather forecast graphic. A navy field at the top holds the page name or the latest reading. Below it, a white sheet holds the trend chart, the goals, and the data. The chart shows a smoothed red trend curve through raw reading dots, with body-fat bars along its base. Without a weight goal, today is at the right edge of the chart. With a weight goal, a forecast pane follows today.

The system has two surfaces in one world. The phone app at `/app/` is a fixed shell: a navy header at the top, a three-tab bar at the bottom, and a sheet between them that scrolls. Its screens are sign-in, Today, Weigh-ins, Add weigh-in, and Profile. The desktop pages are all other pages except the Django admin: Overview, Measurements, the graph, CSV import, guest weigh-ins, My devices, the scale registration pages, My profile, Users, and sign-in. They use a navy top bar and a navy page heading over a wide white sheet. The phone app uses `helvetic/static/helvetic/app/app.css`. The desktop pages use `helvetic/static/helvetic/site/site.css`. Both files declare the same colour tokens.

The system is flat and dense. Colour comes from flat fills and hairline rules. The system has no shadows, no gradients, and no stacked cards on a grey ground. Figures use tabular numerals so that columns of readings align.

**Key Characteristics:**
- A navy field over a white ground, in light mode and dark mode.
- One red trend curve per chart, with today marked by a red dot.
- A dotted red forecast and a dashed goal rule past today when a weight goal exists.
- Alternate time columns banded in pale sky. Projection tables repeat the band on alternate rows.
- Body fat in rain blue, always secondary to weight.
- Tabular figures in every number.
- Flat colour, hairline rules, no shadows.

## Colors

The palette is a weather-chart palette: navy, white, pale sky, temperature red, and rain blue. The frontmatter keys with the `-dark` suffix are the values under `prefers-color-scheme: dark`. The tokens that sit only on the navy field (`navy-ink`, `sky-text`, `sky-soft`, `sky-fat`, `sky-rule`) and `focus` have one value for both modes.

### Primary
- **Forecast Navy** (`forecast-navy`): The header field, the desktop top bar and page heading, the current range item, the primary buttons, and the sign-in page background. It is also the light-mode text colour (`ink`) and the light-mode current tab (`tab-on`). In dark mode the field lifts to `forecast-navy-dark` so that it separates from the near-black ground.
- **Temperature Red** (`temperature-red`): The trend curve, the forecast dots, the today marker, the base-point ring, the goal ETA ring, the change figure, the input caret, the placeholder values in a command box, and the text selection. In dark mode it lightens to `temperature-red-dark`.

### Secondary
- **Rain Blue** (`rain-blue`): The body-fat bars in the chart, the waiting dot on the registration status page, and the keyboard focus ring. The bars use 0.78 opacity.
- **Rain Blue Ink** (`rain-blue-ink`): Body-fat values as text in history rows, data tables, and label/value lists, and the "At goal" mark in projection tables. It is darker than Rain Blue so that small text keeps its contrast.
- **Sky Fat** (`sky-fat`): The body-fat value in the header, the input caret on the sign-in page, and the focus ring on the navy field.

### Neutral
- **Ground** (`ground`): The sheet, the tab bar, the range menu, and the text fields.
- **Ink** (`ink`) and **Ink Soft** (`ink-soft`): Primary text and secondary text (times, captions, field labels, axis labels, section labels, table headers, inactive tabs).
- **Sky Text** (`sky-text`) and **Sky Soft** (`sky-soft`): Primary and secondary text on the navy field. Inactive top-bar links, the display name, and the count lines use Sky Soft.
- **Sky Rule** (`sky-rule`): Hairlines on the navy field: the line under the desktop top bar, the rows of the narrow-screen menu, and the divider before the user name.
- **Pale Sky Band** (`pale-sky-band`): The alternate time columns in the chart, the alternate rows of projection tables, the pressed or hovered control, the hovered data-table row, the just-added history row, the notice, the command box, and `code`.
- **Hairline** (`hairline`): Grid lines, the chart baseline, row dividers, the top and bottom rules of projection tables, the goal fieldset rules, and the tab bar top rule.
- **Reading Dot** (`reading-dot`): The raw reading dots. It is ink at reduced opacity.
- **Control Rule** (`control-rule`): The 1px border of the range button, the range menu, the range segments, and the "Show older readings" button.
- **Input Rule** (`input-rule`): The 1px border of text fields, selects, the file input, and the outline buttons.
- **Field Rule** (`field-rule`): The border of outline buttons and of text fields on the navy field.
- **Navy Ink** (`navy-ink`): The fill of text fields on the sign-in page and the pressed state of `.sky-action`.
- **Tab On** (`tab-on`): The label, the icon, and the 3px top rule of the current phone tab. It is navy in light mode and white in dark mode.
- **Error** (`error`): The border of an invalid field, the field error text, and the error notice.

### Named Rules
**The Trend Owns Red Rule.** Temperature Red marks the trend and its forecast: the curve, the forecast dots, the today marker, the ETA ring, and the change figure. The change figure is red for a loss and for a gain. Red does not mean good or bad. Form validation uses the separate Error token. The sign-in error box uses Temperature Red at 22% opacity with a Temperature Red border.

**The Weight Leads Rule.** Weight uses ink, navy, and red. Body fat uses the blue family (`rain-blue`, `rain-blue-ink`, `sky-fat`) and a smaller size than weight.

**The Validation Only Rule.** The Error token marks invalid input and error messages only. Destructive actions (Deactivate) use the neutral outline button.

## Typography

**Font:** the system UI stack (`-apple-system`, SF Pro Text, Segoe UI, Roboto, `system-ui`). The desktop pages add a monospace stack (`ui-monospace`, SF Mono, Menlo, Consolas) for commands, MAC addresses, and `code`. The system loads no web font. Both surfaces must run on the LAN with no CDN and no build step.

**Character:** One family carries every role. Size and weight make the hierarchy. All text uses tabular numerals (`font-variant-numeric: tabular-nums` on `body`).

### Hierarchy
- **Display** (600, 56px, line-height 0.95, -0.04em): The latest weight in the phone Today header and the desktop Overview heading. The unit "kg" follows at 19px in Sky Soft, on the same baseline.
- **Headline** (600, 44px, -0.03em): The lowercase `helvetic` wordmark on the sign-in pages. The wordmark appears on no other page.
- **Page title** (650, 30px, line-height 1.1, -0.02em): The page name in the desktop page heading. It is 24px below 640px.
- **Title** (650, 22px, -0.01em): The page name in the compact phone header and the empty-state heading. The change figure uses 650 at 20px. The empty header reading ("No weigh-ins yet") uses 600, 28px, -0.02em.
- **Figure** (600, 17px): The weight in each history row, the link-row count, and the step heading (650). Goal names, fieldset legends, phone buttons, and phone text fields use 17px at weight 650 or 400.
- **Body** (400, 16px, line-height 1.4): Running text. Desktop text fields and buttons use 16px. The date in a history row uses 16px at weight 500.
- **Secondary** (400, 15px): The display name in the header (600), top-bar links (500), the change caption, the goal verdict, the range-menu items, the section-bar link (600), notices (600), data-table cells, and the count line in the page heading.
- **Detail** (400, 14px): The time and body fat in the header, the goal trend line, projection tables, field labels (600), hints, history times, the phone count line, and label names in label/value lists.
- **Label** (650, 13px, 0.04em, uppercase): The section labels: "Trend", "Goals", the Profile section headings, fieldset legends on desktop forms, and the month headings on Weigh-ins. Data-table headers and the projection table caption use the same style at 12px. The "At goal" mark and status tags use it at 11px.
- **Axis** (400, 11.5px): Chart axis labels. The Today and target-date labels use 10.5px. The goal label uses weight 650 in Ink. The legend uses 13px. Axis text has a 3px halo in the ground colour (`paint-order: stroke`) so that it reads over bands and dots.
- **Tab** (600, 11px): Phone tab labels. The current tab uses weight 700.
- **Mono** (400, 14px, line-height 1.55): The command box on the registration pages and MAC addresses in tables. Inline `code` uses the mono stack at 0.92em.

### Named Rules
**The Tabular Rule.** Every number uses tabular figures. Weight values show one decimal place.

**The One Label Rule.** Every section label uses the Label style in Ink Soft. Do not make a second label style for a new section.

## Layout

### Phone app
The app is a single column for a phone. The content width is 400px maximum and centres on wider screens. The side gutter is 20px (`pad`).

The shell (`body.shell`) is a flex column at `100dvh` with `overflow: hidden`. It has three parts: the header, the sheet, and the tab bar. The header and the tab bar do not scroll. The sheet scrolls with `overscroll-behavior: contain`. The header top padding adds `env(safe-area-inset-top)`. The tab bar bottom padding adds `env(safe-area-inset-bottom)`.

The Today header has two lines: the display name, then a row with the weight on the left and the time and body fat stacked and right-aligned on the right. The Weigh-ins, Add weigh-in, and Profile headers are compact: the page name on the left and an optional `.sky-action` button on the right, on one baseline.

The order on Today is: header, the "Trend" section bar with the range button in its right corner, the meteogram, the change figure and the legend below the chart, then the "Goals" section bar with an "Edit" link and the goal blocks. Weigh-ins holds a count line, then the history grouped by month. Add weigh-in holds the date-and-time field, the weight and body-fat pair, an optional scale select, and two buttons. Profile holds the display-name field, the goal fieldsets, the Save button, and the Sign out button below a hairline.

The sheet padding is 18px at the top and 28px at the bottom. Sections start 28px apart (`section`). Section bars are 36px minimum (`bar`). The chart, the change figure, and the projection table sit 10px below the element above them (`stack`). Rows use 12px vertical padding (`row`). History rows are 46px minimum in a three-column grid (date, body fat, weight at 64px). Touch targets are 36px minimum for the range button, `.sky-action`, and the section-bar link, 44px for range-menu items, 46px to 52px for buttons, and 54px for tabs.

### Desktop pages
The content sits in a `.wrap` of 1120px maximum (`wrap`) with 32px side padding (`gutter-wide`). Below 640px the side padding is 20px. The navy field holds the top bar (52px) and the page heading (26px top and bottom padding, 18px and 20px below 640px). The sheet (`.page`) has 32px top padding and 64px bottom padding.

Pages with a side column use `.split`: a main column and a 280px to 340px side column, with a 56px gap (`column-gap`). `.split-even` uses two equal columns. Both stack to one column at 900px with a 36px gap. Sections in a column are 36px apart (`section-wide`). Running text has a 64ch maximum. Forms are 560px wide, or 880px for `.form-wide`. Notices are 720px wide maximum. The wide meteogram is 860px maximum. Projection tables are 520px maximum.

Below 1040px the top-bar links move into a `<details>` menu. Below 640px, data tables hide the `.hide-narrow` columns, field pairs stack, and the action buttons fill the row.

### Meteogram geometry
The chart is an SVG with a 360 × 226 viewBox that scales to the column width. A 30-unit gutter on the left holds the weight labels. The weight plot spans y 14 to 168. The body-fat band spans y 176 to 204. Time labels sit at y 222. Bands alternate by week for ranges up to 120 days, by month up to three years, and by year above that. The trend curve breaks when two readings are more than 21 days apart.

With a weight goal and a trend slope, the chart extends past today into a forecast pane. The pane runs to the later of the target date and the ETA, plus 7 days. When neither date exists, the pane runs 182 days. The pane is at most the larger of half the history span and 21 days, and at least 14 days.

On desktop, the meteogram is a size container. Container queries at 480px, 640px, and 800px reduce the SVG font size, the halo, the curve width, and the dot scale. This keeps chart text near 12px on screen. Grid lines and the Today and target-date rules use `vector-effect: non-scaling-stroke`.

## Elevation & Depth

The system is flat. It uses no `box-shadow` and no gradients. Depth comes from two tonal planes: the navy field over the white ground. Inside the chart, the pale sky bands give the only tonal layering. The open range menu sits above the chart with a ground fill and a 1px Control Rule border only.

### Named Rules
**The Flat Forecast Rule.** Surfaces are flat fills separated by colour and 1px hairlines. Do not add shadows to show elevation. This includes the range menu.

## Shapes

Controls use a 10px radius: buttons, text fields, selects, the file input, the range button, `.sky-action`, the segment group, notices, the command box, and the sign-in error box. The range menu uses 12px. Range-menu items and the file-selector button use 8px. Segment buttons use 9px inside the 10px group. The just-added history row uses 6px. The focus ring and `code` use 4px. The current-tab and current-link rules have a 3px radius on the corners away from the edge. The header field, the tab bar, the rows, the goal blocks, and the chart have square edges. Step numbers are 30px circles.

Borders are 1px. The goal blocks, the month headings on Weigh-ins, data-table headers, label/value lists, link-row lists, and the first registration step use a 1.5px ink rule. The step-number ring is 1.5px. The file input has a 1px dashed Input Rule border. The current phone tab has a 3px rule across the top of its cell, inset 22% from each side. The current desktop link and the current section tab have a 3px Sky Text rule along the bottom.

Chart marks are round. Reading dots have a 2.6 radius. The base point is a 4-radius ring. The today marker is a 5-radius red dot with a 2px ground-colour stroke. The ETA mark is a 4.5-radius ring with a 2.5 red stroke and a ground fill. The curve is 3 units wide with round caps and joins. The forecast is a row of round red dots (dash `0.1 6`, round caps, 0.75 opacity). The goal line is a dashed ink rule (`5 4`, 1.5 wide, 0.7 opacity). The Today and target-date rules are dotted (`2 3`, 1 wide).

Icons are line drawings in inline SVG: `currentColor` stroke at 1.8, round caps and joins, no fill. The phone tab icons use a 24-unit viewBox, and the current tab icon uses stroke 2.4. The range chevron, the menu icons, the goal chevron, and the select chevron use the same stroke style. The `.sky-action` plus uses stroke 2. The home-screen icon is the owner's raster set (`icon-32.png`, `icon-180.png`, `icon-192.png`, `icon-512.png`): a pale bathroom scale with a rain-blue dial needle on a navy rounded square.

## Components

### Buttons
- **Shape:** 10px radius (`control`).
- **Phone primary:** Full width. Navy fill, white text, 17px at weight 650, 50px tall, no border. Pressed: 0.85 opacity. Save on Profile and "Add weigh-in" on Add weigh-in.
- **Phone outline:** Full width. Transparent fill, ink text, 17px at weight 650, 1px Input Rule border, 50px tall. Sign out on Profile and "Add and enter another" on Add weigh-in (12px below the primary).
- **More:** The "Show older readings" link on Weigh-ins. Ground fill, ink text at 15px weight 600, 1px Control Rule border, 46px tall.
- **Sky action:** An outline button in the compact phone header ("+ Add", "Cancel"). Sky Text at 15px weight 650, 1px Field Rule border, 36px tall, 12px side padding. Pressed: Navy Ink fill.
- **Desktop button (`.btn`):** Transparent fill, ink text, 16px at weight 650, 1px Input Rule border, 46px tall, 20px side padding. Hover: Ink Soft border and Pale Sky Band fill. `.is-primary` uses a navy fill and white text; hover sets 0.9 opacity. `.is-small` is 34px tall with 12px side padding at 14px. Disabled: 0.55 opacity.
- **Heading buttons (`.sky-btn`):** In the desktop page heading. Transparent fill, Sky Text at 15px weight 650, 1px Field Rule border, 40px tall, 16px side padding. Hover: Sky Soft border. `.is-primary` uses a white fill and navy text; hover sets a Sky Soft fill.
- **Sign in:** White fill, navy text, 17px at weight 650, 52px tall, no border. It appears only on the navy sign-in pages. Pressed: Sky Soft fill.
- **Sign out (desktop):** In the top bar. Transparent fill, Sky Text at 14px weight 600, 1px Field Rule border, 32px tall.

### Range controls
- **Phone range menu:** A `<details class="range">` summary in the right corner of the "Trend" section bar. It shows the current range (1M, 3M, 1Y, All) and a chevron at 14px weight 650 in Ink, in a 1px Control Rule border, 36px tall. The chevron turns 180° in 160ms ease-out when the menu opens. The menu is a list below the button, aligned right, 168px minimum width, 4px padding, ground fill, 1px Control Rule border, 12px radius. Items are 44px tall, 15px in Ink, with an 8px radius. The current item has a navy fill with white text at weight 600 and `aria-current="page"`. Pressed: Pale Sky Band fill. An inline script closes the menu on a tap outside it or on Escape. Escape returns focus to the button.
- **Desktop range segments:** A row of four links (1M, 3M, 1Y, All) in one 1px Control Rule group with a 10px radius. Each segment is 34px tall, 14px at weight 650, with a 9px radius. Hover: Pale Sky Band fill. Current: navy fill, white text, `aria-current="page"`.

### Inputs / Fields
- **Phone field:** Ground fill, 1px Input Rule border, 10px radius, 48px tall, 12px side padding, 17px text in Ink, Temperature Red caret. The label sits above at 14px weight 600 in Ink Soft. A hint sits below at 14px in Ink Soft. Selects use the native menulist appearance.
- **Desktop field:** Ground fill, 1px Input Rule border, 10px radius, 46px tall, 12px side padding, 16px text in Ink, Temperature Red caret. Hover: Ink Soft border. Selects have 36px right padding and the stroked chevron image (`--chevron`) 14px from the right. The file input has a 1px dashed Input Rule border and a 34px outline file-selector button with an 8px radius. Fields stack 18px apart.
- **Number and date fields:** Number fields hide their spin buttons. Date and datetime fields align their text to the left.
- **Field pair:** A goal fieldset puts the target and the target date side by side (1 : 1.25 columns, 12px gap). The legend is 17px at weight 650 over a 1px Hairline rule. On Add weigh-in, `.add-pair` puts weight and body fat side by side (1.25 : 1 columns, 12px gap), with weight wider. On desktop, field pairs stack below 640px.
- **Choices:** Checkbox and radio lists on desktop. Each row is 46px, 16px text, with 1px Hairline rules. The checkbox is 18px with `accent-color` Ink.
- **Error:** An invalid field gets `aria-invalid="true"` and an Error border. The error text sits below at 14px weight 600 in Error.
- **Sign-in field:** Navy Ink fill, 1px Field Rule border, 10px radius, 50px tall, 14px side padding, 17px text in Sky Text. On focus the border and the outline change to Sky Fat.
- **Sign-in error:** A box above the fields with a 1px red border, red fill at 22% opacity, and white 15px text.

### Notices
A notice has a Pale Sky Band fill, 12px by 14px padding, a 10px radius, and 15px text at weight 600. It names the saved or added item, for example "Added 75.6 kg on Sat 28 Nov 2026." The desktop `.is-error` notice has a transparent fill, Error text, and a 1px Error border.

### Navigation
- **Phone tab bar:** Three equal cells: Today, Weigh-ins, and Profile. Each cell is 54px tall with a 24px line icon over an 11px label in Ink Soft. The current tab uses Tab On for the icon and the label, weight 700, a 2.4 icon stroke, and a 3px Tab On rule across the top of the cell. The tab bar has a ground fill and a 1px Hairline top rule. The focus ring sits inside the cell (offset -4px).
- **Desktop top bar:** 52px tall on the navy field, with a 1px Sky Rule line below it. The links are 15px at weight 500 in Sky Soft. Hover: Sky Text. The current link is Sky Text at weight 650 with a 3px Sky Text rule along the bottom. The right group holds the Phone app link, the Admin link for staff, the user name after a Sky Rule divider, and the Sign out button. The focus ring on the navy field is Sky Fat, offset -4px.
- **Narrow-screen menu:** Below 1040px, a `<details class="menu">` replaces the top bar. The summary is 52px tall with a line icon that changes from three bars to a cross. Rows are 46px tall, 17px in Sky Soft, separated by Sky Rule lines. The current row is Sky Text at weight 650.
- **Section tabs:** Inside the desktop page heading, for views of one section (Measurements: list, graph, import). The tabs are 42px tall, 15px in Sky Soft, 24px apart. The current tab is Sky Text at weight 650 with a 3px Sky Text rule along the bottom edge of the navy field.
- **Links:** Links use the parent text colour with a 1px underline at a 3px offset. A skip link at the top of each desktop page shows on focus.

### Page heading (desktop)
The page heading sits on the navy field below the top bar. It holds the page title (Page title style), an optional count line at 15px in Sky Soft with the figure in Sky Text, and the heading buttons on the right. On Overview, the heading holds the display name and the latest reading in the Display style, with the time and body fat stacked beside it.

### Meteogram (signature component)
The chart shows, from back to front: pale sky bands on alternate time columns, the baseline and grid lines in Hairline, the Today rule, the target-date rule, the goal line, body-fat bars in Rain Blue along the base, raw reading dots, the red trend curve, the forecast dots, the ETA ring, the base-point ring, the today marker, and the labels. The figcaption below the chart holds the change figure with its caption, then a legend with keys for Trend, Weigh-ins, Forecast, Goal, and the body-fat range. The Forecast and Goal keys show only when the chart draws them.

With a weight goal, the forecast elements are:
- **Forecast** (`.forecast`): red round dots that continue the trend from the today marker.
- **Goal line** (`.goal-line`): a dashed ink rule across the chart at the target weight. The goal label ("Goal 72.0") sits above its right end in the Axis style at weight 650 in Ink.
- **Today rule** (`.now`): a dotted Ink Soft rule at today, with a "Today" label at the top.
- **Target-date rule** (`.target-date`): a dotted Ink rule with a date label at the top, when the target date is inside the pane. When this rule is near the right edge, the goal label moves to the left of it.
- **Target past the pane:** the goal label reads "Goal 72.0 · 28 Mar" and sits to the left of the Today rule. A drawn chevron (`.goal-chevron`) sits at the right end of the goal line.
- **ETA** (`.eta`): a hollow red ring on the goal line where the forecast reaches it.

With motion allowed, the curve draws from left to right in 900ms (`cubic-bezier(0.16, 1, 0.3, 1)`). The today and base markers scale in over 420ms after a 620ms delay. With `prefers-reduced-motion: reduce`, the chart shows at once. Phone page navigations use a cross-document view transition, and the phone header has the transition name `sky`.

### Goal block
Each goal starts with a 1.5px ink rule. The goal name (17px, 650) sits on the left and the target with its optional date (15px, 500, Ink Soft) on the right. A trend line follows at 14px in Ink Soft, then a verdict sentence at 15px with the key date in weight 650. On desktop, an unset goal shows its name at weight 500 in Ink Soft.

### Projection table
The projection table follows the verdict. The caption "Projected at the end of each month" uses the 12px Label style. Alternate rows have the Pale Sky Band fill. The rows have no rules between them. A 1px Hairline rule sits at the top and the bottom of the body. Cells have 10px side padding. Each row has the month on the left in Ink Soft and the value on the right at weight 600. The target-date row uses Ink at weight 600 for its date, with "target date" after it in Ink Soft. A row that reaches the goal shows "At goal" at 11px uppercase in Rain Blue Ink before the value.

### History rows (phone)
Weigh-ins opens with a count line ("245 readings") at 14px in Ink Soft. Each month starts with a Label heading on a 1.5px ink rule. Each row shows the date and time on the left, the body fat in Rain Blue Ink in the centre, and the weight on the right. 1px Hairline rules separate the rows. After an add, the new row (`li.is-new`) has a Pale Sky Band fill with a 6px radius, extended 10px past the column on each side. It shows once.

### Data tables (desktop)
Headers use the 12px Label style in Ink Soft over a 1.5px ink rule. Cells are 15px with 11px by 14px padding and a 1px Hairline rule below. The first and last cells have no outer padding. Hover: the row gets a Pale Sky Band fill. Numbers align right and do not wrap. The weight cell is 16px at weight 600. Body fat uses Rain Blue Ink. Status tags use the 11px Label style in Ink Soft, or Ink when on. Below 640px, `.hide-narrow` columns are hidden and side padding drops to 8px. A pager below the table holds the previous and next buttons and the page count.

### Label/value lists and link rows (desktop)
- **Label/value list (`.facts`):** A 1.5px ink rule on top, then rows with 11px vertical padding and a 1px Hairline rule below. The label is 14px in Ink Soft. The value is 16px at weight 600.
- **Link rows (`.links`):** A 1.5px ink rule on top, then rows with 12px vertical padding and a 1px Hairline rule below. Each row has a name (16px, 600), a note below it (14px, Ink Soft), and an optional count on the right (17px, 600; a zero count is 400 in Ink Soft). Hover underlines the name. The Overview device rows use the note for "Last upload … · Battery 72 %".

### Registration steps (desktop)
The steps are a numbered list. Each step has a 1px Hairline rule on top (1.5px ink on the first step) and a 48px left indent. The number sits in a 30px circle with a 1.5px ink ring, 15px at weight 650. The step heading is 17px at weight 650. The text is Ink Soft at 64ch maximum. The command box (`.command`) is mono 14px on a Pale Sky Band fill with 14px by 16px padding and a 10px radius; values to replace are Temperature Red. Inline `code` is mono on Pale Sky Band with a 4px radius and does not wrap. The status page shows a 10px Rain Blue waiting dot that pulses over 1.6s. The pulse is off under reduced motion.

## Do's and Don'ts

### Do:
- **Do** put the latest weight in the navy field at 56px, weight 600, with "kg" at 19px in Sky Soft, and the time and body fat beside it.
- **Do** keep the phone header and the phone tab bar fixed and scroll only the sheet.
- **Do** use Temperature Red for the trend curve, the forecast, the today marker, and the change figure in both directions of change.
- **Do** use the Error token for form validation and error messages only.
- **Do** use the neutral outline button for destructive actions.
- **Do** show body fat in the blue family and at a smaller size than weight.
- **Do** use tabular numerals for every number.
- **Do** use the 13px uppercase Label style in Ink Soft for every section label.
- **Do** band alternate projection-table rows in Pale Sky Band, with rules only at the top and bottom of the body.
- **Do** separate surfaces with flat colour and 1px hairlines.
- **Do** give every token on the white ground a value in the `prefers-color-scheme: dark` block of both stylesheets.
- **Do** draw icons as inline SVG lines with a `currentColor` stroke.
- **Do** respect `prefers-reduced-motion` for the chart animation and the waiting dot.
- **Do** add the safe-area insets to the phone header top padding and the tab bar bottom padding.
- **Do** keep chart text near 12px on screen on desktop with container queries.

### Don't:
- **Don't** use `box-shadow` or gradients on any surface, the range menu included.
- **Don't** stack content in cards on a grey ground.
- **Don't** use red to mean a bad result. Red belongs to the trend.
- **Don't** add a second accent hue. The palette is navy, red, and blue on neutral grounds.
- **Don't** put the wordmark in a header. The wordmark appears only on the sign-in pages.
- **Don't** load fonts, stylesheets, or scripts from a CDN. Both surfaces must run offline on the LAN with no build step.
