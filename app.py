from flask import Flask, session
from auth import auth_bp
from home_page import home_bp
from found_page import found_bp
from search_page import search_bp

app = Flask(__name__)
app.secret_key = "ini_password_secret"

app.register_blueprint(auth_bp)
app.register_blueprint(home_bp)
app.register_blueprint(found_bp)
app.register_blueprint(search_bp)


@app.route("/status")
def status():
    user = session.get("user")
    return f"Lost & Found is running! User: {user}"


if __name__ == "__main__":
    app.run(debug=True)