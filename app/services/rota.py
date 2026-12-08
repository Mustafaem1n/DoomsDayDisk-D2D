"""Rota — Aşama 2

Görev: Valhalla servisine (docker compose: valhalla:8002) araç ve yaya rotası sormak.

API taslağı:
  GET /api/rota?hedef_enlem=..&hedef_boylam=..&tur=auto|pedestrian
  -> {mesafe_km, sure_dk, geometri (polyline), adimlar[]}

Yer adı çözme ("ankara'ya nasıl giderim"): OSM'den il/ilçe merkezleri tablosu (SQLite)
ile basit eşleşme yeterli; tam geocoder gerekmez.

Kabul: "ankara'ya nasıl giderim" çalışıyor.
"""
