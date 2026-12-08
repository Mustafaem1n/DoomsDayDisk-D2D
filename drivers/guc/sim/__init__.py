"""Sahte güç servisi. GUC_SENARYO: adaptor | powerbank | kablo_cekildi

Not: "pil" yok. Bu servis giriş gerilimini, kaynak türünü ve kablo çekilme
olayını taklit eder (Yol haritası Bölüm 4 kararı).
"""
import os
import time

from drivers.base import GucDurumu, GucSurucu

SUPERKAP_SN = 15

SENARYOLAR = {
    "adaptor":   dict(kaynak="adaptor",   giris_gerilimi_v=9.0, akim_a=0.72, kablo_bagli=True),
    "powerbank": dict(kaynak="powerbank", giris_gerilimi_v=9.0, akim_a=0.72, kablo_bagli=True),
    "kablo_cekildi": dict(kaynak="yok",   giris_gerilimi_v=0.0, akim_a=None, kablo_bagli=False),
}


class Surucu(GucSurucu):
    def __init__(self) -> None:
        self.ayarla(os.getenv("GUC_SENARYO", "adaptor"))

    def ayarla(self, senaryo: str) -> None:
        if senaryo not in SENARYOLAR:
            raise ValueError(f"Bilinmeyen senaryo: {senaryo}. Geçerli: {list(SENARYOLAR)}")
        self.senaryo = senaryo
        self._cekilme_ani = time.monotonic() if senaryo == "kablo_cekildi" else None

    def durum(self) -> GucDurumu:
        d = GucDurumu(**SENARYOLAR[self.senaryo])
        if self._cekilme_ani is not None:
            gecen = int(time.monotonic() - self._cekilme_ani)
            d.kapanmaya_kalan_sn = max(0, SUPERKAP_SN - gecen)
        return d
