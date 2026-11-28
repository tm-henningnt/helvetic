# -*- mode: python; indent-tabs-mode: nil; tab-width: 4 -*-
from datetime import timezone

from dateutil.parser import parse as parse_date

from .base import CsvImporter, CsvParseError
from .registry import registry


@registry.register
class HelveticCsvImporter(CsvImporter):
    label = 'Helvetic CSV'
    sniff_fields = frozenset({'date', 'weight_kg', 'body_fat_pct'})

    def parse(self, file_obj, **kwargs):
        rows = self._read_csv(file_obj)
        results = []
        for i, row in enumerate(rows, start=2):
            try:
                when = parse_date(row['date'])
                if when.tzinfo is None:
                    when = when.replace(tzinfo=timezone.utc)
            except (ValueError, KeyError, TypeError, OverflowError) as e:
                raise CsvParseError(f'Row {i}: bad date: {row.get("date")!r}') from e

            weight_grams = self._weight_grams(row.get('weight_kg'), i)
            body_fat = self._body_fat((row.get('body_fat_pct') or '').strip(), i)

            results.append({'when': when, 'weight_grams': weight_grams, 'body_fat': body_fat})
        return results
