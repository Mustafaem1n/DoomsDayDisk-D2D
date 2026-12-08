"""Sahte GPS. Şimdilik SIM_KONUM ortam değişkenindeki sabit konumu döndürür.

Aşama 1 hedefi: gpsfake ile kayıtlı NMEA dosyasını (kayitlar/*.nmea) oynatıp gpsd
istemcisi üzerinden okumak. O zaman pi/ sürümüyle neredeyse aynı kod olur.
"""
import os

from drivers.base import GPSSurucu, Konum


class Surucu(GPSSurucu):
    def __init__(self) -> None:
        enlem, boylam = os.getenv("SIM_KONUM", "39.9208,32.8541").split(",")
        self._konum = Konum(float(enlem), float(boylam), dogruluk_m=5.0,
                            uydu_sayisi=9, sabit=True, kaynak="sim")

    def konum(self) -> Konum:
        return self._konum

    # Yalnızca sim: test/demoda konumu değiştirmek için
    def ayarla(self, enlem: float, boylam: float) -> None:
        self._konum.enlem, self._konum.boylam = enlem, boylam
