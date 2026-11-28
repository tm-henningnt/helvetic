---
name: helvetic
description: A private phone app that shows one household member's weight as a forecast graphic.
colors:
  forecast-navy: "#13243A"
  navy-ink: "#0B1626"
  sky-text: "#FFFFFF"
  sky-soft: "#B9C8DB"
  sky-fat: "#9CC3F5"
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
  control-ground: "#FFFFFF"
  control-rule: "#CBD6E3"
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
  control-ground-dark: "#0B1626"
  control-rule-dark: "#2A3C57"
typography:
  display:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "76px"
    fontWeight: 600
    lineHeight: 0.9
    letterSpacing: "-0.04em"
    fontFeature: "tnum"
  headline:
    fontFamily: "-apple-system, BlinkMacSystemFont, \"SF Pro Text\", \"Segoe UI\", Roboto, system-ui, sans-serif"
    fontSize: "44px"
    fontWeight: 600
    letterSpacing: "-0.03em"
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
rounded:
  control: "10px"
  focus: "4px"
spacing:
  pad: "24px"
  row: "12px"
  stack: "14px"
  section: "30px"
components:
  sky-header:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
    padding: "18px 24px 28px"
  segmented-control:
    backgroundColor: "{colors.control-ground}"
    textColor: "{colors.ink-soft}"
    rounded: "{rounded.control}"
    height: "40px"
  segmented-control-current:
    backgroundColor: "{colors.forecast-navy}"
    textColor: "{colors.sky-text}"
  button-outline:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "46px"
  button-primary:
    backgroundColor: "{colors.sky-text}"
    textColor: "{colors.forecast-navy}"
    rounded: "{rounded.control}"
    height: "52px"
  button-primary-active:
    backgroundColor: "{colors.sky-soft}"
  input:
    backgroundColor: "{colors.navy-ink}"
    textColor: "{colors.sky-text}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "50px"
  history-row:
    textColor: "{colors.ink}"
    typography: "{typography.figure}"
    padding: "12px 0"
    height: "46px"
---

# Design System: helvetic

## Overview

**Creative North Star: "The Meteogram"**

The app shows weight as a weather forecast graphic. A navy header field holds the latest reading. Below it, a white ground holds the trend change, a range control, a forecast chart, and the reading history. The chart shows a smoothed red trend curve through raw reading dots, with body-fat bars along its base. Today is pinned at the right edge of the chart.

The system is flat and dense. Colour comes from flat fills and hairline rules. The app has no shadows, no gradients, and no stacked cards on a grey ground. Figures use tabular numerals so that columns of readings align.

This world covers the phone surface at `/app/` only: the sign-in page and the main page. The other pages (`/`, `/scales/`, `/measurements/`, `/users/`, and the Django admin) use stock Bootstrap 3. They are not part of this system.

**Key Characteristics:**
- A navy header field over a white ground, in light mode and dark mode.
- One red trend curve per chart, with today marked by a red dot.
- Alternate time columns banded in pale sky.
- Body fat in rain blue, always secondary to weight.
- Tabular figures in every number.
- Flat colour, hairline rules, no shadows.

## Colors

The palette is a weather-chart palette: navy, white, pale sky, temperature red, and rain blue. Each token has a dark-mode value under `prefers-color-scheme: dark`. The dark values carry the `-dark` suffix in the frontmatter.

### Primary
- **Forecast Navy** (`forecast-navy`): The header field, the current segment of the range control, and the sign-in page background. It is also the light-mode text colour (`ink`). In dark mode the header lifts to `forecast-navy-dark` so that it separates from the near-black ground.
- **Temperature Red** (`temperature-red`): The trend curve, the today marker, the base-point ring, the change figure, and the text selection. In dark mode it lightens to `temperature-red-dark`.

### Secondary
- **Rain Blue** (`rain-blue`): The body-fat bars in the chart and the keyboard focus ring. The bars use 0.78 opacity.
- **Rain Blue Ink** (`rain-blue-ink`): Body-fat values as text in the history rows. It is darker than Rain Blue so that small text keeps its contrast.
- **Sky Fat** (`sky-fat`): The body-fat value in the header, the input caret, and the focus ring on the navy sign-in page.

