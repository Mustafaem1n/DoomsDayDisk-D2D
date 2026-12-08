"""Hayattayım — Aşama 3

Kayıt alanları: ad soyad, kısa mesaj (≤ 280 karakter), toplanma alanı, kayıt zamanı.
KVKK kuralları:
  - T.C. kimlik no, telefon, kesin konum TUTULMAZ.
  - Arama yalnızca TAM ad soyadla (kısmi arama / listeleme yok).
  - Kayıt anında kullanıcıya bir silme kodu verilir; kodla silinebilir.
  - 30 gün sonra otomatik silinir (başlangıçta ve günde bir temizlik).
Veritabanı: data/hayattayim.sqlite (git dışı).

Wi-Fi herkese açık moddayken arayüzde öne çıkar.
İleride (Aşama 5, ekstra): internet bulununca merkezi sunucuya gönderme.

API taslağı:
  POST   /api/hayattayim            -> {silme_kodu}
  GET    /api/hayattayim?ad=Ad+Soyad
  DELETE /api/hayattayim/{silme_kodu}
"""
