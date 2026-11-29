---
version: 1
slug: "site-index-html"
primary_target: "site/index.html"
related_targets: ["site/style.css",".github/workflows/pages.yml"]
---

# Surface: public website (GitHub Pages, `site/index.html`)

Mode: Persuade. Visitors are other Fitbit Aria owners and self-hosters who find the repository. The page must make the offer clear (a self-hosted server for the Aria, with the optim web and phone app), show it working, and give a working path to set it up. It must state plainly who built what: the original project by Michael Farrell, the contributions of Colin Arnott and the BobMoron/helvetic fork, and this fork's work by Henning Naarlien-Tolpinrud, done with the help of OpenAI Codex and Anthropic Claude Code.

Constraints: static HTML and CSS in `site/`, deployed by GitHub Actions. No CDN, no tracking. System fonts. Synthetic demo data only in images. No claims beyond what the code does: tested on the original Aria with firmware 35; Aria 2 and Aria Air are not verified. Not affiliated with Fitbit or Google. AGPL-3.0.

## Direction contract

THESIS: The page is one weather map of the project. Sections are labelled pressure systems on a single continuous isobar chart, and a frontal line runs down the page from the problem to the install steps. It refuses the category default of a centred headline over a row of feature cards.

OWN-WORLD: The optim pre-dawn sky: navy #0B1830 through #13243A to blue #284E8C, a warm horizon glow (#F08A5D into #D83B2D), and the generated isobar texture over the whole page. White type, soft blue-grey secondary text (#C6D4E6). The trend red marks the frontal line and the one live curve. Pressure-system letters (H, L) and isobar rings in thin white lines. No shadows.

STORY: The visitor learns that the Aria can keep working without the Fitbit cloud. They see the phone app and the desktop pages, follow the front to "How it works", copy the setup commands, and read the credits before they go to GitHub.

FIRST VIEWPORT: A thin top bar with the helvetic wordmark and section links. Left: an H system (two isobar rings) holding the headline "Your Aria, back from the cloud.", one line of copy, the install commands in a dark box, and two actions (Set it up, View on GitHub). "Right: an L system (dashed ring) labelled "Fitbit cloud: not needed. Aria uploads: sent to your server." A dashed red front leaves the H system to the right, and the phone features strip rides on it at the lower right.

FORM: One weather map, dealt lead of the surface roll (my list position 7). seed:57602473fe7ef58b

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