### Neutral
- **Ground** (`ground`): The page background under the header. Dark mode uses `ground-dark`.
- **Ink** (`ink`) and **Ink Soft** (`ink-soft`): Primary text and secondary text (times, captions, axis labels, footer links).
- **Sky Text** (`sky-text`) and **Sky Soft** (`sky-soft`): Primary and secondary text on the navy field.
- **Pale Sky Band** (`pale-sky-band`): The alternate time columns in the chart, and the pressed state of a segment.
- **Hairline** (`hairline`): Grid lines, the chart baseline, history row dividers, and the footer rule.
- **Reading Dot** (`reading-dot`): The raw reading dots. It is ink at reduced opacity.
- **Control Ground** and **Control Rule** (`control-ground`, `control-rule`): The fill and the 1px border of the range control and the outline button.
- **Navy Ink** and **Field Rule** (`navy-ink`, `field-rule`): The fill and the border of text fields on the sign-in page.

### Named Rules
**The Trend Owns Red Rule.** Temperature Red marks the trend: the curve, the today marker, and the change figure. The change figure is red for a loss and for a gain. Red does not mean good or bad. The one other use is the sign-in error box.

**The Weight Leads Rule.** Weight uses ink, navy, and red. Body fat uses the blue family only (`rain-blue`, `rain-blue-ink`, `sky-fat`) and a smaller size.

## Typography

**Font:** the system UI stack (`-apple-system`, SF Pro Text, Segoe UI, Roboto, `system-ui`). The app loads no web font. The surface brief requires no CDN and no build step.

**Character:** One family carries every role. Size and weight make the hierarchy. All text uses tabular numerals (`font-variant-numeric: tabular-nums` on `body`).

### Hierarchy
- **Display** (600, 76px, line-height 0.9, -0.04em): The latest weight in the header. The unit "kg" follows at 22px in Sky Soft, on the same baseline.
- **Headline** (600, 44px, -0.03em): The lowercase `helvetic` wordmark on the sign-in page.
- **Title** (650, 22px, -0.01em): The trend change figure and the empty-state heading. The empty header reading ("No weigh-ins yet") uses 600, 34px, -0.02em.
- **Figure** (600, 17px): The weight in each history row, right-aligned. The user name in the header uses the same size.
- **Body** (400, 16px, line-height 1.4): Running text. The date in a history row uses 16px at weight 500.
- **Secondary** (400, 15px): Header metadata, the change caption, and the footer-level text. History times and body-fat values use 14px.
- **Label** (650, 13px, 0.04em, uppercase): The month heading over each history group. It sits on a 1.5px ink rule.
- **Axis** (400, 11.5px): Chart axis labels and the legend (13px). Axis text has a 3px halo in the ground colour (`paint-order: stroke`) so that it reads over bands and dots.

### Named Rules
**The Tabular Rule.** Every number uses tabular figures. Weight values show one decimal place.

## Layout

The app is a single column for a phone. The content width is 400px maximum and centres on wider screens. The side gutter is 24px (`pad`).

The page has two zones. The header field runs full width in navy. Its top padding adds `env(safe-area-inset-top)` for the standalone iPhone mode, and a navy block above it covers the overscroll area. The white sheet below adds `env(safe-area-inset-bottom)` to its bottom padding.

The order on the main page is: header (name, wordmark, latest weight, time, body fat), change figure, range control (1M, 3M, 1Y, All), meteogram, legend, history grouped by month, footer links.

Vertical rhythm uses 14px between the change figure, the control, and the chart. The history starts 30px below the chart. History rows are 46px minimum with 12px vertical padding and a three-column grid (date, body fat, weight at 64px). Touch targets are 40px minimum for segments and 44px minimum for footer links.

### Meteogram geometry
The chart is an SVG with a 360 × 226 viewBox that scales to the column width. A 24-unit gutter on the left holds the weight labels. The weight plot spans y 14 to 168. The body-fat band spans y 176 to 204. Time labels sit at y 220 to 222. Bands alternate by week for ranges up to 120 days, by month up to three years, and by year above that.

## Elevation & Depth

