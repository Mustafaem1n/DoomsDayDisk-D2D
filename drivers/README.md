# drivers/ — Donanım sürücü katmanı

**Aşama:** 1 (sahte sürümler) · D1–D2 (gerçek sürümler, bütçeye bağlı)
**İlke:** Donanım bir "sürücü katmanı"dır. Uygulama donanımı hiç tanımaz; yalnızca
[base.py](base.py)'deki arayüzleri bilir. Hangi sürümün çalışacağını `HW_MODE` seçer.

```
drivers/
├── base.py            # Arayüzler: GPSSurucu, GucSurucu, TusSurucu + veri tipleri
├── __init__.py        # surucu_al("gps") → HW_MODE'a göre sim/ veya pi/ yükler
├── gps/     sim/ pi/  # gpsfake ↔ gpsd (u-blox M10)
├── guc/     sim/ pi/  # sahte senaryolar ↔ ESP32-C3 + INA226
└── tuslar/  sim/ pi/  # klavye kısayolları ↔ ESP32-C3 + 4 ışıklı buton
```

## Nasıl kullanılır

```python
from drivers import surucu_al
konum = surucu_al("gps").konum()          # Konum(enlem=39.92, boylam=32.85, ...)
guc   = surucu_al("guc").durum()          # GucDurumu(kaynak="adaptor", ...)
```

Sanal cihazda senaryo değiştirmek (yalnızca `HW_MODE=sim`):

```bash
curl -X POST http://localhost/api/sim/guc/kablo_cekildi     # kablo çekildi, 15 sn geri sayım
curl -X POST http://localhost/api/sim/guc/adaptor
curl -X POST "http://localhost/api/sim/gps?enlem=41.0082&boylam=28.9784"   # İstanbul
curl -X POST "http://localhost/api/sim/tus/wifi?uzun=true"  # Wi-Fi tuşuna 3 sn bas
```

## Kurallar

1. `sim/` ve `pi/` **aynı metotları, aynı tiplerle** döndürür. Yeni alan gerekiyorsa önce `base.py`'ye ekle.
2. `app/` içinden `drivers.gps.sim` gibi doğrudan içe aktarma **yapma**. Hep `surucu_al()` kullan.
3. Sahte sürümler yalnızca test/demo kolaylıkları (`ayarla`, `bas`) ekleyebilir; uygulama bunlara `HW_MODE=sim` kontrolüyle erişir.
4. **Güç:** cihazda pil yok. "Pil yüzdesi" gibi kavramlar kullanma. Kaynak türü + giriş gerilimi + kablo durumu.

## Yapılacaklar

### Aşama 1 (sim)
- [x] Arayüzler ve seçici (`base.py`, `__init__.py`)
- [x] `gps/sim`: sabit konum (SIM_KONUM)
- [ ] `gps/sim`: gpsfake + kayıtlı NMEA ile gerçekçi konum akışı (bkz. [gps/sim/kayitlar/](gps/sim/kayitlar/))
- [x] `guc/sim`: adaptör / powerbank / kablo çekildi senaryoları
- [ ] Kablo çekildi → arayüzde "15 sn içinde kapanıyor" uyarısı
- [x] `tuslar/sim`: Güç, Wi-Fi, Konum, Ana sayfa (klavye kısayolu → API)
- [ ] Tuş olaylarının arayüze iletilmesi (WebSocket veya SSE ile `/api/olaylar`)

### D1–D2 (pi)
- [ ] `gps/pi`: gpsd istemcisi (u-blox M10)
- [ ] `guc/pi`: ESP32 UART okuyucu, INA226 akım/gerilim, güvenli kapanma
- [ ] `tuslar/pi`: UART tuş olayları + LED komutları
- [ ] Kabul: kablo çekilince **10/10 güvenli kapanma**
- [ ] INA226 ile **soru başına enerji** ölçümü (eval/'e bağlanır)

Protokol: [firmware/PROTOKOL.md](../firmware/PROTOKOL.md)
