# -*- mode: python; indent-tabs-mode: nil; tab-width: 4 -*-
import abc
import csv
import io
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN


class CsvParseError(ValueError):
    pass


class CsvImporter(abc.ABC):
    label: str
    sniff_fields: frozenset  # lowercase header names

    @classmethod
    def sniff(cls, header_fields):
        return cls.sniff_fields.issubset(f.lower().strip() for f in header_fields)

    @abc.abstractmethod
    def parse(self, file_obj, **kwargs):
        """Returns list of dicts: {when, weight_grams, body_fat}"""

    def _read_csv(self, file_obj):
        """Reads rows as dicts with lowercase, stripped keys."""
        file_obj.seek(0)
        text = io.TextIOWrapper(file_obj, encoding='utf-8-sig')
        try:
            rows = []
            for row in csv.DictReader(text, strict=True):
                if None in row or None in row.values():
                    raise CsvParseError('A CSV row has a different number of fields than the header.')
                rows.append({key.lower().strip(): value for key, value in row.items()})
            return rows
        except (csv.Error, UnicodeError) as error:
            raise CsvParseError('The file must be a valid UTF-8 CSV.') from error
        finally:
            text.detach()

    @staticmethod
    def _weight_grams(value, row, kg_per_unit=Decimal(1)):
        try:
            weight = Decimal(value)
            if not weight.is_finite() or not 0 <= weight <= 2147483647:
                raise InvalidOperation
            grams = (weight * kg_per_unit * 1000).to_integral_value(rounding=ROUND_HALF_EVEN)
            if grams > 2147483647:
                raise InvalidOperation
            return int(grams)
        except (InvalidOperation, TypeError) as error:
            raise CsvParseError(f'Row {row}: bad weight: {value!r}') from error

    @staticmethod
    def _body_fat(value, row):
        if not value:
            return None
        try:
            fat = Decimal(value)
            if not fat.is_finite() or not 0 <= fat <= 100:
                raise InvalidOperation
            # Fitbit and the scale use 0 for 'not measured'.
            return fat.quantize(Decimal('0.001')) if fat else None
        except InvalidOperation as error:
            raise CsvParseError(f'Row {row}: bad body fat: {value!r}') from error
