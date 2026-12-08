# docker/ — Sanal cihazın kutusu

**Aşama:** 0 (kurulum) · sonra her yeni servis eklendiğinde güncellenir
**Amaç:** Tüm yazılımı tek komutla (`make up`) ayağa kaldırmak. Aynı imajlar D1'de Pi 5'te de çalışacak.

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `Dockerfile` | `app` servisinin imajı (Python 3.12 + FastAPI). `app/`, `drivers/`, `content/` kopyalanır |
| `docker-compose.yml` | Servisleri, portları, ortam değişkenlerini ve CPU/bellek sınırını tanımlar |

## Nasıl kullanılır

```bash
make up        # derle + başlat (ön planda, günlükler ekranda)
make down      # durdur
make logs      # günlükleri izle
make shell     # konteynere gir
make test      # testleri konteynerde çalıştır
```

- Geliştirmede `app/`, `drivers/`, `content/`, `data/` konteynere **bağlanır (volume)**. Kodu kaydedince sunucu kendini yeniden başlatır; yeniden derlemeye gerek yok.
- Yeni bir Python paketi eklediysen (`app/requirements.txt`) → `make up` yeniden derler.

## Gereksinimler

- Docker Desktop / Colima / OrbStack (Apple Silicon sürümü)
- Diskte 15–40 GB boş yer (veriler indirildiğinde)
- Colima kullanıyorsan sanal makineye yeterli kaynak ver: `colima start --cpu 4 --memory 8 --disk 60`

## Yapılacaklar

- [ ] **Aşama 0:** Docker kur, `make up` ile `http://localhost` açılsın
- [ ] **Aşama 2:** `valhalla` ve `llm` servislerini aç (compose'daki yorumları kaldır, model adını yaz)
- [ ] **Aşama 3:** `kiwix` servisini aç
- [ ] **Aşama 2-3:** `app`'ten diğer servislere servis adıyla eriş (`http://valhalla:8002`, `http://llm:8081`, `http://kiwix:8080`)
- [ ] **D1:** Pi'de `HW_MODE=pi` ile aynı compose'u çalıştır. Gerekirse `docker-compose.pi.yml` ile yalnızca farkları (cihaz erişimi: `/dev/ttyAMA0`, gpsd soketi) ekle

## Önemli notlar

- `cpus: 4` ve `mem_limit: 8g` **yaklaşık** bir sınırdır. Mac çekirdekleri Pi'ninkinden hızlıdır. Burada ölçülen asistan hızı raporda "geliştirme ortamı" diye etiketlenmeli (Risk R2).
- Port 80 doluysa compose'daki `"80:8000"` satırını `"8000:8000"` yap ve `http://localhost:8000` kullan.
- Valhalla, Kiwix ve llama.cpp imaj adları/etiketleri değişebilir. Açmadan önce resmi sayfalarından güncel adı kontrol et.
