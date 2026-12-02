"""DFA minimal 23 state untuk pemeriksa sitasi IEEE (v2).

Sitasi tidak boleh di awal kalimat: minimal satu kata sebelum sitasi pertama.
Sitasi boleh di tengah atau akhir kalimat, dan boleh lebih dari satu.

Regex (INNER = isi kurung siku, sama seperti versi 20 state):
(LL*(c+ε)s)(LL*(c+ε)s)*[INNER]((c+ε)s([INNER]+LL*))*k
INNER = d(d+b)*(csLL*(k+ε)s(d(d+b)*(kd(d+b)*)*(ε+-d(d+b)*)+LL*+ad(d+b)*j))*

DFA ini hasil minimisasi (table filling, disilang dengan Hopcroft)
dari 73 state subset construction. Pemetaan karakter ke kelas simbol
ada di SYMBOL_CHARS.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# ---------------------------------------------------------------------------
# Pemetaan simbol — ubah di sini saja
# ---------------------------------------------------------------------------
#   L = huruf a–z A–Z (termasuk huruf a dan j di dalam kata)
#   d = angka 1–9, b = angka 0
#   s = spasi, c = koma, k = titik
#   '[' dan ']' literal
#   '-' = hyphen, plus en dash '–' yang dipetakan ke simbol yang sama
#   a = '(', j = ')'

EN_DASH = "\u2013"

SYMBOL_CHARS = {
    "d": set("123456789"),
    "b": set("0"),
    "c": set(","),
    "s": set(" "),
    "k": set("."),
    "[": set("["),
    "]": set("]"),
    "-": set("-" + EN_DASH),
    "a": set("("),
    "j": set(")"),
    # "L" diuji terpisah: huruf ASCII a–z A–Z (lihat classify())
}

ALPHABET = ["L", "s", "[", "d", "b", "]", "c", "k", "-", "a", "j"]

SYMBOL_LEGEND = [
    ("L", "huruf (a–z, A–Z); huruf a dan j di kata tetap L"),
    ("s", "spasi"),
    ("[", "kurung siku buka ["),
    ("d", "angka 1–9"),
    ("b", "angka 0"),
    ("]", "kurung siku tutup ]"),
    ("c", "koma (,)"),
    ("k", "titik (.)"),
    ("-", "tanda pisah (- atau en dash –)"),
    ("a", "kurung buka (()"),
    ("j", "kurung tutup ())"),
]

# Pola regex setara atas teks nyata (bukan string formal).
# Dipakai untuk uji silang, bukan untuk menentukan diterima/ditolak.
_NUM = r"[1-9][0-9]*(?:\.[1-9][0-9]*)*(?:[-–][1-9][0-9]*)?"
_CONTENT = rf"(?:{_NUM}|[A-Za-z]+|\([1-9][0-9]*\))"
_INNER = rf"[1-9][0-9]*(?:, [A-Za-z]+\.? {_CONTENT})*"
_KATA = r"[A-Za-z]+"
_SITASI = rf"\[{_INNER}\]"
REGEX_SETARA = rf"(?:{_KATA},? )+{_SITASI}(?:,? (?:{_SITASI}|{_KATA}))*\."

# ---------------------------------------------------------------------------
# Tabel transisi DFA minimal (23 state)
# ---------------------------------------------------------------------------

STATES = [
    "q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14", "q15", "q16", "q17", "q18", "q19",
    "q20", "q21", "q22",
]
START = "q0"
DEAD = "q1"
FINAL = {"q22"}

# Transisi yang tidak tercantum menuju q1. q1 punya self-loop untuk semua simbol.
TRANSITIONS = {
    "q0": {"L": "q2"},
    "q1": {a: "q1" for a in ALPHABET},
    "q2": {"L": "q2", "s": "q3", "c": "q4"},
    "q3": {"L": "q2", "[": "q5"},
    "q4": {"s": "q3"},
    "q5": {"d": "q6"},
    "q6": {"d": "q6", "b": "q6", "]": "q7", "c": "q8"},
    "q7": {"s": "q9", "c": "q10", "k": "q22"},
    "q8": {"s": "q11"},
    "q9": {"L": "q12", "[": "q5"},
    "q10": {"s": "q9"},
    "q11": {"L": "q13"},
    "q12": {"L": "q12", "s": "q9", "c": "q10", "k": "q22"},
    "q13": {"L": "q13", "s": "q14", "k": "q15"},
    "q14": {"L": "q16", "d": "q17", "a": "q18"},
    "q15": {"s": "q14"},
    "q16": {"L": "q16", "]": "q7", "c": "q8"},
    "q17": {"d": "q17", "b": "q17", "]": "q7", "c": "q8", "k": "q19", "-": "q5"},
    "q18": {"d": "q20"},
    "q19": {"d": "q17"},
    "q20": {"d": "q20", "b": "q20", "j": "q21"},
    "q21": {"]": "q7", "c": "q8"},
    "q22": {},
}


def classify(ch: str) -> Optional[str]:
    """Petakan satu karakter ke kelas simbol DFA, atau None jika bukan alfabet.

    Huruf ASCII diuji lebih dulu, jadi 'a' dan 'j' di dalam kata tetap L,
    bukan simbol a (kurung buka) atau j (kurung tutup).
    """
    if len(ch) != 1:
        return None
    if ch.isascii() and ch.isalpha():
        return "L"
    for symbol, chars in SYMBOL_CHARS.items():
        if ch in chars:
            return symbol
    return None


def tokenize(teks: str) -> list[tuple[str, Optional[str]]]:
    """Ubah kalimat menjadi daftar (karakter, simbol). Satu karakter = satu simbol."""
    return [(ch, classify(ch)) for ch in teks]


def delta(state: str, symbol: Optional[str]) -> str:
    """Fungsi transisi δ. Simbol di luar alfabet, atau transisi tak terdefinisi, ke q1."""
    if symbol is None or symbol not in ALPHABET:
        return DEAD
    return TRANSITIONS.get(state, {}).get(symbol, DEAD)


def transition_table() -> list[list[str]]:
    """Tabel transisi lengkap (baris = state, kolom = simbol), termasuk ke q1."""
    rows = []
    for state in STATES:
        rows.append([delta(state, a) for a in ALPHABET])
    return rows


@dataclass
class LangkahJejak:
    langkah: int
    karakter: str
    simbol: str
    dari: str
    ke: str

    def to_dict(self) -> dict:
        return {
            "langkah": self.langkah,
            "karakter": self.karakter,
            "simbol": self.simbol,
            "dari": self.dari,
            "ke": self.ke,
        }


@dataclass
class HasilCek:
    teks: str
    diterima: bool
    state_akhir: str
    jejak: list[LangkahJejak] = field(default_factory=list)
    masuk_q1_pada: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "teks": self.teks,
            "diterima": self.diterima,
            "state_akhir": self.state_akhir,
            "jejak": [j.to_dict() for j in self.jejak],
            "masuk_q1_pada": self.masuk_q1_pada,
        }


def jalankan_dfa(teks: str) -> HasilCek:
    """Jalankan DFA pada seluruh string, kembalikan jejak langkah demi langkah."""
    state = START
    jejak: list[LangkahJejak] = []
    masuk_q1 = None
    for i, (ch, simbol) in enumerate(tokenize(teks), start=1):
        label = simbol if simbol is not None else "lain"
        tujuan = delta(state, simbol)
        jejak.append(
            LangkahJejak(
                langkah=i,
                karakter=ch,
                simbol=label,
                dari=state,
                ke=tujuan,
            )
        )
        if tujuan == DEAD and masuk_q1 is None:
            masuk_q1 = i
        state = tujuan
        # Ditolak di dead state: jejak berhenti di baris ini, tidak dilanjutkan.
        if state == DEAD:
            break
    return HasilCek(
        teks=teks,
        diterima=state in FINAL,
        state_akhir=state,
        jejak=jejak,
        masuk_q1_pada=masuk_q1,
    )


def pecah_kalimat(teks: str) -> list[str]:
    """Pecah paragraf menjadi kalimat pada titik di LUAR kurung siku, dan pada baris baru.

    Titik di dalam kurung (misalnya Th. 1 atau Sec. 4.5) tidak memecah kalimat.
    Titik yang mengakhiri kalimat tetap disimpan. Potongan terakhir yang tidak
    diakhiri titik TIDAK ditambah titik, sehingga akan ditolak DFA.
    """
    teks = teks.replace("\r\n", "\n").replace("\r", "\n")
    kalimat: list[str] = []
    for baris in teks.split("\n"):
        baris = baris.strip()
        if not baris:
            continue
        cur: list[str] = []
        depth = 0
        i = 0
        n = len(baris)
        while i < n:
            ch = baris[i]
            if ch == "[":
                depth += 1
                cur.append(ch)
            elif ch == "]":
                depth = max(0, depth - 1)
                cur.append(ch)
            elif ch == "." and depth == 0:
                cur.append(".")
                pot = "".join(cur).strip()
                if pot:
                    kalimat.append(pot)
                cur = []
                i += 1
                while i < n and baris[i] in " \t":
                    i += 1
                continue
            else:
                cur.append(ch)
            i += 1
        pot = "".join(cur).strip()
        if pot:
            kalimat.append(pot)
    return kalimat


def check_text(teks: str, mode: str = "kalimat") -> dict:
    """Periksa teks. Aplikasi selalu memakai mode='kalimat'."""
    if teks is None:
        teks = ""
    teks = teks.replace("\r\n", "\n").replace("\r", "\n")
    mode = (mode or "kalimat").strip().lower()
    if mode not in {"seluruh", "kalimat"}:
        mode = "kalimat"

    if mode == "kalimat":
        potongan = pecah_kalimat(teks)
        if not potongan:
            hasil = [jalankan_dfa("")]
        else:
            hasil = [jalankan_dfa(p) for p in potongan]
    else:
        teks_utuh = teks.strip("\n")
        hasil = [jalankan_dfa(teks_utuh)]

    diterima = sum(1 for h in hasil if h.diterima)
    return {
        "mode": mode,
        "ringkasan": {
            "jumlah": len(hasil),
            "diterima": diterima,
            "ditolak": len(hasil) - diterima,
        },
        "hasil": [h.to_dict() for h in hasil],
    }
