# eval/ — Akademik çekirdek: ölçüm

**Aşama:** 2 (test seti + ilk ölçüm) · 4 (tam ölçüm) · D1 (gerçek kartta tekrar)
**Soru (Açık soru 1, öneri C):** Arama, dil modeli ve ikisi birlikte — doğruluk, süre, enerji karşılaştırması.

```
eval/
├── komutlar.csv   # 100 Türkçe komut + beklenen cevap (şu an 8 örnek)
├── olcum.py       # Ölçüm betiği (yalnızca standart kütüphane)
└── sonuclar/      # Her çalıştırmanın CSV'si (git dışı; özet tablolar docs/rapor/'a)
```

## komutlar.csv sütunları

| Sütun | Açıklama |
|---|---|
| `id` | q001 … q100 |
| `komut` | Kullanıcının yazacağı gibi: küçük harf, yazım hatalı, kesme işaretsiz örnekler de olsun |
| `beklenen` | Doğru cevap: kart id'si (`ilk_yardim/ciddi-kanama`), `niyet:rota`, `ilac:parasetamol` |
| `tur` | kart / niyet / ilac / wiki |
| `hayati` | 1 ise: dil modeli cevabı **kabul edilmez**, yalnızca kart açılmalı |
| `not` | Neyi test ettiği (yazım hatası, eş anlamlı, halk dili…) |

### 100 komutun önerilen dağılımı
- 30 ilk yardım (farklı söyleyişler, panik dili: "kan durmuyo")
- 20 hayatta kalma, 15 tamir
- 15 harita/rota niyeti
- 10 ilaç (ticari ad, halk dili)
- 10 rehberde olmayan (Wikipedia'ya düşmeli ya da "bilmiyorum" demeli)

Komutları **iki kişi ayrı ayrı** yazsın, sonra birleştirin. Kart yazan kişi kendi kartlarının komutlarını yazmasın (yanlılık).

## Nasıl çalıştırılır

```bash
make up                                     # sanal cihaz açık olmalı
python3 eval/olcum.py --model qwen2.5-1.5b  # 3 yöntem × tüm komutlar
python3 eval/olcum.py --yontem arama        # yalnızca arama
```

## Ölçüm matrisi (Aşama 4)
**100 komut × 3 yöntem × 3–4 model.** Ölçütler: ilk sırada doğru, ilk 3'te doğru, medyan ve p95 süre,
hayati sorularda dil modeli cevabı sızdı mı (0 olmalı), enerji (yalnızca donanımla).

## Önemli
- Docker'daki süreler **"geliştirme ortamı"** diye etiketlenir (`--ortam gelistirme`). Gerçek kart gelince `--ortam pi` ile tekrarla (Risk R2).
- Enerji donanımsız ölçülemez. Donanım gelmezse raporda "donanımla ölçülecek" diye ayrılır (Açık soru 7).
- Ölçümden önce makinede ağır iş çalıştırmayın; her ölçümü en az 2 kez tekrarlayın.

## Yapılacaklar
- [x] Betik iskeleti ve örnek komutlar
- [ ] 100 komutu tamamla (Aşama 2)
- [ ] `app/services/asistan.py` uç noktası hazır olunca ilk ölçüm (Aşama 2 çıktısı)
- [ ] p95 süre ve "hayati sızıntı" sayacını ekle
- [ ] Tam ölçüm ve tablolar → `docs/rapor/` (Aşama 4)
