from auth import auth_bp
from submission import submission_bp, init_submission_db
from flask import Flask, render_template, session

app = Flask(__name__)
app.secret_key = "ini_password_secret"

init_submission_db()
app.register_blueprint(auth_bp)
app.register_blueprint(submission_bp)


@app.route("/")
def home():
  return render_template("home.html", user=session.get("user"))


if __name__ == "__main__":
  app.run(debug=True)