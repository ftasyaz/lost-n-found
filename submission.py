import os
import re
import sqlite3
import uuid
from datetime import date, datetime
from pathlib import Path

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename

from found_page import get_found_db

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "lost_found.db"
UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
LOST_STATUSES = {"Masih dicari", "Sudah ditemukan"}
FOUND_STATUSES = {"Menunggu klaim", "Sudah dikembalikan"}
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
submission_bp = Blueprint("submission", __name__)


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_submission_db():
    with get_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS lost_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL, category TEXT NOT NULL, location TEXT NOT NULL,
            date_lost TEXT NOT NULL, description TEXT NOT NULL, contact TEXT NOT NULL,
            image TEXT, user_id INTEGER REFERENCES users(id),
            status TEXT NOT NULL DEFAULT 'Masih dicari'
        )""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(lost_items)")}
        if "user_id" not in columns:
            conn.execute("ALTER TABLE lost_items ADD COLUMN user_id INTEGER REFERENCES users(id)")
        if "status" not in columns:
            conn.execute("ALTER TABLE lost_items ADD COLUMN status TEXT NOT NULL DEFAULT 'Masih dicari'")


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_image():
    image = request.files.get("image")
    if not image or not image.filename:
        return None
    if not allowed_file(image.filename):
        raise ValueError("Format foto harus JPG, JPEG, PNG, atau WEBP.")
    image.stream.seek(0, os.SEEK_END)
    size = image.stream.tell()
    image.stream.seek(0)
    if size > MAX_UPLOAD_BYTES:
        raise ValueError("Ukuran foto maksimal 5 MB.")
    extension = image.filename.rsplit(".", 1)[1].lower()
    filename = secure_filename(f"{uuid.uuid4().hex}.{extension}")
    image.save(UPLOAD_FOLDER / filename)
    return filename


def form_data(report_type):
    return {
        "item_name": request.form.get("item_name", "").strip(),
        "category": request.form.get("category", "").strip(),
        "location": request.form.get("location", "").strip(),
        "date_lost": request.form.get("date_lost", "").strip(),
        "description": request.form.get("description", "").strip(),
        "contact": request.form.get("contact", "").strip(),
        "status": request.form.get("status", "Masih dicari" if report_type == "lost" else "Menunggu klaim").strip(),
    }


def validate_data(data, report_type):
    if not all(data[key] for key in ("item_name", "category", "location", "date_lost", "description", "contact")):
        return "Semua kolom wajib diisi."
    if len(data["item_name"]) > 100 or len(data["category"]) > 50 or len(data["location"]) > 150 or len(data["description"]) > 2000:
        return "Beberapa kolom melebihi batas panjang yang diizinkan."
    if not re.fullmatch(r"[+0-9() .-]{7,20}", data["contact"]):
        return "Masukkan nomor WhatsApp yang valid."
    try:
        parsed_date = datetime.strptime(data["date_lost"], "%Y-%m-%d").date()
    except ValueError:
        return "Format tanggal tidak valid."
    if parsed_date > date.today():
        return "Tanggal tidak boleh di masa depan."
    digits = re.sub(r"\D", "", data["contact"])
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    elif digits.startswith("8"):
        digits = "62" + digits
    if not 10 <= len(digits) <= 15:
        return "Nomor WhatsApp harus berisi 10 sampai 15 digit."
    valid_statuses = LOST_STATUSES if report_type == "lost" else FOUND_STATUSES
    if data["status"] not in valid_statuses:
        return "Status laporan tidak valid."
    data["contact"] = digits
    return None


def find_owned_report(report_type, item_id, user_id):
    if report_type == "lost":
        with get_db() as conn:
            row = conn.execute("SELECT * FROM lost_items WHERE id = ? AND user_id = ?", (item_id, user_id)).fetchone()
        return dict(row) if row else None
    with get_found_db() as conn:
        row = conn.execute("SELECT * FROM found_items WHERE id = ? AND user_id = ?", (item_id, user_id)).fetchone()
    return dict(row) if row else None


