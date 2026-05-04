"""
price-tracker / cli.py
Command-line interface to manage tracked products and view history.
Usage:
  python cli.py add      → add a product to track
  python cli.py list     → show all tracked products with latest price
  python cli.py history  → show price history for a product
  python cli.py check    → run an immediate price check
  python cli.py remove   → remove a product
"""
import sys
from db import init_db, add_product, get_products, get_history, get_last_price, get_conn
from scraper import fetch_price
from tracker import check_product


def cmd_add():
    print("\n➕ Add a new product to track")
    name     = input("  Product name: ").strip()
    url      = input("  URL: ").strip()
    selector = input("  CSS selector (e.g. .price, #priceblock_ourprice): ").strip()
    target   = input("  Target price in € (leave blank to skip): ").strip()
    target_price = float(target) if target else None

    # Test the selector before saving
    print("  Testing selector...", end=" ")
    result = fetch_price(url, selector)
    if not result["ok"]:
        print(f"❌ Could not fetch price: {result['error']}")
        confirm = input("  Save anyway? [y/N]: ").strip().lower()
        if confirm != "y":
            return
    else:
        print(f"✅ Found price: {result['raw']} (parsed: € {result['price']})")

    pid = add_product(name, url, selector, target_price)
    print(f"  Saved. Product ID: {pid}\n")


def cmd_list():
    products = get_products()
    if not products:
        print("  No products tracked yet. Run: python cli.py add")
        return
    print(f"\n{'ID':<4} {'Name':<30} {'Latest Price':<15} {'Target':<12} {'URL'}")
    print("-" * 90)
    for p in products:
        price = get_last_price(p["id"])
        price_str  = f"€ {price:.2f}" if price else "not checked"
        target_str = f"€ {p['target_price']:.2f}" if p["target_price"] else "-"
        print(f"  {p['id']:<4} {p['name']:<30} {price_str:<15} {target_str:<12} {p['url'][:50]}")
    print()


def cmd_history():
    cmd_list()
    pid = input("  Product ID: ").strip()
    try:
        history = get_history(int(pid), limit=20)
    except ValueError:
        print("  Invalid ID."); return
    if not history:
        print("  No history yet.")
        return
    print(f"\n  {'Date/Time':<22} {'Price'}")
    print("  " + "-" * 35)
    for h in history:
        print(f"  {h['checked_at']:<22} € {h['price']:.2f}")
    print()


def cmd_check():
    products = get_products()
    if not products:
        print("  No products tracked yet."); return
    for p in products:
        check_product(p)


def cmd_remove():
    cmd_list()
    pid = input("  Product ID to remove: ").strip()
    try:
        with get_conn() as conn:
            conn.execute("UPDATE products SET active = 0 WHERE id = ?", (int(pid),))
        print(f"  Product {pid} removed.")
    except Exception as e:
        print(f"  Error: {e}")


COMMANDS = {
    "add":     cmd_add,
    "list":    cmd_list,
    "history": cmd_history,
    "check":   cmd_check,
    "remove":  cmd_remove,
}

if __name__ == "__main__":
    init_db()
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("\nUsage: python cli.py [add|list|history|check|remove]\n")
        for cmd, fn in COMMANDS.items():
            print(f"  {cmd:<10} {fn.__doc__.split(chr(10))[1].strip()}")
        print()
        sys.exit(0)
    COMMANDS[sys.argv[1]]()
