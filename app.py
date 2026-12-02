import os
import secrets
from flask import Flask
from auth import auth_bp, init_auth_db
from home_page import home_bp
from found_page import found_bp, init_found_db
from search_page import search_bp
from submission import submission_bp, init_submission_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    MAX_CONTENT_LENGTH=6 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

init_auth_db()
init_submission_db()

app.register_blueprint(auth_bp)
app.register_blueprint(home_bp)
app.register_blueprint(found_bp)
app.register_blueprint(search_bp)
app.register_blueprint(submission_bp)
init_found_db()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
