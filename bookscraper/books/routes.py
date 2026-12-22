from flask import Blueprint, jsonify, request

from ..shared.state import state

bp = Blueprint("books", __name__)


@bp.route("/api/books")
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
