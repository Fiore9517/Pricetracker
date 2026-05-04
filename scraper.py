"""
price-tracker / scraper.py
Fetches the current price of a product from a URL using a CSS selector.
Handles common anti-bot measures with headers rotation and retry logic.
"""
import re
import time
import random
import httpx
from bs4 import BeautifulSoup

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
]


def _clean_price(raw: str) -> float | None:
    """Extract a float price from a raw string like '€ 1.299,99' or '$12.99'."""
    # Remove currency symbols and whitespace
    cleaned = re.sub(r"[^\d.,]", "", raw.strip())
    # Handle European format: 1.299,99 → 1299.99
    if "," in cleaned and "." in cleaned:
        if cleaned.index(".") < cleaned.index(","):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def fetch_price(url: str, selector: str, retries: int = 3) -> dict:
    """
    Fetch the price from a URL using a CSS selector.
    Returns: {price: float|None, raw: str, ok: bool, error: str|None}
    """
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    for attempt in range(1, retries + 1):
        try:
            with httpx.Client(follow_redirects=True, timeout=15) as client:
                resp = client.get(url, headers=headers)
                resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "html.parser")
            element = soup.select_one(selector)

            if not element:
                return {"price": None, "raw": "", "ok": False,
                        "error": f"Selector '{selector}' not found on page"}

            raw = element.get_text(strip=True)
            price = _clean_price(raw)
            return {"price": price, "raw": raw, "ok": True, "error": None}

        except httpx.HTTPStatusError as e:
            error = f"HTTP {e.response.status_code}"
        except httpx.RequestError as e:
            error = f"Request error: {e}"
        except Exception as e:
            error = f"Unexpected error: {e}"

        if attempt < retries:
            time.sleep(2 ** attempt + random.uniform(0, 1))

    return {"price": None, "raw": "", "ok": False, "error": error}


if __name__ == "__main__":
    # Demo: test price cleaning
    tests = ["€ 1.299,99", "$ 12.99", "29,90 €", "1,499.00", "49€"]
    for t in tests:
        print(f"  {t!r:25} → {_clean_price(t)}")
