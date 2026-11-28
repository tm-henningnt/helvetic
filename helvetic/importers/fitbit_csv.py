# -*- mode: python; indent-tabs-mode: nil; tab-width: 4 -*-
from datetime import timezone
from decimal import Decimal

from dateutil.parser import parse as parse_date

from .base import CsvImporter, CsvParseError
from .registry import registry

_LBS_TO_KG = Decimal('0.453592')


@registry.register
class FitbitCsvImporter(CsvImporter):
    label = 'Fitbit CSV'
    sniff_fields = frozenset({'date', 'weight', 'bmi', 'fat'})
    needs_weight_unit = True

    def parse(self, file_obj, weight_unit='kg', **kwargs):
        if weight_unit not in ('kg', 'lbs'):
            raise CsvParseError(f'Unknown weight unit: {weight_unit!r}')

        rows = self._read_csv(file_obj)
        results = []
        for i, row in enumerate(rows, start=2):
            date_str = (row.get('date') or '').strip()
            try:
                when = parse_date(date_str)
                if when.tzinfo is None:
                    when = when.replace(tzinfo=timezone.utc)
            except (ValueError, TypeError, OverflowError) as e:
                raise CsvParseError(f'Row {i}: bad date: {date_str!r}') from e

            weight_str = (row.get('weight') or '').strip()
            weight_grams = self._weight_grams(
                weight_str, i, _LBS_TO_KG if weight_unit == 'lbs' else Decimal(1))
            body_fat = self._body_fat((row.get('fat') or '').strip(), i)

            results.append({'when': when, 'weight_grams': weight_grams, 'body_fat': body_fat})
        return results
