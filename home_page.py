import html

from flask import Blueprint, session, url_for
from submission import get_db
from template import (
    DAFTAR_BARANG_FOUND,
    ElemenHTML,
    WARNA_BIRU_TUA,
    WARNA_AKSEN_MERAH,
    WARNA_KARTU,
    WARNA_TEKS_UTAMA,
    WARNA_TEKS_SEKUNDER,
    WARNA_BORDER,
    FONT_UTAMA,
    bangun_halaman,
    buat_tombol_navigasi,
)

home_bp = Blueprint("home_bp", __name__)


def buat_kartu_statistik() -> ElemenHTML:
    """Membuat kartu ringkasan jumlah barang ditemukan."""
    menunggu_klaim_contoh = sum(
        1 for item in DAFTAR_BARANG_FOUND if item["status"] == "Menunggu klaim"
    )
    conn = get_db()
    total_found_laporan = conn.execute(
        "SELECT COUNT(*) FROM found_items"
    ).fetchone()[0]
    menunggu_klaim_laporan = conn.execute(
        "SELECT COUNT(*) FROM found_items WHERE status = ?",
        ("Menunggu klaim",),
    ).fetchone()[0]
    conn.close()
    total_found = len(DAFTAR_BARANG_FOUND) + total_found_laporan
    menunggu_klaim = menunggu_klaim_contoh + menunggu_klaim_laporan

    kotak_1 = ElemenHTML(
        "div",
        [
            ElemenHTML(
                "div",
                str(total_found),
                style=f"font-size:24px;font-weight:700;color:{WARNA_BIRU_TUA};",
            ),
            ElemenHTML(
                "div",
                "Total Found Items",
                style=f"font-size:13px;color:{WARNA_TEKS_SEKUNDER};margin-top:4px;",
            ),
        ],
        style=(
            "flex:1;min-width:180px;background:#F8FAFC;border:1px solid #E2E8F0;"
            "border-radius:8px;padding:16px;"
        ),
    )
    kotak_2 = ElemenHTML(
        "div",
        [
            ElemenHTML(
                "div",
                str(menunggu_klaim),
                style=f"font-size:24px;font-weight:700;color:{WARNA_AKSEN_MERAH};",
            ),
            ElemenHTML(
                "div",
                "Menunggu Klaim",
                style=f"font-size:13px;color:{WARNA_TEKS_SEKUNDER};margin-top:4px;",
            ),
        ],
        style=(
            "flex:1;min-width:180px;background:#F8FAFC;border:1px solid #E2E8F0;"
            "border-radius:8px;padding:16px;"
        ),
    )

    return ElemenHTML(
        "div",
        [kotak_1, kotak_2],
        style="display:flex;gap:14px;flex-wrap:wrap;",
    )


@home_bp.route("/")
def home():
    pengguna = session.get("user")
    tombol_logout = (
        [
            buat_tombol_navigasi(
                "Logout",
                url_for("auth.logout"),
                "Keluar dari akun.",
                warna_latar=WARNA_AKSEN_MERAH,
            )
        ]
        if session.get("user")
        else []
    )

    konten = [
        ElemenHTML(
            "div",
            [
                ElemenHTML(
                    "h1",
                    "Home",
                    style=f"margin:0 0 6px 0;font-size:32px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                *(
                    [
                        ElemenHTML(
                            "p",
                            f"Selamat datang {html.escape(pengguna['name'])}",
                            style=f"margin:0 0 6px 0;font-size:16px;color:{WARNA_TEKS_UTAMA};",
                        )
                    ]
                    if pengguna
                    else []
                ),
                ElemenHTML(
                    "p",
                    "Temukan barang anda yang hilang atau kembalikan barang yang anda temukan.",
                    style=f"margin:0;font-size:15px;color:{WARNA_TEKS_SEKUNDER};",
                ),
            ],
        ),
        buat_kartu_statistik(),
        ElemenHTML(
            "div",
            [
                buat_tombol_navigasi(
                    "Found Items",
                    url_for("found_bp.halaman_found"),
                    "Lihat daftar barang ditemukan dan ajukan klaim kepemilikan.",
                ),
                buat_tombol_navigasi(
                    "Lost Items",
                    url_for("submission.lost"),
                    "Lihat barang hilang yang sudah dilaporkan.",
                ),
                buat_tombol_navigasi(
                    "Search Items",
                    url_for("search_bp.halaman_search"),
                    "Cari barang berdasarkan nama, lokasi, kategori, atau deskripsi.",
                ),
                *(
                    [
                        buat_tombol_navigasi(
                            "Login Akun",
                            url_for("auth.login"),
                            "Masuk ke akun Lost & Found.",
                        )
                    ]
                    if not pengguna
                    else []
                ),
                *tombol_logout,
            ],
            style="display:flex;flex-direction:column;gap:12px;",
        ),
        ElemenHTML(
            "div",
            "Tips: Periksa lokasi penitipan pada barang sebelum datang mengambil.",
            style=(
                f"background:#F8FAFC;border:1px solid #E2E8F0;border-left:4px solid {WARNA_BIRU_TUA};"
                f"border-radius:8px;padding:12px 14px;font-size:13px;color:{WARNA_TEKS_SEKUNDER};"
            ),
        ),
    ]
    return bangun_halaman("Home - Lost & Found", konten)


