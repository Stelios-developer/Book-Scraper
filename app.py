"""
BookScraper — books.toscrape.com
Flask backend with real-time scraping via SSE
"""

from flask import Flask, render_template, jsonify, request, Response, stream_with_context
import requests
from bs4 import BeautifulSoup
import json
import csv
import io
import time
import threading
import queue
from urllib.parse import urljoin

app = Flask(__name__)

BASE_URL = "https://books.toscrape.com/"
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


# ─────────────────────────────────────────────────────────────────
# GLOBAL SCRAPER STATE
# ─────────────────────────────────────────────────────────────────
class ScraperState:
    def __init__(self):
        self.books = []
        self.is_running = False
        self.progress = 0
        self.total = 0
        self.current_category = ""
        self.books_found = 0
        self.error = None
        self.completed = False
        self.lock = threading.Lock()          # protects book data & flags
        self._eq_lock = threading.Lock()      # dedicated lock for event_queues
        self.event_queues = []

    def reset(self):
        with self.lock:
            self.books = []
            self.is_running = True
            self.progress = 0
            self.total = 0
            self.current_category = ""
            self.books_found = 0
            self.error = None
            self.completed = False
        # Clear queues under their own lock
        with self._eq_lock:
            self.event_queues = []

    def push_event(self, event: dict):
        """Broadcast event to all SSE subscribers (thread-safe)."""
        with self._eq_lock:
            queues = list(self.event_queues)   # snapshot to avoid mutation issues
        dead = []
        for q in queues:
            try:
                q.put_nowait(event)
            except queue.Full:
                dead.append(q)
        if dead:
            with self._eq_lock:
                for q in dead:
                    if q in self.event_queues:
                        self.event_queues.remove(q)

    def subscribe(self):
        q = queue.Queue(maxsize=200)
        with self._eq_lock:
            self.event_queues.append(q)
        return q

    def unsubscribe(self, q):
        with self._eq_lock:
            if q in self.event_queues:
                self.event_queues.remove(q)


state = ScraperState()


# ─────────────────────────────────────────────────────────────────
# SCRAPING LOGIC
# ─────────────────────────────────────────────────────────────────
def make_session():
    s = requests.Session()
    s.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    })
    return s


def scrape_category(category_url: str, category_name: str, session) -> list:
    """Scrape all pages of a single category. Returns list of book dicts."""
    books = []
    page_url = category_url

    while page_url:
        try:
            resp = session.get(page_url, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.content, "lxml")

            for article in soup.select("article.product_pod"):
                try:
                    title = article.select_one("h3 a")["title"]
                    price_raw = article.select_one(".price_color").text.strip()
                    # Handle encoding issues with £ sign
                    price_clean = price_raw.replace("Â", "").replace("£", "").strip()
                    price = float(price_clean)
                    rating_word = article.select_one(".star-rating")["class"][1]
                    rating = RATING_MAP.get(rating_word, 0)
                    availability = article.select_one(".availability").text.strip()
                    in_stock = "In stock" in availability

                    img_src = article.select_one("img")["src"]
                    # Fix relative URL with ../../ prefixes
                    img_url = urljoin(BASE_URL, img_src.replace("../", "").replace("../../", ""))

                    book_href = article.select_one("h3 a")["href"]
                    book_url = urljoin(page_url, book_href)

                    books.append({
                        "title": title,
                        "price": round(price, 2),
                        "price_display": f"£{price:.2f}",
                        "rating": rating,
                        "availability": availability,
                        "in_stock": in_stock,
                        "image": img_url,
                        "category": category_name,
                        "url": book_url,
                    })
                except Exception:
                    continue  # Skip malformed articles

            # Pagination
            next_btn = soup.select_one("li.next a")
            if next_btn:
                page_url = urljoin(page_url, next_btn["href"])
                time.sleep(0.2)  # Polite delay
            else:
                page_url = None

        except requests.RequestException as e:
            # Network error — stop pagination for this category
            break

    return books


def do_scraping(categories: list):
    """Background thread: scrape categories and broadcast SSE events."""
    session = make_session()

    try:
        with state.lock:
            state.total = len(categories)

        for i, cat in enumerate(categories):
            with state.lock:
                state.current_category = cat["name"]
                state.progress = i

            state.push_event({
                "type": "progress",
                "progress": i,
                "total": len(categories),
                "current": cat["name"],
                "books_found": state.books_found,
            })

            books = scrape_category(cat["url"], cat["name"], session)

            with state.lock:
                state.books.extend(books)
                state.books_found = len(state.books)
                state.progress = i + 1

            state.push_event({
                "type": "category_done",
                "category": cat["name"],
                "books_in_category": len(books),
                "total_books": state.books_found,
                "progress": i + 1,
                "total": len(categories),
            })

            time.sleep(0.3)

        with state.lock:
            state.is_running = False
            state.completed = True

        state.push_event({"type": "done", "total_books": state.books_found})

    except Exception as e:
        with state.lock:
            state.error = str(e)
            state.is_running = False
        state.push_event({"type": "error", "message": str(e)})


