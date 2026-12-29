
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CATALOGUE_PATH = PROJECT_ROOT / "data" / "products.json"


def load_catalogue():
    """
    Load the product catalogue from the project's JSON file.
    """

    with open(CATALOGUE_PATH, "r", encoding="utf-8") as file:
        catalogue = json.load(file)

    required_sections = ["products", "retailer_listings", "offers"]

    for section in required_sections:
        if section not in catalogue:
            raise ValueError(f"Missing catalogue section: {section}")

    return catalogue


def search_products(
    query,
    catalogue,
    in_stock_only=True
):
    """
    Search products by brand, model, variant or category.

    Returns matching products along with their retailer listings.
    """

    query_words = query.lower().split()

    matching_products = []

    for product in catalogue["products"]:

        searchable_text = " ".join([
            product["brand"],
            product["model"],
            product["variant"],
            product["category"]
        ]).lower()

        # Every search word must appear in the product description.
        if not all(word in searchable_text for word in query_words):
            continue

        # Find retailer listings belonging to this product.
        listings = [
            listing
            for listing in catalogue["retailer_listings"]
            if listing["product_id"] == product["product_id"]
        ]

        # Optionally exclude out-of-stock listings.
        if in_stock_only:
            listings = [
                listing
                for listing in listings
                if listing["stock_status"] == "in_stock"
            ]

        # Do not return products without eligible listings.
        if not listings:
            continue

        matching_products.append({
            "product": product,
            "listings": listings
        })

    return matching_products


if __name__ == "__main__":

    catalogue = load_catalogue()

    results = search_products(
        query="Sony WH-1000XM5",
        catalogue=catalogue
    )

    for result in results:
        product = result["product"]

        print(f"\n{product['brand']} {product['model']}")

        for listing in result["listings"]:
            print(
                f"  {listing['merchant']}: "
                f"₹{listing['listed_price']:,}"
            )
