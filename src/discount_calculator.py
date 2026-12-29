
from datetime import datetime


def evaluate_offer(
    offer,
    listing,
    payment_method=None,
    purchase_date=None
):
    """
    Check whether an offer applies to a retailer listing.

    Returns eligibility, discount amount and offer details.
    """

    price = listing["listed_price"]

    # Check merchant eligibility.
    if offer["merchant"] != listing["merchant"]:
        return {
            "eligible": False,
            "reason": "Merchant mismatch"
        }

    # Check stock availability.
    if listing["stock_status"] != "in_stock":
        return {
            "eligible": False,
            "reason": "Product is out of stock"
        }

    # Check minimum purchase requirement.
    if price < offer["minimum_purchase"]:
        return {
            "eligible": False,
            "reason": "Minimum purchase requirement not met"
        }

    # Check payment method eligibility.
    eligible_methods = offer["eligible_payment_methods"]

    if eligible_methods and payment_method not in eligible_methods:
        return {
            "eligible": False,
            "reason": "Payment method not eligible"
        }

    # Check offer validity.
    if purchase_date is None:
        purchase_date = datetime.now().astimezone()

    elif isinstance(purchase_date, str):
        purchase_date = datetime.fromisoformat(purchase_date)

    if purchase_date.tzinfo is None:
        purchase_date = purchase_date.astimezone()

    valid_until = datetime.fromisoformat(offer["valid_until"])

    if purchase_date > valid_until:
        return {
            "eligible": False,
            "reason": "Offer has expired"
        }

    # Calculate the offer value.
    if offer["discount_type"] == "percentage":
        amount = price * offer["discount_value"] / 100

    elif offer["discount_type"] == "flat":
        amount = offer["discount_value"]

    else:
        return {
            "eligible": False,
            "reason": "Unsupported discount type"
        }

    # Apply the maximum discount cap.
    amount = min(amount, offer["maximum_discount"])

    amount = round(amount, 2)

    # Cashback is credited later, not deducted immediately.
    is_cashback = offer["offer_type"] == "cashback"

    return {
        "eligible": True,
        "offer_id": offer["offer_id"],
        "offer_type": offer["offer_type"],
        "discount_amount": 0 if is_cashback else amount,
        "cashback_amount": amount if is_cashback else 0,
        "reason": "Offer successfully applied"
    }


def evaluate_offers_for_listing(
    catalogue,
    listing,
    payment_method=None,
    purchase_date=None
):
    """
    Evaluate every offer against a particular retailer listing.
    """

    results = []

    for offer in catalogue["offers"]:
        result = evaluate_offer(
            offer,
            listing,
            payment_method,
            purchase_date
        )

        results.append(result)

    return results
