import html
from flask import Blueprint, request, url_for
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
    buat_kartu_barang,
    buat_tombol_navigasi,
)

found_bp = Blueprint("found_bp", __name__)


@found_bp.route("/found")
def halaman_found():
    daftar_kartu = [buat_kartu_barang(item) for item in DAFTAR_BARANG_FOUND]
    conn = get_db()
    laporan_found = conn.execute("""
        SELECT * FROM found_items
        ORDER BY id DESC
    """).fetchall()
    conn.close()

    kartu_laporan = []
    for item in laporan_found:
        detail_item = [
            ElemenHTML(
                "span",
                html.escape(item["status"]),
                style=(
                    "display:inline-block;padding:4px 10px;border-radius:999px;"
                    "font-size:12px;font-weight:600;background:"
                    f"{'#FEF3C7' if item['status'] == 'Menunggu klaim' else '#DCFCE7'};"
                    f"color:{'#92400E' if item['status'] == 'Menunggu klaim' else '#166534'};"
                    "margin-bottom:8px;"
                ),
            ),
            ElemenHTML(
                "h3",
                html.escape(item["item_name"]),
                style=f"margin:0 0 8px 0;font-size:17px;font-weight:700;color:{WARNA_BIRU_TUA};",
            ),
            ElemenHTML(
                "p",
                f"Kategori: {html.escape(item['category'])} | Lokasi ditemukan: {html.escape(item['location'])}",
                style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
            ),
            ElemenHTML(
                "p",
                f"Tanggal ditemukan: {html.escape(item['date_found'])}",
                style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};",
            ),
            ElemenHTML(
                "p",
                f"Kontak WhatsApp: {html.escape(item['contact'])}",
                style=f"margin:0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};",
            ),
            ElemenHTML(
                "p",
                html.escape(item["description"]),
                style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
            ),
            ElemenHTML(
                "p",
                "Klik untuk melihat detail dan mengajukan klaim.",
                style=f"margin:8px 0 0 0;font-size:13px;font-weight:600;color:{WARNA_TEKS_SEKUNDER};",
            ),
        ]
        if item["status"] == "Sudah dikembalikan":
            pengklaim = item["claimed_by"] or "Informasi pengklaim belum tersedia."
            detail_item.insert(
                5,
                ElemenHTML(
                    "p",
                    f"Nama lengkap/kontak pengklaim: {html.escape(pengklaim)}",
                    style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
                ),
            )
        if item["image"]:
            detail_item.insert(
                0,
                ElemenHTML(
                    "img",
                    src=url_for("static", filename=f"uploads/{item['image']}"),
                    alt=item["item_name"],
                    style="width:100%;height:175px;object-fit:cover;border-radius:8px;margin-bottom:12px;display:block;",
                ),
            )
        kartu_laporan.append(
            ElemenHTML(
                "a",
                detail_item,
                href=url_for("found_bp.detail_laporan_barang", item_id=item["id"]),
                style=(
                    f"display:block;text-decoration:none;color:{WARNA_TEKS_UTAMA};"
                    f"background:{WARNA_KARTU};border:1px solid #E2E8F0;"
                    "border-radius:10px;padding:16px;"
                ),
            )
        )

    konten = [
        ElemenHTML(
            "div",
            [
                ElemenHTML(
                    "h1",
                    "Found Items",
                    style=f"margin:0 0 6px 0;font-size:30px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                ElemenHTML(
                    "p",
                    "Daftar barang yang ditemukan. Klik kartu untuk melihat detail dan mengajukan klaim.",
                    style=f"margin:0;font-size:15px;color:{WARNA_TEKS_SEKUNDER};",
                ),
            ],
        ),
        *daftar_kartu,
    ]
    if laporan_found:
        konten.extend([
            ElemenHTML(
                "h2",
                "Laporan Barang Temuan",
                style=f"margin:8px 0 0 0;font-size:22px;font-weight:700;color:{WARNA_BIRU_TUA};",
            ),
            *kartu_laporan,
        ])
    konten.append(
        buat_tombol_navigasi(
            "Laporkan Barang Temuan",
            url_for("submission.found_submission"),
            warna_latar=WARNA_AKSEN_MERAH,
        )
    )
    konten.append(
        ElemenHTML(
            "div",
            [buat_tombol_navigasi("Kembali ke Home", url_for("home_bp.home"))],
            style="width:100%;",
        ),
    )
    return bangun_halaman("Found Items - Lost & Found", konten)


