'''Command line interface for the CSV to JSON converter.'''
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

from .store import record_run


def validate_headers(fieldnames: Sequence[str] | None) -> list[str]:
    if not fieldnames:
        raise ValueError('CSV file has no header row')
    cleaned = [name.strip() for name in fieldnames]
    if any(not name for name in cleaned):
        raise ValueError('CSV header contains an empty column name')
    if len(set(cleaned)) != len(cleaned):
        raise ValueError('CSV header contains duplicate column names')
    return list(fieldnames)


def convert_csv(path: Path, encoding: str = 'utf-8-sig') -> list[dict[str, str]]:
    with path.open('r', encoding=encoding, newline='') as handle:
        reader = csv.DictReader(handle)
        headers = validate_headers(reader.fieldnames)
        records: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f'row {line_number} has more fields than the header')
            record: dict[str, str] = {}
            for header in headers:
                value = row.get(header)
                record[header] = '' if value is None else value
            records.append(record)
    return records


def write_json(path: Path, records: Iterable[dict[str, str]], indent: int = 2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as handle:
        json.dump(list(records), handle, ensure_ascii=False, indent=indent)
        handle.write('\n')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='csv2json',
        description='Convert a CSV file with a header row into a JSON array.',
    )
    parser.add_argument('input', type=Path, help='CSV file to read')
    parser.add_argument('--out', type=Path, required=True, help='JSON file to write')
    parser.add_argument('--db', type=Path, help='optional SQLite file for run history')
    parser.add_argument('--indent', type=int, default=2, help='JSON indentation (default: 2)')
    parser.add_argument('--encoding', default='utf-8-sig', help='input text encoding')
    return parser


def run(args: argparse.Namespace) -> int:
    records = convert_csv(args.input, encoding=args.encoding)
    write_json(args.out, records, indent=args.indent)
    if args.db is not None:
        record_run(
            args.db,
            source=args.input,
            target=args.out,
            row_count=len(records),
            created_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
        )
    return len(records)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        count = run(args)
    except (OSError, csv.Error, ValueError) as exc:
        print(f'csv2json: {exc}', file=sys.stderr)
        return 2
    print(f'wrote {count} rows to {args.out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
