# 💰 Price Tracker

A Python tool that monitors product prices on any e-commerce website, stores history in SQLite and sends **WhatsApp alerts** when a price drops or hits your target.

---

## ✨ Features

- 🔍 **Scrape any site** using a CSS selector — no site-specific plugins needed
- 💾 **SQLite history** — keeps the full price history for every product
- 📉 **Drop detection** — alerts you every time a price goes down
- 🎯 **Target price** — set a goal price and get notified when it's reached
- 📱 **WhatsApp alerts** via WhatsApp Business API (falls back to console if not configured)
- 🕐 **Scheduler** — runs automatically at configurable intervals

---

## 🚀 Quick Start

```bash
git clone https://github.com/fiorenzoCH/price-tracker.git
cd price-tracker

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env       # optional: add WhatsApp credentials

# Add your first product
python cli.py add

# Run a manual check
python cli.py check

# Start the automatic scheduler
python tracker.py
```

---

## 🖥️ CLI Commands

```bash
python cli.py add      # add a product URL + CSS selector
python cli.py list     # show all tracked products with latest price
python cli.py history  # show price history for a product
python cli.py check    # run an immediate check for all products
python cli.py remove   # stop tracking a product
```

---

## ⚙️ How to Find the CSS Selector

1. Open the product page in Chrome/Firefox
2. Right-click on the price → **Inspect**
3. Find the element, right-click in DevTools → **Copy → Copy selector**
4. Paste it when `cli.py add` asks for the selector

Common selectors by site:

| Site | Selector |
|------|----------|
| Amazon | `#corePriceDisplay_desktop_feature_div .a-price-whole` |
| Zalando | `.z-pdp-price` |
| eBay | `.x-price-primary span` |
| Generic | `.price`, `[data-price]`, `#price` |

---

## 📁 Project Structure

```
price-tracker/
├── tracker.py      ← scheduler + main check loop
├── scraper.py      ← HTTP fetch + price parsing
├── db.py           ← SQLite operations
├── notifier.py     ← WhatsApp / console alerts
├── cli.py          ← command-line interface
├── config.py       ← environment variables
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| HTTP | httpx |
| Parsing | BeautifulSoup4 |
| Database | SQLite (stdlib) |
| Scheduling | schedule |
| Alerts | WhatsApp Business API / console |
| Config | python-dotenv |

---

## 👤 Author

**Fiorenzo Chieti** — Python developer, automation enthusiast
[LinkedIn](https://linkedin.com/in/fiorenzo-chieti) · [GitHub](https://github.com/fiorenzoCH)

---

## 📄 License

MIT
