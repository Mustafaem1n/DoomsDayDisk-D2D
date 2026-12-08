"""Sürücü seçici.

Kullanım (app içinden):
    from drivers import surucu_al
    gps = surucu_al("gps")
    print(gps.konum())

HW_MODE ortam değişkeni hangi sürümün yükleneceğini seçer: sim | pi
"""
from __future__ import annotations

import importlib
import os
from functools import lru_cache

GECERLI = ("gps", "guc", "tuslar")


def hw_mode() -> str:
    return os.getenv("HW_MODE", "sim")


@lru_cache(maxsize=None)
def surucu_al(ad: str):
    if ad not in GECERLI:
        raise ValueError(f"Bilinmeyen sürücü: {ad}. Geçerli: {GECERLI}")
    modul = importlib.import_module(f"drivers.{ad}.{hw_mode()}")
    return modul.Surucu()
