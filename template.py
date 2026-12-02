import html
from flask import url_for

WARNA_BIRU_TUA = "#172F65"
WARNA_AKSEN_MERAH = "#B92535"
WARNA_LATAR_HALAMAN = "#F4F6F9"
WARNA_KARTU = "#FFFFFF"
WARNA_TEKS_UTAMA = "#1E293B"
WARNA_TEKS_SEKUNDER = "#64748B"
WARNA_BORDER = "#CBD5E1"
FONT_UTAMA = 'system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'

# Data contoh barang ditemukan (disimpan di memori)
DAFTAR_BARANG_FOUND = [
    {
        "id": 1,
        "nama": "Dompet Kulit Hitam (Kategori: Aksesoris)",
        "foto_url": "https://placehold.co/600x300/172F65/ffffff?text=Foto+Dompet+(Sensor)",
        "sensor_foto": True,
        "lokasi_ditemukan": "Kantin Gedung B, Meja 04",
        "waktu_ditemukan": "28 Nov 2026, 10:15 WIB",
        "lokasi_penitipan": "Pos Satpam Utama",
        "status": "Menunggu klaim",
        "deskripsi": "Dompet lipat warna hitam berisi kartu identitas (nomor disensor) dan beberapa uang tunai.",
    },
    {
        "id": 2,
        "nama": "Tumbler Stainless Biru (Kategori: Botol Minum)",
        "foto_url": "https://placehold.co/600x300/172F65/ffffff?text=Foto+Tumbler+Biru",
        "sensor_foto": False,
        "lokasi_ditemukan": "Perpustakaan Lantai 2",
        "waktu_ditemukan": "27 Nov 2026, 15:40 WIB",
        "lokasi_penitipan": "Sekretariat",
        "status": "Menunggu klaim",
        "deskripsi": "Tumbler kapasitas 500ml dengan stiker kecil di bagian bawah.",
    },
    {
        "id": 3,
        "nama": "Tas Ransel Abu-abu (Kategori: Tas)",
        "foto_url": "https://placehold.co/600x300/172F65/ffffff?text=Foto+Tas+Ransel+(Sensor)",
        "sensor_foto": True,
        "lokasi_ditemukan": "Ruang Kelas 302",
        "waktu_ditemukan": "26 Nov 2026, 13:00 WIB",
        "lokasi_penitipan": "Dibawa penemu (Raka - 0812xxxx)",
        "status": "Sudah dikembalikan",
        "deskripsi": "Tas ransel berisi buku catatan dan pengisi daya laptop.",
    },
]


class ElemenHTML:
    """Merepresentasikan tag HTML yang dirakit murni menggunakan Python."""

    def __init__(self, tag: str, konten: list | str = "", **atribut):
        self.tag = tag
        self.konten = (
            [konten]
            if isinstance(konten, str) and konten
            else (konten if isinstance(konten, list) else [])
        )
        self.atribut = atribut

    def render(self) -> str:
        daftar_atribut = []
        for kunci, nilai in self.atribut.items():
            nama_attr = kunci.rstrip("_").replace("_", "-")
            daftar_atribut.append(f'{nama_attr}="{html.escape(str(nilai))}"')
        str_atribut = (" " + " ".join(daftar_atribut)) if daftar_atribut else ""

        isi = "".join(
            item.render() if isinstance(item, ElemenHTML) else str(item)
            for item in self.konten
        )
        return f"<{self.tag}{str_atribut}>{isi}</{self.tag}>"


def buat_navbar() -> ElemenHTML:
    """Membuat bilah navigasi atas sesuai tampilan LOST&FOUND."""
    logo = ElemenHTML(
        "a",
        [
            ElemenHTML("span", "LOST", style="color:#FFFFFF;"),
            ElemenHTML("span", "&", style=f"color:{WARNA_AKSEN_MERAH};"),
            ElemenHTML("span", "FOUND", style="color:#FFFFFF;"),
        ],
        href=url_for("home_bp.home"),
        style=(
            "text-decoration:none;font-size:20px;font-weight:500;"
            "letter-spacing:0.6px;display:inline-flex;align-items:center;"
        ),
    )

    menu_kanan = ElemenHTML(
        "nav",
        [
            ElemenHTML(
                "a",
                "Found Items",
                href=url_for("found_bp.halaman_found"),
                style=(
                    "color:#FFFFFF;text-decoration:none;font-size:14px;"
                    "font-weight:500;white-space:nowrap;"
                ),
            ),
            ElemenHTML(
                "a",
                "Search",
                href=url_for("search_bp.halaman_search"),
                style=(
                    "color:#FFFFFF;text-decoration:none;font-size:14px;"
                    "font-weight:500;white-space:nowrap;"
                ),
            ),
            ElemenHTML(
                "a",
                "Lost Items",
                href=url_for("home_bp.halaman_lost"),
                style=(
                    f"color:{WARNA_AKSEN_MERAH};text-decoration:none;font-size:14px;"
                    "font-weight:600;white-space:nowrap;"
                ),
            ),
        ],
        style="display:flex;align-items:center;gap:22px;flex-wrap:wrap;",
    )

    wadah_nav = ElemenHTML(
        "div",
        [logo, menu_kanan],
        style=(
            "width:100%;max-width:960px;margin:0 auto;padding:0 24px;"
            "display:flex;align-items:center;justify-content:space-between;gap:16px;"
        ),
    )

    return ElemenHTML(
        "header",
        [wadah_nav],
        style=(
            f"width:100%;background:{WARNA_BIRU_TUA};min-height:64px;"
            "display:flex;align-items:center;box-shadow:0 2px 6px rgba(15,23,42,0.12);"
        ),
    )


