from flask import Flask, session
from auth import auth_bp
from home_page import home_bp
from found_page import found_bp
from search_page import search_bp
from submission import submission_bp, init_submission_db

app = Flask(__name__)
app.secret_key = "ini_password_secret"

init_submission_db()

app.register_blueprint(auth_bp)
app.register_blueprint(home_bp)
app.register_blueprint(found_bp)
app.register_blueprint(search_bp)
app.register_blueprint(submission_bp)


@app.route("/")
def home():
    user = session.get("user")
    status_user = (
        f"Halo, <b>{user}</b>!"
        if user
        else "Kamu belum login (atau sedang dalam mode tamu)."
    )

    return f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Lost & Found - Beranda</title>
        <style>
            body {{ font-family: Arial, sans-serif; background: #f4f6f9; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }}
            .card {{ background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); max-width: 420px; width: 100%; text-align: center; }}
            h1 {{ color: #2c3e50; margin-bottom: 8px; }}
            p {{ color: #555; margin-bottom: 24px; }}
            .menu {{ display: flex; flex-direction: column; gap: 12px; }}
            a {{ text-decoration: none; padding: 12px; border-radius: 8px; font-weight: bold; color: white; transition: 0.2s; }}
            .btn-lost {{ background: #2563eb; }}
            .btn-sub {{ background: #16a34a; }}
            .btn-login {{ background: #4b5563; }}
            .btn-reg {{ background: #6b7280; }}
            a:hover {{ opacity: 0.9; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Lost & Found</h1>
            <p>{status_user}</p>
            <div class="menu">
                <a href="/lost" class="btn-lost">🔍 Lihat Daftar Barang Hilang</a>
                <a href="/submission" class="btn-sub">➕ Buat Laporan Barang</a>
                <a href="/login" class="btn-login">🔑 Login Akun</a>
                <a href="/register" class="btn-reg">📝 Daftar Akun Baru</a>
            </div>
        </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(debug=True)