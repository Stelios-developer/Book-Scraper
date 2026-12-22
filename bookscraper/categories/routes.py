from urllib.parse import urljoin

from bs4 import BeautifulSoup
from flask import Blueprint, jsonify

from ..shared.http import BASE_URL, make_session

bp = Blueprint("categories", __name__)


@bp.route("/api/categories")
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
