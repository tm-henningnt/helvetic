---
version: 1
slug: "helvetic-templates-helvetic-app-index-html"
primary_target: "helvetic/templates/helvetic/app/index.html"
related_targets: ["helvetic/views/app.py","helvetic/static/helvetic/app/app.css"]
---

# Surface: phone app (`/app/`)

Mode: Operate. A household member opens the app on an iPhone after a weigh-in. It is added to the home screen and runs standalone.

Job: see the latest reading, the smoothed weight trend, and the history. Weight leads. Body fat is secondary.

Scope: a new `/app/` route only. The existing Bootstrap pages stay as they are. Each user sees only their own data.

Constraints: no CDN, no build step. Static files go through whitenoise in the Docker image. System fonts. kg only. This is a tracker, not a health app: no goals, BMI, streaks, or coaching.

Trend: an exponentially smoothed trend line through raw dots. The headline change compares trend values across the selected range.

## Direction contract

THESIS: Weight read like a weather forecast. A smoothed curve runs through the daily readings, and today is pinned at the right edge. This refuses the category default of cards stacked on system grey.

OWN-WORLD: The header field is forecast-navy #13243A with white type. The ground is white. Alternate time columns are banded in pale sky #EAF2F9. The trend curve is temperature red #D83B2D, raw readings are navy dots at reduced opacity, and body fat is rain-blue #3D7FD9 bars. Figures are tabular. Hairline rules are #E3E9F0. Colour is flat, with no shadows and no gradients.

STORY: The member sees today's weight and body fat first. They read the trend direction and its size over a range they choose. Then they scan the past readings, grouped by month.

FIRST VIEWPORT: A navy header (name, latest weight at 72px, time, body fat). Below it on white: the trend change figure, a 1M/3M/1Y/All segmented control, and a 220px meteogram (banded columns, red curve, dots, body-fat bars along the base). History rows start below the fold.

FORM: The Meteogram, position 1 on the ordered list (taken as the pick card). seed:a01dbca556b1ef0d

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