# ─────────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/categories")
def get_categories():
    try:
        session = make_session()
        resp = session.get(BASE_URL, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "lxml")

        categories = []
        for li in soup.select(".side_categories ul li a"):
            name = li.text.strip()
            href = li["href"]
            if name.lower() == "books":
                continue
            categories.append({"name": name, "url": urljoin(BASE_URL, href)})

        return jsonify({"categories": categories, "count": len(categories)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/scrape", methods=["POST"])
def start_scrape():
    # Check is_running under lock to prevent race condition
    with state.lock:
        if state.is_running:
            return jsonify({"error": "Scraping already in progress"}), 400

    data = request.get_json(silent=True) or {}
    categories = data.get("categories", [])
    if not categories:
        return jsonify({"error": "No categories selected"}), 400

    state.reset()
    thread = threading.Thread(target=do_scraping, args=(categories,), daemon=True)
    thread.start()

    return jsonify({"status": "started", "total": len(categories)})


@app.route("/api/events")
def events():
    """Server-Sent Events endpoint for real-time scraping progress."""
    q = state.subscribe()

    def generate():
        yield "data: {\"type\":\"connected\"}\n\n"
        deadline = time.time() + 600  # 10-minute max stream
        try:
            while time.time() < deadline:
                try:
                    event = q.get(timeout=2)
                    yield f"data: {json.dumps(event)}\n\n"
                    if event.get("type") in ("done", "error"):
                        break
                except queue.Empty:
                    yield ": heartbeat\n\n"
                    if state.completed or state.error:
                        break
        finally:
            state.unsubscribe(q)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/api/status")
def get_status():
    with state.lock:
        return jsonify({
            "running": state.is_running,
            "progress": state.progress,
            "total": state.total,
            "current_category": state.current_category,
            "books_found": state.books_found,
            "completed": state.completed,
            "error": state.error,
        })


@app.route("/api/books")
def get_books():
    search = request.args.get("search", "").lower().strip()
    category = request.args.get("category", "").strip()
    # type= falls back to the default when a value is missing or not a number
    min_price = request.args.get("min_price", 0.0, type=float)
    max_price = request.args.get("max_price", 9999.0, type=float)
    min_rating = request.args.get("min_rating", 0, type=int)
    in_stock_only = request.args.get("in_stock", "").lower() == "true"
    sort_by = request.args.get("sort", "title")
    page = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", 24, type=int)))

    with state.lock:
        filtered = list(state.books)

    if search:
        filtered = [b for b in filtered if search in b["title"].lower()]
    if category:
        filtered = [b for b in filtered if b["category"] == category]
    filtered = [b for b in filtered if min_price <= b["price"] <= max_price]
    if min_rating > 0:
        filtered = [b for b in filtered if b["rating"] >= min_rating]
    if in_stock_only:
        filtered = [b for b in filtered if b["in_stock"]]

    # Sort
    sort_map = {
        "title": ("title", False),
        "price_asc": ("price", False),
        "price_desc": ("price", True),
        "rating_desc": ("rating", True),
        "rating_asc": ("rating", False),
    }
    if sort_by in sort_map:
        key, reverse = sort_map[sort_by]
        filtered.sort(key=lambda x: x[key], reverse=reverse)

    total = len(filtered)
    start = (page - 1) * per_page
    end = start + per_page

    return jsonify({
        "books": filtered[start:end],
        "total": total,
        "page": page,
        "pages": max(1, (total + per_page - 1) // per_page),
        "per_page": per_page,
    })


@app.route("/api/stats")
def get_stats():
    with state.lock:
        books = list(state.books)

    if not books:
        return jsonify({"total": 0})

    prices = [b["price"] for b in books]
    ratings = [b["rating"] for b in books]

    cat_counts: dict = {}
    for b in books:
        cat_counts[b["category"]] = cat_counts.get(b["category"], 0) + 1

    rating_dist = {str(i): 0 for i in range(1, 6)}
    for r in ratings:
        rating_dist[str(r)] = rating_dist.get(str(r), 0) + 1

    in_stock = sum(1 for b in books if b["in_stock"])

    sorted_cats = sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)

    return jsonify({
        "total": len(books),
        "avg_price": round(sum(prices) / len(prices), 2),
        "min_price": round(min(prices), 2),
        "max_price": round(max(prices), 2),
        "avg_rating": round(sum(ratings) / len(ratings), 1),
        "in_stock": in_stock,
        "out_of_stock": len(books) - in_stock,
        "categories_count": len(cat_counts),
        "all_categories": sorted_cats,          # full list for filter dropdown
        "top_categories": sorted_cats[:10],     # top 10 for chart
        "rating_distribution": rating_dist,
    })


@app.route("/api/export/csv")
def export_csv():
    with state.lock:
        books = list(state.books)
    if not books:
        return jsonify({"error": "No books to export"}), 400

    output = io.StringIO()
    fieldnames = ["title", "category", "price", "price_display", "rating",
                  "availability", "in_stock", "url", "image"]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(books)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=books_export.csv"},
    )


@app.route("/api/export/json")
def export_json():
    with state.lock:
        books = list(state.books)
    if not books:
        return jsonify({"error": "No books to export"}), 400

    return Response(
        json.dumps(books, indent=2, ensure_ascii=False),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=books_export.json"},
    )


# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*50)
    print("  📚  BookScraper")
    print("  🌐  http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=False, port=5000, threaded=True)
