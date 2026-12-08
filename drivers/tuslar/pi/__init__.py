"""Gerçek tuşlar: 4 IP67 ışıklı buton ESP32-C3'e bağlı. ESP32 basmaları UART'tan
{"t":"tus","ad":"wifi","olay":"uzun_bas"} olarak gönderir; ışık komutları
{"t":"led","ad":"wifi","durum":"yanip_son"} olarak geri yazılır. (D2)
"""
from drivers.base import TusSurucu


class Surucu(TusSurucu):
    def isik(self, tus: str, durum: str) -> None:
        raise NotImplementedError("D2: UART üzerinden LED komutu yazılacak")
