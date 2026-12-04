
from flask import Blueprint, render_template, request, redirect, url_for
import sqlite3
import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

# Lokasi project
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "lost_found.db"
UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

# Blueprint khusus Submission dan Lost
submission_bp = Blueprint("submission", __name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


# Koneksi database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Membuat tabel laporan
def init_submission_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS lost_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            date_lost TEXT NOT NULL,
            description TEXT NOT NULL,
            contact TEXT NOT NULL,
            image TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS found_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            date_found TEXT NOT NULL,
            description TEXT NOT NULL,
            contact TEXT NOT NULL,
            image TEXT,
            status TEXT NOT NULL DEFAULT 'Menunggu klaim'
        )
    """)

    found_columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(found_items)")
    }
    if "status" not in found_columns:
        conn.execute(
            "ALTER TABLE found_items ADD COLUMN status TEXT NOT NULL DEFAULT 'Menunggu klaim'"
        )
    if "claimed_by" not in found_columns:
        conn.execute("ALTER TABLE found_items ADD COLUMN claimed_by TEXT")

    conn.commit()
    conn.close()


# Mengecek format gambar
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# ROUTE SUBMISSION
@submission_bp.route("/submission", methods=["GET", "POST"])
def submission():

    if request.method == "POST":

        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        date_lost = request.form.get("date_lost", "").strip()
        description = request.form.get("description", "").strip()
        contact = request.form.get("contact", "").strip()

        # Validasi data wajib
        if not all([
            item_name, category, location,
            date_lost, description, contact
        ]):
            return "Semua kolom wajib diisi.", 400

        image = request.files.get("image")
        filename = None

        # Upload foto jika tersedia
        if image and image.filename:

            if not allowed_file(image.filename):
                return "Format foto harus JPG, JPEG, PNG, atau WEBP.", 400

            extension = image.filename.rsplit(".", 1)[1].lower()
            filename = secure_filename(
                f"{uuid.uuid4().hex}.{extension}"
            )

            image.save(UPLOAD_FOLDER / filename)

        # Simpan laporan ke database
        conn = get_db()

        conn.execute("""
            INSERT INTO lost_items
            (item_name, category, location, date_lost,
             description, contact, image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            item_name,
            category,
            location,
            date_lost,
            description,
            contact,
            filename
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("submission.lost"))

    return render_template("submission.html")


@submission_bp.route("/found-submission", methods=["GET", "POST"])
def found_submission():
    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        date_found = request.form.get("date_found", "").strip()
        description = request.form.get("description", "").strip()
        contact = request.form.get("contact", "").strip()

        if not all([
            item_name, category, location,
            date_found, description, contact
        ]):
            return "Semua kolom wajib diisi.", 400

        image = request.files.get("image")
        filename = None

        if image and image.filename:
            if not allowed_file(image.filename):
                return "Format foto harus JPG, JPEG, PNG, atau WEBP.", 400

            extension = image.filename.rsplit(".", 1)[1].lower()
            filename = secure_filename(f"{uuid.uuid4().hex}.{extension}")
            image.save(UPLOAD_FOLDER / filename)

        conn = get_db()
        conn.execute("""
            INSERT INTO found_items
            (item_name, category, location, date_found,
             description, contact, image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            item_name,
            category,
            location,
            date_found,
            description,
            contact,
            filename
        ))
        conn.commit()
        conn.close()

        return redirect(url_for("found_bp.halaman_found"))

    return render_template("found_submission.html")


# ROUTE LOST
@submission_bp.route("/lost")
def lost():

    conn = get_db()

    items = conn.execute("""
        SELECT * FROM lost_items
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template("lost.html", items=items)
