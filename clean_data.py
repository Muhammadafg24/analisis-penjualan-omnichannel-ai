#!/usr/bin/env python3
"""Bersihkan data/penjualan_raw.csv -> data/penjualan_bersih.csv + summary.json.

Python stdlib saja (tanpa pandas). Deterministik: jalan ulang -> hasil sama.

Aturan cleaning (didokumentasikan juga di README):
1. Normalisasi channel ke 6 nama baku: Toko Offline, Shopee, Tokopedia,
   TikTok Shop, Website, WhatsApp. Varian huruf besar/kecil, spasi, dan
   alias "WA"/"Whatsapp" dipetakan ke nama baku.
2. Tanggal ke ISO YYYY-MM-DD. Format yang diterima: 2026-01-05 dan 05/01/2026.
3. Harga ke angka (int Rupiah): buang "Rp", titik pemisah ribuan, dan spasi.
4. Hapus duplikat order_id, simpan baris yang pertama muncul.
5. Buang baris dengan qty <= 0 (data tidak valid).
6. Baris tanpa produk dibuang (tidak bisa dianalisis).
7. Kota kosong diisi "Tidak diketahui" (barisnya tetap dipakai, dicatat).
8. Status Dibatalkan / Retur TETAP ada di file bersih, tapi tidak dihitung
   ke revenue — ratenya tetap dihitung dan dilaporkan.

Jalankan dari root repo:
    python3 clean_data.py
"""

import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime

RAW = "data/penjualan_raw.csv"
BERSIH = "data/penjualan_bersih.csv"
SUMMARY = "summary.json"

CHANNEL_BAKU = ["Toko Offline", "Shopee", "Tokopedia", "TikTok Shop", "Website", "WhatsApp"]
CHANNEL_MAP = {
    "toko offline": "Toko Offline",
    "shopee": "Shopee",
    "tokopedia": "Tokopedia",
    "tiktok shop": "TikTok Shop",
    "website": "Website",
    "whatsapp": "WhatsApp",
    "wa": "WhatsApp",
}

FIELDS = ["order_id", "tanggal", "channel", "produk", "kategori", "qty",
          "harga_satuan", "total", "kota", "status", "metode_bayar"]


def normalisasi_channel(raw):
    return CHANNEL_MAP.get(raw.strip().lower(), raw.strip())


def normalisasi_tanggal(raw):
    raw = raw.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError("Format tanggal tidak dikenal: %r" % raw)


def normalisasi_harga(raw):
    s = str(raw).strip()
    s = s.replace("Rp", "").replace(".", "").replace(",", "").replace(" ", "")
    return int(s)


def bersihkan():
    with open(RAW, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    log = {
        "raw": len(rows),
        "duplikat_dibuang": 0,
        "qty_tidak_valid_dibuang": 0,
        "tanpa_produk_dibuang": 0,
        "kota_kosong_diisi": 0,
    }
    lihat_id = set()
    bersih = []

    for r in rows:
        oid = r["order_id"].strip()
        if oid in lihat_id:
            log["duplikat_dibuang"] += 1
            continue
        lihat_id.add(oid)

        qty = int(str(r["qty"]).strip())
        if qty <= 0:
            log["qty_tidak_valid_dibuang"] += 1
            continue

        produk = r["produk"].strip()
        if not produk:
            log["tanpa_produk_dibuang"] += 1
            continue

        kota = r["kota"].strip()
        if not kota:
            kota = "Tidak diketahui"
            log["kota_kosong_diisi"] += 1

        harga = normalisasi_harga(r["harga_satuan"])
        bersih.append({
            "order_id": oid,
            "tanggal": normalisasi_tanggal(r["tanggal"]),
            "channel": normalisasi_channel(r["channel"]),
            "produk": produk,
            "kategori": r["kategori"].strip(),
            "qty": qty,
            "harga_satuan": harga,
            "total": qty * harga,
            "kota": kota,
            "status": r["status"].strip(),
            "metode_bayar": r["metode_bayar"].strip(),
        })

    with open(BERSIH, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(bersih)

    summary = hitung_ringkas(bersih, log)
    with open(SUMMARY, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    return summary


def hitung_ringkas(bersih, log):
    selesai = [r for r in bersih if r["status"] == "Selesai"]
    batal = [r for r in bersih if r["status"] == "Dibatalkan"]
    retur = [r for r in bersih if r["status"] == "Retur"]

    revenue = sum(r["total"] for r in selesai)
    n = len(bersih)

    per_channel = defaultdict(lambda: {"order": 0, "revenue": 0})
    for r in selesai:
        per_channel[r["channel"]]["order"] += 1
        per_channel[r["channel"]]["revenue"] += r["total"]
    # channel tanpa order selesai tetap muncul dengan 0
    for ch in CHANNEL_BAKU:
        per_channel.setdefault(ch, {"order": 0, "revenue": 0})

    per_bulan = defaultdict(lambda: {"order": 0, "revenue": 0})
    for r in selesai:
        per_bulan[r["tanggal"][:7]]["order"] += 1
        per_bulan[r["tanggal"][:7]]["revenue"] += r["total"]

    per_produk = Counter()
    per_kategori = Counter()
    per_kota = Counter()
    retur_kategori = Counter()
    total_kategori = Counter()
    for r in selesai:
        per_produk[r["produk"]] += r["total"]
        per_kategori[r["kategori"]] += r["total"]
        per_kota[r["kota"]] += r["total"]
    for r in bersih:
        total_kategori[r["kategori"]] += 1
        if r["status"] == "Retur":
            retur_kategori[r["kategori"]] += 1
    return_rate_kategori = {
        k: round(retur_kategori[k] / total_kategori[k] * 100, 1)
        for k in total_kategori
    }

    aov_channel = {
        ch: round(per_channel[ch]["revenue"] / per_channel[ch]["order"])
        for ch in CHANNEL_BAKU if per_channel[ch]["order"]
    }

    return {
        "periode": "Januari - Juni 2026",
        "total_baris_bersih": n,
        "total_order_selesai": len(selesai),
        "total_order_dibatalkan": len(batal),
        "total_order_retur": len(retur),
        "total_revenue_bersih": revenue,
        "aov": round(revenue / len(selesai)) if selesai else 0,
        "cancel_rate_pct": round(len(batal) / n * 100, 1) if n else 0,
        "return_rate_pct": round(len(retur) / n * 100, 1) if n else 0,
        "revenue_per_channel": {ch: per_channel[ch] for ch in CHANNEL_BAKU},
        "aov_per_channel": aov_channel,
        "tren_bulanan": {bln: per_bulan[bln] for bln in sorted(per_bulan)},
        "top_produk": per_produk.most_common(5),
        "top_kategori": per_kategori.most_common(5),
        "top_kota": per_kota.most_common(5),
        "return_rate_per_kategori": return_rate_kategori,
        "cleaning_log": log,
    }


if __name__ == "__main__":
    s = bersihkan()
    print(json.dumps(s, indent=2, ensure_ascii=False))