@found_bp.route("/found/<int:item_id>", methods=["GET", "POST"])
def detail_barang(item_id: int):
    barang = next((item for item in DAFTAR_BARANG_FOUND if item["id"] == item_id), None)
    if not barang:
        return bangun_halaman(
            "Barang Tidak Ditemukan",
            [
                ElemenHTML(
                    "h1",
                    "Barang Tidak Ditemukan",
                    style=f"margin:0;font-size:28px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                buat_tombol_navigasi(
                    "Kembali ke Found Items", url_for("found_bp.halaman_found")
                ),
            ],
        )

    pesan_klaim = ""
    if request.method == "POST" and barang["status"] == "Menunggu klaim":
        nama_pengklaim = request.form.get("nama_pengklaim", "").strip()
        bukti_kepemilikan = request.form.get("bukti_kepemilikan", "").strip()
        if nama_pengklaim and bukti_kepemilikan:
            barang["status"] = "Sudah dikembalikan"
            pesan_klaim = (
                f"Klaim diajukan oleh {html.escape(nama_pengklaim)}. "
                f"Silakan ambil barang di {html.escape(barang['lokasi_penitipan'])}."
            )

    efek_blur = "filter:blur(4px);" if barang["sensor_foto"] else ""
    is_menunggu = barang["status"] == "Menunggu klaim"
    warna_badge_bg = "#FEF3C7" if is_menunggu else "#DCFCE7"
    warna_badge_teks = "#92400E" if is_menunggu else "#166534"

    gaya_input = (
        f"width:100%;padding:11px 14px;background:{WARNA_KARTU};color:{WARNA_TEKS_UTAMA};"
        f"border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"
        f"font-family:{FONT_UTAMA};box-sizing:border-box;"
    )

    konten = [
        ElemenHTML(
            "h1",
            "Detail Barang",
            style=f"margin:0;font-size:30px;font-weight:700;color:{WARNA_BIRU_TUA};",
        ),
        ElemenHTML(
            "img",
            src=barang["foto_url"],
            alt=barang["nama"],
            style=f"width:100%;height:220px;object-fit:cover;border-radius:8px;{efek_blur}",
        ),
        ElemenHTML(
            "span",
            html.escape(barang["status"]),
            style=(
                f"display:inline-block;width:fit-content;padding:5px 12px;border-radius:999px;"
                f"font-size:12px;font-weight:600;background:{warna_badge_bg};color:{warna_badge_teks};"
            ),
        ),
        ElemenHTML(
            "h2",
            html.escape(barang["nama"]),
            style=f"margin:0;font-size:20px;font-weight:700;color:{WARNA_BIRU_TUA};",
        ),
        ElemenHTML(
            "p",
            html.escape(barang["deskripsi"]),
            style=f"margin:0;color:{WARNA_TEKS_UTAMA};font-size:15px;line-height:1.5;",
        ),
        ElemenHTML(
            "div",
            [
                ElemenHTML(
                    "p",
                    f"Lokasi ditemukan: {html.escape(barang['lokasi_ditemukan'])}",
                    style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
                ),
                ElemenHTML(
                    "p",
                    f"Tanggal & waktu: {html.escape(barang['waktu_ditemukan'])}",
                    style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};",
                ),
                ElemenHTML(
                    "p",
                    f"Lokasi penitipan: {html.escape(barang['lokasi_penitipan'])}",
                    style=f"margin:0;font-size:14px;font-weight:600;color:{WARNA_BIRU_TUA};",
                ),
            ],
            style=(
                "background:#F8FAFC;padding:14px 16px;border-radius:8px;"
                "border:1px solid #E2E8F0;"
            ),
        ),
    ]

    if pesan_klaim:
        konten.append(
            ElemenHTML(
                "div",
                pesan_klaim,
                style=(
                    "background:#DCFCE7;color:#166534;padding:12px 16px;"
                    "border-radius:8px;font-size:14px;font-weight:500;"
                ),
            )
        )

    if is_menunggu:
        form_klaim = ElemenHTML(
            "form",
            [
                ElemenHTML(
                    "h3",
                    "Ajukan Klaim Kepemilikan",
                    style=f"margin:0 0 12px 0;font-size:17px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                ElemenHTML(
                    "div",
                    [
                        ElemenHTML(
                            "label",
                            "Nama Lengkap / Kontak",
                            for_="nama_pengklaim",
                            style=f"display:block;font-size:14px;font-weight:600;color:{WARNA_TEKS_UTAMA};margin-bottom:6px;",
                        ),
                        ElemenHTML(
                            "input",
                            type="text",
                            id="nama_pengklaim",
                            name="nama_pengklaim",
                            placeholder="Masukkan nama lengkap atau nomor kontak",
                            required="required",
                            style=gaya_input,
                        ),
                    ],
                    style="margin-bottom:14px;",
                ),
                ElemenHTML(
                    "div",
                    [
                        ElemenHTML(
                            "label",
                            "Bukti / Ciri Khusus Barang",
                            for_="bukti_kepemilikan",
                            style=f"display:block;font-size:14px;font-weight:600;color:{WARNA_TEKS_UTAMA};margin-bottom:6px;",
                        ),
                        ElemenHTML(
                            "input",
                            type="text",
                            id="bukti_kepemilikan",
                            name="bukti_kepemilikan",
                            placeholder="Sebutkan ciri khusus atau isi barang untuk verifikasi",
                            required="required",
                            style=gaya_input,
                        ),
                    ],
                    style="margin-bottom:16px;",
                ),
                ElemenHTML(
                    "button",
                    "Klaim Barang Ini",
                    type="submit",
                    style=(
                        f"width:100%;padding:13px 18px;background:{WARNA_BIRU_TUA};color:#FFFFFF;"
                        f"border:none;border-radius:8px;font-size:15px;font-weight:600;"
                        f"font-family:{FONT_UTAMA};cursor:pointer;"
                    ),
                ),
            ],
            method="POST",
            action=url_for("found_bp.detail_barang", item_id=barang["id"]),
            style="display:flex;flex-direction:column;",
        )
        konten.append(form_klaim)
    else:
        konten.append(
            ElemenHTML(
                "p",
                "Barang ini sudah dikembalikan ke pemiliknya.",
                style=f"margin:0;color:{WARNA_TEKS_SEKUNDER};font-size:14px;",
            )
        )

    konten.append(
        buat_tombol_navigasi("Kembali ke Found Items", url_for("found_bp.halaman_found"))
    )
    return bangun_halaman(f"Detail - {barang['nama']}", konten)


