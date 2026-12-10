# Analisis Data Penjualan Omnichannel dengan AI

Halo, saya Aditiya. Di sini saya analisis data penjualan omnichannel pakai dataset contoh yang saya bikin sendiri.

> **Ini proyek konsep** — saya bikin dari brief Portolabs
> [Analisis Data Penjualan Omnichannel dengan AI](https://portolabs.id/app/brief/analisis-data-penjualan-omnichannel-dengan-ai)
> oleh Altrabyte. **Datanya contoh buatan saya, bukan data klien asli.**
> Altrabyte bukan klien yang bayar saya. Saya nggak bikin testimoni karangan,
> nggak ngaku-ngaku ada angka hasil nyata — semua angka di sini hasil analisis
> saya atas dataset contoh yang saya buat buat portofolio.

## Hasilnya, singkat aja (Jan–Jun 2026, data contoh)

| Metrik | Nilai |
|---|---|
| Total revenue bersih | **Rp64.539.000** |
| Order selesai | **460** dari 502 baris bersih |
| Rata-rata nilai order (AOV) | **Rp140.302** |
| Cancel rate | **5,4%** (27 order dibatalkan) |
| Return rate | **3,0%** (15 order diretur) |

Channel yang paling gede nyumbang revenue: **Shopee (Rp16.755.500)**. AOV tertinggi: **Website (Rp165.611)**. Kategori yang paling menopang: Fashion + Elektronik = 68,2% revenue.
Laporan lengkapnya sama grafik dan rekomendasi saya: buka **`index.html`**.

## Isi repo ini

| File | Isi |
|---|---|
| `index.html` | Dashboard laporan: KPI, grafik per channel, tren bulanan, top produk/kategori/kota, 5 insight + 3 rekomendasi. HTML/CSS/JS vanilla, responsif, SEO friendly. |
| `data/penjualan_raw.csv` | Dataset mentah: 600 baris, Jan–Jun 2026, 6 channel (Toko Offline, Shopee, Tokopedia, TikTok Shop, Website, WhatsApp). |
| `data/penjualan_bersih.csv` | Dataset bersih: 502 baris hasil `clean_data.py`. |
| `clean_data.py` | Script cleaning saya (Python stdlib, tanpa pandas). Raw → bersih + `summary.json`. |
| `generate_raw.py` | Generator dataset mentah (seed 42, deterministik). |
| `generate_report.py` | Membangun `index.html` dari `summary.json` — satu sumber angka. |
| `test_cleaning.py` | Tes unittest (stdlib). **15/15 tes lulus.** |
| `summary.json` | Ringkasan angka hasil cleaning (KPI, per channel, tren, top 5). |

## Cara jalanin

```bash
# 1. Bersihin data mentah -> data/penjualan_bersih.csv + summary.json
python3 clean_data.py

# 2. Bangun ulang laporan HTML dari angka hasil cleaning
python3 generate_report.py

# 3. Jalanin tes
python3 -m unittest test_cleaning.py -v

# 4. Lihat laporan di browser
python3 -m http.server 8000
# buka http://localhost:8000/index.html
```

Butuh Python 3.8+ aja, tanpa library tambahan.

## Aturan cleaning yang saya pakai

1. Channel saya normalisasi ke 6 nama baku (mis. `"shopee"`, `"SHOPEE"`, `"WA"` → nama baku).
2. Tanggal saya seragamin ke ISO `YYYY-MM-DD` (format `2026-01-05` dan `05/01/2026`).
3. Harga teks `"Rp 25.000"` saya ubah jadi angka Rupiah.
4. Duplikat `order_id` saya buang, saya simpen baris pertama (**95 baris**).
5. Baris `qty <= 0` saya buang (**1 baris**).
6. Baris tanpa produk saya buang (**2 baris**).
7. Kota kosong saya isi `"Tidak diketahui"`, barisnya tetap saya pakai (**3 baris**).
8. Order Dibatalkan/Retur tetap ada di dataset bersih, tapi nggak saya hitung ke revenue — ratenya tetap saya laporin.

600 baris mentah → **502 baris bersih**.

## 5 insight utama dari saya

1. **Shopee penyumbang revenue terbesar** (Rp16,76 jt, 26,0% dari total) dari 126 order, tapi AOV-nya cuma Rp132.980 — di bawah rata-rata. Volume tinggi, nilai per order rendah.
2. **Website AOV-nya paling tinggi: Rp165.611**, padahal ordernya paling sedikit (27 order). Pembeli website belanja paling besar per transaksi.
3. **April 2026 bulan terlemah**: revenue turun 12,2% dari Maret (Rp11,01 jt jadi Rp9,67 jt), padahal jumlah order hampir sama (78 jadi 75). Yang turun nilai per ordernya, bukan jumlah pembelinya.
4. **Fashion + Elektronik menopang 68,2% revenue** (Rp22,40 jt + Rp21,63 jt). Makanan dan Minuman gabungan cuma sekitar 12%.
5. **Return rate Kecantikan 8,6% — hampir 3x rata-rata (3,0%)**. Kategori ini paling sering diretur; perlu dicek deskripsi shade/warna dan kemasan.

## 3 rekomendasi bisnis dari saya

1. Naikin AOV Shopee & TikTok Shop pakai bundling — kejar AOV Tokopedia Rp159.728.
2. Perkuat channel Website: AOV tertinggi tapi baru 27 order (5,9% dari total).
3. Audit kategori Kecantikan: target return rate turun ke bawah 4%.

## Skill yang saya pakai

Python (stdlib: `csv`, `json`, `unittest`, `collections`), data cleaning (dedup, normalisasi format, handling missing value), analisis deskriptif (KPI, tren, segmentasi channel/kategori/kota), HTML/CSS/JS vanilla (dashboard responsif + grafik batang CSS, SEO: meta/OG/JSON-LD).

## Catatan data

Semua data di repo ini **data contoh** (nama produk, harga, kota, channel, dan angka penjualan saya bikin sendiri buat latihan analisis). Jangan dipakai sebagai data bisnis nyata.

Dibikin sama saya: Muhammad Aditiya Fieri Gunawan.
