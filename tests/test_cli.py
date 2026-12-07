import json
import tempfile
import unittest
from pathlib import Path

from csv2json.cli import convert_csv, main


class ConvertCsvTests(unittest.TestCase):
    def test_converts_rows_with_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'rows.csv'
            source.write_text('name,score\nAda,10\nGrace,12\n', encoding='utf-8')
            self.assertEqual(
                convert_csv(source),
                [
                    {'name': 'Ada', 'score': '10'},
                    {'name': 'Grace', 'score': '12'},
                ],
            )

    def test_header_only_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'empty.csv'
            source.write_text('name,score\n', encoding='utf-8')
            self.assertEqual(convert_csv(source), [])

    def test_empty_values_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'rows.csv'
            source.write_text('name,note\nAda,\n', encoding='utf-8')
            self.assertEqual(convert_csv(source), [{'name': 'Ada', 'note': ''}])

    def test_missing_header_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'empty.csv'
            source.write_text('', encoding='utf-8')
            with self.assertRaises(ValueError):
                convert_csv(source)

    def test_extra_fields_raise(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'wide.csv'
            source.write_text('name\nAda,extra\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                convert_csv(source)


class MainTests(unittest.TestCase):
    def test_writes_json_and_records_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'rows.csv'
            target = root / 'out' / 'rows.json'
            database = root / 'history.sqlite3'
            source.write_text('name,score\nAda,10\n', encoding='utf-8')
            code = main([str(source), '--out', str(target), '--db', str(database)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(target.read_text(encoding='utf-8')), [{'name': 'Ada', 'score': '10'}])
            self.assertTrue(database.exists())

    def test_missing_input_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'rows.json'
            code = main([str(Path(tmp) / 'missing.csv'), '--out', str(target)])
            self.assertEqual(code, 2)
            self.assertFalse(target.exists())


if __name__ == '__main__':
    unittest.main()
