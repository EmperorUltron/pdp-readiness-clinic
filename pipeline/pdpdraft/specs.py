"""What each document section must cover, how to search for its legal basis, and which
articles a reviewer expects to see cited.

`query` is written the way a practitioner would describe the section, not copied from the
regulation, so that retrieval is tested on realistic wording. `gold` lists the articles that
were checked by hand against the official text as the basis for that section; it doubles as
the label set for the retrieval evaluation.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    id: str
    title: str
    query: str
    gold: tuple[int, ...]
    instructions: str


DOCUMENTS: dict[str, tuple[str, list[Section]]] = {
    "ropa": ("Catatan Aktivitas Pemrosesan (RoPA)", [
        Section("ropa.isi", "Isi minimum catatan", "catatan inventaris kegiatan pemrosesan apa saja yang harus dicatat klinik",
                (74,), "List every processing activity of the clinic with the minimum fields the regulation requires."),
        Section("ropa.dasar", "Dasar pemrosesan", "dasar hukum pemrosesan data pasien kewajiban hukum perjanjian",
                (30,), "State the lawful basis for each activity; separate medical care from marketing."),
        Section("ropa.retensi", "Masa retensi dan pemusnahan", "berapa lama data disimpan kebijakan retensi kapan dimusnahkan",
                (75, 80, 84), "Set retention per data type and the disposal trigger and method."),
        Section("ropa.cctv", "Kamera CCTV", "kamera cctv rekaman video di ruang tunggu klinik",
                (17, 18, 19), "Describe CCTV purpose, notice signage and limits."),
        Section("ropa.transfer", "Penyimpanan di luar negeri", "server cloud aplikasi rekam medis di luar negeri pengiriman data ke luar indonesia",
                (160,), "Record whether any vendor stores data abroad and the safeguard used."),
    ]),
    "notice": ("Kebijakan & Pemberitahuan Privasi Pasien", [
        Section("notice.informasi", "Informasi yang wajib disampaikan", "apa yang harus diberitahukan kepada pasien tentang penggunaan datanya",
                (62,), "Tell patients what is collected, why, on what basis, for how long, and their rights."),
        Section("notice.akses", "Hak akses dan salinan", "pasien minta melihat atau salinan datanya tenggat waktu jawaban",
                (76, 77), "Explain how patients request access or a copy and the response deadline."),
        Section("notice.hapus", "Hak penghapusan", "pasien minta datanya dihapus atau berhenti diproses",
                (79, 84, 85), "Explain deletion requests and the medical-record retention exception."),
        Section("notice.tarik", "Menarik persetujuan", "pasien membatalkan izin yang pernah diberikan",
                (37, 90, 91), "Explain how consent can be withdrawn and what happens afterwards."),
    ]),
    "consent": ("Formulir Persetujuan Pasien", [
        Section("consent.syarat", "Syarat persetujuan sah", "syarat izin pasien yang sah dan tertulis",
                (32, 33), "Make consent specific, informed and explicit; one purpose per tick box."),
        Section("consent.bukti", "Bukti dan mekanisme", "cara klinik membuktikan pasien sudah memberi izin",
                (34, 36), "Record proof of consent and the mechanism used to obtain it."),
        Section("consent.anak", "Pasien anak", "pasien anak di bawah umur izin orang tua wali",
                (38,), "Handle consent for child patients through a parent or guardian."),
    ]),
    "vendor": ("Perjanjian Pemrosesan Data dengan Vendor", [
        Section("vendor.perjanjian", "Isi perjanjian", "kontrak dengan vendor aplikasi yang memegang data pasien",
                (13, 14), "Cover scope, duration, security duties and return or deletion of data."),
        Section("vendor.sub", "Subprosesor", "vendor memakai pihak ketiga lagi subkontraktor",
                (15,), "Require prior written approval before the vendor engages another processor."),
        Section("vendor.kewajiban", "Kewajiban vendor", "tanggung jawab vendor mengikuti perintah klinik",
                (139, 141), "Bind the vendor to the clinic's instructions and accountability duties."),
        Section("vendor.insiden", "Insiden di vendor", "vendor mengalami kebocoran data pasien harus lapor",
                (118,), "Oblige the vendor to report incidents to the clinic without delay."),
    ]),
    "breach": ("Prosedur Kegagalan Pelindungan Data (3×24 jam)", [
        Section("breach.notif", "Pemberitahuan", "kebocoran data pasien harus lapor dalam berapa jam kepada siapa",
                (114, 115), "Notify patients and the agency within 3×24 hours with the required content."),
        Section("breach.dokumentasi", "Dokumentasi insiden", "mencatat kejadian kebocoran untuk bukti",
                (116,), "Keep an incident record with the minimum fields."),
        Section("breach.kebijakan", "Kebijakan pencegahan", "prosedur pencegahan dan penanganan insiden",
                (117,), "Adopt a written prevention and response policy."),
    ]),
    "dpia": ("Penilaian Dampak (DPIA)", [
        Section("dpia.wajib", "Kapan wajib", "kapan klinik wajib melakukan penilaian risiko data kesehatan",
                (120,), "Explain why health data triggers a mandatory DPIA."),
        Section("dpia.isi", "Waktu dan isi", "kapan penilaian dilakukan dan apa isinya",
                (121,), "Run the DPIA before processing and include the required elements."),
        Section("dpia.konsultasi", "Konsultasi", "konsultasi hasil penilaian ke lembaga pengawas",
                (122,), "Note when consultation with the agency is possible."),
    ]),
    "security": ("Pengamanan Data", [
        Section("security.langkah", "Langkah teknis dan organisasi", "keamanan akun staf kata sandi enkripsi cadangan",
                (123, 124), "Describe technical and organisational security measures."),
        Section("security.ppdp", "Penanggung jawab data", "siapa petugas yang ditunjuk mengurus perlindungan data di klinik",
                (142, 143, 144), "Name a data-protection contact; state that a formal officer duty for small clinics is uncertain."),
    ]),
}


def all_sections() -> list[Section]:
    return [s for _, secs in DOCUMENTS.values() for s in secs]
