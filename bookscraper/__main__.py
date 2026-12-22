from .app import app

if __name__ == "__main__":
    print("\n" + "="*50)
    print("  📚  BookScraper")
    print("  🌐  http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=False, port=5000, threaded=True)
