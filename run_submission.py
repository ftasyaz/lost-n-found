
from flask import Flask
from submission import submission_bp, init_submission_db

app = Flask(__name__)

# Konfigurasi upload foto
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Daftarkan fitur Submission dan Lost
app.register_blueprint(submission_bp)

# Buat database jika belum tersedia
init_submission_db()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
