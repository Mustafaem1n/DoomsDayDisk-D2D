"""Sahte tuşlar. Basit mod sayfasındaki klavye kısayolları /api/sim/tus/<ad>
uç noktasına istek atar, o da buradaki bas() metodunu çağırır.

Kısayollar (app/web/basit/index.html):  G=güç  W=wifi  K=konum  H=ana sayfa
Shift ile basmak = uzun basma (3 sn).
"""
from drivers.base import OLAYLAR, TUSLAR, TusOlayi, TusSurucu


class Surucu(TusSurucu):
    def __init__(self) -> None:
        super().__init__()
        self.isiklar = {t: "kapali" for t in TUSLAR}

    def bas(self, tus: str, olay: str = "bas") -> TusOlayi:
        if tus not in TUSLAR or olay not in OLAYLAR:
            raise ValueError(f"Geçersiz tuş/olay: {tus}/{olay}")
        o = TusOlayi(tus, olay)
        self._yayinla(o)
        return o

    def isik(self, tus: str, durum: str) -> None:
        self.isiklar[tus] = durum
