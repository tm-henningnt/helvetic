# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
trend.py - smoothed weight trend and meteogram geometry for the phone app.

The trend is an exponential moving average that weights each reading by the
time since the previous one, so gaps and several weigh-ins on one day do not
distort it.
"""
import math
from dataclasses import dataclass, field
from datetime import timedelta

# Time constant of the smoothing, in days.
TREND_TAU_DAYS = 10.0

# The trend line breaks when two readings are further apart than this.
GAP_BREAK = timedelta(days=21)

RANGES = {
  '1m': ('1M', 'last 30 days', timedelta(days=30)),
  '3m': ('3M', 'last 3 months', timedelta(days=91)),
  '1y': ('1Y', 'last year', timedelta(days=365)),
  'all': ('All', 'all time', None),
}
DEFAULT_RANGE = '1m'

# Chart canvas in SVG user units.
WIDTH = 360
# The weight labels sit in a gutter left of the plot.
GUTTER = 24
PLOT_TOP = 14
PLOT_BOTTOM = 168
FAT_TOP = 176
FAT_BOTTOM = 204
LABEL_Y = 220
HEIGHT = 226


@dataclass
class Point:
  when: object
  weight: float
  body_fat: float | None
  trend: float


def smooth(readings):
  """
  Return a list of Points for (when, weight_kg, body_fat) tuples in
  chronological order.
  """
  points = []
  trend = None
  prev = None
  for when, weight, body_fat in readings:
    if trend is None:
      trend = weight
    else:
      dt = (when - prev).total_seconds() / 86400
      alpha = 1 - math.exp(-max(dt, 0) / TREND_TAU_DAYS)
      # A reading on the same instant still counts a little.
      alpha = max(alpha, 0.02)
      trend += alpha * (weight - trend)
    points.append(Point(when, weight, body_fat, trend))
    prev = when
  return points


def trend_change(points, start):
  """
  Return the change in trend over the range that begins at start, and the
  time the comparison starts from. None when there is nothing to compare.
  """
  if len(points) < 2:
    return None, None
  latest = points[-1]
  if start is None:
    base = points[0]
  else:
    # A reading before the range counts as the base only when it is close
    # to the range start. Otherwise the change would span an old gap.
    before = [p for p in points if start - GAP_BREAK <= p.when <= start]
    after = [p for p in points if p.when >= start]
    if before:
      base = before[-1]
    elif after:
      base = after[0]
    else:
      return None, None
  if base is latest:
    return None, None
  return latest.trend - base.trend, base.when


def smooth_path(coords):
  """
  Return an SVG path through coords as Catmull-Rom curves converted to
  cubic Bezier segments. The curve passes through every point.
  """
  d = [f'M{coords[0][0]} {coords[0][1]}']
  for i in range(len(coords) - 1):
    p0 = coords[i - 1] if i > 0 else coords[i]
    p1, p2 = coords[i], coords[i + 1]
    p3 = coords[i + 2] if i + 2 < len(coords) else p2
    c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
    c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
    d.append(f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]}')
  return ' '.join(d)


def nice_step(span):
  for step in (0.5, 1, 2, 5, 10, 20):
    if span / step <= 4:
      return step
  return 50


@dataclass
class Chart:
  width: int = WIDTH
  height: int = HEIGHT
  plot_top: int = PLOT_TOP
  plot_bottom: int = PLOT_BOTTOM
  fat_top: int = FAT_TOP
  fat_bottom: int = FAT_BOTTOM
  bands: list = field(default_factory=list)
  labels: list = field(default_factory=list)
  gridlines: list = field(default_factory=list)
  dots: list = field(default_factory=list)
  paths: list = field(default_factory=list)
  fat_bars: list = field(default_factory=list)
  fat_bar_width: float = 4
  fat_range: tuple | None = None
  today: tuple | None = None
  base: tuple | None = None
  summary: str = ''


def _x(when, t0, t1):
  span = (t1 - t0).total_seconds() or 1
  return round(GUTTER + 4 + (when - t0).total_seconds() / span * (WIDTH - GUTTER - 12), 1)


def _month_start(d):
  return d.replace(day=1)


def _add_month(d):
  return d.replace(year=d.year + 1, month=1) if d.month == 12 else d.replace(month=d.month + 1)


def _band_edges(t0, t1, unit):
  """
  Yield band start datetimes (aware, in t0's zone) from t0 up to t1.
  """
  if unit == 'week':
    d = t0.replace(hour=0, minute=0, second=0, microsecond=0)
    d -= timedelta(days=d.weekday())
    while d < t1:
      yield d
      d += timedelta(days=7)
  else:
    step = 12 if unit == 'year' else 1
    d = _month_start(t0.replace(hour=0, minute=0, second=0, microsecond=0))
    if unit == 'year':
      d = d.replace(month=1)
    while d < t1:
      yield d
      for _ in range(step):
        d = _add_month(d)


def build_chart(points, t0, t1, tz, base_when=None):
  """
  Lay out the meteogram for the points between t0 and t1. Times are aware.
  base_when marks the reading that the trend change is measured from.
  """
  chart = Chart()
  visible = [p for p in points if t0 <= p.when <= t1]
  t0 = t0.astimezone(tz)
  t1 = t1.astimezone(tz)
  days = (t1 - t0).days

  unit = 'week' if days <= 120 else ('month' if days <= 3 * 366 else 'year')
  edges = list(_band_edges(t0, t1, unit))
  label_every = max(1, math.ceil(len(edges) / 4))
  for i, start in enumerate(edges):
    x0 = max(_x(start, t0, t1), GUTTER)
    end = edges[i + 1] if i + 1 < len(edges) else t1
    x1 = min(_x(end, t0, t1), WIDTH)
    if i % 2 == 0:
      chart.bands.append((x0, round(x1 - x0, 1)))
    if i % label_every == 0 and start >= t0 - timedelta(days=1):
      if unit == 'week':
        text = f'{start.strftime("%b")} {start.day}'
      elif unit == 'month':
        text = start.strftime('%b %Y') if start.month == 1 or i == 0 else start.strftime('%b')
      else:
        text = str(start.year)
      chart.labels.append((x0 + 2, text))

  if not visible:
    return chart

  # Weight axis from the raw readings and the trend, padded to whole steps.
  values = [p.weight for p in visible] + [p.trend for p in visible]
  lo, hi = min(values), max(values)
  span = max(hi - lo, 1.0)
  step = nice_step(span)
  lo = math.floor((lo - span * 0.08) / step) * step
  hi = math.ceil((hi + span * 0.08) / step) * step

  def y(w):
    return round(PLOT_BOTTOM - (w - lo) / (hi - lo) * (PLOT_BOTTOM - PLOT_TOP), 1)

  v = lo + step
  while v < hi - step / 2:
    chart.gridlines.append((y(v), f'{v:g}'))
    v += step

  chart.dots = [(_x(p.when, t0, t1), y(p.weight)) for p in visible]

  segments = [[visible[0]]]
  for prev, p in zip(visible, visible[1:]):
    if p.when - prev.when > GAP_BREAK:
      segments.append([])
    segments[-1].append(p)
  # Longer ranges keep fewer trend points, so the curve shows the direction
  # and not the day-to-day steps. The last point of a segment always stays.
  min_gap = timedelta(days=7 if days > 120 else (2 if days > 45 else 0))
  for seg in segments:
    coords = []
    kept = None
    for p in seg:
      if kept is not None and p.when - kept < min_gap and p is not seg[-1]:
        continue
      coords.append((_x(p.when, t0, t1), y(p.trend)))
      kept = p.when
    if len(coords) == 1:
      continue
    chart.paths.append(smooth_path(coords))

  last = visible[-1]
  chart.today = (_x(last.when, t0, t1), y(last.trend))
  base = next((p for p in visible if p.when == base_when), None)
  if base is not None and base is not last:
    chart.base = (_x(base.when, t0, t1), y(base.trend))

  fats = [p for p in visible if p.body_fat is not None]
  if fats:
    flo = min(p.body_fat for p in fats)
    fhi = max(p.body_fat for p in fats)
    fspan = max(fhi - flo, 1.0)
    base = flo - fspan * 0.5
    top = fhi + fspan * 0.1
    full = FAT_BOTTOM - FAT_TOP
    chart.fat_range = (flo, fhi)
    chart.fat_bar_width = round(max(1.2, min(5.0, (WIDTH - GUTTER - 12) / max(len(fats), 1) * 0.55)), 1)
    for p in fats:
      h = max(2.0, (p.body_fat - base) / (top - base) * full)
      chart.fat_bars.append((
        round(_x(p.when, t0, t1) - chart.fat_bar_width / 2, 1),
        round(FAT_BOTTOM - h, 1),
        round(h, 1),
      ))

  chart.summary = (
    f'{len(visible)} weigh-ins from {visible[0].weight:.1f} to {last.weight:.1f} kg. '
    f'Trend now {last.trend:.1f} kg.'
  )
  return chart
