
from flask import Blueprint, flash, render_template, request, redirect, session, url_for
import sqlite3
import uuid
from datetime import datetime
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
REPORT_STATUSES = ("Aktif", "Dalam proses", "Selesai", "Dibatalkan")
STATUS_TRANSITIONS = {
    "Aktif": {"Dalam proses", "Dibatalkan"},
    "Dalam proses": {"Selesai", "Dibatalkan"},
    "Selesai": set(),
    "Dibatalkan": set(),
}
ACTIVE_STATUSES = {"Aktif", "Dalam proses"}


# Koneksi database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def current_user():
    return session.get("user")


def require_login():
    if not current_user():
        flash("Silakan login terlebih dahulu untuk mengakses fitur ini.", "error")
        return redirect(url_for("auth.login"))
    return None


def add_notification(user_email, title, message, report_type=None, report_id=None):
    if not user_email:
        return
    conn = get_db()
    conn.execute(
        "INSERT INTO notifications (user_email, title, message, report_type, report_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user_email, title, message, report_type, report_id, datetime.now().isoformat(timespec="seconds")),
    )
    conn.commit()
    conn.close()


# Membuat tabel laporan
def init_submission_db():
    conn = get_db()

    conn.execute("CREATE TABLE IF NOT EXISTS app_meta (key TEXT PRIMARY KEY)")
    if not conn.execute(
        "SELECT 1 FROM app_meta WHERE key = 'old_reports_cleared_v1'"
    ).fetchone():
        for table in ("lost_items", "found_items"):
            if conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                (table,),
            ).fetchone():
                conn.execute(f"DELETE FROM {table}")
        for old_file in UPLOAD_FOLDER.iterdir():
            if old_file.is_file():
                old_file.unlink()
        conn.execute("INSERT INTO app_meta (key) VALUES ('old_reports_cleared_v1')")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS lost_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            date_lost TEXT NOT NULL,
            description TEXT NOT NULL,
            contact TEXT NOT NULL,
            image TEXT,
            status TEXT NOT NULL DEFAULT 'Aktif',
            owner_name TEXT,
            owner_email TEXT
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
            status TEXT NOT NULL DEFAULT 'Aktif',
            claimed_by TEXT,
            claimed_by_email TEXT,
            verification_hint TEXT NOT NULL DEFAULT '',
            owner_name TEXT,
            owner_email TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER NOT NULL DEFAULT 0,
            report_type TEXT,
            report_id INTEGER,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            found_item_id INTEGER NOT NULL,
            claimant_email TEXT NOT NULL,
            claimant_name TEXT NOT NULL,
            verification_answer TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Menunggu persetujuan',
            owner_confirmed INTEGER NOT NULL DEFAULT 0,
            claimant_confirmed INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS status_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_type TEXT NOT NULL,
            report_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            changed_by_email TEXT,
            note TEXT,
            created_at TEXT NOT NULL
        )
    """)

    found_columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(found_items)")
    }
    if "status" not in found_columns:
        conn.execute(
            "ALTER TABLE found_items ADD COLUMN status TEXT NOT NULL DEFAULT 'Aktif'"
        )
    if "claimed_by" not in found_columns:
        conn.execute("ALTER TABLE found_items ADD COLUMN claimed_by TEXT")
    if "claimed_by_email" not in found_columns:
        conn.execute("ALTER TABLE found_items ADD COLUMN claimed_by_email TEXT")
    if "verification_hint" not in found_columns:
        conn.execute("ALTER TABLE found_items ADD COLUMN verification_hint TEXT NOT NULL DEFAULT ''")
    if "owner_name" not in found_columns:
        conn.execute("ALTER TABLE found_items ADD COLUMN owner_name TEXT")
    if "owner_email" not in found_columns:
        conn.execute("ALTER TABLE found_items ADD COLUMN owner_email TEXT")

    lost_columns = {row["name"] for row in conn.execute("PRAGMA table_info(lost_items)")}
    if "status" not in lost_columns:
        conn.execute("ALTER TABLE lost_items ADD COLUMN status TEXT NOT NULL DEFAULT 'Aktif'")
    if "owner_name" not in lost_columns:
        conn.execute("ALTER TABLE lost_items ADD COLUMN owner_name TEXT")
    if "owner_email" not in lost_columns:
        conn.execute("ALTER TABLE lost_items ADD COLUMN owner_email TEXT")

    notification_columns = {row["name"] for row in conn.execute("PRAGMA table_info(notifications)")}
    if "report_type" not in notification_columns:
        conn.execute("ALTER TABLE notifications ADD COLUMN report_type TEXT")
    if "report_id" not in notification_columns:
        conn.execute("ALTER TABLE notifications ADD COLUMN report_id INTEGER")

    conn.execute("UPDATE found_items SET status = 'Aktif' WHERE status = 'Menunggu klaim'")
    conn.execute("UPDATE found_items SET status = 'Selesai' WHERE status = 'Sudah dikembalikan'")

    conn.commit()
    conn.close()


# Mengecek format gambar
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def record_status(conn, report_type, report_id, status, changed_by_email=None, note=None):
    conn.execute(
        "INSERT INTO status_history (report_type, report_id, status, changed_by_email, note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (report_type, report_id, status, changed_by_email, note, datetime.now().isoformat(timespec="seconds")),
    )


def mask_contact(contact):
    if not contact:
        return "Kontak belum tersedia"
    cleaned = re.sub(r"\s+", "", contact)
    if len(cleaned) <= 4:
        return "Kontak tersedia setelah login"
    return f"{cleaned[:3]}{'*' * max(3, len(cleaned) - 7)}{cleaned[-4:]}"


# ROUTE SUBMISSION
@submission_bp.route("/submission", methods=["GET", "POST"])
def submission():

    blocked = require_login()
    if blocked:
        return blocked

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
             description, contact, image, status, owner_name, owner_email)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Aktif', ?, ?)
        """, (
            item_name,
            category,
            location,
            date_lost,
            description,
            contact,
            filename,
            current_user()["name"],
            current_user()["email"],
        ))
        report_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        record_status(conn, "lost", report_id, "Aktif", current_user()["email"], "Laporan dibuat")

        conn.commit()
        conn.close()

        return redirect(url_for("submission.lost"))

    return render_template("submission.html")


