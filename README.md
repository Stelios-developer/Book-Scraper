# 📚 BookScraper

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-scraping-4B8BBE?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-C9A84C?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-2ea44f?style=for-the-badge)

**A full-stack web scraping application with real-time progress streaming and a premium dark UI.**

*Built for [books.toscrape.com](https://books.toscrape.com) — a sandbox site designed for scraping practice.*

</div>

---

## ✨ Features

- **Real-time Scraping** — Live progress updates via Server-Sent Events (SSE); no polling required
- **Category Selection** — Choose any combination of the 50 available book categories before scraping
- **Rich Filtering & Sorting** — Search by title, filter by category, price range, rating, and stock status
- **Statistics Dashboard** — Avg price, rating distribution chart, top categories bar chart (Chart.js)
- **Pagination** — Smooth client-side pagination with configurable results per page
- **Export** — Download scraped data as **CSV** or **JSON** with a single click
- **Thread-Safe Architecture** — Dual-lock pattern ensures safe concurrent scraping + SSE streaming
- **Premium Dark UI** — Custom design system with golden amber accents, serif type, and terminal-style progress view

---

## 🖥️ Preview

![BookScraper Dashboard](docs/screenshots/dashboard.png)

> Dark warm background `#0C0C0A` · Golden amber accents `#C9A84C` · Space Mono numerals

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3 · Flask · threading |
| Scraping | requests · BeautifulSoup4 · lxml |
| Real-time | Server-Sent Events (SSE) |
| Frontend | Vanilla JS · CSS custom properties |
| Charts | Chart.js |
| Fonts | Inter · Playfair Display · Space Mono |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Stelios-developer/book-scraper.git
cd book-scraper

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python -m bookscraper
```

Then open **http://localhost:5000** in your browser.

---

## 📡 API Reference

All endpoints return JSON unless otherwise noted.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/categories` | Fetch all 50 book categories from the live site |
| `POST` | `/api/scrape` | Start a scraping job for the selected categories |
| `GET` | `/api/events` | SSE stream — real-time scraping progress |
| `GET` | `/api/status` | Current scraping state (progress, books found, etc.) |
| `GET` | `/api/books` | Paginated + filtered book list |
| `GET` | `/api/stats` | Aggregate statistics (prices, ratings, categories) |
| `GET` | `/api/export/csv` | Download all scraped books as CSV |
| `GET` | `/api/export/json` | Download all scraped books as JSON |

### `POST /api/scrape` — Request Body

```json
{
  "categories": [
    { "name": "Mystery", "url": "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html" },
    { "name": "Science", "url": "https://books.toscrape.com/catalogue/category/books/science_22/index.html" }
  ]
}
```

### `GET /api/books` — Query Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `search` | string | — | Filter by title (case-insensitive) |
| `category` | string | — | Filter by exact category name |
| `min_price` | float | 0 | Minimum price (£) |
| `max_price` | float | 9999 | Maximum price (£) |
| `min_rating` | int | 0 | Minimum star rating (1–5) |
| `in_stock` | bool | false | Show only in-stock books |
| `sort` | string | `title` | `title` · `price_asc` · `price_desc` · `rating_desc` · `rating_asc` |
| `page` | int | 1 | Page number |
| `per_page` | int | 24 | Results per page (max 100) |

---

## 📁 Project Structure

```
book-scraper/
├── bookscraper/
│   ├── app.py              # Flask app
│   ├── categories/         # Category discovery
│   ├── scraping/           # Scraping engine, jobs & SSE progress
│   ├── books/              # Filtering, sorting & pagination
│   ├── statistics/         # Totals & chart data
│   ├── export/             # CSV & JSON export
│   ├── shared/             # Scraper state & HTTP session
│   ├── static/             # Frontend scripts per feature, and styles
│   └── templates/          # Page markup
├── docs/                   # Greek guide & screenshots
├── requirements.txt        # Python dependencies
├── LICENSE
└── README.md
```

---

## ⚙️ How It Works

1. **Category Discovery** — On page load, `/api/categories` fetches and parses the live sidebar from books.toscrape.com
2. **Scraping Job** — `POST /api/scrape` starts a background daemon thread that iterates through selected categories, paginating through each one
3. **Real-time Streaming** — The background thread broadcasts structured events (progress, category_done, done, error) into a `queue.Queue` per connected client; `/api/events` drains this queue as an SSE stream
4. **Thread Safety** — A dual-lock design keeps book data (`state.lock`) and SSE subscriber queues (`state._eq_lock`) isolated, preventing deadlocks under concurrent access
5. **Results** — Once complete, the frontend transitions to a filterable, sortable, paginated results grid with statistics and export options

---

## 🔒 Robustness & Edge Cases

- Malformed HTML articles are silently skipped — scraping continues uninterrupted
- SSE `onerror` is guarded against firing after a clean server-side close (prevents duplicate result loads)
- Duplicate polling intervals are blocked by a `polling` boolean guard
- State flags are reset on every new scrape so re-runs always work correctly
- `JSON.parse` on incoming SSE events is wrapped in `try/catch` to handle malformed frames
- All user-visible strings are XSS-escaped before rendering into the DOM

---

## 📦 Dependencies

```
flask
requests
beautifulsoup4
lxml
```

---

## 📄 License

This project is licensed under the MIT License.

---

<div align="center">

Made with ☕ by [Stelios](https://github.com/Stelios-developer)

*Built as a portfolio project demonstrating real-world web scraping, async streaming, and full-stack Python development.*

</div>
