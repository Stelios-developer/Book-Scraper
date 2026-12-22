from flask import Blueprint, jsonify

from ..shared.state import state

bp = Blueprint("statistics", __name__)


@bp.route("/api/stats")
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
