# -*- mode: python; indent-tabs-mode: nil; tab-width: 2 -*-
"""
projection.py - project goal metrics forward from the smoothed trend.

The projection is a straight line. Its slope is the least-squares slope of
the trend over the most recent SLOPE_WINDOW ending on the household date.
"""
import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta

from dateutil.relativedelta import relativedelta

from django.utils import timezone

from . import trend
from .models import Goal

SLOPE_WINDOW = timedelta(days=28)
# The slope needs readings that span at least this long.
MIN_SPAN = timedelta(days=7)
# A goal counts as reached when the trend is this close to the target.
TOLERANCE = 0.1
# A slope smaller than this, in units per day, counts as flat.
FLAT = 0.002
# Projections further out than this are not shown as a date.
HORIZON_DAYS = 5 * 365
DEFAULT_MONTHS = 6

METRICS = {
  Goal.WEIGHT: ('Weight', 'kg'),
  Goal.BODY_FAT: ('Body fat', '%'),
  Goal.BMI: ('BMI', ''),
}


@dataclass
class Series:
  """
  Trend values of one metric: a list of (when, value), oldest first.
  """
  values: list

  @property
  def latest(self):
    return self.values[-1] if self.values else None

  def slope_per_day(self, today=None):
    """
    Return the least-squares slope over the window, or None when the
    readings in the window span less than MIN_SPAN.
    """
    if not self.values:
      return None
    end = self.values[-1][0]
    today = today or timezone.localdate(end)
    cutoff = today - SLOPE_WINDOW
    window = [(w, v) for w, v in self.values if cutoff <= timezone.localdate(w) <= today]
    if len(window) < 2 or window[-1][0] - window[0][0] < MIN_SPAN:
      return None
    xs = [(w - end).total_seconds() / 86400 for w, _ in window]
    ys = [v for _, v in window]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
      return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def build_series(weight_points, fat_readings, height_mm):
  """
  Return a dict of metric to Series. weight_points are trend.Points.
  fat_readings are (when, body_fat) tuples, oldest first. BMI is left out
  when the height is unknown.
  """
  series = {Goal.WEIGHT: Series([(p.when, p.trend) for p in weight_points])}
  fat_points = trend.smooth((w, f, None) for w, f in fat_readings)
  series[Goal.BODY_FAT] = Series([(p.when, p.trend) for p in fat_points])
  if height_mm:
    h2 = (height_mm / 1000) ** 2
    series[Goal.BMI] = Series([(p.when, p.trend / h2) for p in weight_points])
  return series


@dataclass
class MonthRow:
  day: date
  value: float
  reached: bool
  is_target_date: bool = False


@dataclass
class GoalProjection:
  metric: str
  label: str
  unit: str
  target: float
  target_date: date | None
  current: float | None = None
  slope_per_week: float | None = None
  # One of: no_data, no_trend, reached, eta, far, never.
  status: str = 'no_data'
  eta: date | None = None
  # Days from the target date to the ETA. Negative means early.
  eta_vs_target: int | None = None
  value_at_target_date: float | None = None
  months: list = field(default_factory=list)


def _month_ends(today, until, months):
  """
  Yield month-end dates after today. Stop before until, or after the given
  number of months when until is None.
  """
  d = today
  count = 0
  while True:
    last = calendar.monthrange(d.year, d.month)[1]
    end = d.replace(day=last)
    if end > today:
      if until is not None and end >= until:
        return
      yield end
      count += 1
      if until is None and count >= months:
        return
    d = end + timedelta(days=1)


def project(goal, series, today):
  """
  Return a GoalProjection for a Goal and the Series of its metric. today is
  the local date.
  """
  label, unit = METRICS[goal.metric]
  target = float(goal.target)
  proj = GoalProjection(goal.metric, label, unit, target, goal.target_date)
  if series is None or series.latest is None:
    return proj

  observed, current = series.latest
  origin = timezone.localdate(observed)
  proj.current = current
  if today - origin > SLOPE_WINDOW or origin > today:
    proj.status = 'no_trend'
    return proj
  slope = series.slope_per_day(today)
  gap = target - current

  if abs(gap) <= TOLERANCE:
    proj.status = 'reached'
    return proj

  if slope is None:
    proj.status = 'no_trend'
    return proj
  proj.slope_per_week = slope * 7

  def value_on(day):
    return current + slope * (day - origin).days

  def reached_by(value):
    return value <= target + TOLERANCE if gap < 0 else value >= target - TOLERANCE

  if abs(slope) >= FLAT and (slope < 0) == (gap < 0):
    days = gap / slope
    if days > HORIZON_DAYS:
      proj.status = 'far'
    else:
      proj.status = 'eta'
      proj.eta = origin + timedelta(days=round(days))
      if goal.target_date:
        proj.eta_vs_target = (proj.eta - goal.target_date).days
  else:
    proj.status = 'never'
    if goal.target_date and goal.target_date > today:
      proj.value_at_target_date = value_on(goal.target_date)

  td = goal.target_date
  if td is None or td > today + relativedelta(months=1):
    for end in _month_ends(today, td, DEFAULT_MONTHS):
      v = value_on(end)
      proj.months.append(MonthRow(end, v, reached_by(v)))
    if td is not None:
      v = value_on(td)
      proj.months.append(MonthRow(td, v, reached_by(v), is_target_date=True))
  return proj


def describe_offset(days):
  """
  Return a short text for a number of days, such as '5 days' or '3 weeks'.
  """
  days = abs(days)
  if days < 14:
    return f'{days} day{"s" if days != 1 else ""}'
  if days < 63:
    return f'{round(days / 7)} weeks'
  months = round(days / 30.44)
  return f'{months} months'
