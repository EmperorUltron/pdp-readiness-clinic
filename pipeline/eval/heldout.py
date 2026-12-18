"""Held-out paraphrases, one per section, written after the glossary was frozen.

They use different everyday wording from specs.py so that query expansion is not only
measured on the queries it was built alongside.
"""
HELDOUT = {
    "ropa.isi": "daftar semua proses yang memakai data di klinik",
    "ropa.dasar": "alasan klinik boleh memakai data pasien",
    "ropa.retensi": "jangka waktu arsip pasien sebelum dibuang",
    "ropa.cctv": "rekaman kamera pengawas di lobi",
    "ropa.transfer": "data pasien tersimpan di server luar negeri",
    "notice.informasi": "hal yang perlu diberitahukan saat pasien mendaftar",
    "notice.akses": "pasien ingin melihat salinan rekam datanya",
    "notice.hapus": "pasien meminta datanya dihapus",
    "notice.tarik": "pasien menarik izin pemakaian data",
    "consent.syarat": "formulir izin pasien yang dianggap sah",
    "consent.bukti": "bukti bahwa pasien setuju",
    "consent.anak": "pendaftaran pasien anak oleh orang tua",
    "vendor.perjanjian": "isi kontrak dengan penyedia aplikasi rekam medis",
    "vendor.sub": "penyedia aplikasi memakai subkontraktor",
    "vendor.kewajiban": "kewajiban vendor terhadap klinik",
    "vendor.insiden": "vendor kebobolan data pasien",
    "breach.notif": "data pasien bocor siapa yang harus diberi tahu",
    "breach.dokumentasi": "catatan kejadian insiden data",
    "breach.kebijakan": "aturan internal menangani insiden data",
    "dpia.wajib": "penilaian risiko karena mengolah data kesehatan",
    "dpia.isi": "isi laporan penilaian risiko sebelum sistem baru dipakai",
    "dpia.konsultasi": "bertanya ke lembaga soal hasil penilaian risiko",
    "security.langkah": "langkah keamanan komputer dan akun staf",
    "security.ppdp": "petugas khusus perlindungan data",
}
