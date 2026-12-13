"""Validate a single instrument's daily OHLCV file without importing it."""
import argparse
import csv
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ["date", "open", "high", "low", "close", "volume"]


def inspect_bars(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("Expected header " + ",".join(FIELDS))
    seen = set()
    previous = None
    issues = []
    count = 0
    for count, row in enumerate(reader, start=1):
        errors = []
        if None in row or None in row.values():
            errors.append("wrong column count")
        else:
            try:
                day = date.fromisoformat(row["date"])
                if day.isoformat() != row["date"]:
                    raise ValueError
            except ValueError:
                errors.append("expected YYYY-MM-DD")
            else:
                if day in seen:
                    errors.append("duplicate date")
                if previous and day < previous:
                    errors.append("out of order")
                seen.add(day)
                previous = day
            try:
                numbers = [Decimal(row[key]) for key in FIELDS[1:]]
                if not all(n.is_finite() for n in numbers):
                    raise ValueError
            except (InvalidOperation, ValueError):
                errors.append("missing or non-finite number")
            else:
                opening, high, low, close, volume = numbers
                if not (low <= opening <= high and low <= close <= high):
                    errors.append("price outside low/high range")
                if volume < 0:
                    errors.append("negative volume")
        if errors:
            issues.append({"line": reader.line_num, "errors": errors})
    if not count:
        raise ValueError("No observations")
    return {"rows": count, "invalid_rows": len(issues), "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            result = inspect_bars(stream)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
