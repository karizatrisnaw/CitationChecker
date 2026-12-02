#!/usr/bin/env python3
"""Uji DFA sitasi, DFA daftar pustaka, tokenizer, dan API Flask."""

import unittest

from DFA_Dapus import (
    DEAD as DAPUS_DEAD,
    FINAL as DAPUS_FINAL,
    START as DAPUS_START,
    STATES as DAPUS_STATES,
    check_dapus,
    jalankan_dfa as jalankan_dapus,
    tokenize,
)
from DFA_sitasi import jalankan_dfa as jalankan_sitasi, pecah_kalimat, check_text

CONTOH_DAPUS = (
    "[1] A. B. Jeno, “Sukses di Usia Muda,” Jurnal Kaya, "
    "vol. 5, no. 2, pp. 10-15, 2026."
)
CONTOH_DAPUS_LOLOS = CONTOH_DAPUS.replace("vol. 5", "vol. 15")
SISA_DAPUS = "“Sukses di Usia Muda,” Jurnal Kaya, vol. 5, no. 2, pp. 10-15, 2026."
CONTOH_DUA_PENULIS = "[1] A. B. Jeno and C. Sari, " + SISA_DAPUS
CONTOH_TIGA_PENULIS = "[1] A. Jeno, B. Sari, and C. Dewi, " + SISA_DAPUS

# Regex daftar pustaka IEEE ketat atas simbol formal (z = kata and), untuk cek silang DFA.
_AUTH = r"Lks(?:Lks)*LL*"
REGEX_DAPUS = (
    rf"\[d[db]*\]s{_AUTH}(?:cs(?:(?:{_AUTH}cs)+zs{_AUTH}cs)?|szs{_AUTH}cs)"
    r"nLL*(?:sLL*)*cnsLL*(?:sLL*)*"
    r"csvksd[db]*csmksd[db]*cshksd[db]*(?:-d[db]*)?csd[db]{3}[db]*k"
)


class TestSitasi(unittest.TestCase):
    def test_contoh_diterima(self):
        h = jalankan_sitasi("Contoh [1].")
        self.assertTrue(h.diterima)
        self.assertEqual(h.state_akhir, "q19")
        self.assertIsNone(h.masuk_q1_pada)

    def test_tanpa_titik_ditolak(self):
        h = jalankan_sitasi("Contoh [1]")
        self.assertFalse(h.diterima)
        self.assertEqual(h.state_akhir, "q6")
        # Tidak masuk q1: jejak tetap lengkap, baris terakhir merah di UI.
        self.assertIsNone(h.masuk_q1_pada)
        self.assertEqual(len(h.jejak), len("Contoh [1]"))
        self.assertEqual(h.jejak[-1].ke, "q6")

    def test_sitasi_jejak_berhenti_di_dead(self):
        h = jalankan_sitasi("Data [0].")
        self.assertFalse(h.diterima)
        self.assertEqual(h.state_akhir, "q1")
        self.assertEqual(h.jejak[-1].ke, "q1")
        self.assertEqual(h.jejak[-1].karakter, "0")
        self.assertEqual(h.masuk_q1_pada, h.jejak[-1].langkah)
        # Tidak ada langkah setelah masuk dead state.
        self.assertEqual(len(h.jejak), h.masuk_q1_pada)

    def test_dua_sitasi(self):
        h = jalankan_sitasi("Menurut [1], [2].")
        self.assertTrue(h.diterima)

    def test_banyak_kalimat(self):
        data = check_text("Contoh [1]. Data [0].", mode="kalimat")
        self.assertEqual(data["ringkasan"]["jumlah"], 2)
        self.assertTrue(data["hasil"][0]["diterima"])
        self.assertFalse(data["hasil"][1]["diterima"])  # [0] digit pertama b
        # [0] masuk dead q1 pada digit 0
        self.assertIsNotNone(data["hasil"][1]["masuk_q1_pada"])

    def test_pecah_abaikan_titik_dalam_kurung(self):
        # titik di dalam [Sec. 4.5] bukan pemisah kalimat
        bagian = pecah_kalimat("Lihat [Sec. 4.5].")
        self.assertEqual(bagian, ["Lihat [Sec. 4.5]."])


