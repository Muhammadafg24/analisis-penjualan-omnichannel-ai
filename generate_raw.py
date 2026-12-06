#!/usr/bin/env python3
"""Generate data/penjualan_raw.csv — dataset contoh penjualan omnichannel.

Dataset CONTOH buatan sendiri untuk proyek konsep (brief Portolabs
"Analisis Data Penjualan Omnichannel dengan AI" oleh Altrabyte).
Bukan data perusahaan asli. Seed tetap (42) supaya hasilnya deterministik:
jalan ulang script ini -> file yang sama.

Periode: Jan-Jun 2026. 505 order unik + 95 duplikat = 600 baris mentah.
Kotoran yang sengaja dimasukkan (supaya cleaning-nya kelihatan):
- 95 baris duplikat order_id (salinan persis dari order lain)
- channel ditulis beda-beda: "shopee", "SHOPEE", "WA", "tiktok shop", ...
- tanggal campur format: 2026-01-05 dan 05/01/2026
- harga ada yang teks "Rp 25.000"
- 1 baris qty negatif
- 3 baris tanpa kota
- 2 baris tanpa produk
"""

import csv
import random
from datetime import date, timedelta

random.seed(42)

PRODUK = [
    # (produk, kategori, harga dasar Rp)
    ("Kopi Gula Aren 1L", "Minuman", 25000),
    ("Teh Melati Premium", "Minuman", 18000),
    ("Matcha Latte 500ml", "Minuman", 32000),
    ("Keripik Singkong Balado", "Makanan", 15000),
    ("Basreng Pedas Daun Jeruk", "Makanan", 12000),
    ("Kue Kering Nastar 250g", "Makanan", 45000),
    ("Kaos Polos Katun", "Fashion", 55000),
    ("Hoodie Polos", "Fashion", 129000),
    ("Tas Selempang Kulit", "Fashion", 189000),
    ("Serum Vitamin C 20ml", "Kecantikan", 89000),
    ("Lip Tint", "Kecantikan", 45000),
    ("Sunscreen SPF 50", "Kecantikan", 65000),
    ("Charger 25W", "Elektronik", 99000),
    ("Earbuds TWS", "Elektronik", 149000),
    ("Powerbank 10000mAh", "Elektronik", 179000),
    ("Sabun Cuci Piring 800ml", "Rumah Tangga", 22000),
    ("Lampu LED 10W", "Rumah Tangga", 35000),
]

CHANNELS = ["Toko Offline", "Shopee", "Tokopedia", "TikTok Shop", "Website", "WhatsApp"]
CHANNEL_W = [0.14, 0.28, 0.20, 0.18, 0.08, 0.12]

# Varian penulisan channel yang kotor (dinormalisasi clean_data.py)
CHANNEL_VARIANTS = {
    "Shopee": ["shopee", "SHOPEE", "Shopee "],
    "Tokopedia": ["tokopedia", "TOKOPEDIA"],
    "TikTok Shop": ["tiktok shop", "Tiktok Shop", "TIKTOK SHOP"],
    "Toko Offline": ["toko offline", "TOKO OFFLINE"],
    "Website": ["website", "WEBSITE"],
    "WhatsApp": ["WA", "wa", "Whatsapp", "whatsapp"],
}

KOTA = ["Jakarta", "Bandung", "Surabaya", "Yogyakarta", "Semarang",
        "Bekasi", "Cirebon", "Indramayu"]
KOTA_W = [0.22, 0.16, 0.12, 0.10, 0.10, 0.10, 0.10, 0.10]

BAYAR = ["Transfer Bank", "QRIS", "COD", "E-Wallet"]
BAYAR_W = [0.35, 0.30, 0.15, 0.20]


def rand_tanggal():
    start = date(2026, 1, 1)
    return start + timedelta(days=random.randint(0, 180))  # s.d. 29 Jun 2026


def rand_status():
    r = random.random()
    if r < 0.88:
        return "Selesai"
    if r < 0.96:
        return "Dibatalkan"
    return "Retur"


def harga_bulat(nominal):
    # variasi +-10%, dibulatkan ke 500 terdekat
    v = nominal * random.uniform(0.9, 1.1)
    return int(round(v / 500.0) * 500)


def buat_order(i):
    produk, kategori, harga_dasar = random.choice(PRODUK)
    tgl = rand_tanggal()
    return {
        "order_id": "ORD-2026-%04d" % i,
        "tanggal": tgl.isoformat(),
        "channel": random.choices(CHANNELS, CHANNEL_W)[0],
        "produk": produk,
        "kategori": kategori,
        "qty": random.choices([1, 2, 3, 4, 5], [0.45, 0.30, 0.15, 0.06, 0.04])[0],
        "harga_satuan": harga_bulat(harga_dasar),
        "kota": random.choices(KOTA, KOTA_W)[0],
        "status": rand_status(),
        "metode_bayar": random.choices(BAYAR, BAYAR_W)[0],
    }


def main():
    orders = [buat_order(i) for i in range(1, 506)]  # 505 order unik

    # --- kotoran pada baris unik (bukan duplikat) ---
    idx = list(range(len(orders)))
    random.shuffle(idx)

    # 40 baris: channel ditulis varian kotor
    for j in idx[:40]:
        ch = orders[j]["channel"]
        orders[j]["channel"] = random.choice(CHANNEL_VARIANTS[ch])
    # 35 baris: tanggal format DD/MM/YYYY
    for j in idx[40:75]:
        y, m, d = orders[j]["tanggal"].split("-")
        orders[j]["tanggal"] = "%s/%s/%s" % (d, m, y)
    # 30 baris: harga jadi teks "Rp 25.000"
    for j in idx[75:105]:
        orders[j]["harga_satuan"] = "Rp %s" % format(orders[j]["harga_satuan"], ",d").replace(",", ".")
    # 1 baris: qty negatif
    orders[idx[105]]["qty"] = -2
    # 3 baris: tanpa kota
    for j in idx[106:109]:
        orders[j]["kota"] = ""
    # 2 baris: tanpa produk
    for j in idx[109:111]:
        orders[j]["produk"] = ""

    # --- 95 duplikat: salinan persis dari order yang bersih (bukan yang dikotori
    #     qty negatif / tanpa produk, supaya hasil bersihnya deterministik 502) ---
    bersih_idx = [j for j in range(len(orders))
                  if orders[j]["qty"] > 0 and orders[j]["produk"]]
    duplikat = [dict(orders[random.choice(bersih_idx)]) for _ in range(95)]

    semua = orders + duplikat
    random.shuffle(semua)

    fields = ["order_id", "tanggal", "channel", "produk", "kategori", "qty",
              "harga_satuan", "kota", "status", "metode_bayar"]
    with open("data/penjualan_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(semua)

    print("raw: %d baris (505 unik + 95 duplikat)" % len(semua))


if __name__ == "__main__":
    main()
