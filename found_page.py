import re
import sqlite3
from pathlib import Path

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from template import DAFTAR_BARANG_FOUND, ElemenHTML, WARNA_BIRU_TUA, WARNA_TEKS_SEKUNDER, bangun_halaman, buat_kartu_barang, buat_tombol_navigasi

found_bp = Blueprint("found_bp", __name__)
DATABASE = Path(__file__).resolve().parent / "lost_found.db"


def get_found_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_found_db():
    with get_found_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS found_items (
            id INTEGER PRIMARY KEY,
            nama TEXT NOT NULL,
            foto_url TEXT NOT NULL,
            sensor_foto INTEGER NOT NULL DEFAULT 0,
            lokasi_ditemukan TEXT NOT NULL,
            waktu_ditemukan TEXT NOT NULL,
            lokasi_penitipan TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Menunggu klaim',
            deskripsi TEXT NOT NULL,
            claimant TEXT,
            claim_evidence TEXT,
            user_id INTEGER REFERENCES users(id),
            contact TEXT,
            category TEXT NOT NULL DEFAULT 'Barang temuan'
        )""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(found_items)")}
        if "user_id" not in columns:
            conn.execute("ALTER TABLE found_items ADD COLUMN user_id INTEGER REFERENCES users(id)")
        if "contact" not in columns:
            conn.execute("ALTER TABLE found_items ADD COLUMN contact TEXT")
        if "category" not in columns:
            conn.execute("ALTER TABLE found_items ADD COLUMN category TEXT NOT NULL DEFAULT 'Barang temuan'")
        for item in DAFTAR_BARANG_FOUND:
            conn.execute("""INSERT OR IGNORE INTO found_items
                (id, nama, foto_url, sensor_foto, lokasi_ditemukan, waktu_ditemukan,
                 lokasi_penitipan, status, deskripsi)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (item["id"], item["nama"], item["foto_url"], int(item["sensor_foto"]),
                 item["lokasi_ditemukan"], item["waktu_ditemukan"], item["lokasi_penitipan"],
                 item["status"], item["deskripsi"]))


def get_found_items():
    with get_found_db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM found_items ORDER BY id DESC")]


@found_bp.route("/found")
def halaman_found():
    daftar_kartu = [buat_kartu_barang(item) for item in get_found_items()]
    konten = [
        ElemenHTML("div", [
            ElemenHTML("h1", "Found Items", style=f"margin:0 0 6px;font-size:30px;font-weight:700;color:{WARNA_BIRU_TUA};"),
            ElemenHTML("p", "Daftar barang yang ditemukan. Klik kartu untuk melihat detail dan mengajukan klaim.", style=f"margin:0;font-size:15px;color:{WARNA_TEKS_SEKUNDER};"),
        ], class_="page-heading"),
        ElemenHTML("div", daftar_kartu, class_="lf-list"),
        buat_tombol_navigasi("＋ Laporkan barang temuan", url_for("submission.submission", report_type="found"), "Bantu pemilik menemukan barangnya."),
    ]
    return bangun_halaman("Found Items - Lost & Found", konten)


@found_bp.route("/found/<int:item_id>", methods=["GET", "POST"])
def detail_barang(item_id: int):
    with get_found_db() as conn:
        row = conn.execute("SELECT * FROM found_items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        abort(404)
    source = dict(row)
    if request.method == "POST":
        if source["status"] != "Menunggu klaim":
            flash("Barang ini sudah dikembalikan.", "info")
        else:
            claimant = request.form.get("nama_pengklaim", "").strip()
            evidence = request.form.get("bukti_kepemilikan", "").strip()
            if not claimant or not evidence or len(claimant) > 80 or len(evidence) > 500:
                flash("Isi nama (maksimal 80 karakter) dan bukti kepemilikan (maksimal 500 karakter).", "error")
            else:
                with get_found_db() as conn:
                    result = conn.execute("""UPDATE found_items SET status='Sudah dikembalikan', claimant=?,
                        claim_evidence=? WHERE id=? AND status='Menunggu klaim'""", (claimant, evidence, item_id))
                flash("Klaim barang berhasil diajukan. Silakan hubungi penemu untuk pengambilan.", "success" if result.rowcount else "info")
                return redirect(url_for("found_bp.detail_barang", item_id=item_id))

    item = {
        "item_name": source["nama"], "category": source.get("category") or "Barang temuan", "location": source["lokasi_ditemukan"],
        "date_lost": source["waktu_ditemukan"], "description": source["deskripsi"],
        "contact": source.get("contact") or "", "image": None,
        "status": source["status"], "id": source["id"], "foto_url": source["foto_url"],
        "lokasi_penitipan": source["lokasi_penitipan"],
    }
    if source["foto_url"]:
        item["image_url"] = source["foto_url"]
    whatsapp = re.sub(r"\D", "", item["contact"])
    return render_template("item_detail.html", item=item, item_type="found", whatsapp_number=whatsapp,
        can_edit=bool(session.get("user") and source.get("user_id") == session["user"].get("id")),
        claim_open=source["status"] == "Menunggu klaim")
