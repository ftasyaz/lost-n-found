import html
from flask import get_flashed_messages, request, session, url_for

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
    """Menyusun navbar generated pages dengan class/style yang sama dengan _navbar.html."""
    endpoint = request.endpoint

    def nav_link(label: str, endpoint_name: str, href: str, active: bool = False) -> ElemenHTML:
        class_name = "site-nav-link active" if active else "site-nav-link"
        return ElemenHTML("a", label, href=href, class_=class_name)

    links = [
        nav_link("Found Items", "found_bp.halaman_found", url_for("found_bp.halaman_found"), endpoint in {"found_bp.halaman_found", "found_bp.detail_barang"}),
        nav_link("Lost Items", "submission.lost", url_for("submission.lost"), endpoint in {"submission.lost", "submission.lost_detail"}),
        nav_link("Search", "search_bp.halaman_search", url_for("search_bp.halaman_search"), endpoint == "search_bp.halaman_search"),
    ]
    if session.get("user"):
        links.extend([
            nav_link("Profil", "auth.profile", url_for("auth.profile"), endpoint == "auth.profile"),
            nav_link("Keluar", "auth.logout", url_for("auth.logout")),
        ])
    else:
        links.extend([
            nav_link("Masuk", "auth.login", url_for("auth.login"), endpoint == "auth.login"),
            nav_link("Daftar", "auth.register", url_for("auth.register"), endpoint == "auth.register"),
        ])

    logo = ElemenHTML(
        "a",
        [
            ElemenHTML("span", "📦", class_="site-brand-mark", aria_hidden="true"),
            ElemenHTML("span", ["LOST", ElemenHTML("span", "&", class_="site-brand-amp"), "FOUND"]),
        ],
        href=url_for("home_bp.home"),
        class_="site-brand",
        aria_label="LOST&FOUND beranda",
    )
    return ElemenHTML(
        "header",
        [ElemenHTML(
            "div",
            [logo, ElemenHTML("nav", links, class_="site-nav-links", aria_label="Navigasi utama")],
            class_="site-navbar-inner",
        )],
        class_="site-navbar",
    )


def buat_kartu_utama(isi: list[ElemenHTML]) -> ElemenHTML:
    """Membungkus konten halaman dalam kartu putih bersih."""
    return ElemenHTML(
        "section",
        isi,
        style=(
            f"width:100%;max-width:1120px;background:{WARNA_KARTU};"
            "border-radius:14px;padding:30px;"
            "box-shadow:0 8px 24px rgba(15,23,42,0.06);border:1px solid #E2E8F0;"
            "display:flex;flex-direction:column;gap:18px;"
        ),
        class_="lf-page-card",
    )


def bangun_halaman(judul: str, isi_utama: list[ElemenHTML]) -> str:
    """Menyusun struktur halaman dengan navbar atas dan kartu konten terpusat."""
    gaya_body = (
        f"box-sizing:border-box;font-family:{FONT_UTAMA};margin:0;padding:0;"
        f"background:{WARNA_LATAR_HALAMAN};color:{WARNA_TEKS_UTAMA};"
        "min-height:100vh;display:flex;flex-direction:column;"
    )
    notifikasi = [
        ElemenHTML("div", html.escape(pesan), class_=f"alert alert-{kategori}")
        for kategori, pesan in get_flashed_messages(with_categories=True)
    ]
    wadah_utama = ElemenHTML(
        "main",
        [buat_kartu_utama([*notifikasi, *isi_utama])],
        style=(
        "flex:1;width:100%;max-width:1160px;margin:0 auto;padding:32px 20px;"
        "display:flex;justify-content:center;align-items:flex-start;"
        ),
        class_="lf-page-shell",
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
                    ElemenHTML("link", rel="stylesheet", href=url_for("static", filename="style.css")),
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
    return ElemenHTML("a", isi, href=tujuan_url, style=gaya_tombol, class_="lf-nav-link")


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
        (
            ElemenHTML("img", src=item["foto_url"], alt=item["nama"], style=gaya_gambar)
            if item.get("foto_url")
            else ElemenHTML("div", "📦 Foto belum tersedia", class_="no-image", style=gaya_gambar)
        ),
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
        class_="lf-item-card",
    )