@found_bp.route("/found/reported/<int:item_id>", methods=["GET", "POST"])
def detail_laporan_barang(item_id: int):
    conn = get_db()
    barang = conn.execute(
        "SELECT * FROM found_items WHERE id = ?",
        (item_id,),
    ).fetchone()
    conn.close()

    if not barang:
        return bangun_halaman(
            "Barang Tidak Ditemukan",
            [
                ElemenHTML(
                    "h1",
                    "Barang Tidak Ditemukan",
                    style=f"margin:0;font-size:28px;font-weight:700;color:{WARNA_BIRU_TUA};",
                ),
                buat_tombol_navigasi(
                    "Kembali ke Found Items", url_for("found_bp.halaman_found")
                ),
            ],
        ), 404

    pesan_klaim = ""
    if request.method == "POST" and barang["status"] == "Menunggu klaim":
        nama_pengklaim = request.form.get("nama_pengklaim", "").strip()
        if not nama_pengklaim:
            pesan_klaim = "Nama/kontak wajib diisi."
        else:
            conn = get_db()
            hasil = conn.execute(
                """
                UPDATE found_items
                SET status = 'Sudah dikembalikan', claimed_by = ?
                WHERE id = ? AND status = 'Menunggu klaim'
                """,
                (nama_pengklaim, item_id),
            )
            conn.commit()
            conn.close()
            if hasil.rowcount:
                pesan_klaim = (
                    f"Klaim diajukan oleh {html.escape(nama_pengklaim)}. "
                    f"Silakan hubungi penemu melalui WhatsApp "
                    f"{html.escape(barang['contact'])} untuk mengatur pengambilan."
                )
                barang = dict(barang)
                barang["status"] = "Sudah dikembalikan"
                barang["claimed_by"] = nama_pengklaim
            else:
                conn = get_db()
                barang = conn.execute(
                    "SELECT * FROM found_items WHERE id = ?",
                    (item_id,),
                ).fetchone()
                conn.close()
                pesan_klaim = "Barang ini sudah diklaim oleh pengguna lain."

    menunggu_klaim = barang["status"] == "Menunggu klaim"
    warna_badge_bg = "#FEF3C7" if menunggu_klaim else "#DCFCE7"
    warna_badge_teks = "#92400E" if menunggu_klaim else "#166534"
    gaya_input = (
        f"width:100%;padding:11px 14px;background:{WARNA_KARTU};color:{WARNA_TEKS_UTAMA};"
        f"border:1px solid {WARNA_BORDER};border-radius:8px;font-size:14px;"
        f"font-family:{FONT_UTAMA};box-sizing:border-box;"
    )
    konten = [
        ElemenHTML(
            "h1",
            "Detail Barang Temuan",
            style=f"margin:0;font-size:30px;font-weight:700;color:{WARNA_BIRU_TUA};",
        ),
    ]
    if barang["image"]:
        konten.append(
            ElemenHTML(
                "img",
                src=url_for("static", filename=f"uploads/{barang['image']}"),
                alt=barang["item_name"],
                style="width:100%;height:220px;object-fit:cover;border-radius:8px;",
            )
        )
    konten.extend(
        [
            ElemenHTML(
                "span",
                html.escape(barang["status"]),
                style=(
                    "display:inline-block;width:fit-content;padding:5px 12px;border-radius:999px;"
                    f"font-size:12px;font-weight:600;background:{warna_badge_bg};"
                    f"color:{warna_badge_teks};"
                ),
            ),
            ElemenHTML(
                "h2",
                html.escape(barang["item_name"]),
                style=f"margin:0;font-size:20px;font-weight:700;color:{WARNA_BIRU_TUA};",
            ),
            ElemenHTML(
                "p",
                html.escape(barang["description"]),
                style=f"margin:0;color:{WARNA_TEKS_UTAMA};font-size:15px;line-height:1.5;",
            ),
            ElemenHTML(
                "div",
                [
                    ElemenHTML(
                        "p",
                        f"Kategori: {html.escape(barang['category'])}",
                        style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
                    ),
                    ElemenHTML(
                        "p",
                        f"Lokasi ditemukan: {html.escape(barang['location'])}",
                        style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_UTAMA};",
                    ),
                    ElemenHTML(
                        "p",
                        f"Tanggal ditemukan: {html.escape(barang['date_found'])}",
                        style=f"margin:0 0 6px 0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};",
                    ),
                    ElemenHTML(
                        "p",
                        f"Kontak WhatsApp penemu: {html.escape(barang['contact'])}",
                        style=f"margin:0;font-size:14px;color:{WARNA_TEKS_SEKUNDER};",
                    ),
                ],
                style="background:#F8FAFC;padding:14px 16px;border-radius:8px;border:1px solid #E2E8F0;",
            ),
        ]
    )

    if pesan_klaim:
        konten.append(
            ElemenHTML(
                "div",
                pesan_klaim,
                style="background:#DCFCE7;color:#166534;padding:12px 16px;border-radius:8px;font-size:14px;font-weight:500;",
            )
        )

    if menunggu_klaim:
        konten.append(
            ElemenHTML(
                "form",
                [
                    ElemenHTML(
                        "h3",
                        "Ajukan Klaim Kepemilikan",
                        style=f"margin:0 0 12px 0;font-size:17px;font-weight:700;color:{WARNA_BIRU_TUA};",
                    ),
                    ElemenHTML(
                        "label",
                        "Nama Lengkap / Kontak",
                        for_="nama_pengklaim",
                        style=f"display:block;font-size:14px;font-weight:600;color:{WARNA_TEKS_UTAMA};margin-bottom:6px;",
                    ),
                    ElemenHTML(
                        "input",
                        type="text",
                        id="nama_pengklaim",
                        name="nama_pengklaim",
                        placeholder="Masukkan nama lengkap atau nomor kontak",
                        required="required",
                        style=gaya_input,
                    ),
                    ElemenHTML(
                        "button",
                        "Klaim Barang Ini",
                        type="submit",
                        style=(
                            f"width:100%;padding:13px 18px;margin-top:16px;background:{WARNA_AKSEN_MERAH};"
                            f"color:#FFFFFF;border:none;border-radius:8px;font-size:15px;"
                            f"font-weight:600;font-family:{FONT_UTAMA};cursor:pointer;"
                        ),
                    ),
                ],
                method="POST",
                action=url_for("found_bp.detail_laporan_barang", item_id=item_id),
                style="display:flex;flex-direction:column;",
            )
        )
    else:
        konten.append(
            ElemenHTML(
                "p",
                "Barang ini sudah diklaim atau dikembalikan.",
                style=f"margin:0;color:{WARNA_TEKS_SEKUNDER};font-size:14px;",
            )
        )

    konten.append(
        buat_tombol_navigasi("Kembali ke Found Items", url_for("found_bp.halaman_found"))
    )
    return bangun_halaman(f"Detail - {barang['item_name']}", konten)