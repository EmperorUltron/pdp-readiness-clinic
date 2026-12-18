"""Lay-to-legal vocabulary for query expansion.

Clinic staff say "vendor", "kebocoran", "CCTV", "izin"; the regulation says "Prosesor Data
Pribadi", "Kegagalan Pelindungan Data Pribadi", "alat pemroses atau pengolah data visual",
"persetujuan". BM25 only matches words, so the gap is bridged with a small, general glossary.
It was frozen before the held-out queries in eval/heldout.py were written.
"""
from __future__ import annotations

import re

GLOSSARY: dict[str, str] = {
    "vendor": "prosesor penunjukan prosesor",
    "pihak ketiga": "prosesor lain",
    "subkontraktor": "prosesor lain",
    "kontrak": "perjanjian",
    "kebocoran": "kegagalan pelindungan pemberitahuan",
    "bocor": "kegagalan pelindungan",
    "insiden": "kegagalan pelindungan",
    "cctv": "alat pemroses pengolah data visual",
    "kamera": "alat pemroses pengolah data visual",
    "izin": "persetujuan",
    "setuju": "persetujuan",
    "dihapus": "penghapusan pemusnahan",
    "hapus": "penghapusan pemusnahan",
    "membatalkan": "penarikan kembali",
    "menarik": "penarikan kembali",
    "lama disimpan": "masa retensi",
    "disimpan": "masa retensi",
    "luar negeri": "transfer luar wilayah hukum",
    "petugas": "ppdp",
    "penanggung jawab": "ppdp",
    "melihat": "akses salinan",
    "salinan": "akses",
    "diberitahukan": "informasi menyampaikan",
    "beritahu": "informasi menyampaikan",
    "anak": "anak orang tua wali",
    "risiko": "penilaian dampak risiko tinggi",
    "keamanan": "pengamanan langkah teknis",
    "lapor": "pemberitahuan",
    "bukti": "membuktikan",
}


def expand(query: str) -> str:
    q = query.lower()
    extra = [v for k, v in GLOSSARY.items() if re.search(rf"\b{re.escape(k)}\b", q)]
    return query + (" " + " ".join(extra) if extra else "")
