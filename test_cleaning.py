#!/usr/bin/env python3
"""Tes cleaning + laporan (stdlib unittest, tanpa pandas).

Jalankan dari root repo:
    python3 -m unittest test_cleaning.py -v
"""

import csv
import json
import re
import unittest
from datetime import datetime

CHANNEL_BAKU = {"Toko Offline", "Shopee", "Tokopedia", "TikTok Shop",
                "Website", "WhatsApp"}
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def baca(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rp(n):
    return "Rp" + format(int(n), ",d").replace(",", ".")


class TestCleaning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = baca("data/penjualan_raw.csv")
        cls.bersih = baca("data/penjualan_bersih.csv")
        with open("summary.json", encoding="utf-8") as f:
            cls.summary = json.load(f)
        with open("index.html", encoding="utf-8") as f:
            cls.html = f.read()

    def test_raw_600_baris(self):
        self.assertEqual(len(self.raw), 600)

    def test_bersih_502_baris(self):
        self.assertEqual(len(self.bersih), 502)

    def test_bersih_tanpa_duplikat_order_id(self):
        ids = [r["order_id"] for r in self.bersih]
        self.assertEqual(len(ids), len(set(ids)))

    def test_channel_hanya_6_nama_baku(self):
        channels = {r["channel"] for r in self.bersih}
        self.assertEqual(channels, CHANNEL_BAKU)

    def test_semua_tanggal_valid_iso(self):
        for r in self.bersih:
            self.assertRegex(r["tanggal"], ISO)
            datetime.strptime(r["tanggal"], "%Y-%m-%d")

    def test_harga_semua_angka_lebih_dari_nol(self):
        for r in self.bersih:
            self.assertTrue(r["harga_satuan"].isdigit())
            self.assertGreater(int(r["harga_satuan"]), 0)

    def test_qty_semua_lebih_dari_nol(self):
        for r in self.bersih:
            self.assertGreater(int(r["qty"]), 0)

    def test_tidak_ada_baris_tanpa_produk(self):
        for r in self.bersih:
            self.assertTrue(r["produk"].strip())

    def test_kota_kosong_diisi_bukan_dibuang(self):
        kota = [r["kota"] for r in self.bersih]
        self.assertEqual(kota.count("Tidak diketahui"), 3)
        self.assertNotIn("", kota)

    def test_total_revenue_bersih_sama_dengan_jumlah_selesai(self):
        hitung = sum(int(r["qty"]) * int(r["harga_satuan"]) for r in self.bersih
                     if r["status"] == "Selesai")
        self.assertEqual(hitung, self.summary["total_revenue_bersih"])
        self.assertEqual(hitung, 64539000)

    def test_cancel_dan_return_rate_sesuai_hitungan_manual(self):
        n = len(self.bersih)
        batal = sum(1 for r in self.bersih if r["status"] == "Dibatalkan")
        retur = sum(1 for r in self.bersih if r["status"] == "Retur")
        self.assertAlmostEqual(batal / n * 100,
                               self.summary["cancel_rate_pct"], places=1)
        self.assertAlmostEqual(retur / n * 100,
                               self.summary["return_rate_pct"], places=1)

    def test_aov_sama_dengan_revenue_dibagi_order_selesai(self):
        selesai = sum(1 for r in self.bersih if r["status"] == "Selesai")
        self.assertEqual(self.summary["total_revenue_bersih"] // selesai,
                         self.summary["aov"])

    def test_total_kolom_sama_dengan_qty_kali_harga(self):
        for r in self.bersih:
            self.assertEqual(int(r["total"]),
                             int(r["qty"]) * int(r["harga_satuan"]))

    def test_html_memuat_kpi_yang_sama_dengan_summary(self):
        self.assertIn(rp(self.summary["total_revenue_bersih"]), self.html)
        self.assertIn(rp(self.summary["aov"]), self.html)
        self.assertIn("%.1f%%" % self.summary["cancel_rate_pct"], self.html)
        self.assertIn("%.1f%%" % self.summary["return_rate_pct"], self.html)
        self.assertIn(str(self.summary["total_order_selesai"]), self.html)

    def test_html_memuat_semua_channel_dan_label_konsep(self):
        for ch in CHANNEL_BAKU:
            self.assertIn(ch, self.html)
        self.assertIn("Proyek konsep", self.html)
        self.assertIn("analisis-data-penjualan-omnichannel-dengan-ai", self.html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
