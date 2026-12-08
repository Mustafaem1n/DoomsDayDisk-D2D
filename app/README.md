# app/ — Arka uç ve arayüz

**Aşama:** 0 → 4 · **Teknoloji:** Python 3.12, FastAPI, SQLite, tek web uygulaması

```
app/
├── main.py           # Uygulama girişi: /api/saglik, /api/durum, /api/sim/*, statik arayüz
├── requirements.txt  # Python bağımlılıkları
├── services/         # Arama, asistan, harita, rota, kartlar, ilaçlar, wikipedia, hayattayım
├── web/
│   ├── basit/        # Cihaz ekranı (Basit mod)
│   └── tam/          # Telefon (Tam mod)
└── tests/            # pytest testleri (make test)
```

## Nasıl çalıştırılır

```bash
make up                         # Docker ile → http://localhost
make test                       # testler
```

Şu an çalışan uç noktalar:

| Yol | Açıklama |
|---|---|
| `GET /api/saglik` | Sunucu ayakta mı, hangi HW_MODE |
| `GET /api/durum` | Konum + güç durumu (sürücülerden) |
| `POST /api/sim/guc/{adaptor\|powerbank\|kablo_cekildi}` | Sahte güç senaryosu |
| `POST /api/sim/gps?enlem=..&boylam=..` | Sahte konumu değiştir |
| `POST /api/sim/tus/{guc\|wifi\|konum\|ana_sayfa}?uzun=true` | Sahte tuş basma |
| `/` ve `/basit/` | Tam mod ve basit mod arayüzleri |
| `/docs` | Otomatik API belgesi |

## Kurallar

- Donanıma **yalnızca** `drivers.surucu_al()` ile eriş.
- `/api/sim/*` uçları `HW_MODE=pi` iken 404 döner. Gerçek cihazda sahte senaryo olmaz.
- Hayati konularda (ilk yardım, ilaç, mantar, bitki) dil modeli cevabı **gösterilmez**, yalnızca onaylı kart.
- Ortam değişkenleri: [../.env.example](../.env.example)

## Yapılacaklar (özet, ayrıntı servis dosyalarında)

- [x] **Aşama 0:** Boş FastAPI ayağa kalkıyor
- [ ] **Aşama 1:** kartlar + arama servisleri, basit/tam mod kart akışı
- [ ] **Aşama 2:** harita, rota, asistan
- [ ] **Aşama 3:** ilaçlar, wikipedia, hayattayım, Wi-Fi tuşu davranışı (şifreli / herkese açık, 3 sn + onay)
- [ ] **Aşama 4:** hata düzeltme, erişilebilirlik
