"""Türkçe arama — Aşama 1

Görev: kartlar, ilaçlar, bitki/mantar sayfaları üzerinde SQLite FTS5 araması.

Türkçe toleransları:
  - Karakter katlama: ı→i, İ→i, ş→s, ğ→g, ü→u, ö→o, ç→c (hem dizinde hem sorguda)
  - Kök/ek toleransı: önek araması ("kanam*") ya da basit ek kırpma (-lar, -ler, -da, -dan...)
  - Yazım hatası: "hastahane" → "hastane" (rapidfuzz ile sözlüğe en yakın kelime)
  - Eş anlamlılar: content/sozluk/es_anlamlilar.yaml ("acil" → hastane)

API taslağı:
  GET /api/arama?q=kanama  -> [{id, baslik, tur, skor}]

Kabul (Aşama 1 çıktısı): "kanama" araması "Ciddi kanama" kartını İLK sırada gösteriyor.
"""
