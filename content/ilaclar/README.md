# İlaç rehberi (~200 ilaç, Aşama 3)

**Kaynak:** yalnızca TİTCK kısa ürün bilgisi (KÜB) ve kullanma talimatı (KT).
Türkilaçrehberi ve RxMediaPharma yalnızca kontrol/karşılaştırma için; metin kopyalanmaz (Risk R7).

## ⛔ Kesin kural: DOZ BİLGİSİ YOK
Dosyalarda "kaç mg", "günde kaç kez" gibi bilgi bulunmaz. Kullanıcı "kullanma talimatına ve
hekime/eczacıya danışın" yönlendirmesi görür.

## Dosya biçimi
Her ilaç (etken madde) bir YAML dosyası: `parasetamol.yaml`. Şablon: [_sablon.yaml](_sablon.yaml)

## Arama
- Ticari ad → etken madde ("parol" → parasetamol)
- Halk dili ("ağrı kesici", "ateş düşürücü", "mide ilacı")

## Yapılacaklar
- [ ] TİTCK kullanım şartlarını kontrol et (docs/LISANSLAR.md)
- [ ] Afette en çok gereken ~200 ilacın listesini çıkar (ağrı kesici, antibiyotik, tansiyon, şeker, astım, epilepsi...)
- [ ] Her biri için YAML doldur, `kontrol_eden` alanı için bir eczacı/hekim bul
