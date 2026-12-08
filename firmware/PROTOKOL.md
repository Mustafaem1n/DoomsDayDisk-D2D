# ESP32-C3 ↔ Raspberry Pi UART protokolü (taslak)

- Fiziksel: UART, 115200 baud, 8N1, 3,3 V seviyesi. Pi tarafı `/dev/ttyAMA0`.
- Her mesaj **tek satır JSON + `\n`**. Alan `t` mesaj türüdür.
- Bilinmeyen `t` sessizce yok sayılır (ileriye uyumluluk).

## ESP32 → Pi

| t | Örnek | Ne zaman |
|---|---|---|
| `merhaba` | `{"t":"merhaba","surum":"0.1.0"}` | Açılışta |
| `tus` | `{"t":"tus","ad":"wifi","olay":"uzun_bas"}` | Butona basılınca. `ad`: guc, wifi, konum, ana_sayfa · `olay`: bas, uzun_bas (3 sn) |
| `guc` | `{"t":"guc","v_in":9.02,"a":0.71,"w":6.4,"kaynak":"pd"}` | Saniyede 1 |
| `kapanma_uyarisi` | `{"t":"kapanma_uyarisi","sn_kaldi":15}` | Giriş gerilimi düşünce (kablo çekildi) |
| `enerji` | `{"t":"enerji","id":"q042","wh":0.0123}` | Pi'nin `olcum_bitir` isteğine cevap |

## Pi → ESP32

| t | Örnek | Ne işe yarar |
|---|---|---|
| `led` | `{"t":"led","ad":"wifi","durum":"yanip_son"}` | `durum`: acik, kapali, yanip_son |
| `olcum_basla` | `{"t":"olcum_basla","id":"q042"}` | Soru başına enerji ölçümünü başlat |
| `olcum_bitir` | `{"t":"olcum_bitir","id":"q042"}` | Ölçümü bitir, `enerji` mesajı döner |
| `kapandim` | `{"t":"kapandim"}` | Pi kapanmaya hazır. ESP32 birkaç sn sonra gücü keser |

## Güvenli kapanma akışı

```
Kablo çekildi → ESP32: kapanma_uyarisi (15) → Pi: arayüzde uyarı + systemctl poweroff
→ Pi kapanmadan hemen önce: kapandim → ESP32: 2 sn bekle, gücü kes
Kapandim gelmezse: süperkapasitör bitene kadar bekle (zorunlu kesinti, günlüğe yaz)
```
