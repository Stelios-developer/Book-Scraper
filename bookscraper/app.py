"""
BookScraper — books.toscrape.com
Flask backend with real-time scraping via SSE
"""

from flask import Flask, render_template

from .books.routes import bp as books_bp
from .categories.routes import bp as categories_bp
from .export.routes import bp as export_bp
from .scraping.routes import bp as scraping_bp
from .statistics.routes import bp as statistics_bp

app = Flask(__name__)

app.register_blueprint(categories_bp)
app.register_blueprint(scraping_bp)
app.register_blueprint(books_bp)
app.register_blueprint(statistics_bp)
app.register_blueprint(export_bp)


@app.route("/")
def index():
    return render_template("index.html")
