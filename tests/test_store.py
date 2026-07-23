import tempfile
import unittest
from pathlib import Path

from csv2json.store import recent_runs, record_run


class StoreTests(unittest.TestCase):
    def test_records_and_reads_recent_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            database = Path(tmp) / 'history.sqlite3'
            first = record_run(
                database,
                source=Path('a.csv'),
                target=Path('a.json'),
                row_count=2,
                created_at='2025-01-01T00:00:00+00:00',
            )
            second = record_run(
                database,
                source=Path('b.csv'),
                target=Path('b.json'),
                row_count=0,
                created_at='2025-01-02T00:00:00+00:00',
            )
            runs = recent_runs(database, limit=1)
            self.assertEqual(first, 1)
            self.assertEqual(second, 2)
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]['source'], 'b.csv')
            self.assertEqual(runs[0]['row_count'], 0)

    def test_rejects_invalid_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                recent_runs(Path(tmp) / 'history.sqlite3', limit=0)

    def test_rejects_negative_row_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                record_run(
                    Path(tmp) / 'history.sqlite3',
                    source=Path('a.csv'),
                    target=Path('a.json'),
                    row_count=-1,
                )


if __name__ == '__main__':
    unittest.main()
