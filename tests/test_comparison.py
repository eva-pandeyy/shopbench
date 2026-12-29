
import unittest

from src.product_search import load_catalogue
from src.product_comparison import compare_listings


class TestProductComparison(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.catalogue = load_catalogue()

    def test_comparison_returns_all_in_stock_listings(self):
        results = compare_listings(
            self.catalogue,
            product_id="P001",
            payment_method="Bank_X_Credit",
            purchase_date="2026-12-29T10:00:00+05:30"
        )

        self.assertEqual(len(results), 2)

    def test_instant_discount_calculation(self):
        results = compare_listings(
            self.catalogue,
            product_id="P001",
            payment_method="Bank_X_Credit",
            purchase_date="2026-12-29T10:00:00+05:30"
        )

        retailer_a = next(
            result for result in results
            if result["merchant"] == "Retailer_A"
        )

        self.assertEqual(retailer_a["instant_discount"], 2000)
        self.assertEqual(retailer_a["payable_price"], 22990)

    def test_cashback_is_separate_from_payable_price(self):
        results = compare_listings(
            self.catalogue,
            product_id="P001",
            payment_method="Bank_X_Credit",
            purchase_date="2026-12-29T10:00:00+05:30"
        )

        retailer_b = next(
            result for result in results
            if result["merchant"] == "Retailer_B"
        )

        self.assertEqual(retailer_b["instant_discount"], 1000)
        self.assertEqual(retailer_b["payable_price"], 22499)
        self.assertEqual(retailer_b["cashback"], 500)
        self.assertEqual(retailer_b["effective_cost"], 21999)

    def test_results_are_ranked_by_payable_price(self):
        results = compare_listings(
            self.catalogue,
            product_id="P001",
            payment_method="Bank_X_Credit",
            purchase_date="2026-12-29T10:00:00+05:30"
        )

        self.assertEqual(results[0]["merchant"], "Retailer_B")
        self.assertEqual(results[0]["payable_price"], 22499)

    def test_unknown_product_returns_empty_list(self):
        results = compare_listings(
            self.catalogue,
            product_id="UNKNOWN"
        )

        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()

