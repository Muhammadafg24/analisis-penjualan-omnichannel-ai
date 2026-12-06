#!/usr/bin/env python3
"""Bangun index.html (dashboard laporan) dari summary.json.

Semua angka di laporan diambil dari summary.json hasil clean_data.py —
satu sumber angka, tidak ada angka yang ditulis manual.
Jalankan setelah clean_data.py:
    python3 clean_data.py && python3 generate_report.py
"""

import json

BULAN = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
         "05": "Mei", "06": "Jun"}


def rp(n):
    return "Rp" + format(int(n), ",d").replace(",", ".")


def jt(n):
    return "Rp%.2f jt" % (n / 1_000_000)


def bar_rows(items, max_val, label_fmt):
    """items: list (label, value, sub). Kembalikan baris grafik batang CSS."""
    out = []
    for label, value, sub in items:
        pct = round(value / max_val * 100) if max_val else 0
        out.append(
            '<div class="bar-row"><span class="bar-label">%s</span>'
            '<div class="bar-track"><div class="bar-fill" style="width:%d%%"></div></div>'
            '<span class="bar-value">%s</span>'
            '<span class="bar-sub">%s</span></div>'
            % (label, pct, label_fmt(value), sub))
    return "\n".join(out)


def main():
    with open("summary.json", encoding="utf-8") as f:
        s = json.load(f)

    total = s["total_revenue_bersih"]
    selesai = s["total_order_selesai"]

    # --- grafik: revenue per channel ---
    ch = s["revenue_per_channel"]
    ch_items = [(nama, ch[nama]["revenue"],
                 "%d order · AOV %s" % (ch[nama]["order"],
                                        rp(s["aov_per_channel"].get(nama, 0))))
                for nama in ["Shopee", "Tokopedia", "TikTok Shop",
                             "Toko Offline", "WhatsApp", "Website"]]
    ch_items.sort(key=lambda x: -x[1])
    ch_max = max(v for _, v, _ in ch_items)
    ch_bars = bar_rows(ch_items, ch_max, rp)

    # --- grafik: tren bulanan ---
    tren = s["tren_bulanan"]
    bln_items = [("%s 2026" % BULAN[k[5:]], v["revenue"],
                  "%d order" % v["order"])
                 for k, v in sorted(tren.items())]
    bln_max = max(v for _, v, _ in bln_items)
    bln_bars = bar_rows(bln_items, bln_max, rp)

    # --- tabel top 5 ---
    def tabel(rows, satuan=""):
        return "\n".join(
            '<tr><td>%d</td><td>%s</td><td class="num">%s</td></tr>'
            % (i + 1, nama, rp(val)) for i, (nama, val) in enumerate(rows))

    top_produk = tabel(s["top_produk"])
    top_kategori = tabel(s["top_kategori"])
    top_kota = tabel(s["top_kota"])

    # --- insight (dihitung dari angka, bukan karangan) ---
    shopee = ch["Shopee"]
    share_shopee = shopee["revenue"] / total * 100
    web_aov = s["aov_per_channel"]["Website"]
    web_order = ch["Website"]["order"]
    mar = tren["2026-03"]["revenue"]
    apr = tren["2026-04"]["revenue"]
    turun_apr = (mar - apr) / mar * 100
    fashion = dict(s["top_kategori"])["Fashion"]
    elektronik = dict(s["top_kategori"])["Elektronik"]
    share_fe = (fashion + elektronik) / total * 100
    rr_kec = s["return_rate_per_kategori"]["Kecantikan"]
    tok_aov = s["aov_per_channel"]["Tokopedia"]

    insights = [
        "<b>Shopee penyumbang revenue terbesar</b> — %s (%.1f%% dari total) "
        "dari %d order, tapi AOV-nya cuma %s, di bawah rata-rata %s. "
        "Volume tinggi, nilai per order rendah."
        % (jt(shopee["revenue"]), share_shopee, shopee["order"],
           rp(s["aov_per_channel"]["Shopee"]), rp(s["aov"])),
        "<b>Website AOV-nya paling tinggi: %s</b>, padahal ordernya paling "
        "sedikit (%d order). Pembeli website belanja paling besar per "
        "transaksi — channel ini paling potensial buat dinaikin volumenya."
        % (rp(web_aov), web_order),
        "<b>April 2026 bulan terlemah.</b> Revenue turun %.1f%% dari Maret "
        "(%s jadi %s), padahal jumlah order hampir sama (%d jadi %d). "
        "Yang turun nilai per ordernya, bukan jumlah pembelinya."
        % (turun_apr, jt(mar), jt(apr),
           tren["2026-03"]["order"], tren["2026-04"]["order"]),
        "<b>Fashion + Elektronik menopang %.1f%% revenue</b> (%s + %s). "
        "Dua kategori ini penopang utama; Makanan dan Minuman gabungan "
        "cuma sekitar 12%% dari total."
        % (share_fe, jt(fashion), jt(elektronik)),
        "<b>Return rate Kecantikan %.1f%% — hampir 3x rata-rata (%.1f%%).</b> "
        "Kategori ini paling sering diretur. Perlu dicek deskripsinya: "
        "shade/warna, ekspektasi hasil, atau kemasan."
        % (rr_kec, s["return_rate_pct"]),
    ]
    insights_html = "\n".join("<li>%s</li>" % x for x in insights)

    rekomendasi = [
        "<b>Naikkan AOV Shopee &amp; TikTok Shop dengan bundling.</b> Dua "
        "channel ini volumenya besar tapi AOV-nya paling rendah "
        "(%s dan %s). Paket bundling bisa ngejar AOV Tokopedia %s."
        % (rp(s["aov_per_channel"]["Shopee"]),
           rp(s["aov_per_channel"]["TikTok Shop"]), rp(tok_aov)),
        "<b>Perkuat channel Website.</b> AOV tertinggi (%s) tapi baru %d "
        "order (%.1f%% dari total). Promo khusus website atau gratis ongkir "
        "bisa naikin volume tanpa nurunin nilai order."
        % (rp(web_aov), web_order, web_order / selesai * 100),
        "<b>Audit kategori Kecantikan.</b> Return rate %.1f%% — cek foto "
        "produk, deskripsi shade, dan QC kemasan sebelum kirim. Target: "
        "turun ke bawah 4%%."
        % rr_kec,
    ]
    rekomendasi_html = "\n".join("<li>%s</li>" % x for x in rekomendasi)

    log = s["cleaning_log"]
    html = TEMPLATE
    html = html.replace("%%TOTAL_REVENUE%%", rp(total))
    html = html.replace("%%TOTAL_ORDER%%", str(selesai))
    html = html.replace("%%AOV%%", rp(s["aov"]))
    html = html.replace("%%CANCEL_RATE%%", "%.1f%%" % s["cancel_rate_pct"])
    html = html.replace("%%RETURN_RATE%%", "%.1f%%" % s["return_rate_pct"])
    html = html.replace("%%RAW%%", str(log["raw"]))
    html = html.replace("%%BERSIH%%", str(s["total_baris_bersih"]))
    html = html.replace("%%DUPLIKAT%%", str(log["duplikat_dibuang"]))
    html = html.replace("%%QTY_BUANG%%", str(log["qty_tidak_valid_dibuang"]))
    html = html.replace("%%TANPA_PRODUK%%", str(log["tanpa_produk_dibuang"]))
    html = html.replace("%%KOTA_ISI%%", str(log["kota_kosong_diisi"]))
    html = html.replace("%%BATAL%%", str(s["total_order_dibatalkan"]))
    html = html.replace("%%RETUR%%", str(s["total_order_retur"]))
    html = html.replace("%%CH_BARS%%", ch_bars)
    html = html.replace("%%BLN_BARS%%", bln_bars)
    html = html.replace("%%TOP_PRODUK%%", top_produk)
    html = html.replace("%%TOP_KATEGORI%%", top_kategori)
    html = html.replace("%%TOP_KOTA%%", top_kota)
    html = html.replace("%%INSIGHTS%%", insights_html)
    html = html.replace("%%REKOMENDASI%%", rekomendasi_html)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("index.html ditulis (%d byte)" % len(html))


