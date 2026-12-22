import json
import queue
import threading
import time

from flask import Blueprint, Response, jsonify, request, stream_with_context

from ..shared.state import state
from .scraper import do_scraping

bp = Blueprint("scraping", __name__)


@bp.route("/api/scrape", methods=["POST"])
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


@bp.route("/api/events")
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


@bp.route("/api/status")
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
