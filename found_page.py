import html
from datetime import datetime
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from submission import add_notification, get_db, mask_contact, record_status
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
    return redirect(url_for("home_bp.home", type="found"))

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
                        f"{'#FEF3C7' if item['status'] == 'Aktif' else '#DBEAFE' if item['status'] == 'Dalam proses' else '#DCFCE7'};"
                        f"color:{'#92400E' if item['status'] == 'Aktif' else '#1D4ED8' if item['status'] == 'Dalam proses' else '#166534'};"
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
                f"Kontak WhatsApp: {html.escape(mask_contact(item['contact']))}",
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
        if item["status"] == "Selesai":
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
    return redirect(url_for("home_bp.home", type="found"))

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
    if request.method == "POST" and barang["status"] == "Aktif":
        nama_pengklaim = request.form.get("nama_pengklaim", "").strip()
        bukti_kepemilikan = request.form.get("bukti_kepemilikan", "").strip()
        if nama_pengklaim and bukti_kepemilikan:
            barang["status"] = "Dalam proses"
            pesan_klaim = (
                f"Klaim diajukan oleh {html.escape(nama_pengklaim)}. "
                f"Silakan ambil barang di {html.escape(barang['lokasi_penitipan'])}."
            )

    efek_blur = "filter:blur(4px);" if barang["sensor_foto"] else ""
    is_menunggu = barang["status"] == "Aktif"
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
                        "Detail verifikasi kepemilikan",
                        for_="verification_answer",
                            style=f"display:block;font-size:14px;font-weight:600;color:{WARNA_TEKS_UTAMA};margin-bottom:6px;",
                        ),
                        ElemenHTML(
                            "input",
                            type="text",
                        id="verification_answer",
                        name="verification_answer",
                        placeholder="Masukkan detail khusus barang yang kamu miliki",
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
    if request.method == "POST" and barang["status"] == "Aktif":
        if not session.get("user"):
            flash("Silakan login terlebih dahulu untuk mengajukan klaim.", "error")
            return redirect(url_for("auth.login"))
        if session["user"]["email"] == barang["owner_email"]:
            pesan_klaim = "Kamu tidak dapat mengklaim laporan barang milikmu sendiri."
        else:
            verification_answer = request.form.get("verification_answer", "").strip()
            if not verification_answer:
                pesan_klaim = "Jawaban verifikasi wajib diisi."
            elif verification_answer.casefold() != (barang["verification_hint"] or "").strip().casefold():
                pesan_klaim = "Jawaban verifikasi belum sesuai. Periksa kembali detail barangmu."
            else:
                conn = get_db()
                existing = conn.execute(
                    "SELECT id FROM claims WHERE found_item_id = ? AND status = 'Menunggu persetujuan'",
                    (item_id,),
                ).fetchone()
                if existing:
                    pesan_klaim = "Klaim untuk barang ini sedang menunggu persetujuan pelapor."
                    conn.close()
                else:
                    now = datetime.now().isoformat(timespec="seconds")
                    claim = conn.execute(
                        "INSERT INTO claims (found_item_id, claimant_email, claimant_name, verification_answer, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (item_id, session["user"]["email"], session["user"]["name"], verification_answer, now, now),
                    )
                    claim_id = claim.lastrowid
                    conn.execute(
                        "UPDATE found_items SET status = 'Dalam proses', claimed_by = ?, claimed_by_email = ? WHERE id = ? AND status = 'Aktif'",
                        (session["user"]["name"], session["user"]["email"], item_id),
                    )
                    record = conn.execute("SELECT status FROM found_items WHERE id = ?", (item_id,)).fetchone()
                    if record["status"] == "Dalam proses":
                        record_status(conn, "found", item_id, "Dalam proses", session["user"]["email"], "Klaim baru menunggu persetujuan")
                    conn.commit()
                    conn.close()
                    add_notification(
                        barang["owner_email"],
                        "Klaim baru menunggu persetujuan",
                        f"{session['user']['name']} mengajukan klaim untuk barang {barang['item_name']}.",
                        "found",
                        item_id,
                    )
                    pesan_klaim = "Klaim berhasil dikirim dan sedang menunggu persetujuan pelapor."

    conn = get_db()
    barang = conn.execute("SELECT * FROM found_items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    is_owner = bool(session.get("user") and session["user"]["email"] == barang["owner_email"])
    return render_template(
        "item_detail.html",
        item=barang,
        report_type="found",
        logged_in=bool(session.get("user")),
        is_owner=is_owner,
        claim_message=pesan_klaim,
    )

    is_owner = bool(session.get("user") and session["user"]["email"] == barang["owner_email"])
    bisa_klaim = barang["status"] == "Aktif" and bool((barang["verification_hint"] or "").strip()) and bool(session.get("user")) and not is_owner
    warna_badge_bg = {
        "Aktif": "#FEF3C7",
        "Dalam proses": "#DBEAFE",
        "Selesai": "#DCFCE7",
        "Dibatalkan": "#FEE2E2",
    }.get(barang["status"], "#E2E8F0")
    warna_badge_teks = {
        "Aktif": "#92400E",
        "Dalam proses": "#1D4ED8",
        "Selesai": "#166534",
        "Dibatalkan": "#991B1B",
    }.get(barang["status"], "#475569")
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
                        f"Kontak WhatsApp penemu: {html.escape(barang['contact'] if session.get('user') else mask_contact(barang['contact']))}",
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

    if barang["status"] == "Aktif" and not session.get("user"):
        konten.append(ElemenHTML("a", "Login untuk mengajukan klaim", href=url_for("auth.login", next=request.path), style=f"display:block;text-decoration:none;background:#FEF3C7;color:#92400E;padding:12px 16px;border-radius:8px;font-size:14px;font-weight:600;"))
    elif barang["status"] == "Aktif" and is_owner:
        konten.append(ElemenHTML("p", "Kamu adalah pelapor barang ini dan tidak dapat mengajukan klaim sendiri.", style="background:#E2E8F0;color:#475569;padding:12px 16px;border-radius:8px;font-size:14px;"))
    elif barang["status"] == "Aktif" and not (barang["verification_hint"] or "").strip():
        konten.append(ElemenHTML("p", "Pelapor belum melengkapi detail verifikasi untuk laporan ini.", style="background:#FEF3C7;color:#92400E;padding:12px 16px;border-radius:8px;font-size:14px;"))

    if bisa_klaim:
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
                        "p",
                        "Klaim akan dikirim menggunakan identitas akun yang sedang login.",
                        style=f"margin:0;color:{WARNA_TEKS_SEKUNDER};font-size:14px;line-height:1.5;",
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
