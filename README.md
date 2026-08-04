# csv2json-cli

`csv2json` converts a CSV file with a header row into a JSON array. It keeps values as strings and can write a local SQLite history of each conversion.

## Quick start

```sh
python -m csv2json.cli rows.csv --out rows.json
```

Given `rows.csv`:

```csv
name,score
Ada,10
Grace,12
```

The command prints:

```text
wrote 2 rows to rows.json
```

`rows.json` contains:

```json
[
  {
    "name": "Ada",
    "score": "10"
  },
  {
    "name": "Grace",
    "score": "12"
  }
]
```

## How it works

- `csv.DictReader` reads the header row and maps each data row to an object.
- Header names must be non-empty and unique after trimming whitespace.
- Values are copied as strings; the converter does not coerce numbers or booleans.
- The default input encoding is `utf-8-sig`, so files with a byte-order mark load cleanly.
- Output directories are created when needed.
- With `--db`, each run is inserted into a `runs` table with source, target, row count, and UTC timestamp.

## Options

| Flag | Default | Purpose |
| --- | --- | --- |
| `input` | required | CSV file to read |
| `--out` | required | JSON file to write |
| `--db` | none | SQLite file for conversion history |
| `--indent` | `2` | Spaces used in the JSON output |
| `--encoding` | `utf-8-sig` | Encoding used to read the CSV |

## Run history

```sh
python -m csv2json.cli rows.csv --out rows.json --db history.sqlite3
```

The history is optional. Omit `--db` when a one-off conversion is enough.

## Development and tests

```sh
python -m unittest discover -s tests -v
python -m py_compile csv2json/*.py
```

The project uses only the Python standard library and targets Python 3.10 or newer.

## Limitations

- Rows with more fields than the header fail instead of being silently truncated.
- The delimiter is fixed at a comma.
- JSON output is an array of objects, not newline-delimited JSON.

## License

MIT. See `LICENSE`.
