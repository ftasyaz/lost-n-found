import json
from pathlib import Path
from urllib.parse import urlparse
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint("auth", __name__)
USERS_FILE = Path(__file__).resolve().parent / "data" / "users.json"


def load_users() -> list[dict]:
    if not USERS_FILE.exists():
        return []
    with USERS_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_users(users: list[dict]) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with USERS_FILE.open("w", encoding="utf-8") as file:
        json.dump(users, file, indent=2, ensure_ascii=False)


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

        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Format email tidak valid.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password minimal 6 karakter.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Konfirmasi password tidak cocok.", "error")
            return render_template("register.html")

        users = load_users()
        if any(user["email"] == email for user in users):
            flash("Email sudah terdaftar. Silakan login.", "error")
            return render_template("register.html")

        users.append({
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password),
        })
        save_users(users)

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

        users = load_users()
        matched_user = next((u for u in users if u["email"] == email), None)

        if not matched_user or not check_password_hash(matched_user["password_hash"], password):
            flash("Email atau password salah.", "error")
            return render_template("login.html")

        session["user"] = {
            "name": matched_user["name"],
            "email": matched_user["email"],
        }
        flash(f"Selamat datang, {matched_user['name']}!", "success")
        next_url = request.form.get("next", "").strip()
        parsed_next = urlparse(next_url)
        if next_url.startswith("/") and not next_url.startswith("//") and not parsed_next.netloc:
            return redirect(next_url)
        return redirect(url_for("home_bp.home"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("Kamu sudah keluar dari akun.", "info")
    return redirect(url_for("auth.login"))
