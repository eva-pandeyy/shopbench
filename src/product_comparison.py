
from src.discount_calculator import evaluate_offers_for_listing


def compare_listings(
    catalogue,
    product_id,
    payment_method=None,
    purchase_date=None
):
    """
    Compare retailer listings for one canonical product.

    Calculates the best individual instant discount and
    separately reports eligible cashback.

    Offers are not stacked in this initial version.
    """

    comparisons = []

    listings = [
        listing
        for listing in catalogue["retailer_listings"]
        if listing["product_id"] == product_id
        and listing["stock_status"] == "in_stock"
    ]

    for listing in listings:

        offer_results = evaluate_offers_for_listing(
            catalogue,
            listing,
            payment_method,
            purchase_date
        )

        eligible_offers = [
            result
            for result in offer_results
            if result["eligible"]
        ]

        instant_offers = [
            offer for offer in eligible_offers
            if offer["offer_type"] != "cashback"
        ]

        cashback_offers = [
            offer for offer in eligible_offers
            if offer["offer_type"] == "cashback"
        ]

        # Select the best individual instant discount.
        best_instant_offer = max(
            instant_offers,
            key=lambda offer: offer["discount_amount"],
            default=None
        )

        # Report the largest eligible cashback separately.
        best_cashback_offer = max(
            cashback_offers,
            key=lambda offer: offer["cashback_amount"],
            default=None
        )

        instant_discount = (
            best_instant_offer["discount_amount"]
            if best_instant_offer
            else 0
        )

        cashback = (
            best_cashback_offer["cashback_amount"]
            if best_cashback_offer
            else 0
        )

        listed_price = listing["listed_price"]

        payable_price = listed_price - instant_discount

        effective_cost = payable_price - cashback

        comparisons.append({
            "listing_id": listing["listing_id"],
            "merchant": listing["merchant"],
            "listed_price": listed_price,
            "instant_discount": instant_discount,
            "payable_price": payable_price,
            "cashback": cashback,
            "effective_cost": effective_cost,
            "best_instant_offer": (
                best_instant_offer["offer_id"]
                if best_instant_offer
                else None
            ),
            "best_cashback_offer": (
                best_cashback_offer["offer_id"]
                if best_cashback_offer
                else None
            )
        })

    # Rank by actual payable price first, then effective cost.
    comparisons.sort(
        key=lambda item: (
            item["payable_price"],
            item["effective_cost"]
        )
    )

    return comparisons


if __name__ == "__main__":

    from src.product_search import load_catalogue

    catalogue = load_catalogue()

    results = compare_listings(
        catalogue,
        product_id="P001",
        payment_method="Bank_X_Credit",
        purchase_date="2026-12-29T10:00:00+05:30"
    )

    for result in results:
        print(f"\n{result['merchant']}")
        print(f"Listed price: ₹{result['listed_price']:,}")
        print(f"Instant discount: ₹{result['instant_discount']:,}")
        print(f"Payable price: ₹{result['payable_price']:,}")
        print(f"Cashback: ₹{result['cashback']:,}")
        print(f"Effective cost: ₹{result['effective_cost']:,}")
