"""Clinic intake: the facts a clinic gives in the intake form. Never patient data."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Vendor(BaseModel):
    role: str = Field(description="What the vendor does, e.g. e-medical record app, lab, cloud backup")
    name: str
    storage_country: str = "Indonesia"
    has_agreement: bool = False


class ClinicIntake(BaseModel):
    clinic_name: str
    city: str
    clinic_type: str = "klinik pratama"
    staff_count: int
    branches: int = 0
    services: list[str] = []
    vendors: list[Vendor] = []
    whatsapp_reminders: bool = False
    marketing_messages: bool = False
    cctv: bool = False
    child_patients: bool = True
    national_insurance: bool = True
    data_contact: str = "belum ditunjuk"

    def summary(self) -> str:
        v = "; ".join(f"{x.role}: {x.name} (data di {x.storage_country}, perjanjian {'ada' if x.has_agreement else 'belum ada'})"
                      for x in self.vendors) or "tidak ada"
        flags = {"pengingat WhatsApp": self.whatsapp_reminders, "pesan promosi": self.marketing_messages,
                 "CCTV": self.cctv, "pasien anak": self.child_patients, "BPJS/JKN": self.national_insurance}
        return (f"{self.clinic_name}, {self.clinic_type} di {self.city}; {self.staff_count} staf, {self.branches} cabang. "
                f"Layanan: {', '.join(self.services) or '-'}. Vendor: {v}. "
                + ", ".join(f"{k}: {'ya' if on else 'tidak'}" for k, on in flags.items())
                + f". Narahubung data: {self.data_contact}.")