@home_bp.route("/report-lost")
def halaman_lost():
    gaya_input = (
        f"width:100%;padding:11px 14px;background:{WARNA_KARTU};color:{WARNA_TEKS_UTAMA};"
        f"border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"
        f"font-family:{FONT_UTAMA};box-sizing:border-box;"
    )
    gaya_label = (
        f"display:block;font-size:14px;font-weight:600;"
        f"color:{WARNA_TEKS_UTAMA};margin-bottom:6px;"
    )

    form_lost = ElemenHTML(
        "form",
        [
            ElemenHTML(
                "div",
                [
                    ElemenHTML("label", "Item Name", for_="item_name", style=gaya_label),
                    ElemenHTML(
                        "input",
                        type="text",
                        id="item_name",
                        name="item_name",
                        placeholder="Enter item name",
                        required=True,
                        style=gaya_input,
                    ),
                ],
                style="margin-bottom:16px;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML("label", "Category", for_="category", style=gaya_label),
                    ElemenHTML(
                        "select",
                        [
                            ElemenHTML("option", "Choose category", value=""),
                            ElemenHTML("option", "Electronics", value="Electronics"),
                            ElemenHTML("option", "Accessories", value="Accessories"),
                            ElemenHTML("option", "Documents", value="Documents"),
                            ElemenHTML("option", "Clothing", value="Clothing"),
                            ElemenHTML("option", "Others", value="Others`"),
                        ],
                        id="category",
                        name="category",
                        required=True,
                        style=gaya_input,
                    ),
                ],
                style="margin-bottom:16px;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML(
                        "label",
                        "Last Seen Location",
                        for_="last_seen_location",
                        style=gaya_label,
                    ),
                    ElemenHTML(
                        "input",
                        type="text",
                        id="last_seen_location",
                        name="location",
                        placeholder="Enter location",
                        required=True,
                        style=gaya_input,
                    ),
                ],
                style="margin-bottom:16px;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML("label", "Date Lost", for_="date_lost", style=gaya_label),
                    ElemenHTML(
                        "input",
                        type="date",
                        id="date_lost",
                        name="date_lost",
                        required=True,
                        style=gaya_input,
                    ),
                ],
                style="margin-bottom:18px;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML(
                        "label",
                        "Description",
                        for_="description",
                        style=gaya_label,
                    ),
                    ElemenHTML(
                        "textarea",
                        id="description",
                        name="description",
                        placeholder="Describe your lost item",
                        required=True,
                        style=f"{gaya_input}height:100px;resize:vertical;",
                    ),
                ],
                style="margin-bottom:16px;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML(
                        "label",
                        "WhatsApp Number",
                        for_="contact",
                        style=gaya_label,
                    ),
                    ElemenHTML(
                        "input",
                        type="text",
                        id="contact",
                        name="contact",
                        placeholder="628123456789",
                        required=True,
                        style=gaya_input,
                    ),
                ],
                style="margin-bottom:18px;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML(
                        "label",
                        "Upload Item Image",
                        for_="image",
                        style=gaya_label,
                    ),
                    ElemenHTML(
                        "input",
                        type="file",
                        id="image",
                        name="image",
                        accept=".jpg,.jpeg,.png,.webp",
                        style=gaya_input,
                    ),
                ],
                style="margin-bottom:18px;",
            ),
            ElemenHTML(
                "button",
                "Submit Report",
                type="submit",
                style=(
                    "width:100%;padding:13px 18px;background:#D93645;color:#FFFFFF;"
                    f"border:none;border-radius:8px;font-size:15px;font-weight:600;"
                    f"font-family:{FONT_UTAMA};cursor:pointer;"
                ),
            ),
        ],
        method="POST",
        action=url_for("submission.submission"),
        enctype="multipart/form-data",
    )

    konten = [
        ElemenHTML(
            "div",
            [
                ElemenHTML(
                    "h1",
                    "Laporkan Barang Hilang",
                    style=f"margin:0 0 6px 0;font-size:30px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                ElemenHTML(
                    "p",
                    "Help us find your missing belongings.",
                    style=f"margin:0;font-size:15px;color:{WARNA_TEKS_SEKUNDER};",
                ),
            ],
        ),
        form_lost,
        buat_tombol_navigasi("Kembali ke Home", url_for("home_bp.home")),
    ]
    return bangun_halaman("Report Lost Item - Lost & Found", konten)