@submission_bp.route("/found-submission", methods=["GET", "POST"])
def found_submission():
    blocked = require_login()
    if blocked:
        return blocked

    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        date_found = request.form.get("date_found", "").strip()
        description = request.form.get("description", "").strip()
        contact = request.form.get("contact", "").strip()
        verification_hint = request.form.get("verification_hint", "").strip()

        if not all([
            item_name, category, location,
            date_found, description, contact
        ]):
            return "Semua kolom wajib diisi.", 400
        if not verification_hint:
            return "Detail verifikasi wajib diisi.", 400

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
             description, contact, image, status, verification_hint, owner_name, owner_email)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Aktif', ?, ?, ?)
        """, (
            item_name,
            category,
            location,
            date_found,
            description,
            contact,
            filename,
            verification_hint,
            current_user()["name"],
            current_user()["email"],
        ))
        report_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        record_status(conn, "found", report_id, "Aktif", current_user()["email"], "Laporan dibuat")
        conn.commit()
        conn.close()

        return redirect(url_for("found_bp.halaman_found"))

    return render_template("found_submission.html")


# ROUTE LOST
@submission_bp.route("/lost")
def lost():
    return redirect(url_for("home_bp.home", type="lost"))

    conn = get_db()

    items = conn.execute("""
        SELECT * FROM lost_items
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template("lost.html", items=items)