def buat_kartu_utama(isi: list[ElemenHTML]) -> ElemenHTML:
    """Membungkus konten halaman dalam kartu putih bersih."""
    return ElemenHTML(
        "section",
        isi,
        style=(
            f"width:100%;max-width:720px;background:{WARNA_KARTU};"
            "border-radius:12px;padding:36px 40px;"
            "box-shadow:0 8px 24px rgba(15,23,42,0.06);border:1px solid #E2E8F0;"
            "display:flex;flex-direction:column;gap:18px;"
        ),
    )


def bangun_halaman(judul: str, isi_utama: list[ElemenHTML]) -> str:
    """Menyusun struktur halaman dengan navbar atas dan kartu konten terpusat."""
    gaya_body = (
        f"box-sizing:border-box;font-family:{FONT_UTAMA};margin:0;padding:0;"
        f"background:{WARNA_LATAR_HALAMAN};color:{WARNA_TEKS_UTAMA};"
        "min-height:100vh;display:flex;flex-direction:column;"
    )
    wadah_utama = ElemenHTML(
        "main",
        [buat_kartu_utama(isi_utama)],
        style=(
            "flex:1;width:100%;padding:36px 20px;"
            "display:flex;justify-content:center;align-items:flex-start;"
        ),
    )

    body = ElemenHTML("body", [buat_navbar(), wadah_utama], style=gaya_body)
    html_root = ElemenHTML(
        "html",
        [
            ElemenHTML(
                "head",
                [
                    ElemenHTML("meta", charset="utf-8"),
                    ElemenHTML(
                        "meta",
                        name="viewport",
                        content="width=device-width, initial-scale=1.0",
                    ),
                    ElemenHTML("title", html.escape(judul)),
                ],
            ),
            body,
        ],
    )
    return "<!DOCTYPE html>" + html_root.render()


def buat_tombol_navigasi(
    teks: str,
    tujuan_url: str,
    keterangan: str = "",
    warna_latar: str = WARNA_BIRU_TUA,
    warna_teks: str = "#FFFFFF",
) -> ElemenHTML:
    """Membuat tombol navigasi menggunakan tag <a> dengan warna serasi."""
    gaya_tombol = (
        f"display:flex;flex-direction:column;align-items:flex-start;justify-content:center;"
        f"text-decoration:none;color:{warna_teks};background:{warna_latar};"
        "padding:14px 18px;border-radius:8px;font-weight:600;"
    )
    isi = [ElemenHTML("span", html.escape(teks), style="font-size:15px;")]
    if keterangan:
        isi.append(
            ElemenHTML(
                "small",
                html.escape(keterangan),
                style="font-size:12px;font-weight:400;opacity:0.88;margin-top:3px;",
            )
        )
    return ElemenHTML("a", isi, href=tujuan_url, style=gaya_tombol)


def buat_kartu_barang(item: dict) -> ElemenHTML:
    """Membuat kartu barang ditemukan yang dapat diklik menuju detail produk."""
    efek_blur = "filter:blur(4px);" if item["sensor_foto"] else ""
    gaya_gambar = (
        f"width:100%;height:175px;object-fit:cover;border-radius:8px;"
        f"display:block;margin-bottom:12px;{efek_blur}"
    )

    is_menunggu = item["status"] == "Menunggu klaim"
    warna_badge_bg = "#FEF3C7" if is_menunggu else "#DCFCE7"
    warna_badge_teks = "#92400E" if is_menunggu else "#166534"

    gaya_badge = (
        f"display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;"
        f"font-weight:600;background:{warna_badge_bg};color:{warna_badge_teks};margin-bottom:8px;"
    )

    catatan_sensor = (
        ElemenHTML(
            "small",
            "Foto disensor ringan untuk menjaga privasi detail sensitif.",
            style=f"display:block;color:{WARNA_TEKS_SEKUNDER};font-size:12px;margin-bottom:8px;",
        )
        if item["sensor_foto"]
        else ElemenHTML("span", "")
    )

    gaya_kartu = (
        f"display:block;text-decoration:none;background:{WARNA_KARTU};"
        f"border:1px solid #E2E8F0;border-radius:10px;padding:16px;color:{WARNA_TEKS_UTAMA};"
    )

    isi_kartu = [
        ElemenHTML("img", src=item["foto_url"], alt=item["nama"], style=gaya_gambar),
        catatan_sensor,
        ElemenHTML("span", html.escape(item["status"]), style=gaya_badge),
        ElemenHTML(
            "h3",
            html.escape(item["nama"]),
            style=f"margin:0 0 8px 0;font-size:17px;font-weight:700;color:{WARNA_BIRU_TUA};",
        ),
        ElemenHTML(
            "p",
            f"Lokasi ditemukan: {html.escape(item['lokasi_ditemukan'])}",
            style=f"margin:0 0 4px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
        ),
        ElemenHTML(
            "p",
            f"Waktu: {html.escape(item['waktu_ditemukan'])}",
            style=f"margin:0 0 4px 0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};",
        ),
        ElemenHTML(
            "p",
            f"Lokasi penitipan: {html.escape(item['lokasi_penitipan'])}",
            style=f"margin:0 0 10px 0;font-size:14px;font-weight:600;color:{WARNA_BIRU_TUA};",
        ),
        ElemenHTML(
            "small",
            "Klik kartu untuk melihat detail & klaim barang ->",
            style=f"color:{WARNA_AKSEN_MERAH};font-weight:600;font-size:13px;",
        ),
    ]

    return ElemenHTML(
        "a",
        isi_kartu,
        href=url_for("found_bp.detail_barang", item_id=item["id"]),
        style=gaya_kartu,
    )