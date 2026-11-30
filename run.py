import os
from app import create_app, db
from app.models import ensure_default_categories

app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        ensure_default_categories()

    app.run(host="0.0.0.0", port=5000, debug=True)