The system is flat. It uses no `box-shadow` and no gradients. Depth comes from two tonal planes: the navy header field over the white ground. Inside the chart, the pale sky bands give the only tonal layering.

### Named Rules
**The Flat Forecast Rule.** Surfaces are flat fills separated by colour and 1px hairlines. Do not add shadows to show elevation.

## Shapes

Controls use a 10px radius: the range control, the outline button, text fields, the sign-in button, and the error box. The focus ring uses a 4px radius. The header field, the history rows, and the chart have square edges. Borders are 1px. The month heading rule is 1.5px.

Chart marks are round. Reading dots have a 2.6 radius. The base point is a 4-radius ring. The today marker is a 5-radius red dot with a 2px ground-colour stroke. The curve is 3 units wide with round caps and joins.

## Components

### Buttons
- **Shape:** 10px radius (`control`).
- **Primary:** The sign-in button. White fill, navy text, 17px at weight 650, 52px tall, no border. It appears only on the navy sign-in page.
- **Pressed:** The primary fill changes to Sky Soft.
- **Outline:** The "Show older readings" button. Ground fill, ink text at 15px weight 600, 1px Control Rule border, 46px tall, full width.
- **Text button:** "Sign out" in the footer looks like a footer link: no fill, underline 1px at 3px offset.

### Segmented control (range)
- **Style:** Four equal columns in a 1px Control Rule border, 10px radius, 40px tall. Labels are 14px at weight 600 in Ink Soft. 1px rules separate the segments.
- **Current:** Navy fill with white text, marked with `aria-current="page"`.
- **Pressed:** Pale Sky Band fill. Colour changes take 160ms ease-out.
- **Focus:** The focus ring sits inside the segment (offset -3px).

### Inputs / Fields
- **Style:** Navy Ink fill, 1px Field Rule border, 10px radius, 50px tall, 14px side padding, 17px text in Sky Text.
- **Focus:** The border and the outline change to Sky Fat.
- **Error:** A box above the fields with a 1px red border and red fill at 22% opacity, white 15px text.

### Navigation
The app has no navigation bar. The range control changes the chart range through the `range` query parameter. The footer holds text links: "Export CSV", "Full site", and "Sign out". Links use the parent text colour with a 1px underline at a 3px offset.

### Meteogram (signature component)
The chart shows, from back to front: pale sky bands on alternate time columns, the baseline and grid lines in Hairline, body-fat bars in Rain Blue along the base, raw reading dots, the red trend curve, the base-point ring, the today marker, and the axis labels. The trend curve breaks when two readings are more than 21 days apart. A legend below the chart names the trend, the weigh-ins, and the body-fat range.

With motion allowed, the curve draws from left to right in 900ms (`cubic-bezier(0.16, 1, 0.3, 1)`). The today and base markers scale in over 420ms after a 620ms delay. With `prefers-reduced-motion: reduce`, the chart shows at once. Page navigations use a cross-document view transition, and the header has the transition name `sky`.

### History rows
Each month starts with a Label heading on a 1.5px ink rule. Each row shows the date and time on the left, the body fat in Rain Blue Ink in the centre, and the weight on the right. 1px Hairline rules separate the rows.

## Do's and Don'ts

### Do:
- **Do** put the latest weight in the navy header at 76px, weight 600, with "kg" at 22px in Sky Soft.
- **Do** use Temperature Red for the trend curve, the today marker, and the change figure in both directions of change.
- **Do** show body fat in the blue family and at a smaller size than weight.
- **Do** use tabular numerals for every number.
- **Do** separate surfaces with flat colour and 1px hairlines.
- **Do** give every colour token a value in the `prefers-color-scheme: dark` block.
- **Do** respect `prefers-reduced-motion` for the chart animation.
- **Do** add the safe-area insets to the header top padding and the sheet bottom padding.

### Don't:
- **Don't** use `box-shadow` or gradients on any surface.
- **Don't** stack content in cards on a grey ground.
- **Don't** use red to mean a bad result. Red belongs to the trend.
- **Don't** add a second accent hue. The palette is navy, red, and blue on neutral grounds.
- **Don't** load fonts or scripts from a CDN. The app must run offline on the LAN with no build step.
