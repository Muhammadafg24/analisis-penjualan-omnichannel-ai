# Analisis Data Penjualan Omnichannel dengan AI

> **Proyek konsep** — dibuat berdasarkan brief Portolabs
> [Analisis Data Penjualan Omnichannel dengan AI](https://portolabs.id/app/brief/analisis-data-penjualan-omnichannel-dengan-ai)
> oleh Altrabyte. **Data contoh buatan sendiri, bukan data klien asli.**
> Altrabyte bukan klien berbayar. Tidak ada testimoni karangan dan tidak ada
> angka hasil nyata — semua angka di sini adalah hasil analisis atas dataset
> contoh yang dibuat untuk keperluan portofolio.

## Ringkasan hasil (Jan–Jun 2026, data contoh)

| Metrik | Nilai |
|---|---|
| Total revenue bersih | **Rp64.539.000** |
| Order selesai | **460** dari 502 baris bersih |
| Rata-rata nilai order (AOV) | **Rp140.302** |
| Cancel rate | **5,4%** (27 order dibatalkan) |
| Return rate | **3,0%** (15 order diretur) |

Channel penyumbang revenue terbesar: **Shopee (Rp16.755.500)**. AOV tertinggi:
**Website (Rp165.611)**. Kategori penopang: Fashion + Elektronik = 68,2% revenue.
Laporan lengkap dengan grafik dan rekomendasi: buka **`index.html`**.

## Isi repo

| File | Isi |
|---|---|
| `index.html` | Dashboard laporan: KPI, grafik per channel, tren bulanan, top produk/kategori/kota, 5 insight + 3 rekomendasi. HTML/CSS/JS vanilla, responsif, SEO friendly. |
| `data/penjualan_raw.csv` | Dataset mentah: 600 baris, Jan–Jun 2026, 6 channel (Toko Offline, Shopee, Tokopedia, TikTok Shop, Website, WhatsApp). |
| `data/penjualan_bersih.csv` | Dataset bersih: 502 baris hasil `clean_data.py`. |
| `clean_data.py` | Script cleaning (Python stdlib, tanpa pandas). Raw → bersih + `summary.json`. |
| `generate_raw.py` | Generator dataset mentah (seed 42, deterministik). |
| `generate_report.py` | Membangun `index.html` dari `summary.json` — satu sumber angka. |
| `test_cleaning.py` | Tes unittest (stdlib). **15/15 tes lulus.** |
| `summary.json` | Ringkasan angka hasil cleaning (KPI, per channel, tren, top 5). |

## Cara jalanin

```bash
# 1. Bersihkan data mentah -> data/penjualan_bersih.csv + summary.json
python3 clean_data.py

# 2. Bangun ulang laporan HTML dari angka hasil cleaning
python3 generate_report.py

# 3. Jalankan tes
python3 -m unittest test_cleaning.py -v

# 4. Lihat laporan di browser
python3 -m http.server 8000
# buka http://localhost:8000/index.html
```

Butuh Python 3.8+ saja, tanpa library tambahan.

## Aturan cleaning

1. Channel dinormalisasi ke 6 nama baku (mis. `"shopee"`, `"SHOPEE"`, `"WA"` → nama baku).
2. Tanggal diseragamkan ke ISO `YYYY-MM-DD` (format `2026-01-05` dan `05/01/2026`).
3. Harga teks `"Rp 25.000"` diubah jadi angka Rupiah.
4. Duplikat `order_id` dibuang, disimpan baris pertama (**95 baris**).
5. Baris `qty <= 0` dibuang (**1 baris**).
6. Baris tanpa produk dibuang (**2 baris**).
7. Kota kosong diisi `"Tidak diketahui"`, barisnya tetap dipakai (**3 baris**).
8. Order Dibatalkan/Retur tetap ada di dataset bersih, tapi tidak dihitung ke revenue — ratenya tetap dilaporkan.

600 baris mentah → **502 baris bersih**.

## 5 insight utama

1. **Shopee penyumbang revenue terbesar** (Rp16,76 jt, 26,0% dari total) dari 126 order, tapi AOV-nya cuma Rp132.980 — di bawah rata-rata. Volume tinggi, nilai per order rendah.
2. **Website AOV-nya paling tinggi: Rp165.611**, padahal ordernya paling sedikit (27 order). Pembeli website belanja paling besar per transaksi.
3. **April 2026 bulan terlemah**: revenue turun 12,2% dari Maret (Rp11,01 jt jadi Rp9,67 jt), padahal jumlah order hampir sama (78 jadi 75). Yang turun nilai per ordernya, bukan jumlah pembelinya.
4. **Fashion + Elektronik menopang 68,2% revenue** (Rp22,40 jt + Rp21,63 jt). Makanan dan Minuman gabungan cuma sekitar 12%.
5. **Return rate Kecantikan 8,6% — hampir 3x rata-rata (3,0%)**. Kategori ini paling sering diretur; perlu dicek deskripsi shade/warna dan kemasan.

## 3 rekomendasi bisnis

1. Naikkan AOV Shopee & TikTok Shop dengan bundling — kejar AOV Tokopedia Rp159.728.
2. Perkuat channel Website: AOV tertinggi tapi baru 27 order (5,9% dari total).
3. Audit kategori Kecantikan: target return rate turun ke bawah 4%.

## Skill yang dipakai

Python (stdlib: `csv`, `json`, `unittest`, `collections`), data cleaning
(dedup, normalisasi format, handling missing value), analisis deskriptif
(KPI, tren, segmentasi channel/kategori/kota), HTML/CSS/JS vanilla
(dashboard responsif + grafik batang CSS, SEO: meta/OG/JSON-LD).

## Catatan data

Semua data di repo ini adalah **data contoh** (nama produk, harga, kota, channel,
dan angka penjualan dibuat sendiri untuk latihan analisis). Jangan dipakai
sebagai data bisnis nyata.
