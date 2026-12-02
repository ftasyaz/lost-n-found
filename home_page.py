import html
import sqlite3
from pathlib import Path

from flask import Blueprint, session, url_for

from template import (
    ElemenHTML,
    WARNA_AKSEN_MERAH,
    WARNA_BIRU_TUA,
    WARNA_TEKS_SEKUNDER,
    bangun_halaman,
    buat_tombol_navigasi,
)

home_bp = Blueprint("home_bp", __name__)
DATABASE = Path(__file__).resolve().parent / "lost_found.db"


def buat_kartu_statistik() -> ElemenHTML:
    with sqlite3.connect(DATABASE) as conn:
        total_found = conn.execute("SELECT COUNT(*) FROM found_items").fetchone()[0]
        menunggu_klaim = conn.execute(
            "SELECT COUNT(*) FROM found_items WHERE status = 'Menunggu klaim'"
        ).fetchone()[0]
        total_lost = conn.execute("SELECT COUNT(*) FROM lost_items").fetchone()[0]

    cards = [
        (total_found, "Barang ditemukan", WARNA_BIRU_TUA),
        (menunggu_klaim, "Menunggu klaim", WARNA_AKSEN_MERAH),
        (total_lost, "Laporan barang hilang", WARNA_BIRU_TUA),
    ]
    return ElemenHTML(
        "div",
        [
            ElemenHTML(
                "div",
                [
                    ElemenHTML("div", str(value), style=f"font-size:26px;font-weight:750;color:{color};"),
                    ElemenHTML("div", label, style=f"font-size:13px;color:{WARNA_TEKS_SEKUNDER};margin-top:4px;"),
                ],
                style="flex:1;min-width:170px;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:18px;",
            )
            for value, label, color in cards
        ],
        style="display:flex;gap:14px;flex-wrap:wrap;",
    )


@home_bp.route("/")
def home():
    user = session.get("user")
    greeting = f"Halo, {html.escape(user['name'])}! 👋" if user else "Barang hilang? Kita cari bareng. 👋"
    content = [
        ElemenHTML(
            "div",
            [
                ElemenHTML("span", "LOST & FOUND · KAMPUS UI", style=f"color:{WARNA_AKSEN_MERAH};font-size:12px;font-weight:750;letter-spacing:1.4px;"),
                ElemenHTML("h1", greeting, style=f"margin:0;font-size:32px;font-weight:750;color:{WARNA_BIRU_TUA};"),
                ElemenHTML("p", "Temukan kembali barangmu atau bantu barang temuan pulang ke pemiliknya.", style=f"margin:0;font-size:15px;color:{WARNA_TEKS_SEKUNDER};line-height:1.65;"),
            ],
            style="display:flex;flex-direction:column;gap:8px;",
        ),
        buat_kartu_statistik(),
        ElemenHTML(
            "div",
            [
                buat_tombol_navigasi("📦 Lihat barang temuan", url_for("found_bp.halaman_found"), "Lihat barang yang sudah ditemukan dan ajukan klaim."),
                buat_tombol_navigasi("📍 Lihat laporan barang hilang", url_for("submission.lost"), "Jelajahi laporan terbaru dari komunitas."),
                buat_tombol_navigasi("＋ Laporkan barang hilang", url_for("submission.submission"), "Beri detail supaya pemilik barang bisa menghubungimu."),
                buat_tombol_navigasi("＋ Laporkan barang temuan", url_for("submission.submission", report_type="found"), "Bantu pemilik menemukan barangnya."),
                buat_tombol_navigasi("🔎 Cari barang", url_for("search_bp.halaman_search"), "Cari berdasarkan nama, lokasi, kategori, atau deskripsi."),
            ],
            style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;",
        ),
        ElemenHTML("div", "💡 Pastikan ciri khusus barang disampaikan saat mengajukan klaim.", style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:10px;padding:14px 16px;font-size:13px;color:#9A3412;"),
    ]
    return bangun_halaman("Beranda - Lost & Found", content)
