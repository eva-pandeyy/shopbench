
import unittest

from src.product_search import load_catalogue, search_products


class TestProductSearch(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.catalogue = load_catalogue()

    def test_exact_model_search(self):
        results = search_products(
            "Sony WH-1000XM5",
            self.catalogue
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["product"]["product_id"],
            "P001"
        )

    def test_different_generations_are_not_confused(self):
        results = search_products(
            "Sony WH-1000XM4",
            self.catalogue
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["product"]["product_id"],
            "P002"
        )

    def test_stock_filter(self):
        results = search_products(
            "Anker Soundcore Space One",
            self.catalogue
        )

        self.assertEqual(len(results), 0)

    def test_include_out_of_stock(self):
        results = search_products(
            "Anker Soundcore Space One",
            self.catalogue,
            in_stock_only=False
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["listings"][0]["stock_status"],
            "out_of_stock"
        )

    def test_case_insensitive_search(self):
        results = search_products(
            "sony wh-1000xm5",
            self.catalogue
        )

        self.assertEqual(len(results), 1)


if __name__ == "__main__":
    unittest.main()
