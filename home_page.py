import html

from flask import Blueprint, request, session, url_for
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


def ambil_semua_laporan(kata_kunci: str, tipe: str, status: str) -> list[dict]:
    conn = get_db()
    found_items = [dict(item) | {"item_type": "found", "type_label": "DITEMUKAN"} for item in conn.execute("SELECT * FROM found_items ORDER BY id DESC").fetchall()]
    lost_items = [dict(item) | {"item_type": "lost", "type_label": "HILANG"} for item in conn.execute("SELECT * FROM lost_items ORDER BY id DESC").fetchall()]
    conn.close()

    hasil = []
    query = kata_kunci.lower()
    for item in found_items + lost_items:
        if tipe in {"lost", "found"} and item["item_type"] != tipe:
            continue
        if status and item.get("status") != status:
            continue
        teks = " ".join(
            str(item.get(k, ""))
            for k in ("item_name", "category", "location", "description", "contact", "status")
        ).lower()
        if query and query not in teks:
            continue
        hasil.append(item)
    return hasil


def buat_kartu_laporan(item: dict) -> ElemenHTML:
    status = item.get("status", "Aktif")
    status_bg = {
        "Aktif": "#FEF3C7",
        "Dalam proses": "#DBEAFE",
        "Selesai": "#DCFCE7",
        "Dibatalkan": "#FEE2E2",
    }.get(status, "#E2E8F0")
    status_text = {
        "Aktif": "#92400E",
        "Dalam proses": "#1D4ED8",
        "Selesai": "#166534",
        "Dibatalkan": "#991B1B",
    }.get(status, "#475569")
    tanggal_label = "Tanggal ditemukan" if item["item_type"] == "found" else "Tanggal hilang"
    tanggal = item.get("date_found") or item.get("date_lost") or "-"
    detail_url = (
        url_for("found_bp.detail_laporan_barang", item_id=item["id"])
        if item["item_type"] == "found"
        else url_for("submission.detail_lost_report", item_id=item["id"])
    )
    isi = []
    if item.get("image"):
        isi.append(ElemenHTML("img", src=url_for("static", filename=f"uploads/{item['image']}"), alt=item["item_name"], style="width:100%;height:175px;object-fit:cover;border-radius:8px;margin-bottom:12px;display:block;"))
    isi.extend([
        ElemenHTML("span", html.escape(item["type_label"]), style="display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700;background:#E9EFFB;color:#172F65;margin-right:6px;"),
        ElemenHTML("span", html.escape(status), style=f"display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:600;background:{status_bg};color:{status_text};"),
        ElemenHTML("h3", html.escape(item["item_name"]), style=f"margin:10px 0 8px 0;font-size:17px;font-weight:700;color:{WARNA_BIRU_TUA};"),
        ElemenHTML("p", f"Kategori: {html.escape(item['category'])} | Lokasi: {html.escape(item['location'])}", style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};"),
        ElemenHTML("p", f"{tanggal_label}: {html.escape(tanggal)}", style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};"),
        ElemenHTML("p", html.escape(item["description"]), style=f"margin:0 0 8px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};"),
        ElemenHTML("small", "Lihat detail ->", style=f"color:{WARNA_AKSEN_MERAH};font-weight:600;font-size:13px;"),
    ])
    return ElemenHTML("a", isi, href=detail_url, style=f"display:block;text-decoration:none;background:{WARNA_KARTU};border:1px solid #E2E8F0;border-radius:10px;padding:16px;color:{WARNA_TEKS_UTAMA};")


@home_bp.route("/")
def home():
    pengguna = session.get("user")
    kata_kunci = request.args.get("q", "").strip()
    tipe = request.args.get("type", "all").strip().lower()
    status = request.args.get("status", "").strip()
    if tipe not in {"all", "lost", "found"}:
        tipe = "all"
    if status not in {"", "Aktif", "Dalam proses", "Selesai", "Dibatalkan"}:
        status = ""
    laporan = ambil_semua_laporan(kata_kunci, tipe, status)
    kartu_laporan = [buat_kartu_laporan(item) for item in laporan]
    katalog = (
        ElemenHTML("div", kartu_laporan, style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px;")
        if kartu_laporan
        else ElemenHTML("p", "Belum ada laporan yang sesuai dengan pencarian atau filter.", style=f"color:{WARNA_TEKS_SEKUNDER};")
    )

    type_options = [
        ElemenHTML("option", "Semua jenis", value="all", **({"selected": "selected"} if tipe == "all" else {})),
        ElemenHTML("option", "Barang hilang", value="lost", **({"selected": "selected"} if tipe == "lost" else {})),
        ElemenHTML("option", "Barang ditemukan", value="found", **({"selected": "selected"} if tipe == "found" else {})),
    ]
    status_values = ("Aktif", "Dalam proses", "Selesai", "Dibatalkan")
    status_options = [ElemenHTML("option", "Semua status", value="", **({"selected": "selected"} if not status else {}))]
    status_options.extend(
        ElemenHTML("option", value, value=value, **({"selected": "selected"} if status == value else {}))
        for value in status_values
    )

    form_pencarian = ElemenHTML(
        "form",
        [
            ElemenHTML("input", type="text", name="q", value=kata_kunci, placeholder="Cari nama, lokasi, kategori, atau deskripsi...", style=f"flex:2;min-width:220px;padding:11px 14px;border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"),
            ElemenHTML("select", type_options, name="type", style=f"flex:1;min-width:160px;padding:11px 14px;border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"),
            ElemenHTML("select", status_options, name="status", style=f"flex:1;min-width:160px;padding:11px 14px;border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"),
            ElemenHTML("button", "Cari", type="submit", style=f"padding:11px 18px;background:{WARNA_AKSEN_MERAH};color:#FFFFFF;border:none;border-radius:8px;font-size:14px;font-weight:600;cursor:pointer;"),
        ],
        method="GET",
        action=url_for("home_bp.home"),
        style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;",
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
        ElemenHTML("div", [ElemenHTML("h2", "Cari Barang", style=f"margin:0 0 12px 0;font-size:22px;color:{WARNA_BIRU_TUA};"), form_pencarian], style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:16px;"),
        ElemenHTML("div", [ElemenHTML("h2", "Semua Laporan", style=f"margin:0;font-size:22px;color:{WARNA_BIRU_TUA};"), ElemenHTML("p", f"Menampilkan {len(laporan)} laporan sesuai filter.", style=f"margin:5px 0 0 0;color:{WARNA_TEKS_SEKUNDER};font-size:14px;")]),
        katalog,
        ElemenHTML(
            "div",
            [
                buat_tombol_navigasi(
                    "Laporkan Barang Hilang",
                    url_for("submission.submission"),
                    "Buat laporan barang yang hilang.",
                ),
                buat_tombol_navigasi(
                    "Laporkan Barang Ditemukan",
                    url_for("submission.found_submission"),
                    "Bantu mengembalikan barang yang kamu temukan.",
                ),
                *([buat_tombol_navigasi("Login Akun", url_for("auth.login"), "Masuk ke akun Lost & Found.")] if not pengguna else []),
                *(
                    [
                        buat_tombol_navigasi(
                            "Dashboard Saya",
                            url_for("submission.dashboard"),
                            "Kelola laporan dan lihat notifikasi.",
                        )
                    ]
                    if pengguna
                    else []
                ),
                *([buat_tombol_navigasi("Logout", url_for("auth.logout"), "Keluar dari akun.", warna_latar=WARNA_AKSEN_MERAH)] if pengguna else []),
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
