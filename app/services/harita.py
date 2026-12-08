"""Harita ve acil noktalar — Aşama 2

Görev:
  - data/harita/turkiye.pmtiles dosyasını HTTP Range istekleriyle sunmak (MapLibre okur)
  - Acil noktalar katmanı (OSM etiketleri):
      hastane          amenity=hospital
      sağlık ocağı     amenity=clinic / healthcare=centre
      eczane           amenity=pharmacy
      polis/jandarma   amenity=police
      itfaiye          amenity=fire_station
      toplanma alanı   emergency=assembly_point (+ AFAD verisi, izin durumuna bakın)
      çeşme            amenity=drinking_water
  - "En yakın hastane": sürücüden (gps) konumu al, en yakın 5 noktayı mesafeyle döndür.

API taslağı:
  GET /api/acil-noktalar?tur=hastane&n=5  -> [{ad, enlem, boylam, mesafe_m}]

Kabul: "en yakın hastane" sahte GPS konumundan 5 hastane + "Yol tarifi" butonu.
"""
