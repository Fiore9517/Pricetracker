"""
price-tracker / tracker.py
Main loop: fetch prices for all tracked products,
detect drops and fire alerts.
"""
import time
import schedule
from datetime import datetime

from db import init_db, get_products, save_price, get_last_price
from scraper import fetch_price
from notifier import send_whatsapp_alert, console_alert
from config import CHECK_INTERVAL, WA_TOKEN


def check_product(product: dict) -> dict:
    """Check one product and return a result summary."""
    print(f"  Checking: {product['name']} ...", end=" ")
    result = fetch_price(product["url"], product["selector"])

    if not result["ok"] or result["price"] is None:
        print(f"❌ {result['error']}")
        return {"product": product["name"], "ok": False, "error": result["error"]}

    new_price = result["price"]
    save_price(product["id"], new_price)

    old_price = get_last_price(product["id"])
    drop = old_price and new_price < old_price
    target_hit = product["target_price"] and new_price <= product["target_price"]

    status = f"€ {new_price:.2f}"
    if drop:
        status += f" ↓ (was € {old_price:.2f})"
    print(status)

    if drop or target_hit:
        use_wa = bool(WA_TOKEN)
        if use_wa:
            send_whatsapp_alert(
                product["name"], product["url"],
                old_price or new_price, new_price,
                product.get("target_price")
            )
        else:
            console_alert(
                product["name"], product["url"],
                old_price or new_price, new_price,
                product.get("target_price")
            )

    return {
        "product":    product["name"],
        "ok":         True,
        "price":      new_price,
        "dropped":    drop,
        "target_hit": target_hit
    }


def run_checks():
    """Run all checks for active products."""
    products = get_products()
    if not products:
        print("No products tracked yet. Add one with: python cli.py add")
        return

    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Checking {len(products)} product(s)...")
    results = [check_product(p) for p in products]
    ok = sum(1 for r in results if r["ok"])
    print(f"Done. {ok}/{len(results)} successful.\n")
    return results


def start_scheduler():
    """Run checks on a schedule."""
    init_db()
    print(f"Price Tracker started. Checking every {CHECK_INTERVAL // 60} minutes.")
    print("Press Ctrl+C to stop.\n")
    run_checks()
    schedule.every(CHECK_INTERVAL).seconds.do(run_checks)
    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    start_scheduler()
