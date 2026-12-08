"""İlaç rehberi — Aşama 3

Kaynak: yalnızca TİTCK kısa ürün bilgisi (KÜB) ve kullanma talimatı (KT). (Risk R7)
Kapsam: ~200 ilaç, content/ilaclar/*.yaml

KESİN KURAL: DOZ BİLGİSİ YOK.

Arama: ticari ad, etken madde, halk dili ("parol" → parasetamol, "ağrı kesici").
API taslağı:
  GET /api/ilaclar?q=parol -> [{ticari_ad, etken_madde, ne_icin, uyarilar}]
"""