class TestTokenizerDapus(unittest.TestCase):
    def test_kata_kunci(self):
        self.assertEqual(
            tokenize("vol. 15, no. 2, pp. 10-15"),
            [
                ("vol", "v"), (".", "k"), (" ", "s"),
                ("1", "d"), ("5", "d"), (",", "c"), (" ", "s"),
                ("no", "m"), (".", "k"), (" ", "s"),
                ("2", "d"), (",", "c"), (" ", "s"),
                ("pp", "h"), (".", "k"), (" ", "s"),
                ("1", "d"), ("0", "b"), ("-", "-"),
                ("1", "d"), ("5", "d"),
            ],
        )

    def test_jeno_bukan_no(self):
        toks = tokenize("Jeno, no. 2")
        self.assertEqual(
            [s for _, s in toks],
            ["L", "L", "L", "L", "c", "s", "m", "k", "s", "d"],
        )

    def test_petik_lurus_dan_lengkung(self):
        self.assertEqual(tokenize("“")[0][1], "n")
        self.assertEqual(tokenize("”")[0][1], "n")
        self.assertEqual(tokenize('"')[0][1], "n")

    def test_huruf_besar_vol(self):
        self.assertEqual(tokenize("Vol.")[0], ("Vol", "v"))
        self.assertEqual(tokenize("PP.")[0], ("PP", "h"))
        self.assertEqual(tokenize("NO.")[0], ("NO", "m"))


class TestDapusDFA(unittest.TestCase):
    def test_jumlah_state(self):
        self.assertEqual(len(DAPUS_STATES), 63)
        self.assertEqual(DAPUS_START, "q0")
        self.assertEqual(DAPUS_FINAL, {"q62"})
        self.assertEqual(DAPUS_DEAD, "q1")

    def test_contoh_mockup_diterima(self):
        # Volume satu digit boleh (berbeda dari DFA 48 state sebelumnya).
        h = jalankan_dapus(CONTOH_DAPUS)
        self.assertTrue(h.diterima, h.state_akhir)
        self.assertEqual(h.state_akhir, "q62")
        self.assertIsNone(h.masuk_dead_pada)

    def test_volume_dua_digit_diterima(self):
        h = jalankan_dapus(CONTOH_DAPUS_LOLOS)
        self.assertTrue(h.diterima, h.state_akhir)
        self.assertEqual(h.state_akhir, "q62")
        self.assertIsNone(h.masuk_dead_pada)

    def test_petik_lurus_sama(self):
        teks = CONTOH_DAPUS.replace("“", '"').replace("”", '"')
        self.assertTrue(jalankan_dapus(teks).diterima)

    def test_koma_di_luar_petik_ditolak(self):
        # Koma judul harus di dalam petik: …Muda,” bukan …Muda”,
        teks = (
            "[1] A. B. Jeno, “Sukses di Usia Muda”, Jurnal Kaya, "
            "vol. 5, no. 2, pp. 10-15, 2026."
        )
        h = jalankan_dapus(teks)
        self.assertFalse(h.diterima)
        self.assertEqual(h.state_akhir, "q1")
        langkah = h.jejak[h.masuk_dead_pada - 1]
        self.assertEqual(langkah.simbol, "n")
        self.assertEqual(langkah.dari, "q20")
        self.assertEqual(langkah.ke, "q1")
        self.assertEqual(len(h.jejak), h.masuk_dead_pada)

    def test_nomor_nol_masuk_dead(self):
        h = jalankan_dapus(CONTOH_DAPUS.replace("[1]", "[0]"))
        self.assertFalse(h.diterima)
        self.assertEqual(h.state_akhir, "q1")
        langkah = h.jejak[h.masuk_dead_pada - 1]
        self.assertEqual(langkah.karakter, "0")
        self.assertEqual(langkah.ke, "q1")
        self.assertEqual(h.jejak[-1].ke, "q1")
        self.assertEqual(len(h.jejak), h.masuk_dead_pada)

    def test_check_dapus_dict(self):
        data = check_dapus(CONTOH_DAPUS)
        self.assertTrue(data["diterima"])
        self.assertTrue(data["jejak"])
        self.assertIsNone(data["masuk_dead_pada"])


