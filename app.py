from flask import Flask

from auth import auth_bp
from found_page import found_bp
from home_page import home_bp
from search_page import search_bp
from submission import init_submission_db, submission_bp

app = Flask(__name__)
app.secret_key = "ini_password_secret"

init_submission_db()
app.register_blueprint(auth_bp)
app.register_blueprint(submission_bp)
app.register_blueprint(home_bp)
app.register_blueprint(found_bp)
app.register_blueprint(search_bp)


if __name__ == "__main__":
  app.run(debug=True)