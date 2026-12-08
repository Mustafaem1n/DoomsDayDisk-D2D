"""Sürücü arayüzleri.

Uygulama (app/) yalnızca bu sınıfları tanır. Her sürücünün iki sürümü vardır:
  drivers/<ad>/sim/  -> bilgisayarda / Docker'da sahte sürüm   (HW_MODE=sim)
  drivers/<ad>/pi/   -> Raspberry Pi 5 üzerinde gerçek sürüm    (HW_MODE=pi)
İki sürüm aynı metotları aynı tiplerle döndürmek ZORUNDADIR.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Optional


# ---------------------------------------------------------------- GPS
@dataclass
class Konum:
    enlem: Optional[float]
    boylam: Optional[float]
    dogruluk_m: Optional[float] = None
    uydu_sayisi: int = 0
    sabit: bool = False          # True: geçerli konum alındı (fix)
    kaynak: str = "sim"          # sim | gpsd


class GPSSurucu(ABC):
    @abstractmethod
    def konum(self) -> Konum:
        """Son bilinen konumu döndür. Konum yoksa sabit=False."""


# ---------------------------------------------------------------- Güç
# Not: cihazda dahili pil YOK (Taslak 2 kararı). Güç kaynağı USB-C PD adaptör
# ya da powerbank'tir. Kablo çekilince süperkapasitör ~15 sn güvenli kapanma sağlar.
@dataclass
class GucDurumu:
    kaynak: str                  # adaptor | powerbank | yok
    giris_gerilimi_v: float      # PD tetikleyici sonrası (hedef 9 V)
    akim_a: Optional[float]      # INA226 ölçümü; sim'de tahmini
    kablo_bagli: bool
    kapanmaya_kalan_sn: Optional[int] = None   # kablo çekildiyse geri sayım


class GucSurucu(ABC):
    @abstractmethod
    def durum(self) -> GucDurumu:
        ...


# ---------------------------------------------------------------- Tuşlar
TUSLAR = ("guc", "wifi", "konum", "ana_sayfa")
OLAYLAR = ("bas", "uzun_bas")    # uzun_bas = 3 sn basılı tutma


@dataclass
class TusOlayi:
    tus: str                     # TUSLAR içinden
    olay: str                    # OLAYLAR içinden


class TusSurucu(ABC):
    def __init__(self) -> None:
        self._dinleyiciler: list[Callable[[TusOlayi], None]] = []

    def dinle(self, geri_cagir: Callable[[TusOlayi], None]) -> None:
        self._dinleyiciler.append(geri_cagir)

    def _yayinla(self, olay: TusOlayi) -> None:
        for f in self._dinleyiciler:
            f(olay)

    @abstractmethod
    def isik(self, tus: str, durum: str) -> None:
        """Tuş ışığını ayarla. durum: acik | kapali | yanip_son"""
