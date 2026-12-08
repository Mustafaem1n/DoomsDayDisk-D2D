#!/usr/bin/env python3
"""100 komutluk ölçüm betiği (Aşama 2'de ilk sürüm, Aşama 4'te tam ölçüm).

Her komut × her yöntem için asistana sorar, şunları kaydeder:
  - ilk sırada doğru mu (top1), ilk 3'te doğru mu (top3)
  - cevap süresi (ms)
  - (D2'de) enerji (Wh) — INA226 ile, donanım gelirse

Kullanım (sanal cihaz açıkken):
  python3 eval/olcum.py --adres http://localhost
  python3 eval/olcum.py --yontem arama hibrit --model qwen2.5-1.5b

Beklenen API (app/services/asistan.py):
  POST /api/asistan {"soru","yontem"} -> {"sonuclar":[{"id":...}, ...], "sure_ms":...}
Yalnızca standart kütüphane kullanır.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import time
import urllib.request
from datetime import datetime
from pathlib import Path

KLASOR = Path(__file__).parent


def sor(adres: str, soru: str, yontem: str) -> tuple[list[str], float]:
    govde = json.dumps({"soru": soru, "yontem": yontem}).encode()
    istek = urllib.request.Request(f"{adres}/api/asistan", data=govde,
                                   headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(istek, timeout=120) as r:
        cevap = json.load(r)
    sure = (time.perf_counter() - t0) * 1000
    return [s.get("id") for s in cevap.get("sonuclar", [])], sure


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--adres", default="http://localhost")
    p.add_argument("--yontem", nargs="+", default=["arama", "llm", "hibrit"])
    p.add_argument("--model", default="varsayilan", help="Sonuç dosyasına yazılacak model adı")
    p.add_argument("--ortam", default="gelistirme", help="gelistirme | pi  (Risk R2: etiketleyin!)")
    a = p.parse_args()

    komutlar = list(csv.DictReader(open(KLASOR / "komutlar.csv", encoding="utf-8")))
    zaman = datetime.now().strftime("%Y%m%d-%H%M")
    cikti = KLASOR / "sonuclar" / f"{zaman}_{a.ortam}_{a.model}.csv"
    satirlar = []

    for yontem in a.yontem:
        for k in komutlar:
            try:
                ids, sure = sor(a.adres, k["komut"], yontem)
                hata = ""
            except Exception as e:  # uç nokta henüz yoksa da devam et
                ids, sure, hata = [], float("nan"), str(e)
            satirlar.append({
                "id": k["id"], "yontem": yontem, "model": a.model, "ortam": a.ortam,
                "top1": int(ids[:1] == [k["beklenen"]]),
                "top3": int(k["beklenen"] in ids[:3]),
                "sure_ms": round(sure, 1), "hata": hata,
            })

    with open(cikti, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=satirlar[0].keys())
        w.writeheader()
        w.writerows(satirlar)

    print(f"\nSonuç: {cikti}\n")
    print(f"{'yöntem':<8} {'top1':>6} {'top3':>6} {'medyan ms':>10} {'hata':>5}")
    for yontem in a.yontem:
        s = [r for r in satirlar if r["yontem"] == yontem]
        sureler = [r["sure_ms"] for r in s if not r["hata"]]
        print(f"{yontem:<8} {sum(r['top1'] for r in s)/len(s):>6.0%} "
              f"{sum(r['top3'] for r in s)/len(s):>6.0%} "
              f"{statistics.median(sureler) if sureler else float('nan'):>10.0f} "
              f"{sum(1 for r in s if r['hata']):>5}")


if __name__ == "__main__":
    main()
