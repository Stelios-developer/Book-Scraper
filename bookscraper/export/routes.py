import csv
import io
import json

from flask import Blueprint, Response, jsonify

from ..shared.state import state

bp = Blueprint("export", __name__)


@bp.route("/api/export/csv")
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


@bp.route("/api/export/json")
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
