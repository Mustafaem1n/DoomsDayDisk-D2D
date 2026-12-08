"""Kart servisi — Aşama 1

Görev: content/kartlar/**/*.md dosyalarını okuyup (YAML başlık + Markdown gövde)
bellekte / SQLite'ta tutmak ve API ile sunmak.

API taslağı:
  GET /api/kartlar?kategori=ilk_yardim   -> [{id, baslik, kategori, hayati, durum}]
  GET /api/kartlar/{id}                  -> başlık alanları + HTML gövde

Kurallar:
  - durum != "onayli" olan HAYATİ kartlar arayüzde "TASLAK — kontrol edilmedi" bandıyla gösterilir.
  - Format: content/KART_FORMATI.md
"""
