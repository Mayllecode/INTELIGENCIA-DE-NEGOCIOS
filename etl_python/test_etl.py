"""Pruebas de reglas que protegen la carga y la granularidad de Olist."""
import csv
import tempfile
import unittest
from pathlib import Path

from etl import DATES, DECIMAL, HEADERS, ID_FIELDS, INTEGER, normalize, prepare


class OlistValidationTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parent
        self.temp = tempfile.TemporaryDirectory(dir=root, prefix="test-data-")
        assert Path(self.temp.name).resolve().is_relative_to(root)
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "source"
        self.source.mkdir()
        self.config = {"source_dir": self.source}
        for table, fields in HEADERS.items():
            row = {}
            for field in fields.split():
                value = "categoria"
                if field in ID_FIELDS:
                    value = "a" * 32
                elif field in DATES:
                    value = "2018-01-01 12:00:00"
                elif field in INTEGER | DECIMAL:
                    value = "1"
                elif field.endswith("_state"):
                    value = "SP"
                elif field.endswith("zip_code_prefix"):
                    value = "01000"
                elif field == "order_status":
                    value = "delivered"
                row[field] = value
            self.write(table, [row])

    def write(self, table, rows):
        with (self.source / (table + ".csv")).open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=HEADERS[table].split())
            writer.writeheader()
            writer.writerows(rows)

    def rows(self, table):
        with (self.source / (table + ".csv")).open(newline="", encoding="utf-8-sig") as file:
            return list(csv.DictReader(file))

    def run_prepare(self):
        return prepare(self.config, Path(self.temp.name) / "run")

    def test_valid_dataset_and_originals_unchanged(self):
        original = (self.source / "olist_orders_dataset.csv").read_bytes()
        audit = self.run_prepare()
        self.assertEqual(audit["errors"], 0)
        self.assertEqual(original, (self.source / "olist_orders_dataset.csv").read_bytes())

    def test_legitimate_nulls_and_multiline_reviews(self):
        table = "olist_order_reviews_dataset"
        row = self.rows(table)[0]
        row["review_comment_title"] = ""
        row["review_comment_message"] = 'Entrega\ncon texto, comas y "comillas"'
        self.write(table, [row])
        self.assertEqual(self.run_prepare()["errors"], 0)
        with (Path(self.temp.name) / "run/preparados" / (table + ".csv")).open(newline="", encoding="utf-8-sig") as file:
            self.assertEqual(next(csv.DictReader(file))["review_comment_message"], row["review_comment_message"])
        self.assertEqual(normalize("order_delivered_customer_date", ""), "")

    def test_exact_duplicate_removed_but_multiple_payments_preserved(self):
        table = "olist_order_payments_dataset"
        row = self.rows(table)[0]
        other = dict(row, payment_sequential="2")
        self.write(table, [row, row, other])
        audit = self.run_prepare()
        self.assertEqual(audit["tables"][table]["output_rows"], 2)
        self.assertEqual(audit["tables"][table]["duplicates_removed"], 1)

    def test_conflicting_primary_key_blocks_load(self):
        table = "olist_order_reviews_dataset"
        row = self.rows(table)[0]
        self.write(table, [row, dict(row, review_score="5")])
        self.assertEqual(self.run_prepare()["status"], "validation_failed")

    def test_orphan_item_blocks_load(self):
        table = "olist_order_items_dataset"
        self.write(table, [dict(self.rows(table)[0], product_id="b" * 32)])
        self.assertGreater(self.run_prepare()["errors"], 0)

    def test_invalid_values_and_zero_payment(self):
        for field, value in [("review_score", "6"), ("price", "-1"), ("price", "NaN"), ("price", "12.345"), ("order_item_id", "1.5"), ("customer_state", "XX"), ("order_purchase_timestamp", "no-fecha")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                normalize(field, value)
        self.assertEqual(normalize("payment_value", "0"), "0")
        self.assertEqual(normalize("payment_installments", "0"), "0")


if __name__ == "__main__":
    unittest.main()
