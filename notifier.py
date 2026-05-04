"""
price-tracker / notifier.py
Send price-drop alerts via WhatsApp Business API or print to console.
"""
import os
import httpx
from config import WA_TOKEN, WA_PHONE_ID, NOTIFY_NUMBER


def _wa_headers():
    return {
        "Authorization": f"Bearer {WA_TOKEN}",
        "Content-Type": "application/json"
    }


def send_whatsapp_alert(product_name: str, url: str,
                        old_price: float, new_price: float,
                        target_price: float = None):
    """Send a WhatsApp message with the price drop alert."""
    drop_pct = round((old_price - new_price) / old_price * 100, 1)
    body = (
        f"📉 *Price Drop Alert!*\n\n"
        f"🛍 *{product_name}*\n"
        f"💰 {old_price:.2f} € → *{new_price:.2f} €* (-{drop_pct}%)\n"
    )
    if target_price and new_price <= target_price:
        body += f"🎯 Below your target price of {target_price:.2f} €!\n"
    body += f"\n🔗 {url}"

    payload = {
        "messaging_product": "whatsapp",
        "to": NOTIFY_NUMBER,
        "type": "text",
        "text": {"preview_url": True, "body": body}
    }
    url_api = f"https://graph.facebook.com/v19.0/{WA_PHONE_ID}/messages"
    try:
        r = httpx.post(url_api, headers=_wa_headers(), json=payload, timeout=10)
        r.raise_for_status()
        print(f"  ✅ WhatsApp alert sent to {NOTIFY_NUMBER}")
        return True
    except Exception as e:
        print(f"  ⚠️  WhatsApp send failed: {e}. Falling back to console.")
        console_alert(product_name, url, old_price, new_price, target_price)
        return False


def console_alert(product_name: str, url: str,
                  old_price: float, new_price: float,
                  target_price: float = None):
    """Print alert to console (fallback / demo mode)."""
    drop_pct = round((old_price - new_price) / old_price * 100, 1)
    print(f"\n{'='*50}")
    print(f"  📉 PRICE DROP: {product_name}")
    print(f"  {old_price:.2f} € → {new_price:.2f} € (-{drop_pct}%)")
    if target_price and new_price <= target_price:
        print(f"  🎯 Below your target: {target_price:.2f} €!")
    print(f"  🔗 {url}")
    print(f"{'='*50}\n")
