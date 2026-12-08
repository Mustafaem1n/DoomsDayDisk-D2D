# content/ — İçerik

**Aşama:** 1 (ilk 30 kart) · 3 (ilaçlar, bitki/mantar, içerik kontrolü) · 4 (tamamlama)
**İlke:** Hayati içerikte uydurma yok. İlk yardım, ilaç, mantar ve bitki için asistan yalnızca
**kontrol edilmiş kartı** açar.

```
content/
├── KART_FORMATI.md          # Kart yazım standardı — önce bunu okuyun
├── kartlar/
│   ├── ilk_yardim/          # 10 kart (Aşama 1) — HAYATİ, hekim/eğitmen kontrolü şart
│   ├── hayatta_kalma/       # 10 kart (Aşama 1)
│   └── tamir/               # 10 kart (Aşama 1)
├── ilaclar/                 # ~200 ilaç, YAML (Aşama 3) — DOZ YOK
├── bitkiler_mantarlar/      # Benzeri zehirli türler yan yana (Aşama 3)
└── sozluk/
    └── es_anlamlilar.yaml   # Arama için eş anlamlılar ve yazım hataları
```

## Nasıl kullanılır

1. Yeni kart: ilgili klasördeki `_sablon.md`'yi kopyala → yeniden adlandır → doldur.
2. `durum: taslak` ile başla. Kaynak ekle. Kontrol edilince `onayli` yap ve `kontrol_eden` doldur.
3. Sanal cihaz açıkken kayıt anında görünür (klasör konteynere bağlı).
4. Yeni anahtar kelime/eş anlamlı → `sozluk/es_anlamlilar.yaml`.

## Yapılacaklar

### Aşama 0
- [ ] Kart formatını kararlaştır ([KART_FORMATI.md](KART_FORMATI.md)): başlık, uyarı kutusu, adımlar, kendine/başkasına, kaynak, kontrol eden
- [ ] İlk yardım kartlarını kontrol edecek kişiyi belirle (Açık soru 5)
- [ ] İlk 3 örnek kart: Ciddi kanama, CPR yetişkin, Ateş yakma (taslak dosyaları hazır)

### Aşama 1
- [ ] 10 ilk yardım + 10 hayatta kalma + 10 tamir = **30 kart**
- [ ] Eş anlamlılar sözlüğünü kartlarla birlikte büyüt

### Aşama 3
- [ ] ~200 ilaç (TİTCK KÜB/KT)
- [ ] Bitki ve mantar sayfaları (Commons fotoğrafları)
- [ ] İlk yardım kartlarını hekim/eğitmen kontrolüne gönder

## Lisans kuralları (bkz. [docs/LISANSLAR.md](../docs/LISANSLAR.md))

- Başka siteden **metin kopyalama yok**; kaynaktan okuyup kendi cümlenizle yazın, kaynağı belirtin.
- İlaç: yalnızca TİTCK belgeleri. Türkilaçrehberi / RxMediaPharma yalnızca karşılaştırma için (Risk R7).
- FM 21-76 (ABD ordusu hayatta kalma el kitabı) kamu malıdır; çeviride kaynak belirtin.
- iFixit içeriği ticari olmayan lisanslıdır: doğrudan almayın (Risk R9).
- Çizimler ekipçe yapılır ya da açık lisanslı olur.
