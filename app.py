from auth import auth_bp
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "ini_password_secret"
app.register_blueprint(auth_bp)


@app.route("/")
def home():
  user = session.get("user")
  return f"Lost & Found is running! User: {user}"


if __name__ == "__main__":
  app.run(debug=True)