"""Gerçek GPS: u-blox M10 GNSS -> gpsd -> bu sürücü. (Donanım aşaması D2)

Yapılacak: gpsd'ye 127.0.0.1:2947 üzerinden bağlan (ör. `gps` veya `gpsdclient`
paketi), TPV mesajlarından enlem/boylam/eph, SKY mesajlarından uydu sayısını oku.
"""
from drivers.base import GPSSurucu, Konum


class Surucu(GPSSurucu):
    def konum(self) -> Konum:
        raise NotImplementedError("D2: gpsd istemcisi yazılacak")
