"""Tests for portfolio metadata consistency only (not CNN or hardware validation)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from verify_recorded_metrics import validate  # noqa: E402


class RecordedMetricsTest(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((ROOT / 'docs' / 'recorded-metrics.json').read_text(encoding='utf-8'))

    def test_valid_original_metadata(self):
        self.assertEqual(validate(self.doc), [])

    def test_rejects_fabricated_safety_accuracy(self):
        self.doc['circuit_safety_accuracy'] = 0.9
        self.assertIn('Unverified task accuracy must remain null', validate(self.doc))

    def test_rejects_bad_inference_correct_count(self):
        self.doc['independent_inference_2026_12_01']['correct_predictions'] = 3
        self.assertIn('3 sample correct count inconsistent', validate(self.doc))


if __name__ == '__main__':
    unittest.main()
