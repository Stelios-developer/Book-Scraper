import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from ..shared.http import BASE_URL, make_session
from ..shared.state import state

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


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