class TestDapusAnd(unittest.TestCase):
    """Penulis IEEE ketat: 1 penulis; 2 penulis dengan and tanpa koma; 3+ penulis dengan tepat satu , and sebelum penulis terakhir."""

    def test_token_and_jadi_z(self):
        simbol = [s for _, s in tokenize("A. Jeno and B. Sari, ")]
        self.assertEqual(
            simbol,
            ["L", "k", "s", "L", "L", "L", "L", "s", "z", "s",
             "L", "k", "s", "L", "L", "L", "L", "c", "s"],
        )

    def test_and_di_dalam_kata_bukan_z(self):
        # "Sandra" dan "Andi" tetap huruf, bukan z
        self.assertNotIn("z", [s for _, s in tokenize("A. Sandra, B. Andi, ")])

    def test_and_huruf_besar(self):
        self.assertEqual(tokenize("A. Jeno AND B. Sari")[8], ("AND", "z"))

    def test_and_di_judul_tetap_huruf(self):
        teks = (
            "[3] A. Jeno, “Deep Learning and Vision,” Science and Technology, "
            "vol. 1, no. 1, pp. 1-9, 2024."
        )
        self.assertNotIn("z", [s for _, s in tokenize(teks)])
        self.assertTrue(jalankan_dapus(teks).diterima)

    def test_dua_penulis_diterima(self):
        h = jalankan_dapus(CONTOH_DUA_PENULIS)
        self.assertTrue(h.diterima, h.state_akhir)
        self.assertEqual(h.state_akhir, "q62")
        self.assertIsNone(h.masuk_dead_pada)

    def test_tiga_penulis_diterima(self):
        h = jalankan_dapus(CONTOH_TIGA_PENULIS)
        self.assertTrue(h.diterima, h.state_akhir)
        self.assertIsNone(h.masuk_dead_pada)

    def test_empat_penulis_diterima(self):
        teks = "[2] A. Jeno, B. Sari, C. Dewi, and D. Putra, " + SISA_DAPUS
        self.assertTrue(jalankan_dapus(teks).diterima)

    def test_enam_penulis_diterima(self):
        teks = "[2] A. Jeno, B. Sari, C. Dewi, D. Putra, E. Adi, and F. Eka, " + SISA_DAPUS
        self.assertTrue(jalankan_dapus(teks).diterima)

    def _tolak(self, penulis):
        h = jalankan_dapus("[1] " + penulis + " " + SISA_DAPUS)
        self.assertFalse(h.diterima, penulis)
        self.assertIsNotNone(h.masuk_dead_pada, penulis)
        return h

    def test_dua_penulis_dengan_koma_ditolak(self):
        # "A. Jeno, and B. Sari," ditolak; masuk dead state tepat di kata and.
        h = self._tolak("A. Jeno, and B. Sari,")
        langkah = h.jejak[h.masuk_dead_pada - 1]
        self.assertEqual((langkah.karakter, langkah.simbol), ("and", "z"))
        self.assertEqual(h.state_akhir, "q1")
        self.assertEqual(h.jejak[-1].ke, "q1")
        self.assertEqual(len(h.jejak), h.masuk_dead_pada)

    def test_api_jejak_dapus_berhenti_di_dead(self):
        from app import app

        app.config["TESTING"] = True
        client = app.test_client()
        teks = "[1] A. Jeno, and B. Sari, " + SISA_DAPUS
        data = client.post("/api/dapus", json={"teks": teks}).get_json()
        self.assertFalse(data["diterima"])
        self.assertEqual(data["state_akhir"], "q1")
        self.assertEqual(data["jejak"][-1]["ke"], "q1")
        self.assertEqual(data["jejak"][-1]["karakter"], "and")
        self.assertEqual(len(data["jejak"]), data["masuk_dead_pada"])

    def test_tiga_penulis_tanpa_and_ditolak(self):
        self._tolak("A. Jeno, B. Sari, C. Dewi,")

    def test_empat_penulis_tanpa_and_ditolak(self):
        self._tolak("A. Jeno, B. Sari, C. Dewi, D. Putra,")

    def test_and_dua_kali_ditolak(self):
        self._tolak("A. Jeno, and B. Sari, and C. Dewi,")
        self._tolak("A. Jeno and B. Sari and C. Dewi,")

    def test_tanpa_koma_sebelum_and_ditolak(self):
        # "A, B and C"
        h = self._tolak("A. Jeno, B. Sari and C. Dewi,")
        langkah = h.jejak[h.masuk_dead_pada - 1]
        self.assertEqual((langkah.karakter, langkah.simbol), (" ", "s"))

    def test_and_bukan_sebelum_penulis_terakhir_ditolak(self):
        self._tolak("A. Jeno, and B. Sari, C. Dewi,")
        self._tolak("A. Jeno and B. Sari, C. Dewi,")
        self._tolak("A. Jeno, B. Sari, and C. Dewi, D. Putra,")

    def test_and_tanpa_penulis_ditolak(self):
        self._tolak("A. Jeno and,")

    def test_tanpa_koma_setelah_penulis_terakhir_ditolak(self):
        teks = "[1] A. Jeno and B. Sari " + SISA_DAPUS
        self.assertFalse(jalankan_dapus(teks).diterima)
        teks = "[1] A. Jeno, B. Sari, and C. Dewi " + SISA_DAPUS
        self.assertFalse(jalankan_dapus(teks).diterima)

    def test_semua_pola_penghubung_penulis(self):
        # Semua kombinasi penghubung untuk 2 sampai 6 penulis; hanya bentuk IEEE ketat yang lolos.
        import itertools

        penghubung = {"c": ", ", "ca": ", and ", "a": " and "}
        for k in range(2, 7):
            for pola in itertools.product(penghubung, repeat=k - 1):
                teks = "A. Jeno"
                for j in pola:
                    teks += penghubung[j] + "B. Sari"
                teks += ", "
                harus = (k == 2 and pola == ("a",)) or (
                    k >= 3 and pola == ("c",) * (k - 2) + ("ca",)
                )
                h = jalankan_dapus("[1] " + teks + SISA_DAPUS)
                self.assertEqual(h.diterima, harus, (k, pola, teks))

    def test_json_lengkap(self):
        import json
        from DFA_Dapus import ALPHABET, JSON_PATH, TRANSITIONS

        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.assertIn("z", data["alphabet"])
        self.assertEqual(data["alphabet"], ALPHABET)
        self.assertEqual(len(data["transitions"]), 63 * len(ALPHABET))
        for q in DAPUS_STATES:
            self.assertEqual(set(TRANSITIONS[q]), set(ALPHABET))
        self.assertEqual([s["label"] for s in data["states"] if s["isAccept"]], ["q62"])
        self.assertEqual([s["label"] for s in data["states"] if s["isStart"]], ["q0"])

    def test_cek_silang_regex(self):
        import itertools
        import random
        import re

        from DFA_Dapus import ALPHABET, delta

        rx = re.compile(REGEX_DAPUS)

        def dfa_terima(w):
            q = DAPUS_START
            for ch in w:
                q = delta(q, ch)
            return q in DAPUS_FINAL

        def simbol(teks):
            return "".join(s for _, s in tokenize(teks))

        dasar = [simbol(t) for t in (CONTOH_DAPUS, CONTOH_DUA_PENULIS, CONTOH_TIGA_PENULIS)]
        uji = set()
        for n in range(3):
            uji.update("".join(p) for p in itertools.product(ALPHABET, repeat=n))
        for b in dasar:
            for i in range(len(b) + 1):
                uji.add(b[:i])
            for i in range(len(b)):
                uji.add(b[:i] + b[i + 1:])
                for ch in ALPHABET:
                    uji.add(b[:i] + ch + b[i + 1:])
        rng = random.Random(7)
        for _ in range(2000):
            uji.add("".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 40))))
        beda = [w for w in uji if dfa_terima(w) != bool(rx.fullmatch(w))]
        self.assertEqual(beda, [])
        for b in dasar:
            self.assertTrue(dfa_terima(b))


class TestFlaskApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app import app

        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_halaman(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        body = res.data
        self.assertIn(b"IEEE Citation Checker", body)
        self.assertIn(b"KELOMPOK 3", body)
        self.assertIn("Cek Validasi".encode(), body)
        self.assertIn(b"Daftar Simbol", body)
        self.assertIn("Hasil Validasi Sitasi".encode(), body)
        self.assertIn("Hasil Validasi Daftar Pustaka".encode(), body)

    def test_api_sitasi_diterima(self):
        res = self.client.post("/api/sitasi", json={"teks": "Contoh [1]."})
        data = res.get_json()
        self.assertTrue(data["hasil"][0]["diterima"])
        self.assertEqual(data["ringkasan"]["ditolak"], 0)

    def test_api_sitasi_jejak_berhenti_di_dead(self):
        res = self.client.post("/api/sitasi", json={"teks": "Data [0]."})
        data = res.get_json()
        item = data["hasil"][0]
        self.assertFalse(item["diterima"])
        self.assertEqual(item["state_akhir"], "q1")
        self.assertEqual(item["jejak"][-1]["ke"], "q1")
        self.assertEqual(item["jejak"][-1]["karakter"], "0")
        self.assertEqual(len(item["jejak"]), item["masuk_q1_pada"])

    def test_api_sitasi_jejak_penuh_jika_bukan_dead(self):
        res = self.client.post("/api/sitasi", json={"teks": "Contoh [1]"})
        data = res.get_json()
        item = data["hasil"][0]
        self.assertFalse(item["diterima"])
        self.assertEqual(item["state_akhir"], "q6")
        self.assertIsNone(item["masuk_q1_pada"])
        self.assertEqual(len(item["jejak"]), len("Contoh [1]"))

    def test_api_sitasi_banyak(self):
        res = self.client.post(
            "/api/sitasi", json={"teks": "Contoh [1]. Data [2]."}
        )
        data = res.get_json()
        self.assertEqual(data["ringkasan"]["jumlah"], 2)
        self.assertTrue(data["hasil"][0]["diterima"])
        self.assertTrue(data["hasil"][1]["diterima"])

    def test_api_dapus_mockup_diterima(self):
        res = self.client.post("/api/dapus", json={"teks": CONTOH_DAPUS})
        data = res.get_json()
        self.assertTrue(data["diterima"])
        self.assertEqual(data["state_akhir"], "q62")

    def test_api_dapus_dua_penulis(self):
        res = self.client.post("/api/dapus", json={"teks": CONTOH_DUA_PENULIS})
        data = res.get_json()
        self.assertTrue(data["diterima"])
        self.assertIn("z", [j["simbol"] for j in data["jejak"]])

    def test_halaman_simbol_z(self):
        body = self.client.get("/").get_data(as_text=True)
        self.assertIn('<span class="badge">z</span>', body)

    def test_api_dapus_lolos(self):
        res = self.client.post("/api/dapus", json={"teks": CONTOH_DAPUS_LOLOS})
        self.assertTrue(res.get_json()["diterima"])


if __name__ == "__main__":
    unittest.main()
