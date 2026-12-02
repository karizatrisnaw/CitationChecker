"""DFA daftar pustaka (63 state minimal, penulis boleh digabung dengan "and"/"dan").

Transisi dimuat dari DFA_Dapus.json.
Yang ditulis di modul ini hanya pemetaan teks nyata ke simbol alfabet DFA
(tokenizer), lalu jejak langkah demi langkah.
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

JSON_PATH = Path(__file__).resolve().parent / "DFA_Dapus.json"

# Kata kunci IEEE yang menjadi SATU simbol. Titik di belakangnya
# tetap token terpisah (simbol k). Dicocokkan utuh (bukan di dalam kata),
# tanpa membedakan huruf besar/kecil. Jadi "Jeno" tidak menjadi "... m".
KEYWORDS = (
    ("vol", "v"),  # vol.  -> v k
    ("pp", "h"),   # pp.   -> h k
    ("no", "m"),   # no.   -> m k
)

# Kata utuh "and" atau "dan" di bagian penulis menjadi simbol z, misalnya
# "A. Jeno and B. Sari," atau "A. Jeno, B. Sari, dan C. Dewi,".
# Hanya dikenali SEBELUM tanda petik pertama, supaya "and"/"dan" di judul
# atau nama jurnal (misalnya "Science and Technology") tetap huruf L.
KATA_AND = (("and", "z"), ("dan", "z"))

QUOTE_CHARS = set("\"“”„‟")
HYPHEN_CHARS = set("-–—")  # hyphen, en dash, em dash
EN_DASH = "\u2013"

ALPHABET = ["[", "]", "-", "L", "s", "k", "c", "z", "n", "v", "m", "h", "d", "b"]
START = "q0"
DEAD = "q1"
FINAL = {"q62"}


def _muat_dfa():
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    id2lab = {s["id"]: s["label"] for s in data["states"]}
    trans = defaultdict(dict)
    for t in data["transitions"]:
        trans[id2lab[t["from"]]][t["symbol"]] = id2lab[t["to"]]
    states = sorted(id2lab.values(), key=lambda x: int(x[1:]))
    return states, dict(trans)


STATES, TRANSITIONS = _muat_dfa()


def classify_char(ch: str) -> Optional[str]:
    """Petakan satu karakter (bukan kata kunci) ke simbol DFA."""
    if len(ch) != 1:
        return None
    if ch.isascii() and ch.isalpha():
        return "L"
    if ch == "0":
        return "b"
    if ch in "123456789":
        return "d"
    if ch == ",":
        return "c"
    if ch in " \t":
        return "s"
    if ch == ".":
        return "k"
    if ch == "[":
        return "["
    if ch == "]":
        return "]"
    if ch in HYPHEN_CHARS:
        return "-"
    if ch in QUOTE_CHARS:
        return "n"
    return None


def tokenize(teks: str) -> list[tuple[str, Optional[str]]]:
    """Ubah teks daftar pustaka menjadi daftar (lexem, simbol).

    vol / pp / no (utuh, tanpa huruf di kiri atau kanan) menjadi v / h / m.
    "and" atau "dan" utuh menjadi z, tetapi hanya di bagian penulis (sebelum tanda petik pertama).
    Karakter lain dipetakan satu per satu.
    """
    if teks is None:
        teks = ""
    tokens: list[tuple[str, Optional[str]]] = []
    i, n = 0, len(teks)
    sudah_petik = False
    while i < n:
        prev_bukan_huruf = (i == 0) or (not teks[i - 1].isalpha())
        terpasang = False
        if prev_bukan_huruf:
            daftar = KEYWORDS if sudah_petik else KEYWORDS + KATA_AND
            for kata, simbol in daftar:
                L = len(kata)
                if teks[i : i + L].lower() == kata:
                    nxt = teks[i + L] if i + L < n else ""
                    if not nxt.isalpha():
                        tokens.append((teks[i : i + L], simbol))
                        i += L
                        terpasang = True
                        break
        if terpasang:
            continue
        ch = teks[i]
        simbol = classify_char(ch)
        if simbol == "n":
            sudah_petik = True
        tokens.append((ch, simbol))
        i += 1
    return tokens


def delta(state: str, symbol: Optional[str]) -> str:
    if symbol is None or symbol not in ALPHABET:
        return DEAD
    return TRANSITIONS.get(state, {}).get(symbol, DEAD)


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
    masuk_dead_pada: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "teks": self.teks,
            "diterima": self.diterima,
            "state_akhir": self.state_akhir,
            "jejak": [j.to_dict() for j in self.jejak],
            "masuk_dead_pada": self.masuk_dead_pada,
        }


def jalankan_dfa(teks: str) -> HasilCek:
    """Jalankan DFA daftar pustaka pada satu entri."""
    if teks is None:
        teks = ""
    state = START
    jejak: list[LangkahJejak] = []
    masuk_dead = None
    for i, (lexem, simbol) in enumerate(tokenize(teks), start=1):
        label = simbol if simbol is not None else "lain"
        tujuan = delta(state, simbol)
        jejak.append(
            LangkahJejak(
                langkah=i,
                karakter=lexem,
                simbol=label,
                dari=state,
                ke=tujuan,
            )
        )
        if tujuan == DEAD and masuk_dead is None:
            masuk_dead = i
        state = tujuan
        # Ditolak di dead state: jejak berhenti di baris ini, tidak dilanjutkan.
        if state == DEAD:
            break
    return HasilCek(
        teks=teks,
        diterima=state in FINAL,
        state_akhir=state,
        jejak=jejak,
        masuk_dead_pada=masuk_dead,
    )


def check_dapus(teks: str) -> dict:
    """Periksa satu teks daftar pustaka (tidak dipecah kalimat)."""
    if teks is None:
        teks = ""
    # Hapus baris kosong di ujung; isi tetap apa adanya.
    teks = teks.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    hasil = jalankan_dfa(teks)
    return {
        "diterima": hasil.diterima,
        "state_akhir": hasil.state_akhir,
        "jejak": [j.to_dict() for j in hasil.jejak],
        "masuk_dead_pada": hasil.masuk_dead_pada,
    }
