"""Gerçek güç: ESP32-C3 + INA226, Pi'ye UART üzerinden satır başına bir JSON gönderir.
(Donanım aşaması D2, protokol: firmware/PROTOKOL.md)

Yapılacak: /dev/ttyAMA0 (115200) dinle, {"t":"guc",...} satırlarını GucDurumu'na çevir,
{"t":"kapanma_uyarisi"} gelince uygulamaya bildir ve `systemctl poweroff` sürecini başlat.
"""
from drivers.base import GucDurumu, GucSurucu


class Surucu(GucSurucu):
    def durum(self) -> GucDurumu:
        raise NotImplementedError("D2: ESP32 UART okuyucu yazılacak")