def save_report(report_type, data, image, user_id, item_id=None, existing=None):
    filename = image or (existing.get("image") if existing and report_type == "lost" else None)
    if report_type == "lost":
        with get_db() as conn:
            if item_id is None:
                conn.execute("""INSERT INTO lost_items
                    (item_name, category, location, date_lost, description, contact, image, user_id, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (data["item_name"], data["category"], data["location"], data["date_lost"], data["description"], data["contact"], filename, user_id, data["status"]))
            else:
                conn.execute("""UPDATE lost_items SET item_name=?, category=?, location=?, date_lost=?,
                    description=?, contact=?, image=?, status=? WHERE id=? AND user_id=?""",
                    (data["item_name"], data["category"], data["location"], data["date_lost"], data["description"], data["contact"], filename, data["status"], item_id, user_id))
        return

    photo_url = url_for("static", filename=f"uploads/{filename}") if filename else (existing.get("foto_url", "") if existing else "")
    with get_found_db() as conn:
        if item_id is None:
            conn.execute("""INSERT INTO found_items
                (nama, foto_url, sensor_foto, lokasi_ditemukan, waktu_ditemukan,
                 lokasi_penitipan, status, deskripsi, claimant, claim_evidence, user_id, contact, category)
                VALUES (?, ?, 0, ?, ?, ?, ?, ?, NULL, NULL, ?, ?, ?)""",
                (data["item_name"], photo_url, data["location"], data["date_lost"], "Hubungi penemu", data["status"], data["description"], user_id, data["contact"], data["category"]))
        else:
            conn.execute("""UPDATE found_items SET nama=?, foto_url=?, lokasi_ditemukan=?, waktu_ditemukan=?,
                status=?, deskripsi=?, contact=?, category=?,
                claimant=CASE WHEN ?='Menunggu klaim' THEN NULL ELSE claimant END,
                claim_evidence=CASE WHEN ?='Menunggu klaim' THEN NULL ELSE claim_evidence END
                WHERE id=? AND user_id=?""",
                (data["item_name"], photo_url, data["location"], data["date_lost"], data["status"], data["description"], data["contact"], data["category"], data["status"], data["status"], item_id, user_id))


@submission_bp.route("/submission", defaults={"report_type": "lost"}, methods=["GET", "POST"])
@submission_bp.route("/submission/<report_type>", methods=["GET", "POST"])
def submission(report_type="lost"):
    if report_type not in {"lost", "found"}:
        abort(404)
    user = session.get("user")
    if not user:
        flash("Login dulu untuk membuat laporan barang.", "info")
        return redirect(url_for("auth.login", next=url_for("submission.submission", report_type=report_type)))
    if request.method == "POST":
        data = form_data(report_type)
        error = validate_data(data, report_type)
        if error:
            flash(error, "error")
            return render_template("submission.html", report_type=report_type, form=request.form)
        try:
            filename = save_uploaded_image()
        except ValueError as error:
            flash(str(error), "error")
            return render_template("submission.html", report_type=report_type, form=request.form)
        save_report(report_type, data, filename, user["id"])
        flash("Laporan berhasil dikirim!", "success")
        return redirect(url_for("submission.lost" if report_type == "lost" else "found_bp.halaman_found"))
    return render_template("submission.html", report_type=report_type, form={})


@submission_bp.route("/reports/<report_type>/<int:item_id>/edit", methods=["GET", "POST"])
def edit_report(report_type, item_id):
    if report_type not in {"lost", "found"}:
        abort(404)
    user = session.get("user")
    if not user:
        flash("Login untuk mengedit laporanmu.", "info")
        return redirect(url_for("auth.login"))
    item = find_owned_report(report_type, item_id, user["id"])
    if not item:
        abort(404)
    form = (dict(item) if report_type == "lost" else {
        "item_name": item["nama"], "category": item.get("category") or "Barang temuan", "location": item["lokasi_ditemukan"],
        "date_lost": item["waktu_ditemukan"], "description": item["deskripsi"],
        "contact": item.get("contact", ""), "status": item["status"],
    })
    if request.method == "POST":
        data = form_data(report_type)
        error = validate_data(data, report_type)
        if error:
            flash(error, "error")
            form = request.form
        else:
            try:
                filename = save_uploaded_image()
            except ValueError as error:
                flash(str(error), "error")
                form = request.form
            else:
                save_report(report_type, data, filename, user["id"], item_id=item_id, existing=item)
                flash("Laporan berhasil diperbarui.", "success")
                return redirect(url_for("submission.lost_detail" if report_type == "lost" else "found_bp.detail_barang", item_id=item_id))
    return render_template("submission.html", report_type=report_type, form=form, editing=True, item_id=item_id)


@submission_bp.route("/lost")
def lost():
    with get_db() as conn:
        items = conn.execute("SELECT * FROM lost_items ORDER BY id DESC").fetchall()
    return render_template("lost.html", items=items)


@submission_bp.route("/lost/<int:item_id>")
def lost_detail(item_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM lost_items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        abort(404)
    item = dict(row)
    phone_digits = re.sub(r"\D", "", item["contact"] or "")
    return render_template("item_detail.html", item=item, item_type="lost", whatsapp_number=phone_digits,
                           can_edit=bool(session.get("user") and item.get("user_id") == session["user"].get("id")))