@submission_bp.route("/lost/reported/<int:item_id>")
def detail_lost_report(item_id):
    conn = get_db()
    item = conn.execute("SELECT * FROM lost_items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    if not item:
        return "Laporan barang hilang tidak ditemukan.", 404
    return render_template(
        "item_detail.html",
        item=item,
        report_type="lost",
        logged_in=bool(current_user()),
        is_owner=bool(current_user() and current_user()["email"] == item["owner_email"]),
        claim_message="",
    )


@submission_bp.route("/dashboard")
def dashboard():
    blocked = require_login()
    if blocked:
        return blocked

    email = current_user()["email"]
    conn = get_db()
    lost_items = conn.execute(
        "SELECT * FROM lost_items WHERE owner_email = ? ORDER BY id DESC", (email,)
    ).fetchall()
    found_items = conn.execute(
        "SELECT * FROM found_items WHERE owner_email = ? ORDER BY id DESC", (email,)
    ).fetchall()
    notifications = conn.execute(
        "SELECT * FROM notifications WHERE user_email = ? ORDER BY id DESC", (email,)
    ).fetchall()
    unread_count = conn.execute(
        "SELECT COUNT(*) FROM notifications WHERE user_email = ? AND is_read = 0", (email,)
    ).fetchone()[0]
    owner_claims = conn.execute(
        """
        SELECT c.*, f.item_name, f.owner_email, f.contact
        FROM claims c JOIN found_items f ON f.id = c.found_item_id
        WHERE f.owner_email = ? ORDER BY c.id DESC
        """,
        (email,),
    ).fetchall()
    my_claims = conn.execute(
        """
        SELECT c.*, f.item_name, f.status AS report_status, f.contact
        FROM claims c JOIN found_items f ON f.id = c.found_item_id
        WHERE c.claimant_email = ? ORDER BY c.id DESC
        """,
        (email,),
    ).fetchall()
    history = conn.execute(
        """
        SELECT h.*, COALESCE(l.item_name, f.item_name) AS item_name
        FROM status_history h
        LEFT JOIN lost_items l ON h.report_type = 'lost' AND l.id = h.report_id AND l.owner_email = ?
        LEFT JOIN found_items f ON h.report_type = 'found' AND f.id = h.report_id AND f.owner_email = ?
        WHERE l.id IS NOT NULL OR f.id IS NOT NULL
        ORDER BY h.id DESC
        """,
        (email, email),
    ).fetchall()
    conn.commit()
    conn.close()
    return render_template(
        "dashboard.html",
        lost_items=lost_items,
        found_items=found_items,
        notifications=notifications,
        unread_count=unread_count,
        owner_claims=owner_claims,
        my_claims=my_claims,
        history=history,
    )


@submission_bp.route("/notifications/<int:notification_id>/read", methods=["POST"])
def mark_notification_read(notification_id):
    blocked = require_login()
    if blocked:
        return blocked
    conn = get_db()
    conn.execute("UPDATE notifications SET is_read = 1 WHERE id = ? AND user_email = ?", (notification_id, current_user()["email"]))
    conn.commit()
    conn.close()
    return redirect(url_for("submission.dashboard"))


@submission_bp.route("/dashboard/claims/<int:claim_id>/decision", methods=["POST"])
def decide_claim(claim_id):
    blocked = require_login()
    if blocked:
        return blocked
    decision = request.form.get("decision", "").strip()
    if decision not in {"accept", "reject"}:
        flash("Keputusan klaim tidak valid.", "error")
        return redirect(url_for("submission.dashboard"))
    email = current_user()["email"]
    conn = get_db()
    claim = conn.execute(
        "SELECT c.*, f.item_name, f.owner_email FROM claims c JOIN found_items f ON f.id = c.found_item_id WHERE c.id = ? AND f.owner_email = ?",
        (claim_id, email),
    ).fetchone()
    if not claim or claim["status"] != "Menunggu persetujuan":
        conn.close()
        flash("Klaim ini tidak lagi menunggu keputusan.", "error")
        return redirect(url_for("submission.dashboard"))

    now = datetime.now().isoformat(timespec="seconds")
    if decision == "accept":
        conn.execute("UPDATE claims SET status = 'Disetujui', updated_at = ? WHERE id = ?", (now, claim_id))
        message = f"Klaimmu untuk barang {claim['item_name']} disetujui. Silakan atur serah-terima dengan pelapor."
        title = "Klaim disetujui"
    else:
        conn.execute("UPDATE claims SET status = 'Ditolak', updated_at = ? WHERE id = ?", (now, claim_id))
        conn.execute("UPDATE found_items SET status = 'Aktif', claimed_by = NULL, claimed_by_email = NULL WHERE id = ? AND owner_email = ?", (claim["found_item_id"], email))
        record_status(conn, "found", claim["found_item_id"], "Aktif", email, "Klaim ditolak")
        message = f"Klaimmu untuk barang {claim['item_name']} ditolak oleh pelapor."
        title = "Klaim ditolak"
    conn.commit()
    conn.close()
    add_notification(claim["claimant_email"], title, message, "found", claim["found_item_id"])
    flash("Keputusan klaim berhasil disimpan.", "success")
    return redirect(url_for("submission.dashboard"))


@submission_bp.route("/dashboard/claims/<int:claim_id>/owner-confirm", methods=["POST"])
def owner_confirm_handover(claim_id):
    blocked = require_login()
    if blocked:
        return blocked
    email = current_user()["email"]
    conn = get_db()
    claim = conn.execute(
        "SELECT c.*, f.item_name, f.owner_email FROM claims c JOIN found_items f ON f.id = c.found_item_id WHERE c.id = ? AND f.owner_email = ?",
        (claim_id, email),
    ).fetchone()
    if not claim or claim["status"] != "Disetujui":
        conn.close()
        flash("Klaim belum dapat dikonfirmasi.", "error")
        return redirect(url_for("submission.dashboard"))
    conn.execute("UPDATE claims SET owner_confirmed = 1, updated_at = ? WHERE id = ?", (datetime.now().isoformat(timespec="seconds"), claim_id))
    if claim["claimant_confirmed"]:
        conn.execute("UPDATE found_items SET status = 'Selesai' WHERE id = ?", (claim["found_item_id"],))
        record_status(conn, "found", claim["found_item_id"], "Selesai", email, "Serah-terima dikonfirmasi kedua pihak")
    conn.commit()
    conn.close()
    add_notification(claim["claimant_email"], "Pelapor mengonfirmasi serah-terima", f"Pelapor menandai barang {claim['item_name']} sudah diserahkan. Konfirmasi jika kamu sudah menerimanya.", "found", claim["found_item_id"])
    flash("Konfirmasi serah-terima disimpan.", "success")
    return redirect(url_for("submission.dashboard"))


@submission_bp.route("/dashboard/claims/<int:claim_id>/claimant-confirm", methods=["POST"])
def claimant_confirm_handover(claim_id):
    blocked = require_login()
    if blocked:
        return blocked
    email = current_user()["email"]
    conn = get_db()
    claim = conn.execute(
        "SELECT c.*, f.item_name, f.owner_email FROM claims c JOIN found_items f ON f.id = c.found_item_id WHERE c.id = ? AND c.claimant_email = ?",
        (claim_id, email),
    ).fetchone()
    if not claim or claim["status"] != "Disetujui":
        conn.close()
        flash("Klaim belum dapat dikonfirmasi.", "error")
        return redirect(url_for("submission.dashboard"))
    conn.execute("UPDATE claims SET claimant_confirmed = 1, updated_at = ? WHERE id = ?", (datetime.now().isoformat(timespec="seconds"), claim_id))
    if claim["owner_confirmed"]:
        conn.execute("UPDATE found_items SET status = 'Selesai' WHERE id = ?", (claim["found_item_id"],))
        record_status(conn, "found", claim["found_item_id"], "Selesai", email, "Serah-terima dikonfirmasi kedua pihak")
    conn.commit()
    conn.close()
    add_notification(claim["owner_email"], "Claimant mengonfirmasi penerimaan", f"Claimant mengonfirmasi barang {claim['item_name']} sudah diterima.", "found", claim["found_item_id"])
    flash("Konfirmasi penerimaan disimpan.", "success")
    return redirect(url_for("submission.dashboard"))


def report_config(report_type):
    return {
        "lost": ("lost_items", "date_lost", "Laporan Barang Hilang"),
        "found": ("found_items", "date_found", "Laporan Barang Temuan"),
    }.get(report_type)


@submission_bp.route("/dashboard/<report_type>/<int:item_id>/edit", methods=["GET", "POST"])
def edit_report(report_type, item_id):
    blocked = require_login()
    if blocked:
        return blocked
    config = report_config(report_type)
    if not config:
        return "Jenis laporan tidak valid.", 404
    table, date_field, title = config
    email = current_user()["email"]
    conn = get_db()
    item = conn.execute(
        f"SELECT * FROM {table} WHERE id = ? AND owner_email = ?", (item_id, email)
    ).fetchone()
    conn.close()
    if not item:
        return "Laporan tidak ditemukan atau bukan milik akun ini.", 404
    if item["status"] not in ACTIVE_STATUSES:
        flash("Laporan yang sudah selesai atau dibatalkan tidak dapat diedit.", "error")
        return redirect(url_for("submission.dashboard"))

    if request.method == "POST":
        values = [
            request.form.get("item_name", "").strip(),
            request.form.get("category", "").strip(),
            request.form.get("location", "").strip(),
            request.form.get(date_field, "").strip(),
            request.form.get("description", "").strip(),
            request.form.get("contact", "").strip(),
        ]
        if not all(values):
            flash("Semua kolom wajib diisi.", "error")
            return render_template("edit_report.html", item=item, report_type=report_type, date_field=date_field, title=title)

        new_image = request.files.get("image")
        filename = item["image"]
        if new_image and new_image.filename:
            if not allowed_file(new_image.filename):
                flash("Format foto harus JPG, JPEG, PNG, atau WEBP.", "error")
                return render_template("edit_report.html", item=item, report_type=report_type, date_field=date_field, title=title)

        verification_hint = request.form.get("verification_hint", "").strip() if report_type == "found" else None
        if report_type == "found" and not verification_hint:
            flash("Detail verifikasi wajib diisi.", "error")
            return render_template("edit_report.html", item=item, report_type=report_type, date_field=date_field, title=title)
            extension = new_image.filename.rsplit(".", 1)[1].lower()
            filename = secure_filename(f"{uuid.uuid4().hex}.{extension}")
            new_image.save(UPLOAD_FOLDER / filename)

        conn = get_db()
        if report_type == "found":
            conn.execute(
                f"UPDATE {table} SET item_name = ?, category = ?, location = ?, {date_field} = ?, description = ?, contact = ?, image = ?, verification_hint = ? WHERE id = ? AND owner_email = ?",
                (*values, filename, verification_hint, item_id, email),
            )
        else:
            conn.execute(
                f"UPDATE {table} SET item_name = ?, category = ?, location = ?, {date_field} = ?, description = ?, contact = ?, image = ? WHERE id = ? AND owner_email = ?",
                (*values, filename, item_id, email),
            )
        conn.commit()
        conn.close()
        if filename != item["image"] and item["image"]:
            old_image = UPLOAD_FOLDER / item["image"]
            if old_image.exists():
                old_image.unlink()
        flash("Laporan berhasil diperbarui.", "success")
        return redirect(url_for("submission.dashboard"))

    return render_template("edit_report.html", item=item, report_type=report_type, date_field=date_field, title=title)


@submission_bp.route("/dashboard/<report_type>/<int:item_id>/delete", methods=["POST"])
def delete_report(report_type, item_id):
    blocked = require_login()
    if blocked:
        return blocked
    config = report_config(report_type)
    if not config:
        return "Jenis laporan tidak valid.", 404
    table = config[0]
    email = current_user()["email"]
    conn = get_db()
    item = conn.execute(
        f"SELECT image FROM {table} WHERE id = ? AND owner_email = ?", (item_id, email)
    ).fetchone()
    if item:
        status_row = conn.execute(
            f"SELECT status FROM {table} WHERE id = ? AND owner_email = ?", (item_id, email)
        ).fetchone()
        if status_row["status"] not in ACTIVE_STATUSES:
            conn.close()
            flash("Laporan yang sudah selesai atau dibatalkan tidak dapat dihapus.", "error")
            return redirect(url_for("submission.dashboard"))
        conn.execute(f"DELETE FROM {table} WHERE id = ? AND owner_email = ?", (item_id, email))
        conn.commit()
    conn.close()
    if item and item["image"]:
        image_path = UPLOAD_FOLDER / item["image"]
        if image_path.exists():
            image_path.unlink()
    flash("Laporan berhasil dihapus.", "success")
    return redirect(url_for("submission.dashboard"))


@submission_bp.route("/dashboard/<report_type>/<int:item_id>/status", methods=["POST"])
def update_report_status(report_type, item_id):
    blocked = require_login()
    if blocked:
        return blocked
    config = report_config(report_type)
    if not config:
        return "Jenis laporan tidak valid.", 404

    table = config[0]
    requested_status = request.form.get("status", "").strip()
    if requested_status not in REPORT_STATUSES:
        flash("Status laporan tidak valid.", "error")
        return redirect(url_for("submission.dashboard"))

    email = current_user()["email"]
    conn = get_db()
    item = conn.execute(
        f"SELECT * FROM {table} WHERE id = ? AND owner_email = ?", (item_id, email)
    ).fetchone()
    if not item:
        conn.close()
        return "Laporan tidak ditemukan atau bukan milik akun ini.", 404

    if requested_status not in STATUS_TRANSITIONS.get(item["status"], set()):
        conn.close()
        flash("Perubahan status itu tidak tersedia untuk kondisi laporan saat ini.", "error")
        return redirect(url_for("submission.dashboard"))
    if table == "found_items" and requested_status == "Selesai":
        conn.close()
        flash("Barang found harus diselesaikan melalui konfirmasi kedua pihak.", "error")
        return redirect(url_for("submission.dashboard"))
    if table == "found_items" and requested_status == "Dalam proses":
        conn.close()
        flash("Status found menjadi Dalam proses setelah ada klaim.", "error")
        return redirect(url_for("submission.dashboard"))

    conn.execute(
        f"UPDATE {table} SET status = ? WHERE id = ? AND owner_email = ?",
        (requested_status, item_id, email),
    )
    record_status(conn, report_type, item_id, requested_status, email, "Status diubah oleh pemilik laporan")
    if table == "found_items" and requested_status == "Selesai" and item["claimed_by_email"]:
        conn.execute(
            "INSERT INTO notifications (user_email, title, message, created_at) VALUES (?, ?, ?, ?)",
            (
                item["claimed_by_email"],
                "Klaim barang selesai",
                f"Laporan barang {item['item_name']} telah dikonfirmasi selesai oleh pelapor.",
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
    conn.commit()
    conn.close()
    flash("Status laporan berhasil diperbarui.", "success")
    return redirect(url_for("submission.dashboard"))
