
import unittest

from src.product_search import load_catalogue
from src.discount_calculator import evaluate_offer


class TestDiscountCalculator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.catalogue = load_catalogue()

        cls.listing_a = cls.catalogue["retailer_listings"][0]
        cls.listing_b = cls.catalogue["retailer_listings"][1]
        cls.listing_out_of_stock = cls.catalogue["retailer_listings"][4]

        cls.offers = {
            offer["offer_id"]: offer
            for offer in cls.catalogue["offers"]
        }

        # Fixed date makes the tests reproducible.
        cls.purchase_date = "2026-12-29T10:00:00+05:30"

    def test_bank_discount_with_eligible_card(self):
        result = evaluate_offer(
            self.offers["O001"],
            self.listing_a,
            payment_method="Bank_X_Credit",
            purchase_date=self.purchase_date
        )

        self.assertTrue(result["eligible"])
        self.assertEqual(result["discount_amount"], 2000)

    def test_bank_discount_with_wrong_card(self):
        result = evaluate_offer(
            self.offers["O001"],
            self.listing_a,
            payment_method="Other_Bank_Card",
            purchase_date=self.purchase_date
        )

        self.assertFalse(result["eligible"])
        self.assertEqual(result["reason"], "Payment method not eligible")

    def test_coupon_discount(self):
        result = evaluate_offer(
            self.offers["O002"],
            self.listing_b,
            purchase_date=self.purchase_date
        )

        self.assertTrue(result["eligible"])
        self.assertEqual(result["discount_amount"], 1000)

    def test_cashback_is_not_instant_discount(self):
        result = evaluate_offer(
            self.offers["O003"],
            self.listing_b,
            purchase_date=self.purchase_date
        )

        self.assertTrue(result["eligible"])
        self.assertEqual(result["discount_amount"], 0)
        self.assertEqual(result["cashback_amount"], 500)

    def test_wrong_merchant(self):
        result = evaluate_offer(
            self.offers["O001"],
            self.listing_b,
            payment_method="Bank_X_Credit",
            purchase_date=self.purchase_date
        )

        self.assertFalse(result["eligible"])
        self.assertEqual(result["reason"], "Merchant mismatch")

    def test_out_of_stock_listing(self):
        result = evaluate_offer(
            self.offers["O003"],
            self.listing_out_of_stock,
            purchase_date=self.purchase_date
        )

        self.assertFalse(result["eligible"])
        self.assertEqual(result["reason"], "Product is out of stock")

    def test_expired_offer(self):
        result = evaluate_offer(
            self.offers["O002"],
            self.listing_b,
            purchase_date="2027-02-01T10:00:00+05:30"
        )

        self.assertFalse(result["eligible"])
        self.assertEqual(result["reason"], "Offer has expired")


if __name__ == "__main__":
    unittest.main()
