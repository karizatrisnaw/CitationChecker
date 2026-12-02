# IEEE Citation Checker (versi 2)

Aplikasi web untuk memeriksa sitasi dalam teks dan daftar pustaka, berdasarkan DFA.

- Sitasi memakai DFA minimal 23 *state* (rancangan sendiri, IEEE; sitasi di tengah atau akhir kalimat, tidak boleh di awal).
- Daftar pustaka memakai DFA minimal 63 *state* (rancangan sendiri, penulis IEEE ketat dengan `and`), dimuat dari `DFA_Dapus.json`.

## Cara menjalankan (Windows)

Di folder proyek ini, dari CMD atau PowerShell:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Lalu buka browser ke [http://127.0.0.1:5000](http://127.0.0.1:5000).

Kalau *virtual environment*-nya sudah ada, cukup:

```
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Kalau PowerShell menolak mengaktifkan venv, jalankan sekali:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Untuk menjalankan tes:

```
python -m unittest test_dfa
```

## Cara memakai

1. Isi kotak **Teks Sitasi** atau **Daftar Pustaka**.
2. Tekan **Cek Validasi** pada kotak yang diisi. Jejak DFA muncul di tabel bawah, dan status **Diterima** / **Ditolak** muncul di pojok kanan bawah kartu hasil.
3. **Hapus** mengosongkan kotak itu beserta hasilnya. Kedua pemeriksa berdiri sendiri.

Teks sitasi yang berisi lebih dari satu kalimat dipecah pada titik di luar kurung siku. Status sitasi **Diterima** hanya jika semua kalimat diterima.

Pada tabel jejak, baris terakhir diwarnai hijau jika diterima dan merah jika ditolak. Kalau DFA masuk *dead state* (q1), penelusuran berhenti di baris itu (diwarnai merah) dan langkah berikutnya tidak ditampilkan. Jika ditolak tanpa masuk q1 (misalnya sitasi `Contoh [1]` berakhir di q6), jejak tetap lengkap dan baris terakhir merah.

## Pemetaan simbol sitasi

| Simbol | Arti |
|--------|------|
| L | huruf (a–z, A–Z) |
| s | spasi |
| [ ] | kurung siku |
| d | angka 1–9 |
| b | angka 0 |
| c | koma |
| k | titik |
| - | tanda hubung (- atau en dash) |
| a | kurung buka ( |
| j | kurung tutup ) |

Regex sitasi (INNER = isi kurung siku, sama seperti versi 20 *state*):

```
(LL*(c+ε)s)(LL*(c+ε)s)*[INNER]((c+ε)s([INNER]+LL*))*k
INNER = d(d+b)*(csLL*(k+ε)s(d(d+b)*(kd(d+b)*)*(ε+-d(d+b)*)+LL*+ad(d+b)*j))*
```

Regex lengkap tanpa singkatan:

```
(LL*(c+ε)s)(LL*(c+ε)s)*[d(d+b)*(csLL*(k+ε)s(d(d+b)*(kd(d+b)*)*(ε+-d(d+b)*)+LL*+ad(d+b)*j))*]((c+ε)s([d(d+b)*(csLL*(k+ε)s(d(d+b)*(kd(d+b)*)*(ε+-d(d+b)*)+LL*+ad(d+b)*j))*]+LL*))*k
```

Kalimat = kata dipisah satu spasi, boleh koma setelah kata atau setelah `]`, minimal satu kata sebelum sitasi pertama (sitasi tidak boleh di awal kalimat), minimal satu sitasi, diakhiri titik.

Contoh yang diterima:

- `Menurut Smith [4], sistem ini cepat.`
- `Hal ini dijelaskan pada [4].`
- `Smith [4] dan Brown [5] menjelaskan hal itu.`
- `Contoh [1].`, `Smith and Brown [5].`, `Menurut [1] dan [2].`, `Smith, Brown [3].`
- `Hal ini dibahas [4, Fig. 5-7].`, `Data [3, pp. 10-12].`, `Hasil [2, Tbl. 3].`
- `in [3, pp. 5-10].`, `in [3, eq. (2)].`, `Brown [4], [5].`

Contoh yang ditolak: `[1] menjelaskan konsep ini.` dan `[1], [2], [3].` (sitasi di awal kalimat, belum ada kata sebelum `[`), `Sistem ini cepat.` (tanpa sitasi), `Menurut  [1].` (spasi ganda), `Menurut [1]` (tanpa titik), `Menurut [0].`, `Menurut (Smith) [1].` (kurung di luar kurung siku), `Smith et al. [4].` (titik pada `al.` mengakhiri kalimat sebelum sitasi; tidak ada simbol khusus untuk `et al.`).

Pemecah kalimat memotong pada setiap titik di luar kurung siku (termasuk titik pada `et al.`), tetapi tidak memotong pada titik di dalam kurung siku.

## Pemetaan simbol daftar pustaka

Alfabet DFA: `- L [ ] b c d h k m n s v z`.

Tokenizer mengubah teks nyata ke simbol itu, tanpa mengubah tabel transisi:

| Simbol | Arti |
|--------|------|
| [ ] | kurung siku |
| b | angka 0 |
| d | angka 1–9 |
| L | huruf (a–z, A–Z) |
| s | spasi |
| k | titik |
| c | koma |
| - | tanda hubung |
| n | tanda petik (`"`, `“`, `”`) |
| v | kata `vol` (lalu titik tetap `k`) |
| m | kata `no` (lalu titik tetap `k`) |
| h | kata `pp` (lalu titik tetap `k`) |
| z | kata `and` atau `dan` di antara penulis |

`vol`, `no`, `pp`, `and`, dan `dan` hanya dikenali sebagai kata utuh, jadi `Jeno` tidak terbaca sebagai `... m` dan `Sandra` tidak terbaca sebagai `z`. Huruf besar/kecil tidak dibedakan (`Vol.` sama dengan `vol.`). Kata `and`/`dan` hanya menjadi `z` di bagian penulis (sebelum tanda petik pertama), jadi `and`/`dan` di judul atau nama jurnal tetap huruf `L`. Contoh `A. Jeno dan B. Sari,` sama dengan `A. Jeno and B. Sari,`.

Bentuk penulis yang diterima (IEEE ketat, tidak ada bentuk lain):

- satu penulis: `A. B. Jeno,`
- dua penulis: `A. Jeno and B. Sari,` (tanpa koma sebelum `and`)
- tiga penulis atau lebih: `A. Jeno, B. Sari, and C. Dewi,` (dipisah koma, tepat satu `, and` sebelum penulis terakhir)

Contoh yang ditolak:

- `A. Jeno, and B. Sari,` (dua penulis, tidak boleh ada koma sebelum `and`)
- `A. Jeno, B. Sari, C. Dewi,` (tiga penulis tanpa `and`)
- `A. Jeno, and B. Sari, and C. Dewi,` (`and` dua kali)
- `A. Jeno, B. Sari and C. Dewi,` (tanpa koma sebelum `and`)

Regex daftar pustaka (satu penulis = `Lks(Lks)*LL*`):

```
[d(d+b)*]sLks(Lks)*LL*(cs(ε+(Lks(Lks)*LL*cs)(Lks(Lks)*LL*cs)*zsLks(Lks)*LL*cs)+szsLks(Lks)*LL*cs)nLL*(sLL*)*cnsLL*(sLL*)*csvksd(d+b)*csmksd(d+b)*cshksd(d+b)*(ε+-d(d+b)*)csd(d+b)(d+b)(d+b)(d+b)*k
```

Koma judul harus **di dalam** tanda petik: `“Sukses di Usia Muda,”` (bukan `…Muda”,`). Volume boleh satu digit atau lebih. Tahun minimal empat digit, lalu titik.

## Contoh daftar pustaka

```
[1] A. B. Jeno, “Sukses di Usia Muda,” Jurnal Kaya, vol. 5, no. 2, pp. 10-15, 2026.
```

Hasilnya **Diterima**. Begitu juga dengan penulis `A. B. Jeno and C. Sari,` atau `A. Jeno, B. Sari, and C. Dewi,`. Bentuk `A. Jeno, and B. Sari,` ditolak.

## Isi folder

- `DFA_sitasi.py` — DFA sitasi 23 *state*
- `DFA_Dapus.py` — tokenizer dan runner DFA daftar pustaka
- `DFA_Dapus.json` — tabel transisi DFA daftar pustaka (63 *state*)
- `app.py` — *backend* Flask (`/api/sitasi` dan `/api/dapus`)
- `templates/` dan `static/` — tampilan
- `test_dfa.py` — *unit test*
- `screenshot.png` — contoh tampilan setelah kedua teks dicek
