import html
from flask import Blueprint, request, redirect, url_for
from template import (
    DAFTAR_BARANG_FOUND,
    ElemenHTML,
    WARNA_BIRU_TUA,
    WARNA_KARTU,
    WARNA_TEKS_UTAMA,
    WARNA_TEKS_SEKUNDER,
    WARNA_BORDER,
    FONT_UTAMA,
    bangun_halaman,
    buat_kartu_barang,
    buat_tombol_navigasi,
)

search_bp = Blueprint("search_bp", __name__)


def cari_barang(kata_kunci: str) -> list[dict]:
    """Mencari barang berdasarkan nama/kategori, lokasi, penitipan, atau deskripsi."""
    query = kata_kunci.strip().lower()
    if not query:
        return []

    hasil = []
    for item in DAFTAR_BARANG_FOUND:
        teks_gabungan = " ".join(
            [
                item["nama"],
                item["lokasi_ditemukan"],
                item["lokasi_penitipan"],
                item["deskripsi"],
                item["status"],
            ]
        ).lower()
        if query in teks_gabungan:
            hasil.append(item)
    return hasil


@search_bp.route("/search", methods=["GET", "POST"])
def halaman_search():
    if request.method == "POST":
        kata_kunci = request.form.get("kata_kunci", "").strip()
        return redirect(url_for("search_bp.halaman_search", q=kata_kunci))

    kata_kunci = request.args.get("q", "").strip()
    gaya_input = (
        f"width:100%;padding:11px 14px;background:{WARNA_KARTU};color:{WARNA_TEKS_UTAMA};"
        f"border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"
        f"font-family:{FONT_UTAMA};box-sizing:border-box;margin-bottom:12px;"
    )

    form_pencarian = ElemenHTML(
        "form",
        [
            ElemenHTML(
                "label",
                "Kata Kunci Pencarian",
                for_="kata_kunci",
                style=f"display:block;font-size:14px;font-weight:600;color:{WARNA_TEKS_UTAMA};margin-bottom:6px;",
            ),
            ElemenHTML(
                "input",
                type="text",
                id="kata_kunci",
                name="kata_kunci",
                value=kata_kunci,
                placeholder="Cari nama barang, lokasi, atau kategori...",
                style=gaya_input,
            ),
            ElemenHTML(
                "button",
                "Cari Barang",
                type="submit",
                style=(
                    f"width:100%;padding:13px 18px;background:{WARNA_BIRU_TUA};color:#FFFFFF;"
                    f"border:none;border-radius:8px;font-size:15px;font-weight:600;"
                    f"font-family:{FONT_UTAMA};cursor:pointer;"
                ),
            ),
        ],
        method="POST",
        action=url_for("search_bp.halaman_search"),
    )

    elemen_hasil: list[ElemenHTML] = []
    if kata_kunci:
        barang_cocok = cari_barang(kata_kunci)
        elemen_hasil.append(
            ElemenHTML(
                "p",
                f"Hasil pencarian untuk: {html.escape(kata_kunci)}",
                style=f"margin:0;color:{WARNA_TEKS_UTAMA};font-size:14px;font-weight:600;",
            )
        )
        if barang_cocok:
            for item in barang_cocok:
                elemen_hasil.append(buat_kartu_barang(item))
        else:
            elemen_hasil.append(
                ElemenHTML(
                    "div",
                    "Barang tidak ada.",
                    style=(
                        f"background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;"
                        f"padding:18px;text-align:center;color:{WARNA_TEKS_SEKUNDER};font-size:14px;"
                    ),
                )
            )
    else:
        elemen_hasil.append(
            ElemenHTML(
                "p",
                "Masukkan kata kunci untuk mencari barang.",
                style=f"margin:0;color:{WARNA_TEKS_SEKUNDER};font-size:14px;",
            )
        )

    konten = [
        ElemenHTML(
            "div",
            [
                ElemenHTML(
                    "h1",
                    "Search Items",
                    style=f"margin:0 0 6px 0;font-size:30px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                ElemenHTML(
                    "p",
                    "Cari barang temuan berdasarkan nama, lokasi, atau kategori.",
                    style=f"margin:0;font-size:15px;color:{WARNA_TEKS_SEKUNDER};",
                ),
            ],
        ),
        form_pencarian,
        *elemen_hasil,
        buat_tombol_navigasi("Kembali ke Home", url_for("home_bp.home")),
    ]
    return bangun_halaman("Search - Lost & Found", konten)