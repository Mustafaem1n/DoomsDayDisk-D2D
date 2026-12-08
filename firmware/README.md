# firmware/ — ESP32-C3 kontrol kartı

**Aşama:** D2 (donanım hattı, bütçeye bağlı) · **Şu an:** yalnızca protokol tasarımı
**Teknoloji:** ESP-IDF (C), ESP32-C3, Pi ile UART (115200 baud), satır başına bir JSON

## Görevleri
- 4 IP67 ışıklı buton: **Güç, Wi-Fi, Konum, Ana sayfa** (kısa basma / 3 sn uzun basma)
- Buton ışıkları (Pi'den gelen komutla)
- Giriş gerilimi izleme + **INA226** ile akım/gerilim/güç ölçümü
- **Güvenli kapanma:** kablo çekilince Pi'ye haber ver, süperkapasitör (≥15 sn) bitmeden Pi'nin kapanmasını bekle, sonra gücü kes

## Güç zinciri (tasarım, Aşama 3'te şema çizilecek → docs/semalar/)
```
USB-C PD tetikleyici (9 V) → sigorta + ters akım koruması → süperkapasitör (≥15 sn)
→ 5,1 V 5 A dönüştürücü → Raspberry Pi 5
                     └── INA226 ölçüm ── ESP32-C3 ── UART ── Pi
```

## Protokol
Ayrıntı: [PROTOKOL.md](PROTOKOL.md). Pi tarafı: `drivers/guc/pi`, `drivers/tuslar/pi`.

## Başlarken (donanım gelince)
```bash
# ESP-IDF kurulumu: https://docs.espressif.com/projects/esp-idf/ (ESP32-C3 için "Get Started")
idf.py create-project kontrol_karti
cd kontrol_karti && idf.py set-target esp32c3
idf.py build flash monitor
```

## Donanımsız da yapılabilecekler
- [ ] Protokolü kesinleştir (PROTOKOL.md)
- [ ] Pi tarafını sahte bir seri portla test et: `socat -d -d pty,raw,echo=0 pty,raw,echo=0` iki sanal port açar; birine Python ile ESP32 gibi JSON yaz, diğerini `drivers/guc/pi` okusun
- [ ] Wokwi simülatöründe (wokwi.com, ESP32-C3 destekli) buton + LED kodunu dene

## Kabul (D2)
- [ ] Powerbank'le çalışıyor
- [ ] Kablo çekilince **10/10 güvenli kapanma**
- [ ] Soru başına enerji ölçümü (eval/ ile birlikte)
