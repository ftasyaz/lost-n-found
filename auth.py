import re
import sqlite3
from urllib.parse import urlparse
from pathlib import Path
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint("auth", __name__)
DATABASE = Path(__file__).resolve().parent / "lost_found.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_auth_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password or not confirm_password:
            flash("Semua kolom wajib diisi.", "error")
            return render_template("register.html")
        if len(name) > 80:
            flash("Nama maksimal 80 karakter.", "error")
            return render_template("register.html")
        if len(email) > 254 or len(password) > 128:
            flash("Email maksimal 254 karakter dan password maksimal 128 karakter.", "error")
            return render_template("register.html")

        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            flash("Format email tidak valid.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password minimal 6 karakter.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Konfirmasi password tidak cocok.", "error")
            return render_template("register.html")

        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
        except sqlite3.IntegrityError:
            flash("Email sudah terdaftar. Silakan login.", "error")
            return render_template("register.html")

        flash("Registrasi berhasil! Silakan masuk.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email dan password wajib diisi.", "error")
            return render_template("login.html")

        with get_db() as conn:
            matched_user = conn.execute(
                "SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email,)
            ).fetchone()

        if not matched_user or not check_password_hash(matched_user["password_hash"], password):
            flash("Email atau password salah.", "error")
            return render_template("login.html")

        session.clear()
        session["user"] = {
            "id": matched_user["id"],
            "name": matched_user["name"],
            "email": matched_user["email"],
        }
        flash(f"Selamat datang, {matched_user['name']}!", "success")
        next_url = request.args.get("next", "")
        if (
            next_url.startswith("/")
            and not next_url.startswith("//")
            and "\\" not in next_url
            and urlparse(next_url).netloc == ""
        ):
            return redirect(next_url)
        return redirect(url_for("home_bp.home"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("Kamu sudah keluar dari akun.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile")
def profile():
    user = session.get("user")
    if not user:
        flash("Silakan login untuk melihat profil.", "info")
        return redirect(url_for("auth.login"))

    with get_db() as conn:
        account = conn.execute(
            "SELECT id, name, email FROM users WHERE email = ? COLLATE NOCASE",
            (user.get("email", ""),),
        ).fetchone()
        if account is None:
            session.clear()
            flash("Akun tidak ditemukan. Silakan login kembali.", "info")
            return redirect(url_for("auth.login"))
        user = dict(account)
        session["user"] = user
        reports = conn.execute(
            "SELECT id, item_name, category, location, date_lost, status, 'lost' AS report_type FROM lost_items "
            "WHERE user_id = ? ORDER BY id DESC", (user["id"],)
        ).fetchall()
    from found_page import get_found_db
    with get_found_db() as conn:
        found_reports = conn.execute(
            "SELECT id, nama AS item_name, 'Barang temuan' AS category, lokasi_ditemukan AS location, "
            "waktu_ditemukan AS date_lost, status, 'found' AS report_type FROM found_items "
            "WHERE user_id = ? ORDER BY id DESC", (user["id"],)
        ).fetchall()
    all_reports = sorted([*reports, *found_reports], key=lambda report: report["id"], reverse=True)
    return render_template("profile.html", user=user, reports=all_reports)
