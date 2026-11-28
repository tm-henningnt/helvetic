---
version: 1
slug: "helvetic-templates-helvetic-app-index-html"
primary_target: "helvetic/templates/helvetic/app/index.html"
related_targets: ["helvetic/views/app.py","helvetic/static/helvetic/app/app.css"]
---

# Surface: phone app (`/app/`)

Mode: Operate. A household member opens the app on an iPhone after a weigh-in. It is added to the home screen and runs standalone.

Job: see the latest reading, the smoothed weight trend, goal projections, and the history. Weight leads. Body fat is secondary.

Shell: the header and a three-tab bar (Today, Weigh-ins, Profile) stay fixed. Only the sheet between them scrolls. The header is compact: the weight on the left, the time and body fat on the right. The range menu sits in the chart's corner. The trend change sits below the chart.

Add weigh-in (`/app/history/add/`): the user's request is "a simple form to input manual weigh-ins so users can input some history easily without using the full gui and csv import". The form takes a date and time, the weight, and an optional body fat. "Add and enter another" saves and reopens the form one day earlier, for back-filling. A confirmation names the saved reading.

Scope: a new `/app/` route only. The existing Bootstrap pages stay as they are. Each user sees only their own data.

Constraints: no CDN, no build step. Static files go through whitenoise in the Docker image. System fonts. kg only. This is a tracker: readings, trend, and goal projections (weight, body fat, BMI). No coaching, streaks, or food logs.

Trend: an exponentially smoothed trend line through raw dots. The headline change compares trend values across the selected range.

## Direction contract

THESIS: Weight read like a weather forecast. A smoothed curve runs through the daily readings. Without a weight goal, today is pinned at the right edge. With a weight goal, a forecast area follows the today pin: a dotted red continuation of the trend, a dashed goal rule, and the target date marked (in the chart, or as an edge mark when it is past the window). This follows the user's request: "draw the goal projection on the chart, and repeat the shading". This refuses the category default of cards stacked on system grey.

OWN-WORLD: The header field is a pre-dawn sky: a gradient from navy #0B1830 through #13243A to blue #284E8C, with a warm horizon glow (#F08A5D into #D83B2D) at the lower right and a generated isobar texture over it. Type on it is white. The ground is white with a faint pale-sky tint at the top. Alternate time columns are banded in pale sky #EAF2F9. The trend curve runs from warm #F08A5D to temperature red #D83B2D, with a shallow red glow under it that fades out near the curve. Raw readings are navy dots at reduced opacity, and body fat is rain-blue gradient bars. Primary actions use a navy-to-blue gradient. Figures are tabular. Hairline rules are #E3E9F0. There are no shadows. The gradients follow the user's request: "Add som coloring and gradients so it comes alive a bit". The sign-in screen and the empty states carry generated illustrations in the same sky palette. The product name on screen is optim.

STORY: The member sees today's weight and body fat first. They read the trend direction and its size over a range they choose. Then they scan the past readings, grouped by month.

FIRST VIEWPORT: A compact navy header: the display name (h1), the latest weight at 56px on the left, the time and body fat stacked on the right. No wordmark. Below it on white: a "Trend" section bar with the range menu (1M/3M/1Y/All dropdown) in its right corner, a 226-unit meteogram (banded columns, red curve, dots, body-fat bars along the base), then the trend change and the legend below the chart. With a weight goal the chart extends past today into a forecast area (at most half the history span, at least 21 days). Goals follow; their month tables use the chart's pale-sky band on alternate rows. A three-tab bar (Today, Weigh-ins, Profile) is fixed at the bottom. History is on the Weigh-ins tab. This layout follows the user's tightening request: "Header: Too tall ... no need for helvetic ... date ... + bodyfat % can go on the right side ... period selector can be a compact dropdown on the corner of the chart ... Trend description: move below the chart. Weigh-in history: Separate page".

FORM: The Meteogram, position 1 on the ordered list (taken as the pick card). seed:a01dbca556b1ef0d

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
