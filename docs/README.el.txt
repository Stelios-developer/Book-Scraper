╔══════════════════════════════════════════════════════╗
║           📚  BookScraper — books.toscrape.com        ║
╚══════════════════════════════════════════════════════╝

Μια modern web εφαρμογή για scraping βιβλίων από το
books.toscrape.com, με Python backend (Flask + BeautifulSoup)
και ένα dark-themed, responsive UI.

──────────────────────────────────────────────────────
ΕΓΚΑΤΑΣΤΑΣΗ
──────────────────────────────────────────────────────

1. Βεβαιώσου ότι έχεις Python 3.8+
   python --version

2. Εγκατέστησε τα dependencies:
   pip install -r requirements.txt

──────────────────────────────────────────────────────
ΕΚΚΙΝΗΣΗ
──────────────────────────────────────────────────────

   python -m bookscraper

   Η εφαρμογή θα τρέξει στο:
   👉  http://localhost:5000

──────────────────────────────────────────────────────
ΧΑΡΑΚΤΗΡΙΣΤΙΚΑ
──────────────────────────────────────────────────────

✅  Φόρτωση 50 κατηγοριών από books.toscrape.com
✅  Επιλογή συγκεκριμένων κατηγοριών για scraping
✅  Real-time progress bar μέσω Server-Sent Events (SSE)
✅  Live counter βιβλίων & κατηγοριών
✅  Dashboard με στατιστικά (συνολικά βιβλία, μέση τιμή, βαθμολογία)
✅  Διαδραστικά γραφήματα (Chart.js)
✅  Φίλτρα: αναζήτηση, κατηγορία, τιμή, βαθμολογία, διαθεσιμότητα
✅  Ταξινόμηση αποτελεσμάτων
✅  Σελιδοποίηση
✅  Εξαγωγή σε CSV και JSON
✅  Dark / Light mode toggle
✅  Responsive design (mobile-friendly)

──────────────────────────────────────────────────────
ΔΟΜΗ ΑΡΧΕΙΩΝ
──────────────────────────────────────────────────────

BookScraper/
├── bookscraper/        ← Η εφαρμογή, ένας φάκελος ανά λειτουργία
│   ├── categories/     ← Κατηγορίες
│   ├── scraping/       ← Scraping engine + SSE
│   ├── books/          ← Φίλτρα και σελιδοποίηση
│   ├── statistics/     ← Στατιστικά
│   ├── export/         ← CSV και JSON
│   ├── shared/         ← Κοινή κατάσταση και HTTP
│   ├── static/         ← JavaScript και CSS
│   └── templates/      ← HTML
├── docs/
│   └── README.el.txt   ← Αυτό το αρχείο
└── requirements.txt    ← Python dependencies

──────────────────────────────────────────────────────
API ENDPOINTS
──────────────────────────────────────────────────────

GET  /api/categories      — Φόρτωση κατηγοριών
POST /api/scrape          — Έναρξη scraping
GET  /api/events          — SSE stream (real-time progress)
GET  /api/status          — Τρέχουσα κατάσταση
GET  /api/books           — Βιβλία με φίλτρα/pagination
GET  /api/stats           — Στατιστικά
GET  /api/export/csv      — Εξαγωγή CSV
GET  /api/export/json     — Εξαγωγή JSON

──────────────────────────────────────────────────────
