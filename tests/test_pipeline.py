import csv
import tempfile
import unittest
from pathlib import Path

import schema
import tools


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.record = {
            "sector": "ensanche naco",
            "area_m2": 80,
            "bedrooms": 2,
            "bathrooms": 1,
            "parking_spots": 0,
            "furnished": 0,
            "age_years": 5,
            "price_dop": 35000,
            "source_url": "https://example.test/listing/1",
        }

    def test_valid_record_and_sector_normalization(self):
        self.assertEqual(schema.validate(self.record), [])
        self.assertEqual(schema.normalize_sector(self.record["sector"]), "Naco")

    def test_bad_record_inputs_are_reported(self):
        self.assertEqual(schema.validate(None), ["record must be an object"])
        bad = dict(self.record, area_m2=True, price_dop=0, source_url="https://")
        problems = schema.validate(bad)
        self.assertTrue(any("area_m2 must be a number" in item for item in problems))
        self.assertTrue(any("price_dop=0 outside sane range" in item for item in problems))
        self.assertTrue(any("hostname" in item for item in problems))


class ListingStoreTests(unittest.TestCase):
    def test_save_reject_duplicate_and_stamp_capture_date(self):
        record = {
            "sector": "Bella Vista", "area_m2": 95, "bedrooms": 2,
            "bathrooms": 2, "parking_spots": 1, "furnished": 0,
            "age_years": 8, "price_dop": 38500, "source_url": "sample:listing",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "listings.csv"
            store = tools.ListingStore(path)
            self.assertTrue(store.save(record)["ok"])
            duplicate = store.save(record)
            self.assertFalse(duplicate["ok"])
            self.assertIn("duplicate", duplicate["problems"][0])
            with path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["collected_at"], __import__("datetime").date.today().isoformat())

    def test_invalid_record_is_not_written(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "listings.csv"
            store = tools.ListingStore(path)
            result = store.save({"source_url": "sample:bad"})
            self.assertFalse(result["ok"])
            self.assertEqual(store.saved, 0)
            self.assertEqual(store.rejected, 1)


class FetchTests(unittest.TestCase):
    def test_bundled_fixture_fetch_is_offline_and_cleaned(self):
        session = tools.FetchSession()
        result = session.fetch("sample:sample_listing")
        self.assertTrue(result["ok"])
        self.assertIn("Bella Vista", result["content"])
        self.assertIn("LINKS:", result["content"])
        self.assertEqual(session.fetch_count, 0)


if __name__ == "__main__":
    unittest.main()