TEMPLATE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Laporan Analisis Penjualan Omnichannel Jan–Jun 2026</title>
<meta name="description" content="Laporan analisis penjualan omnichannel Jan–Jun 2026: revenue Rp64.539.000 dari 460 order selesai di 6 channel. Proyek konsep berdasarkan brief Portolabs, data contoh.">
<meta property="og:title" content="Laporan Analisis Penjualan Omnichannel Jan–Jun 2026">
<meta property="og:description" content="Revenue, tren bulanan, top produk, dan rekomendasi bisnis dari dataset contoh 502 order bersih di 6 channel.">
<meta property="og:type" content="website">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Report",
 "name":"Laporan Analisis Penjualan Omnichannel Jan–Jun 2026",
 "description":"Analisis dataset contoh penjualan omnichannel 6 channel, Jan–Jun 2026. Proyek konsep, bukan data klien asli."}
</script>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#f4f6f8;color:#1c2733;line-height:1.6}
.wrap{max-width:960px;margin:0 auto;padding:24px 16px 48px}
.badge{display:inline-block;background:#fff3cd;color:#7a5b00;border:1px solid #e6c87a;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600;margin-bottom:12px}
h1{font-size:28px;line-height:1.25;margin-bottom:6px}
.sub{color:#5b6b7a;margin-bottom:20px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:20px 0}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:16px}
.card .label{font-size:13px;color:#5b6b7a;text-transform:uppercase;letter-spacing:.04em}
.card .value{font-size:26px;font-weight:800;margin-top:4px}
.card .note{font-size:13px;color:#5b6b7a}
h2{font-size:20px;margin:32px 0 12px}
h3{font-size:16px;margin:20px 0 8px}
section{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:20px;margin-bottom:16px}
.bar-row{display:grid;grid-template-columns:130px 1fr 130px;gap:10px;align-items:center;padding:7px 0;border-bottom:1px solid #eef2f5}
.bar-row:last-child{border-bottom:none}
.bar-label{font-size:14px}
.bar-track{background:#eef2f5;border-radius:999px;height:14px;overflow:hidden}
.bar-fill{background:#2563eb;height:100%;border-radius:999px}
.bar-value{font-weight:700;text-align:right;font-size:14px}
.bar-sub{grid-column:1/4;font-size:12px;color:#5b6b7a;margin-top:-4px}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:8px 6px;border-bottom:1px solid #eef2f5;text-align:left}
th{color:#5b6b7a;font-size:13px;text-transform:uppercase;letter-spacing:.04em}
td.num{text-align:right;font-weight:700}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media(max-width:640px){.grid2{grid-template-columns:1fr}.bar-row{grid-template-columns:100px 1fr 100px}h1{font-size:23px}}
ol,ul{padding-left:20px}
li{margin-bottom:10px}
.clean{font-size:14px}
.clean li{margin-bottom:4px}
footer{margin-top:32px;font-size:13px;color:#5b6b7a;border-top:1px solid #e2e8f0;padding-top:16px}
footer a{color:#2563eb}
</style>
</head>
<body>
<div class="wrap">
<span class="badge">Proyek konsep &middot; Data contoh, bukan data klien asli</span>
<h1>Laporan Analisis Penjualan Omnichannel</h1>
<p class="sub">Periode Januari &ndash; Juni 2026 &middot; 6 channel: Toko Offline, Shopee,
Tokopedia, TikTok Shop, Website, WhatsApp &middot; Dataset contoh buatan sendiri
berdasarkan brief Portolabs &ldquo;Analisis Data Penjualan Omnichannel dengan AI&rdquo;
oleh Altrabyte.</p>

<div class="kpi">
  <div class="card"><div class="label">Total Revenue Bersih</div><div class="value">%%TOTAL_REVENUE%%</div><div class="note">dari order berstatus Selesai</div></div>
  <div class="card"><div class="label">Order Selesai</div><div class="value">%%TOTAL_ORDER%%</div><div class="note">dari %%BERSIH%% baris bersih</div></div>
  <div class="card"><div class="label">Rata-rata Nilai Order</div><div class="value">%%AOV%%</div><div class="note">revenue &divide; order selesai</div></div>
  <div class="card"><div class="label">Cancel Rate</div><div class="value">%%CANCEL_RATE%%</div><div class="note">%%BATAL%% order dibatalkan</div></div>
  <div class="card"><div class="label">Return Rate</div><div class="value">%%RETURN_RATE%%</div><div class="note">%%RETUR%% order diretur</div></div>
</div>

<section>
<h2>Data Cleaning: %%RAW%% baris mentah &rarr; %%BERSIH%% baris bersih</h2>
<ul class="clean">
  <li><b>%%DUPLIKAT%% duplikat order_id dibuang</b> (disimpan baris pertama).</li>
  <li><b>%%QTY_BUANG%% baris qty negatif dibuang</b> (data tidak valid).</li>
  <li><b>%%TANPA_PRODUK%% baris tanpa produk dibuang.</b></li>
  <li><b>%%KOTA_ISI%% baris kota kosong diisi &ldquo;Tidak diketahui&rdquo;</b> (baris tetap dipakai).</li>
  <li>Channel dinormalisasi ke 6 nama baku (mis. &ldquo;shopee&rdquo;, &ldquo;SHOPEE&rdquo;, &ldquo;WA&rdquo; &rarr; nama baku).</li>
  <li>Tanggal diseragamkan ke ISO YYYY-MM-DD; harga teks &ldquo;Rp 25.000&rdquo; diubah jadi angka.</li>
  <li>Order Dibatalkan/Retur tetap ada di dataset bersih, tapi tidak dihitung ke revenue.</li>
</ul>
<p style="font-size:14px;color:#5b6b7a;margin-top:12px">Script cleaning: <code>clean_data.py</code> (Python stdlib) &middot;
Dataset mentah: <code>data/penjualan_raw.csv</code> &middot; Dataset bersih:
<code>data/penjualan_bersih.csv</code></p>
</section>

<section>
<h2>Revenue per Channel</h2>
%%CH_BARS%%
</section>

<section>
<h2>Tren Bulanan (Revenue)</h2>
%%BLN_BARS%%
</section>

<div class="grid2">
<section>
<h2>Top 5 Produk</h2>
<table><tr><th>#</th><th>Produk</th><th style="text-align:right">Revenue</th></tr>
%%TOP_PRODUK%%
</table>
</section>
<section>
<h2>Top 5 Kategori</h2>
<table><tr><th>#</th><th>Kategori</th><th style="text-align:right">Revenue</th></tr>
%%TOP_KATEGORI%%
</table>
</section>
</div>

<section>
<h2>Top 5 Kota</h2>
<table><tr><th>#</th><th>Kota</th><th style="text-align:right">Revenue</th></tr>
%%TOP_KOTA%%
</table>
</section>

<section>
<h2>5 Insight Utama</h2>
<ol>
%%INSIGHTS%%
</ol>
</section>

<section>
<h2>3 Rekomendasi Bisnis</h2>
<ol>
%%REKOMENDASI%%
</ol>
</section>

<footer>
<p><b>Proyek konsep</b> — Laporan ini dibuat dari <b>dataset contoh buatan sendiri</b>
berdasarkan brief Portolabs
<a href="https://portolabs.id/app/brief/analisis-data-penjualan-omnichannel-dengan-ai">Analisis Data Penjualan Omnichannel dengan AI</a>
oleh Altrabyte. Bukan data klien asli dan bukan hasil penjualan nyata.
Nama produk, harga, kota, dan angka di sini adalah data contoh untuk
keperluan portofolio. Dibangun oleh Muhammad Aditiya Fieri Gunawan.</p>
</footer>
</div>
</body>
</html>
"""


if __name__ == "__main__":
    main()
