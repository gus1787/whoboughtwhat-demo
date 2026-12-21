"""Run with: python3 -m unittest discover tests"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "scripts")]

import csv_import
import db_utils
from generate_sample_data import generate


class PipelineTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.database = self.folder / "test.db"

    def load(self, tables):
        for name, (header, rows) in tables.items():
            with open(self.folder / f"{name}.csv", "w", newline="") as file:
                csv.writer(file).writerows([header, *rows])
        for name in tables:
            csv_import.csv_import_pipeline(
                csv_import.CSVImport(f"{name}.csv", name), self.database, self.folder
            )

    def query(self, sql):
        connection = db_utils.create_connection(self.database)
        try:
            return db_utils.db_query(connection, sql)
        finally:
            connection.close()

    def answer(self, prefix):
        return self.query(next((ROOT / "sql").glob(f"{prefix}_*.sql")).read_text())

    def test_same_seed_gives_same_data(self):
        self.assertEqual(generate(customers=20), generate(customers=20))

    def test_running_the_import_twice_does_not_duplicate_rows(self):
        tables = generate(customers=20)
        self.load(tables)
        self.load(tables)
        for name, (_, rows) in tables.items():
            self.assertEqual(self.query(f"SELECT COUNT(*) FROM {name}")[0][0], len(rows))

    def test_the_four_answers(self):
        tables = generate(customers=0, offers=0)
        tables["customer_offers"][1].extend([
            [1, 1, 1, "2025-06-01 00:00:00", "2025-06-02 00:00:00"],
            [2, 1, 2, "2025-06-01 00:00:00", ""],
            [3, 2, 1, "2025-01-01 00:00:00", ""],
            [4, 3, 1, "", ""],
        ])
        tables["customer_offer_redemptions"][1].append([1, 1, 2, 2, 1.5, "2025-06-02 00:00:00"])
        self.load(tables)
        self.assertEqual(self.answer("01"), [(1, 2), (2, 1), (3, 0)])
        self.assertEqual(self.answer("02"), [(2, "2025-01-01 00:00:00"), (3, None)])
        self.assertEqual(self.answer("03"), [(1, 2, 1, 50.0), (2, 1, 0, 0.0), (3, 0, 0, None)])
        self.assertEqual(self.answer("04"), [(1, 3.0), (2, 0), (3, 0)])


if __name__ == "__main__":
    unittest.main()
