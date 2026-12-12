import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from render_financial_card import _fmt_pct, render_financial_card


class TestFinancialCardRenderer(unittest.TestCase):
    def test_pct_positive_and_negative(self) -> None:
        s_pos, c_pos = _fmt_pct(110.0, 100.0)
        self.assertEqual(s_pos, "+%10,00")
        self.assertEqual(c_pos, "#00875a")

        s_neg, c_neg = _fmt_pct(90.0, 100.0)
        self.assertEqual(s_neg, "-%10,00")
        self.assertEqual(c_neg, "#d32f2f")

    def test_render_sample_bank_card(self) -> None:
        sample = ROOT / "samples" / "json" / "sample_bank_qoq.json"
        payload = json.loads(sample.read_text(encoding="utf-8"))
        svg = render_financial_card(payload)
        self.assertIn("<svg", svg)
        self.assertIn("Sample Commercial Bank A.S.", svg)
        self.assertIn("+%14,76", svg)
        self.assertIn("Net Profit", svg)


if __name__ == "__main__":
    unittest.main()
