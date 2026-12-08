"""Kart çizimlerini (blueprint tarzı SVG) üretir.

Çalıştırma (kök klasörden):  python3 tools/gorsel_uret.py
Çıktı: content/kartlar/<kategori>/gorseller/<kart>/<anahtar>.svg

Anahtarlar:
  uyari                 → kartın uyarı kutusu
  adim-N                → "Hemen yap" bölümünün N. adımı
  <bolum>-N             → başka numaralı bölümün N. adımı (ör. kaynatamiyorsan-camasir-suyuyla-2)
  <bolum>               → madde işaretli bölümün tek çizimi (ör. disaridaysan)
<bolum>, bölüm başlığının küçük harfli, Türkçe karaktersiz, tireli halidir
(basit moddaki slug() ile aynı kural).

Kural: çizim yalnızca kartta yazanı gösterir; kartta olmayan bir yöntem çizilmez.
Kart metni değişirse ilgili çizim de gözden geçirilmeli.
"""
from __future__ import annotations

from pathlib import Path

KOK = Path(__file__).resolve().parent.parent / "content" / "kartlar"
W, H = 600, 340          # çizim alanı
HT = 384                 # toplam yükseklik: altta başlık şeridi

STIL = """<style>
.l{stroke:#e9f3ff;stroke-width:3.5;fill:none;stroke-linecap:round;stroke-linejoin:round}
.ls{stroke:#e9f3ff;stroke-width:2;fill:none;stroke-linecap:round;stroke-linejoin:round}
.k{stroke:#9cc9ff;stroke-width:2;fill:none;stroke-dasharray:7 7}
.f{fill:#0f3d6e}
.t{fill:#e9f3ff;font:700 19px system-ui,-apple-system,sans-serif;letter-spacing:.04em}
.tb{fill:#e9f3ff;font:800 30px system-ui,-apple-system,sans-serif}
.ts{fill:#bcd9ff;font:500 16px system-ui,-apple-system,sans-serif}
.a{fill:#ffb347;stroke:#ffd27a;stroke-width:2}
.su{stroke:#7fd3ff;stroke-width:3.5;fill:none;stroke-linecap:round}
.suf{fill:#7fd3ff;fill-opacity:.3}
.y{stroke:#ff5a52;stroke-width:10;fill:none;stroke-linecap:round}
.ok{stroke:#5fe08a;stroke-width:8;fill:none;stroke-linecap:round;stroke-linejoin:round}
.no{fill:#0f3d6e;stroke:#e9f3ff;stroke-width:2}
.nt{fill:#e9f3ff;font:800 18px system-ui,-apple-system,sans-serif}
.dm{fill:#d7e3ef;fill-opacity:.55}
</style>"""

TANIM = """<defs>
<pattern id="iz" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="rgba(255,255,255,.07)"/></pattern>
<pattern id="iz5" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M100 0H0V100" fill="none" stroke="rgba(255,255,255,.13)"/></pattern>
<marker id="ok" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#e9f3ff"/></marker>
</defs>"""


def svg(baslik: str, govde: str, aciklama: str) -> str:
    gen = len(baslik) * 9.6 + 24
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HT}" role="img" aria-label="{aciklama}">'
        f"<title>{aciklama}</title>{STIL}{TANIM}"
        f'<rect width="{W}" height="{HT}" fill="#0f3d6e"/><rect width="{W}" height="{HT}" fill="url(#iz)"/>'
        f'<rect width="{W}" height="{HT}" fill="url(#iz5)"/>'
        f"{govde}"
        f'<line x1="0" y1="{H + 2}" x2="{W}" y2="{H + 2}" stroke="#9cc9ff" stroke-width="1.5"/>'
        f'<rect x="{W - gen - 14}" y="{H + 8}" width="{gen}" height="30" class="f" stroke="#9cc9ff" stroke-width="1.5"/>'
        f'<text x="{W - gen - 2}" y="{H + 29}" class="ts">{baslik}</text></svg>'
    )


# ------------------------------------------------------------------ temel parçalar
def t(x, y, s, a="start", c="t"):
    return f'<text x="{x}" y="{y}" class="{c}" text-anchor="{a}">{s}</text>'


def cizgi(x1, y1, x2, y2, c="l"):
    return f'<line class="{c}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'


def ok(x1, y1, x2, y2, c="l", iki=False):
    bas = ' marker-start="url(#ok)"' if iki else ""
    return f'<line class="{c}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#ok)"{bas}/>'


def egri_ok(d, c="l"):
    return f'<path class="{c}" d="{d}" marker-end="url(#ok)"/>'


def yol(d, c="l"):
    return f'<path class="{c}" d="{d}"/>'


def daire(x, y, r, c="l"):
    return f'<circle class="{c}" cx="{x}" cy="{y}" r="{r}"/>'


def kutu(x, y, w, h, rx=0, c="l f"):
    return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'


def etiket(x1, y1, x2, y2, yazi, sol=False, c="t"):
    return (cizgi(x1, y1, x2, y2, "ls") + f'<circle cx="{x1}" cy="{y1}" r="4" fill="#e9f3ff"/>'
            + t(x2 + (-8 if sol else 8), y2 + 6, yazi, "end" if sol else "start", c))


def no(x, y, n):
    return f'<circle class="no" cx="{x}" cy="{y}" r="17"/>' + t(x, y + 6, n, "middle", "nt")


def yasak(x, y, r):
    d = r * 0.7071
    return daire(x, y, r, "y") + cizgi(x - d, y - d, x + d, y + d, "y")


def carpi(x, y, r=20):
    return cizgi(x - r, y - r, x + r, y + r, "y") + cizgi(x - r, y + r, x + r, y - r, "y")


def tik(x, y, s=1.0):
    return yol(f"M{x - 20 * s} {y} L{x - 6 * s} {y + 16 * s} L{x + 22 * s} {y - 18 * s}", "ok")


def alev(x, y, s=1.0):
    return (f'<path class="a" d="M{x} {y} C{x - 22 * s} {y - 8 * s} {x - 24 * s} {y - 38 * s} {x - 6 * s} {y - 62 * s} '
            f'C{x - 4 * s} {y - 44 * s} {x + 6 * s} {y - 40 * s} {x + 4 * s} {y - 70 * s} '
            f'C{x + 26 * s} {y - 46 * s} {x + 24 * s} {y - 10 * s} {x} {y}Z"/>')


def zemin(y, x1=20, x2=W - 20):
    tarama = "".join(cizgi(x, y + 4, x - 10, y + 14, "ls") for x in range(x1 + 10, x2, 20))
    return cizgi(x1, y, x2, y) + f'<g opacity=".5">{tarama}</g>'


def ruzgar(x, ys, yazi="RÜZGÂR"):
    return "".join(egri_ok(f"M{x} {y} q30 -12 60 0 t60 0") for y in ys) + (t(x, ys[0] - 22, yazi) if yazi else "")


def dalga(x, y, n=3, r0=18, yon=1):
    """ses dalgası yayları; yon=1 sağa"""
    return "".join(
        yol(f"M{x + yon * (r0 + i * 16) * 0.5} {y - (r0 + i * 16) * 0.85} "
            f"A{r0 + i * 16} {r0 + i * 16} 0 0 {1 if yon > 0 else 0} {x + yon * (r0 + i * 16) * 0.5} {y + (r0 + i * 16) * 0.85}", "ls")
        for i in range(n))


def duman(x, y, n=3, ara=30, boy=70):
    return "".join(yol(f"M{x + i * ara} {y} c-12 -{boy / 4} 12 -{boy / 4 * 1.4} 0 -{boy / 2} "
                       f"c-12 -{boy / 4} 12 -{boy / 4 * 1.4} 0 -{boy / 2}", "ls") for i in range(n))


def bulut(x, y, yazi=""):
    return (yol(f"M{x - 30} {y} c-16 -2 -18 -26 0 -28 c2 -22 34 -26 42 -8 c14 -12 38 -2 34 16 "
                f"c18 4 14 28 -4 28 z", "ls f") + (t(x + 10, y - 6, yazi, "middle") if yazi else ""))


def saat(x, y, r=40, akrep=(0, -0.5), yelkovan=(0.6, 0)):
    cent = "".join(cizgi(x + r * 0.82 * c, y + r * 0.82 * s, x + r * c, y + r * s, "ls")
                   for c, s in ((0, -1), (1, 0), (0, 1), (-1, 0)))
    return (daire(x, y, r, "l f") + cent + cizgi(x, y, x + r * akrep[0], y + r * akrep[1])
            + cizgi(x, y, x + r * yelkovan[0], y + r * yelkovan[1], "ls") + f'<circle cx="{x}" cy="{y}" r="4" fill="#e9f3ff"/>')


# ------------------------------------------------------------------ figürler
def kisi(x, y, s=1.0, kollar="asagi"):
    h = lambda v: y - v * s
    k = {"asagi": f"M{x - 26 * s} {h(80)} L{x} {h(118)} L{x + 26 * s} {h(80)}",
         "yukari": f"M{x - 30 * s} {h(160)} L{x} {h(118)} L{x + 30 * s} {h(160)}",
         "yan": f"M{x - 40 * s} {h(112)} L{x} {h(118)} L{x + 40 * s} {h(112)}"}[kollar]
    return (daire(x, h(146), 14 * s, "l f") + cizgi(x, h(132), x, h(68)) + yol(k)
            + yol(f"M{x - 20 * s} {y} L{x} {h(68)} L{x + 20 * s} {y}"))


def cok_kisi(x, y, s=1.0, kol="kapan", tut=None):
    """Çök-kapan-tut duruşu, yandan (yüz sağa). (x,y): dizlerin yere değdiği nokta.
    kol: "kapan" → kollar başın ve ensenin üstünde; "yere" → eller yerde.
    tut: (hx, hy) verilirse bir el o noktaya uzanıp tutar, öbür kol başı korur."""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    f = lambda pt: f"{pt[0]:.1f} {pt[1]:.1f}"
    diz, ayak, kalca, omuz = P(0, 4), P(-58, 4), P(-40, 50), P(26, 54)
    bas = P(46, 30)
    g = yol(f"M{f(P(-66, 14))} L{f(ayak)} L{f(diz)} L{f(kalca)}")                # ayak, kaval, uyluk
    g += yol(f"M{f(kalca)} C{f(P(-30, 96))} {f(P(14, 90))} {f(omuz)}")           # kambur sırt
    g += yol(f"M{f(omuz)} L{f(P(36, 40))}")                                       # boyun
    g += f'<circle class="l f" cx="{bas[0]:.1f}" cy="{bas[1]:.1f}" r="{15 * s:.1f}"/>'   # baş, dizlerin önünde, yere yakın
    if kol == "yere" and tut is None:
        g += yol(f"M{f(omuz)} L{f(P(18, 28))} L{f(P(28, 4))}")                    # el yerde, omzun altında
    else:
        g += yol(f"M{f(omuz)} Q{f(P(52, 64))} {f(P(62, 40))} L{f(P(34, 34))}")     # kol başın üstünden enseye
        g += f'<circle cx="{P(34, 34)[0]:.1f}" cy="{P(34, 34)[1]:.1f}" r="{5 * s:.1f}" fill="#e9f3ff"/>'
    if tut is not None:
        g += yol(f"M{f(P(20, 50))} L{f(P(40, 30))} L{tut[0]} {tut[1]}")           # öbür kol tutunuyor
        g += f'<circle cx="{tut[0]}" cy="{tut[1]}" r="{5 * s:.1f}" fill="#e9f3ff"/>'
    return g

def yatan(x, y, s=1.0):
    """yerde sırtüstü yatan kişi, yandan; baş solda, (x,y) zemin"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (f'<circle class="l f" cx="{x:.1f}" cy="{y - 15 * s:.1f}" r="{13 * s:.1f}"/>'
            + yol(f"M{P(14, 14)} L{P(92, 12)}")                                    # gövde
            + yol(f"M{P(92, 12)} L{P(160, 6)} M{P(92, 12)} L{P(158, 18)}")          # bacaklar
            + yol(f"M{P(28, 14)} L{P(70, 8)}"))                                     # kol gövdenin yanında

def agac(x, y, s=1.0, kuru=False):
    if kuru:
        return (cizgi(x, y, x, y - 120 * s) + yol(f"M{x} {y - 70 * s} L{x - 34 * s} {y - 110 * s} M{x} {y - 90 * s} "
                                                  f"L{x + 30 * s} {y - 130 * s} M{x - 20 * s} {y - 92 * s} L{x - 40 * s} {y - 96 * s}"))
    return cizgi(x, y, x, y - 60 * s) + daire(x, y - 100 * s, 44 * s, "l f")


def bina(x, y, w, h, hasar=False):
    g = kutu(x, y - h, w, h)
    for r in range(int(h // 50)):
        for c in range(int(w // 40)):
            g += kutu(x + 12 + c * 40, y - h + 14 + r * 50, 18, 24, 0, "ls")
    if hasar:
        g += yol(f"M{x + w * 0.6} {y - h} l-14 30 l18 22 l-16 34 l14 26", "l")
    return g


def direk(x, y, h=150):
    return cizgi(x, y, x, y - h) + cizgi(x - 24, y - h + 16, x + 24, y - h + 16) + yol(f"M{x + 24} {y - h + 16} q60 30 120 10", "ls")


def sise(x, y, s=1.0, dolu=True):
    """su şişesi; taban (x,y)"""
    g = yol(f"M{x - 22 * s} {y} V{y - 90 * s} Q{x - 22 * s} {y - 110 * s} {x - 8 * s} {y - 118 * s} V{y - 132 * s} "
            f"H{x + 8 * s} V{y - 118 * s} Q{x + 22 * s} {y - 110 * s} {x + 22 * s} {y - 90 * s} V{y} Z", "l f")
    if dolu:
        g += f'<rect class="suf" x="{x - 20 * s}" y="{y - 80 * s}" width="{40 * s}" height="{78 * s}"/>'
    return g


def bardak(x, y, s=1.0, bulanik=False):
    g = yol(f"M{x - 28 * s} {y - 80 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 28 * s} {y - 80 * s}", "l f")
    g += f'<path class="suf" d="M{x - 25 * s} {y - 56 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 25 * s} {y - 56 * s} Z"/>'
    if bulanik:
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y - dy * s}" r="2.5" fill="#c9a86a"/>'
                     for dx, dy in ((-10, 10), (6, 18), (-4, 30), (12, 8), (-14, 40), (8, 44), (0, 20)))
    return g


def tencere(x, y, s=1.0, kapak=False):
    g = kutu(x - 60 * s, y - 70 * s, 120 * s, 70 * s, 8) + cizgi(x - 78 * s, y - 60 * s, x - 60 * s, y - 60 * s) + cizgi(x + 60 * s, y - 60 * s, x + 78 * s, y - 60 * s)
    g += f'<rect class="suf" x="{x - 58 * s}" y="{y - 52 * s}" width="{116 * s}" height="{50 * s}"/>'
    if kapak:
        g += yol(f"M{x - 64 * s} {y - 72 * s} Q{x} {y - 100 * s} {x + 64 * s} {y - 72 * s} Z", "l f") + cizgi(x, y - 88 * s, x, y - 98 * s)
    return g


def telefon(x, y, s=1.0, yazi="112"):
    return (kutu(x - 34 * s, y - 120 * s, 68 * s, 120 * s, 10) + cizgi(x - 10 * s, y - 10 * s, x + 10 * s, y - 10 * s, "ls")
            + (t(x, y - 52 * s, yazi, "middle", "tb") if yazi else ""))


def duduk(x, y, s=1.0):
    return (yol(f"M{x - 50 * s} {y - 30 * s} H{x + 10 * s} A26 26 0 1 1 {x + 10 * s} {y + 10 * s} H{x - 50 * s} Z", "l f")
            + daire(x + 24 * s, y + 2 * s, 8 * s, "ls") + kutu(x - 38 * s, y - 30 * s, 14 * s, 10 * s, 0, "ls"))


def fener(x, y, s=1.0):
    return (kutu(x - 70 * s, y - 16 * s, 90 * s, 32 * s, 6) + yol(f"M{x + 20 * s} {y - 16 * s} L{x + 46 * s} {y - 28 * s} V{y + 28 * s} L{x + 20 * s} {y + 16 * s}", "l f")
            + kutu(x - 40 * s, y - 24 * s, 16 * s, 8 * s, 2, "ls"))


def canta(x, y, s=1.0):
    return (kutu(x - 50 * s, y - 110 * s, 100 * s, 110 * s, 18) + yol(f"M{x - 24 * s} {y - 110 * s} Q{x} {y - 140 * s} {x + 24 * s} {y - 110 * s}")
            + kutu(x - 32 * s, y - 60 * s, 64 * s, 40 * s, 8, "ls"))


def buzdolabi(x, y, w=110, h=200, dondurucu=True):
    g = kutu(x, y - h, w, h, 10)
    if dondurucu:
        g += cizgi(x, y - h * 0.68, x + w, y - h * 0.68)
        g += cizgi(x + w - 16, y - h + 20, x + w - 16, y - h * 0.68 - 16)
    g += cizgi(x + w - 16, y - h * 0.68 + 18, x + w - 16, y - h * 0.68 + 70)
    return g


def kaya(x, y, w=140, h=110):
    return yol(f"M{x} {y} Q{x + 6} {y - h * 0.9} {x + w * 0.45} {y - h} Q{x + w * 0.95} {y - h * 0.95} {x + w} {y}", "l f")


def bez(x1, y1, x2, y2):
    """süzme bezi (sarkık)"""
    return yol(f"M{x1} {y1} Q{(x1 + x2) / 2} {y2 + 40} {x2} {y2}", "l")


def odun_yigini(x, y):
    return "".join(daire(cx, cy, 15) + daire(cx, cy, 5, "ls") for cx, cy in
                   ((x, y - 15), (x + 32, y - 15), (x + 64, y - 15), (x + 16, y - 43), (x + 48, y - 43)))


def cadir_dal(x, ty, y, w):
    return "".join(cizgi(x + k * w, y, x - k * 14, ty) for k in (-1, -.5, 0, .5, 1))


def yumak(x, y, s=1.0):
    return yol(f"M{x - 34 * s} {y} c8 -18 20 -20 28 -6 c6 -16 22 -18 26 -2 c8 -12 22 -8 20 8 "
               f"M{x - 28 * s} {y - 6 * s} c10 -14 24 -10 30 0 c4 -10 18 -12 22 2", "ls")


def kor(x, y, n=5):
    return "".join(f'<ellipse class="ls" cx="{x + i * 30}" cy="{y + (4 if i % 2 else 0)}" rx="16" ry="7"/>' for i in range(n))


def iki_panel(sol, sag, sol_ok=False):
    """ortadan bölünmüş iki panel; sol/sag içerik, sol_ok=True ise sol ✓ sağ ✕"""
    g = cizgi(W / 2, 30, W / 2, H - 60, "k") + sol + sag
    g += (tik(150, 50) + carpi(450, 50)) if sol_ok else (carpi(150, 50) + tik(450, 50))
    return g


# ================================================================== KARTLAR
def ates_yakma():
    c = {}
    c["uyari"] = svg("UYARI · KAPALI ALAN",
                     yol("M150 290 L300 80 L450 290 Z") + yol("M270 290 L300 200 L330 290") + alev(300, 288, .7)
                     + bulut(352, 178, "CO") + yasak(300, 190, 140),
                     "Çadırın içinde yanan ateşin üstü çizilmiş; karbonmonoksit bulutu")
    c["adim-1"] = svg("ADIM 1 · YER SEÇ",
                      zemin(270) + ruzgar(30, [150, 195, 240]) + kaya(175, 270, 137, 112) + t(243, 225, "kaya / set", "middle", "ts")
                      + '<ellipse class="k" cx="385" cy="266" rx="44" ry="9"/>' + etiket(385, 262, 400, 140, "ATEŞ YERİ")
                      + odun_yigini(480, 270) + t(512, 200, "ODUN YAKINDA", "middle"),
                      "Rüzgârı kesen kayanın arkasında ateş yeri, yanında odun yığını")
    otlar = "".join(yol(f"M{x} {y} l6 -16 l6 16 l6 -12 l6 12", "ls") for x, y in
                    ((60, 80), (90, 270), (470, 62), (505, 250), (150, 60), (440, 300), (40, 175), (535, 150), (200, 300), (380, 30)))
    c["adim-2"] = svg("ADIM 2 · ÜSTTEN",
                      otlar + daire(300, 170, 115) + ok(192, 170, 408, 170, iki=True)
                      + '<text x="300" y="158" class="tb" text-anchor="middle">en az 1 m</text>'
                      + t(300, 215, "otsuz, yapraksız toprak", "middle", "ts") + t(24, 30, "üstten görünüş", c="ts"),
                      "Üstten görünüş: çapı en az 1 metre olan, otları temizlenmiş daire")
    c["adim-3"] = svg("ADIM 3 · TOPLA",
                      no(100, 50, 1) + no(300, 50, 2) + no(500, 50, 3)
                      + yol("M50 230 c10 -40 40 -50 56 -20 c10 -34 48 -34 52 0 c14 -18 40 -6 34 20 Z")
                      + yol("M62 222 c12 -24 30 -28 40 -8 M96 214 c8 -22 30 -24 36 -4 M70 200 l10 -18 M120 190 l6 -20 M150 205 l12 -14", "ls")
                      + "".join(cizgi(255 + d, 235, 345 + d, 130) for d in (-30, -15, 0, 15, 30))
                      + kutu(440, 150, 120, 34, 17) + kutu(452, 200, 120, 34, 17)
                      + '<ellipse class="ls" cx="457" cy="167" rx="8" ry="14"/><ellipse class="ls" cx="469" cy="217" rx="8" ry="14"/>'
                      + t(100, 275, "TUTUŞTURUCU", "middle") + t(100, 298, "kuru ot, kâğıt", "middle", "ts")
                      + t(300, 275, "İNCE DAL", "middle") + t(300, 298, "kuru", "middle", "ts")
                      + t(500, 275, "KALIN ODUN", "middle"),
                      "Üç yığın: tutuşturucu, ince kuru dal, kalın odun")
    c["adim-4"] = svg("ADIM 4 · YANDAN",
                      zemin(285) + cadir_dal(190, 110, 283, 90) + yumak(190, 278, 1.1)
                      + etiket(196, 262, 320, 240, "tutuşturucu ortada") + etiket(238, 190, 320, 150, "ince dallar çadır gibi"),
                      "Yandan görünüş: ortada tutuşturucu, üstüne çadır gibi yaslanmış ince dallar")
    c["adim-5"] = svg("ADIM 5 · YAK",
                      zemin(285) + ruzgar(24, [150, 195], "RÜZGÂR BURADAN") + cadir_dal(360, 130, 283, 80) + yumak(360, 278)
                      + alev(340, 280, .45) + cizgi(185, 215, 298, 266) + '<circle cx="301" cy="267" r="6" fill="#ffb347"/>'
                      + alev(306, 262, .35) + t(90, 250, "KİBRİT") + t(24, 85, "rüzgârın geldiği taraftan tutuştur", c="ts"),
                      "Rüzgâr soldan esiyor; kibrit sol taraftan tutuşturucuya uzatılmış")
    c["adim-6"] = svg("ADIM 6 · EKLE",
                      zemin(290) + cadir_dal(300, 150, 288, 80) + alev(300, 288, 1.25) + alev(270, 288, .7) + alev(332, 288, .75)
                      + no(110, 60, 1) + cizgi(80, 110, 170, 90) + egri_ok("M140 125 Q190 150 225 200")
                      + t(40, 160, "ÖNCE") + t(40, 183, "ince dal", c="ts")
                      + no(490, 60, 2) + kutu(430, 88, 120, 30, 15) + egri_ok("M470 135 Q420 160 380 205")
                      + t(560, 160, "SONRA", "end") + t(560, 183, "kalın odun", "end", "ts"),
                      "Yanan ateşe önce ince dal, sonra kalın odun ekleniyor")
    c["adim-7"] = svg("ADIM 7 · SÖNDÜR",
                      iki_panel(zemin(270, 30, 280) + kor(90, 262) + alev(150, 258, .5) + duman(110, 236, 3, 40, 90)
                                + t(155, 305, "duman, kor var", "middle", "ts"),
                                zemin(270, 320, 570) + kor(390, 262) + t(450, 305, "tamamen sönmüş", "middle", "ts")),
                      "Solda hâlâ dumanı ve koru olan ateş, yanlış; sağda tamamen sönmüş ateş yeri, doğru")
    return c


def su_aritma():
    c = {}
    c["uyari"] = svg("UYARI · SU",
                     iki_panel(bardak(150, 250, 1.3, bulanik=True) + t(150, 290, "emin olmadığın su", "middle", "ts"),
                               sise(420, 250, 1.1) + sise(480, 250, 1.1) + t(450, 290, "ambalajlı su", "middle", "ts")),
                     "Bulanık bardak su yanlış; ambalajlı su şişeleri doğru")
    c["adim-1"] = svg("ADIM 1 · KULLAN",
                      sise(110, 270, 1.4) + ok(170, 190, 240, 190)
                      + bardak(300, 230, .8) + t(300, 270, "içmek", "middle", "ts")
                      + tencere(420, 230, .7) + t(420, 270, "yemek", "middle", "ts")
                      + yol("M500 230 L540 160", "l") + kutu(530, 140, 24, 30, 4, "ls") + t(525, 270, "diş", "middle", "ts"),
                      "Ambalajlı su: içmek, yemek ve diş fırçalamak için")
    c["adim-2"] = svg("ADIM 2 · SÜZ",
                      yol("M120 70 L210 70 L230 150 L140 150 Z", "l f") + yol("M210 150 Q236 170 250 200", "su")
                      + cizgi(220, 200, 400, 200) + bez(220, 200, 400, 200)
                      + "".join(yol(f"M{x} 236 v14", "su") for x in (285, 310, 335))
                      + tencere(310, 320, 1.0) + etiket(330, 222, 400, 150, "temiz bez / tülbent") + t(150, 50, "bulanık su", "middle", "ts"),
                      "Bulanık su temiz bir bezden süzülerek tencereye akıtılıyor")
    c["adim-3"] = svg("ADIM 3 · DİNLENDİR",
                      kutu(180, 90, 200, 210, 8) + '<rect class="suf" x="182" y="120" width="196" height="178"/>'
                      + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#c9a86a"/>' for x, y in
                                ((200, 286), (230, 290), (260, 284), (300, 290), (340, 286), (360, 290), (215, 278), (285, 280), (325, 279)))
                      + cizgi(182, 270, 378, 270, "k") + etiket(370, 284, 440, 290, "tortu") + etiket(372, 140, 440, 120, "duru su")
                      + bardak(300, 165, .55) + egri_ok("M330 120 Q380 60 450 70"),
                      "Kapta bulanıklık dibe çökmüş; üstteki duru su bardakla alınıyor")
    c["adim-4"] = svg("ADIM 4 · KAYNAT",
                      tencere(220, 240, 1.3) + alev(180, 290, .6) + alev(220, 292, .7) + alev(260, 290, .6)
                      + "".join(daire(x, y, 6, "ls") for x, y in ((180, 200), (230, 190), (260, 205)))
                      + duman(190, 140, 3, 30, 60) + saat(450, 110, 44, (0, -0.6), (0.7, 0)) + t(450, 190, "en az 1 dk", "middle")
                      + yol("M390 310 L440 250 L465 275 L500 230 L550 310 Z", "ls") + t(470, 334, "2000 m üstü: 3 dk", "middle", "ts"),
                      "Fokurdayarak kaynayan su; saat en az 1 dakika; 2000 metre üstünde 3 dakika")
    c["adim-5"] = svg("ADIM 5 · SAKLA",
                      kutu(220, 120, 160, 180, 14) + '<rect class="suf" x="222" y="150" width="156" height="148"/>'
                      + kutu(210, 96, 180, 26, 6) + etiket(390, 110, 410, 70, "ağzı sıkı kapalı") + etiket(370, 250, 410, 250, "temiz kap"),
                      "Soğuyan su temiz, ağzı sıkı kapalı bir kapta")
    c["adim-6"] = svg("ADIM 6 · KLORLA",
                      tencere(130, 230, .9) + yasak(130, 190, 80) + t(130, 300, "kaynatamıyorsan", "middle", "ts")
                      + ok(240, 190, 330, 190)
                      + kutu(390, 110, 100, 160, 14) + kutu(420, 86, 40, 26, 4) + t(440, 190, "ÇAMAŞIR", "middle", "ts") + t(440, 212, "SUYU", "middle", "ts"),
                      "Kaynatamıyorsan çamaşır suyuyla klorla")
    k = "kaynatamiyorsan-camasir-suyuyla"
    sise_cs = lambda x, y, s=1.0: kutu(x - 50 * s, y - 160 * s, 100 * s, 160 * s, 14) + kutu(x - 20 * s, y - 184 * s, 40 * s, 26 * s, 4)
    c[f"{k}-1"] = svg("KLOR 1 · SEÇ",
                      sise_cs(200, 290) + t(200, 200, "ÇAMAŞIR", "middle", "ts") + t(200, 222, "SUYU", "middle", "ts")
                      + tik(310, 120) + t(350, 110, "kokusuz") + t(350, 160, "katkısız") + t(350, 210, "koyu kıvamlı değil")
                      + tik(310, 170, .6) + tik(310, 220, .6),
                      "Kokusuz, katkısız, koyu kıvamlı olmayan çamaşır suyu")
    c[f"{k}-2"] = svg("KLOR 2 · OKU",
                      sise_cs(170, 290) + kutu(130, 170, 80, 60, 4, "ls")
                      + daire(330, 150, 70, "l f") + cizgi(380, 200, 440, 260) + t(330, 140, "sodyum", "middle", "ts")
                      + t(330, 165, "hipoklorit", "middle", "ts") + t(330, 195, "% ?", "middle", "tb") + cizgi(210, 200, 262, 170, "k"),
                      "Şişe etiketindeki sodyum hipoklorit oranını büyüteçle oku")
    satirlar = (("%5", "4"), ("%6", "5"), ("%9", "8"), ("%10", "9"))
    tablo = kutu(330, 60, 230, 200, 4, "ls")
    tablo += t(370, 88, "ORAN", "middle", "ts") + t(490, 88, "SU (bardak)", "middle", "ts") + cizgi(330, 100, 560, 100, "ls") + cizgi(410, 60, 410, 260, "ls")
    for i, (o, b) in enumerate(satirlar):
        tablo += t(370, 136 + i * 38, o, "middle") + t(490, 136 + i * 38, b, "middle")
    c[f"{k}-3"] = svg("KLOR 3 · HAZIRLA",
                      bardak(100, 200, .8) + t(100, 225, "1 bardak", "middle", "ts") + t(100, 245, "çamaşır suyu", "middle", "ts")
                      + t(170, 175, "+", "middle", "tb") + bardak(240, 200, .8) + t(240, 225, "su", "middle", "ts")
                      + tablo + t(200, 300, "= %1'lik çözelti", "middle"),
                      "1 bardak çamaşır suyuna orana göre 4, 5, 8 ya da 9 bardak su; sonuç yüzde 1'lik çözelti")
    c[f"{k}-4"] = svg("KLOR 4 · EKLE",
                      kutu(200, 110, 200, 190, 18) + kutu(270, 86, 60, 26, 4) + '<rect class="suf" x="202" y="140" width="196" height="158"/>'
                      + t(300, 230, "19 L", "middle", "tb")
                      + "".join(f'<ellipse class="l f" cx="{x}" cy="60" rx="14" ry="9"/>' + cizgi(x + 12, 54, x + 40, 36, "l") for x in (440, 490, 540))
                      + t(500, 110, "3 çay kaşığı", "middle") + egri_ok("M470 120 Q420 130 380 150"),
                      "19 litre suya yüzde 1'lik çözeltiden 3 çay kaşığı")
    c[f"{k}-5"] = svg("KLOR 5 · BEKLE",
                      saat(300, 160, 90, (0, -0.55), (0, 0.8)) + t(300, 290, "30 dakika", "middle", "tb"),
                      "Saat: 30 dakika bekle")
    return c


def deprem_aninda():
    c = {}
    c["uyari"] = svg("UYARI · SARSINTI",
                     iki_panel(cizgi(40, 270, 270, 270) + kutu(200, 130, 50, 140, 2, "ls") + kisi(140, 270, .9, "yan") + ok(170, 180, 205, 180),
                               cizgi(330, 270, 570, 270) + cok_kisi(470, 270)) + t(150, 310, "dışarı koşma", "middle", "ts")
                     + t(450, 310, "çök, kapan, tutun", "middle", "ts"),
                     "Kapıya koşan kişi yanlış; çökmüş, başını koruyan kişi doğru")
    c["adim-1"] = svg("ADIM 1 · ÇÖK",
                      zemin(270) + cok_kisi(300, 268, 1.5, kol="yere") + etiket(300, 264, 190, 170, "dizlerinin üstüne", sol=True),
                      "Diz üstü çökmüş kişi")
    c["adim-2"] = svg("ADIM 2 · KAPAN",
                      zemin(270) + cok_kisi(280, 268, 1.5) + etiket(382, 193, 420, 100, "baş ve ense")
                      + t(428, 130, "kollarınla ya da yastıkla", c="ts"),
                      "Çökmüş kişi kollarıyla başını ve ensesini koruyor")
    c["adim-3"] = svg("ADIM 3 · TUTUN",
                      zemin(270) + kutu(330, 150, 200, 16, 3) + cizgi(350, 166, 350, 270) + cizgi(510, 166, 510, 270)
                      + cok_kisi(250, 268, 1.25, tut=(350, 228))
                      + etiket(350, 228, 330, 100, "sabit bir yere tutun"),
                      "Çökmüş kişi sabit bir masanın ayağına tutunuyor")
    c["adim-4"] = svg("ADIM 4 · KAL",
                      zemin(270) + cok_kisi(220, 268, 1.2) + yol("M60 120 l20 -20 l20 20 l20 -20 l20 20 l20 -20 l20 20", "ls")
                      + saat(450, 150, 60) + t(450, 250, "sarsıntı bitene kadar", "middle", "ts"),
                      "Sarsıntı bitene kadar yerinde kalan kişi")
    olcu = lambda x1, x2, yazi: (cizgi(x1, 280, x1, 318, "k") + cizgi(x2, 280, x2, 318, "k")
                                 + ok(x1 + 4, 304, x2 - 4, 304, "ls", True) + t((x1 + x2) / 2, 332, yazi, "middle", "ts"))
    c["adim-5"] = svg("ADIM 5 · UZAK DUR",
                      zemin(280) + cizgi(20, 30, 20, 280)
                      + kutu(20, 70, 110, 130, 2) + cizgi(75, 70, 75, 200, "ls")
                      + yol("M40 95 l18 26 l-8 16 l16 24 M112 82 l-12 30 l14 20 l-10 22", "ls")
                      + "".join(yol(f"M{x} {y} l8 -6 l4 10 z", "ls") for x, y in ((150, 230), (170, 255), (140, 262)))
                      + t(75, 52, "cam, pencere", "middle", "ts")
                      + cok_kisi(310, 278, 1.05)
                      + kutu(470, 60, 110, 220, 2) + cizgi(470, 130, 580, 130) + cizgi(470, 200, 580, 200)
                      + kutu(482, 92, 26, 38, 2, "ls") + kutu(514, 104, 40, 26, 2, "ls") + kutu(484, 166, 34, 34, 2, "ls")
                      + yol("M444 150 l22 -16 l14 18 l-22 16 z", "l f") + ok(450, 172, 436, 214, "ls")
                      + t(500, 48, "düşebilecek eşya", "middle", "ts")
                      + olcu(130, 242, "uzak") + olcu(372, 470, "uzak"),
                      "Çökmüş kişi pencereden ve dolaptaki düşebilecek eşyalardan uzakta; aralar ölçü çizgisiyle gösterilmiş")
    vana = lambda x, y: daire(x, y, 22) + cizgi(x - 50, y, x - 22, y) + cizgi(x + 22, y, x + 50, y) + cizgi(x - 16, y - 34, x + 16, y - 34) + cizgi(x, y - 34, x, y - 22)
    c["adim-6"] = svg("ADIM 6 · KAPAT",
                      kutu(50, 80, 80, 110, 6) + kutu(78, 110, 24, 40, 4, "ls") + ok(90, 120, 90, 145, "ls") + t(90, 220, "ELEKTRİK", "middle")
                      + vana(250, 140) + t(250, 220, "GAZ", "middle") + vana(410, 140) + t(410, 220, "SU", "middle")
                      + kutu(500, 100, 70, 90, 6) + alev(535, 160, .4) + yasak(535, 140, 50) + t(535, 220, "SOBA", "middle")
                      + t(300, 280, "sarsıntı bitince", "middle", "ts"),
                      "Sarsıntı bitince elektrik şalteri, gaz ve su vanaları kapatılır; soba söndürülür")
    c["adim-7"] = svg("ADIM 7 · ÇIK",
                      zemin(270) + bina(30, 270, 140, 200) + kisi(250, 270, .9) + canta(282, 200, .35) + ok(300, 200, 400, 200)
                      + cizgi(480, 270, 480, 120) + kutu(420, 60, 140, 70, 6) + kisi(470, 120, .3) + kisi(490, 120, .3) + kisi(510, 120, .3)
                      + t(490, 45, "TOPLANMA ALANI", "middle", "ts"),
                      "Afet çantasıyla binadan çıkıp toplanma alanına giden kişi")
    c["disaridaysan"] = svg("DIŞARIDAYSAN",
                            zemin(280) + bina(30, 280, 110, 190) + direk(200, 280, 160) + agac(500, 280, 1, False)
                            + kisi(330, 280, .9) + ok(290, 200, 160, 200, "ls", True) + ok(370, 200, 450, 200, "ls", True)
                            + t(330, 70, "açık alanda kal", "middle"),
                            "Dışarıda: bina, direk ve ağaçtan uzakta, açık alanda duran kişi")
    return c


def enkaz_altinda():
    c = {}
    leke = "".join(f'<circle class="dm" cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
                   ((150, 200, 3), (190, 180, 2), (230, 210, 3), (280, 190, 2), (330, 205, 3), (380, 185, 2), (420, 200, 3)))
    c["uyari"] = svg("UYARI · ENKAZ",
                     iki_panel(cizgi(90, 230, 190, 160) + alev(195, 158, .45) + yasak(150, 190, 80) + t(150, 300, "kibrit, çakmak", "middle", "ts"),
                               bulut(450, 200) + t(450, 196, "!", "middle", "tb") + t(450, 300, "bağırma: son çare", "middle", "ts"), sol_ok=False)
                     .replace(tik(450, 50), ""),
                     "Kibrit ve çakmak yakma; bağırmayı son çareye sakla")
    tavan = yol("M20 140 L240 170 L380 120 L580 150", "l") + yol("M20 140 L20 100 L580 100 L580 150", "ls")
    c["adim-1"] = svg("ADIM 1 · KIPIRDAMA",
                      tavan + zemin(280) + yatan(190, 280, 1.3) + leke + t(300, 60, "hareket etme, toz kaldırma", "middle"),
                      "Enkaz altında hareketsiz yatan kişi, havada toz")
    c["adim-2"] = svg("ADIM 2 · ÖRT",
                      yol("M220 80 Q300 60 330 130 L345 170 L330 178 Q340 210 320 230 Q300 270 240 260", "l") + daire(280, 130, 5, "ls")
                      + yol("M300 175 L370 165 L360 250 L290 255 Z", "l f") + "".join(cizgi(305, y, 360, y - 4, "ls") for y in (190, 210, 230))
                      + etiket(360, 210, 380, 120, "ağız ve burun kapalı") + t(388, 150, "mendil ya da giysi", c="ts"),
                      "Mendil ya da giysiyle kapatılmış ağız ve burun")
    c["adim-3"] = svg("ADIM 3 · VUR",
                      kutu(30, 150, 540, 40, 20) + cizgi(30, 140, 570, 140, "k")
                      + yol("M180 330 L268 236", "l") + yol("M262 222 l22 -14 l26 6 l8 22 l-14 18 l-28 2 l-16 -16 z", "l f")
                      + "".join(cizgi(300 + dx, 194 + dy, 300 + dx * 2.2, 194 + dy * 2.2, "ls") for dx, dy in ((-14, 4), (0, 10), (14, 4)))
                      + dalga(110, 170, 3, 20, -1) + dalga(490, 170, 3, 20, 1)
                      + t(300, 90, "TIK  TIK  TIK", "middle", "tb") + etiket(262, 238, 360, 280, "taşla ya da elinle")
                      + t(300, 125, "boru ya da duvar", "middle", "ts"),
                      "Elde tutulan taşla boruya vuruluyor, ses borudan yayılıyor")
    c["adim-4"] = svg("ADIM 4 · SES ÇIKAR",
                      duduk(240, 170, 1.6) + dalga(330, 170, 4, 30, 1) + t(240, 280, "düdük ya da ıslık", "middle"),
                      "Düdük öttürülüyor, ses dalgaları yayılıyor")
    c["adim-5"] = svg("ADIM 5 · ARA",
                      telefon(300, 270, 1.5) + "".join(kutu(390 + i * 18, 110 - i * 16, 10, 30 + i * 16, 2, "ls") for i in range(4))
                      + t(300, 300, "çekiyorsa ara, yerini anlat", "middle", "ts"),
                      "Telefon ekranında 112, çekim çubukları")
    c["adim-6"] = svg("ADIM 6 · BAĞIR",
                      yol("M150 90 Q230 70 260 140 L275 180 L260 188 Q270 220 250 240 Q230 280 170 270", "l")
                      + yol("M268 200 L300 196 L270 214 Z", "l f") + dalga(320, 205, 3, 20, 1) + leke.replace("cx=\"1", "cx=\"3")
                      + t(470, 90, "SON ÇARE", "middle") + t(470, 116, "çok toz yutturur", "middle", "ts"),
                      "Bağırmak yalnızca son çare; çok toz yutturur")
    return c


def gecici_barinak():
    c = {}
    c["uyari"] = svg("UYARI · BARINAK",
                     zemin(280) + bina(40, 280, 140, 200, hasar=True) + yasak(110, 180, 90)
                     + yol("M400 280 L470 190 L540 280 Z", "l f") + ok(210, 240, 380, 240, "l", True)
                     + t(295, 225, "uzak kur", "middle"),
                     "Hasarlı binaya girme; barınak binadan uzakta")
    c["adim-1"] = svg("ADIM 1 · YER SEÇ",
                      zemin(260, 20, 360) + yatan(110, 258, 1.1) + ok(100, 290, 290, 290, "ls", True) + t(195, 318, "uzanabileceğin kadar", "middle", "ts")
                      + t(190, 80, "düz yer", "middle") + tik(190, 130)
                      + yol("M390 240 Q450 220 470 260 T580 250", "su") + yol("M380 280 Q450 260 480 300 T580 290", "su") + carpi(480, 150)
                      + t(480, 80, "sel yatağı, dere", "middle"),
                      "Düz, uzanacak kadar geniş yer doğru; dere kenarı yanlış")
    c["adim-2"] = svg("ADIM 2 · UZAK DUR",
                      zemin(280) + agac(100, 280, 1.1, kuru=True) + yol("M420 280 L480 80 L580 80 L580 280", "l")
                      + daire(470, 140, 14, "l f") + daire(455, 180, 10, "l f") + ok(470, 160, 440, 230, "ls")
                      + yol("M260 280 L300 220 L340 280 Z", "l f") + ok(240, 250, 150, 250, "ls", True) + ok(360, 250, 420, 250, "ls", True)
                      + t(100, 70, "kuru ağaç", "middle", "ts") + t(470, 60, "kaya düşebilecek yamaç", "middle", "ts"),
                      "Barınak kuru ağaçtan ve kaya düşebilecek yamaçtan uzakta")
    c["adim-3"] = svg("ADIM 3 · GER",
                      zemin(280) + cizgi(160, 280, 160, 140) + cizgi(160, 140, 460, 140, "ls")
                      + yol("M160 150 L400 280", "l") + '<path d="M160 150 L400 280 L160 280 Z" fill="#e9f3ff" fill-opacity=".12"/>'
                      + ruzgar(470, [200, 240], "").replace("q30 -12 60 0 t60 0", "q-30 -12 -60 0 t-60 0") + t(470, 180, "RÜZGÂR", "start")
                      + etiket(300, 222, 330, 90, "branda sırtı rüzgâra") + t(140, 130, "ağaç / direk", "end", "ts"),
                      "Yandan görünüş: iki direk arasına gerilmiş branda, sırtı rüzgâra dönük")
    c["adim-4"] = svg("ADIM 4 · BAĞLA",
                      zemin(280) + cizgi(100, 280, 100, 100) + cizgi(500, 280, 500, 100) + cizgi(100, 200, 500, 200)
                      + kisi(300, 280, .95) + cizgi(250, 200, 250, 280, "k") + t(244, 245, "bel hizası", "end", "ts")
                      + "".join(yol(f"M{x} 280 l-8 -26 h16 z", "l f") for x in (160, 300, 440)) + t(300, 318, "alt kenar kazıkla", "middle", "ts"),
                      "İp bel yüksekliğinde bağlı; alt kenar kazıklarla yerde")
    c["adim-5"] = svg("ADIM 5 · KAPAT",
                      zemin(280) + yol("M200 280 L300 160 L400 280 Z", "l f")
                      + "".join(daire(x, y, r, "l f") for x, y, r in ((170, 260, 24), (195, 240, 20), (425, 262, 22)))
                      + canta(455, 280, .45) + ruzgar(20, [200, 240], "RÜZGÂR") + t(300, 80, "yanları kapat", "middle")
                      + t(180, 310, "çalı", "middle", "ts") + t(455, 310, "çanta, eşya", "middle", "ts"),
                      "Barınağın yanları çalı ve çantayla rüzgâra karşı kapatılmış")
    yaprak = "".join(f'<ellipse class="ls" cx="{x}" cy="{258 + (i % 2) * 6}" rx="16" ry="6"/>' for i, x in enumerate(range(130, 480, 26)))
    c["adim-6"] = svg("ADIM 6 · YALIT",
                      zemin(280) + yaprak + yatan(150, 252, 1.4) + ok(250, 120, 250, 215, "ls") + t(262, 126, "ısının çoğu yere gider", c="ts")
                      + etiket(470, 262, 470, 190, "kuru yaprak, ot", sol=True),
                      "Yere serilmiş kuru yaprakların üstünde yatan kişi")
    c["adim-7"] = svg("ADIM 7 · KÜÇÜK TUT",
                      iki_panel(zemin(280, 30, 280) + yol("M60 280 L150 120 L250 280 Z", "l f") + yatan(90, 278, .7),
                                zemin(280, 320, 570) + yol("M370 280 L445 205 L520 280 Z", "l f") + yatan(395, 278, .7), sol_ok=False)
                      + t(150, 316, "büyük: ısıyı tutmaz", "middle", "ts") + t(450, 316, "ancak sığacağın kadar", "middle", "ts"),
                      "Büyük barınak yanlış; ancak sığacak kadar küçük barınak doğru")
    return c


def soguk_isinma():
    c = {}
    gomlek = lambda x, y, s=1.0: yol(f"M{x - 30 * s} {y - 120 * s} L{x - 70 * s} {y - 95 * s} L{x - 55 * s} {y - 70 * s} L{x - 40 * s} {y - 78 * s} "
                                     f"V{y} H{x + 40 * s} V{y - 78 * s} L{x + 55 * s} {y - 70 * s} L{x + 70 * s} {y - 95 * s} L{x + 30 * s} {y - 120 * s} "
                                     f"Q{x} {y - 100 * s} {x - 30 * s} {y - 120 * s} Z", "l f")
    damlalar = lambda x, y: "".join(yol(f"M{x + dx} {y + dy} q6 10 0 14 q-6 -4 0 -14", "su") for dx, dy in ((-20, 0), (10, 20), (-6, 50), (18, 64)))
    c["uyari"] = svg("UYARI · SOĞUK",
                     gomlek(150, 280) + damlalar(150, 180) + "".join(ok(150, 220, 150 + dx, 220 + dy, "ls") for dx, dy in ((-110, -60), (110, -60), (-120, 20), (120, 20)))
                     + t(150, 316, "ıslak giysi ısıyı çeker", "middle", "ts")
                     + cizgi(W / 2, 30, W / 2, H - 60, "k") + yol("M370 270 L450 150 L530 270 Z", "l f") + alev(450, 268, .5) + yasak(450, 210, 80)
                     + t(450, 316, "çadırda ateş yakma", "middle", "ts"),
                     "Islak giysi ısıyı hızla çeker; çadırda ateş yakma")
    c["adim-1"] = svg("ADIM 1 · ÖRT",
                      daire(300, 160, 56, "l f") + yol("M240 150 Q240 80 300 80 Q360 80 360 150 Z", "l f") + cizgi(236, 150, 364, 150)
                      + yol("M250 205 Q300 240 350 205 L360 235 Q300 268 240 235 Z", "l f") + yol("M330 240 L345 300 L320 300 Z", "l f")
                      + etiket(360, 110, 440, 90, "baş") + etiket(355, 230, 440, 240, "boyun"),
                      "Bere ve atkıyla örtülmüş baş ve boyun")
    c["adim-2"] = svg("ADIM 2 · KATLA",
                      gomlek(300, 300, 1.35) + gomlek(300, 285, 1.15) + gomlek(300, 270, .95)
                      + etiket(350, 220, 440, 140, "birkaç ince kat") + etiket(370, 280, 440, 280, "bol"),
                      "Üst üste giyilmiş birkaç ince, bol kat giysi")
    c["adim-3"] = svg("ADIM 3 · KURU KAL",
                      gomlek(140, 260) + damlalar(140, 170) + t(140, 300, "ıslak", "middle", "ts") + ok(250, 190, 350, 190)
                      + gomlek(460, 260) + tik(460, 70) + t(460, 300, "kuru", "middle", "ts"),
                      "Islak giysi kuru olanla değiştiriliyor")
    c["adim-4"] = svg("ADIM 4 · TERLEME",
                      gomlek(220, 290, 1.2) + cizgi(220, 160, 220, 290, "k") + yol("M220 170 L200 290 M220 170 L240 290", "ls")
                      + "".join(yol(f"M{x} 120 q-8 -14 0 -28", "ls") for x in (200, 220, 240))
                      + ok(330, 200, 420, 200) + gomlek(500, 290, .9) + t(500, 316, "bir kat çıkar", "middle", "ts")
                      + t(220, 316, "fermuarı aç", "middle", "ts"),
                      "Isınınca fermuarı aç ya da bir kat çıkar")
    dallar = "".join(cizgi(x, 262, x + 60, 256, "ls") for x in range(120, 470, 24))
    c["adim-5"] = svg("ADIM 5 · YALIT",
                      zemin(280) + dallar + kutu(120, 262, 410, 10, 2, "ls") + yatan(150, 254, 1.4)
                      + ok(300, 150, 300, 215, "ls") + carpi(300, 230, 12) + etiket(500, 264, 400, 190, "dal, ot, battaniye"),
                      "Yere değil, dal ve battaniye üstüne uzanan kişi")
    c["adim-6"] = svg("ADIM 6 · DARALT",
                      zemin(280) + yol("M260 280 L340 170 L420 280 Z", "l f") + kisi(340, 278, .6) + cizgi(260, 280, 420, 280)
                      + kutu(232, 200, 18, 80, 4, "l f") + ruzgar(30, [200, 240]) + etiket(240, 200, 180, 120, "girişi kapat", sol=True)
                      + t(450, 120, "küçük yer", "start"),
                      "Küçük barınak; girişi rüzgâra karşı kapatılmış")
    c["adim-7"] = svg("ADIM 7 · KOLLA",
                      zemin(280) + kisi(200, 280, 1.0) + kisi(400, 280, 1.0)
                      + "".join(yol(f"M{x} {y} l6 -6 l6 6 l6 -6", "ls") for x, y in ((150, 200), (236, 220), (150, 240), (236, 180)))
                      + bulut(250, 100) + t(260, 96, "?", "middle", "tb") + t(200, 316, "titreme, konuşma", "middle", "ts"),
                      "Yanındakinin titremesine ve konuşmasına dikkat et")
    return c


def yon_bulma():
    c = {}
    pusula = daire(300, 170, 100, "l f") + yol("M300 80 L318 170 L300 260 L282 170 Z", "l") + '<path d="M300 80 L318 170 L282 170 Z" fill="#ff5a52"/>' + t(300, 62, "K", "middle", "tb")
    c["uyari"] = svg("UYARI · YAKLAŞIK", pusula + t(470, 120, "harita ve pusula", "middle") + t(470, 146, "varsa onları kullan", "middle", "ts"),
                     "Pusula: harita ve pusulan varsa onları kullan")
    gunes = lambda x, y: daire(x, y, 26, "l f") + "".join(cizgi(x + 34 * a, y + 34 * b, x + 46 * a, y + 46 * b, "ls")
                                                            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))
    cubuk = lambda: cizgi(200, 270, 200, 140) + zemin(270)
    tas = lambda x, n: f'<ellipse class="l f" cx="{x}" cy="266" rx="16" ry="8"/>' + t(x, 300, n, "middle")
    c["adim-1"] = svg("ADIM 1 · DİK",
                      cubuk() + gunes(470, 80) + ok(170, 270, 170, 140, "ls", True) + t(160, 210, "1 m", "end")
                      + t(300, 60, "düz, açık yer", "middle", "ts"),
                      "Düz yere dikilmiş 1 metrelik çubuk, güneş")
    c["adim-2"] = svg("ADIM 2 · İŞARETLE",
                      cubuk() + gunes(80, 80) + cizgi(200, 268, 360, 268, "k") + tas(360, "1 · BATI"),
                      "Gölgenin ucuna konan ilk taş: batı")
    c["adim-3"] = svg("ADIM 3 · BEKLE",
                      cubuk() + cizgi(200, 268, 360, 268, "k") + tas(360, "1") + saat(470, 110, 50, (0.3, -0.5), (0.5, 0.5))
                      + t(470, 190, "10–15 dk", "middle"),
                      "Saat: 10 ile 15 dakika bekle")
    c["adim-4"] = svg("ADIM 4 · İŞARETLE",
                      cubuk() + cizgi(200, 268, 360, 268, "k") + cizgi(200, 268, 340, 236, "k") + tas(360, "1")
                      + f'<ellipse class="l f" cx="340" cy="232" rx="16" ry="8"/>' + t(380, 230, "2", "start"),
                      "Gölgenin yeni ucuna konan ikinci taş")
    c["adim-5"] = svg("ADIM 5 · ÜSTTEN",
                      f'<ellipse class="l f" cx="160" cy="170" rx="18" ry="12"/><ellipse class="l f" cx="440" cy="170" rx="18" ry="12"/>'
                      + cizgi(178, 170, 422, 170) + t(160, 220, "1", "middle", "tb") + t(440, 220, "2", "middle", "tb")
                      + t(160, 120, "BATI", "middle") + t(440, 120, "DOĞU", "middle") + t(24, 30, "üstten görünüş", c="ts"),
                      "Üstten: iki taşı birleştiren çizgi batı-doğu yönü")
    c["adim-6"] = svg("ADIM 6 · DUR",
                      f'<ellipse class="l f" cx="140" cy="220" rx="18" ry="12"/><ellipse class="l f" cx="460" cy="220" rx="18" ry="12"/>'
                      + cizgi(158, 220, 442, 220, "k") + t(140, 260, "1 · solunda", "middle", "ts") + t(460, 260, "2 · sağında", "middle", "ts")
                      + daire(300, 220, 22, "l f") + yol("M270 220 Q300 196 330 220", "ls") + ok(300, 190, 300, 80)
                      + t(300, 62, "KUZEY", "middle", "tb") + t(24, 30, "üstten görünüş", c="ts"),
                      "Üstten: ilk taş solda, ikinci sağda; yüzün kuzeye")
    yildiz = lambda x, y, r=5: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffe9a8"/>'
    merak, dubhe = (120, 185), (150, 180)                     # kepçenin ucundaki iki yıldız
    kutup = (dubhe[0] + 5 * (dubhe[0] - merak[0]), dubhe[1] + 5 * (dubhe[1] - merak[1]))
    kepce = [merak, dubhe, (156, 226), (118, 230), (98, 262), (90, 296), (60, 320)]
    kralice = [(410, 120), (440, 160), (470, 125), (500, 162), (530, 120)]
    c["gece-kutup-yildizi"] = svg("GECE · KUTUP YILDIZI",
                                  "".join(yildiz(x, y) for x, y in kepce)
                                  + yol(f"M{merak[0]} {merak[1]} L{dubhe[0]} {dubhe[1]} L156 226 L118 230 Z M118 230 L98 262 L90 296 L60 320", "ls")
                                  + cizgi(dubhe[0], dubhe[1], kutup[0], kutup[1], "k") + yildiz(*kutup, 9)
                                  + t(kutup[0], kutup[1] - 22, "KUTUP YILDIZI", "middle") + t(kutup[0], kutup[1] + 34, "KUZEY", "middle", "ts")
                                  + t(220, 200, "aranın 5 katı", "middle", "ts")
                                  + "".join(yildiz(x, y) for x, y in kralice) + yol("M410 120 L440 160 L470 125 L500 162 L530 120", "ls")
                                  + cizgi(470, 125, kutup[0] + 12, kutup[1], "k")
                                  + t(140, 150, "Büyük Ayı", "middle", "ts") + t(470, 195, "Kraliçe (W)", "middle", "ts"),
                                  "Büyük Ayı'nın uçtaki iki yıldızının arası 5 kat uzatılınca Kutup Yıldızı; karşı tarafta Kraliçe")
    # saat: akrep güneşe (sol üst), 1 ile akrep arasının ortası güney
    import math
    akrep_aci = math.radians(-150)       # sol üst
    bir_aci = math.radians(-60)          # saatteki 1
    orta = (akrep_aci + bir_aci) / 2
    cx, cy, r = 230, 205, 100
    c["akrep-yelkovanli-saatle"] = svg("SAATLE · GÜNEY",
                                       daire(cx, cy, r, "l f") + "".join(t(cx + 82 * math.cos(math.radians(-90 + 30 * i)), cy + 82 * math.sin(math.radians(-90 + 30 * i)) + 6, str(i or 12), "middle", "ts") for i in range(12))
                                       + cizgi(cx, cy, cx + 60 * math.cos(akrep_aci), cy + 60 * math.sin(akrep_aci))
                                       + cizgi(cx, cy, cx + 100 * math.cos(bir_aci), cy + 100 * math.sin(bir_aci), "k")
                                       + ok(cx, cy, cx + 145 * math.cos(orta), cy + 145 * math.sin(orta))
                                       + t(cx + 60 + 145 * math.cos(orta), cy + 4 + 145 * math.sin(orta), "GÜNEY", "start", "tb")
                                       + gunes(cx + 150 * math.cos(akrep_aci), cy + 125 * math.sin(akrep_aci)) + t(470, 250, "akrep güneşe", "middle", "ts")
                                       + t(470, 275, "akrep ile 1'in ortası", "middle", "ts"),
                                       "Akrep güneşe çevrilmiş; akrep ile 1 arasının ortası güneyi gösterir")
    return c


def yardim_sinyali():
    c = {}
    c["uyari"] = svg("UYARI · SİNYAL",
                     telefon(150, 260, 1.2) + t(150, 300, "önce 112", "middle", "ts") + cizgi(W / 2, 30, W / 2, H - 60, "k")
                     + "".join(yol(f"M{x} 270 l6 -18 l6 18 l6 -14 l6 14", "ls") for x in range(350, 560, 30))
                     + alev(450, 262, .8) + yasak(450, 200, 90) + t(450, 316, "yangın çıkarma", "middle", "ts"),
                     "Telefon çekiyorsa önce 112; otlukta sinyal ateşi yakma")
    c["adim-1"] = svg("ADIM 1 · SEÇ",
                      yol("M20 290 Q200 280 300 120 Q400 280 580 290", "l") + kisi(300, 124, .55, "yukari")
                      + agac(80, 290, .5) + agac(510, 290, .5) + t(470, 110, "geniş, açık, yüksek", "middle"),
                      "Tepenin açık, yüksek yerinde kollarını sallayan kişi")
    c["adim-2"] = svg("ADIM 2 · ÖTTÜR",
                      duduk(200, 170, 1.6) + dalga(290, 170, 5, 30, 1) + t(300, 290, "1,6 km'ye kadar duyulabilir", "middle"),
                      "Düdük öttürülüyor; ses 1,6 kilometreye kadar duyulabilir")
    c["adim-3"] = svg("ADIM 3 · YANSIT",
                      daire(80, 70, 30, "l f") + "".join(cizgi(80 + 40 * a, 70 + 40 * b, 80 + 52 * a, 70 + 52 * b, "ls") for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7)))
                      + ok(110, 100, 270, 240, "k") + kutu(250, 240, 50, 36, 4) + ok(290, 240, 470, 110, "k")
                      + yol("M460 100 h90 q20 0 20 20 h-110 z M470 90 h80 M510 90 v-14 M440 80 h140", "l") + t(275, 300, "ayna", "middle", "ts"),
                      "Güneş ışığı aynayla helikoptere yansıtılıyor")
    c["adim-4"] = svg("ADIM 4 · SER",
                      t(24, 30, "üstten görünüş", c="ts")
                      + "".join(f'<rect x="{x}" y="{y}" width="46" height="28" rx="3" transform="rotate({a} {x + 23} {y + 14})" fill="#ffb347" stroke="#ffd27a" stroke-width="2"/>'
                                for x, y, a in ((150, 70, 40), (190, 110, 40), (230, 150, 40), (270, 190, 40), (310, 230, 40),
                                                (390, 70, -40), (350, 110, -40), (270, 150, -40), (230, 190, -40), (190, 230, -40)))
                      + t(480, 180, "zeminden", "middle") + t(480, 206, "farklı renk", "middle") + t(480, 240, "büyük şekil", "middle", "ts"),
                      "Üstten: zeminden farklı renkte giysilerle yere dizilmiş büyük bir X")
    c["adim-5"] = svg("ADIM 5 · GECE",
                      t(24, 30, "üstten görünüş", c="ts") + alev(150, 280, .7) + alev(450, 280, .7) + alev(300, 110, .7)
                      + ok(180, 270, 420, 270, "ls", True) + t(300, 300, "25 m", "middle") + ok(165, 235, 280, 115, "ls", True)
                      + t(195, 170, "25 m", "end") + ok(435, 235, 320, 115, "ls", True) + t(405, 170, "25 m", "start"),
                      "Üstten: aralarında 25 metre olan, üçgen şeklinde üç ateş")
    c["adim-6"] = svg("ADIM 6 · DUMAN",
                      zemin(290) + alev(300, 288, 1.1) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="16" ry="7" fill="#5fe08a" fill-opacity=".8"/>' for x, y in ((270, 230), (300, 222), (330, 232)))
                      + "".join(bulut(x, y) for x, y in ((300, 160), (270, 100), (320, 60))) + t(420, 240, "yeşil yaprak", "start")
                      + t(400, 90, "beyaz duman", "start"),
                      "Ateşin üstüne atılan yeşil yapraklar beyaz duman çıkarıyor")
    nokta = lambda x: daire(x, 220, 9, "l f")
    uzun = lambda x: kutu(x - 22, 212, 44, 16, 8)
    c["adim-7"] = svg("ADIM 7 · SOS",
                      fener(150, 100, 1.4) + yol("M220 60 L320 30 M220 100 L330 100 M220 140 L320 170", "ls")
                      + "".join(nokta(x) for x in (80, 110, 140)) + "".join(uzun(x) for x in (210, 270, 330)) + "".join(nokta(x) for x in (400, 430, 460))
                      + t(110, 270, "3 kısa", "middle", "ts") + t(270, 270, "3 uzun", "middle", "ts") + t(430, 270, "3 kısa", "middle", "ts")
                      + t(450, 110, "S O S", "middle", "tb"),
                      "Fenerle SOS: üç kısa, üç uzun, üç kısa")
    return c


def yiyecek_saklama():
    c = {}
    c["uyari"] = svg("UYARI · YİYECEK",
                     yol("M80 90 Q150 70 175 140 L188 175 L175 182 Q183 210 165 228 Q150 262 95 252", "l") + daire(140, 135, 5, "ls")
                     + f'<ellipse class="l f" cx="230" cy="200" rx="22" ry="12"/>' + cizgi(250, 198, 320, 190) + yasak(190, 180, 105) + t(200, 300, "tadına bakma", "middle", "ts")
                     + kutu(410, 130, 100, 140, 6) + kutu(400, 110, 120, 22, 4) + "".join(cizgi(x, 150, x, 250, "ls") for x in (435, 460, 485))
                     + t(460, 300, "emin değilsen at", "middle", "ts"),
                     "Tadına bakarak anlamaya çalışma; emin değilsen çöpe at")
    c["adim-1"] = svg("ADIM 1 · KAPALI TUT",
                      iki_panel(buzdolabi(95, 300) + t(150, 330, "kapalı tut", "middle", "ts"),
                                kutu(400, 100, 110, 200, 10) + cizgi(400, 168, 510, 168, "ls")
                                + "".join(cizgi(404, y, 506, y, "ls") for y in (210, 250))
                                + yol("M400 100 L345 82 L345 318 L400 300", "l f") + cizgi(357, 150, 357, 230, "ls")
                                + "".join(egri_ok(f"M{x} {y} q-14 -8 -28 0 t-28 0", "su") for x, y in ((470, 140), (480, 190), (470, 240)))
                                + t(450, 330, "kapağı açma", "middle", "ts"), sol_ok=True),
                      "Kapalı buzdolabı doğru; kapağı açık, soğuğu kaçan buzdolabı yanlış")
    c["adim-2"] = svg("ADIM 2 · SAY",
                      buzdolabi(120, 300, dondurucu=False) + saat(420, 150, 70, (0.5, 0), (0, -0.8)) + t(420, 270, "en fazla 4 saat", "middle", "tb"),
                      "Kapalı buzdolabı en fazla 4 saat")
    c["adim-3"] = svg("ADIM 3 · DONDURUCU",
                      kutu(80, 90, 160, 180, 8) + '<rect x="84" y="94" width="152" height="172" fill="#e9f3ff" fill-opacity=".25"/>'
                      + t(160, 300, "dolu: ~48 saat", "middle")
                      + kutu(360, 90, 160, 180, 8) + '<rect x="364" y="180" width="152" height="86" fill="#e9f3ff" fill-opacity=".25"/>'
                      + t(440, 300, "yarı dolu: 24 saat", "middle"),
                      "Dolu dondurucu yaklaşık 48 saat, yarı dolu 24 saat dayanır")
    c["adim-4"] = svg("ADIM 4 · SOĞUT",
                      kutu(160, 130, 280, 150, 12) + kutu(150, 110, 300, 26, 8) + cizgi(260, 110, 340, 110)
                      + "".join(kutu(x, y, 30, 30, 4, "ls") for x, y in ((190, 160), (230, 175), (290, 160), (340, 172), (380, 158), (200, 220), (360, 220)))
                      + kutu(250, 210, 90, 50, 6, "l f") + t(300, 315, "buzla dolu soğutucu kap", "middle"),
                      "Yiyecekler buzla dolu soğutucu kapta")
    c["adim-5"] = svg("ADIM 5 · AT",
                      yol("M70 170 Q90 120 150 130 Q200 140 190 180 Q170 220 110 210 Q60 205 70 170 Z", "l f") + daire(130, 170, 12, "ls")
                      + '<ellipse class="l f" cx="240" cy="170" rx="26" ry="34"/>' + ok(290, 170, 370, 170)
                      + kutu(410, 130, 100, 140, 6) + kutu(400, 110, 120, 22, 4) + saat(160, 60 + 200, 30) + t(220, 270, "4 saatten uzun soğuksuz", "start", "ts"),
                      "4 saatten uzun soğuksuz kalan et ve yumurta çöpe")
    c["adim-6"] = svg("ADIM 6 · PİŞİR",
                      tencere(300, 270, 1.6, kapak=True) + alev(250, 320, .5) + alev(300, 322, .6) + alev(350, 320, .5) + duman(260, 110, 3, 40, 70)
                      + etiket(380, 140, 450, 120, "üstü kapalı") + t(300, 30, "iyice pişir, sıcakken ye", "middle", "ts"),
                      "Kapağı kapalı tencerede iyice pişen yemek")
    c["adim-7"] = svg("ADIM 7 · SOY",
                      iki_panel(daire(150, 180, 60, "l f") + yol("M150 120 Q190 100 200 140 Q170 150 150 120 Z", "l") + yol("M200 220 q40 10 50 60", "ls")
                                + t(150, 300, "kendin soyduğun", "middle", "ts"),
                                yol("M380 180 Q450 260 520 180 Z", "l f") + "".join(daire(x, 170, 12, "ls") for x in (410, 450, 490))
                                + t(450, 300, "çiğ yiyecek", "middle", "ts"), sol_ok=True),
                      "Kendi soyduğun meyve doğru; başka çiğ yiyecek yanlış")
    return c


def afet_cantasi():
    c = {}
    c["uyari"] = svg("UYARI · ÇANTA",
                     zemin(280) + kutu(380, 80, 110, 200, 4) + daire(470, 180, 5, "ls") + canta(300, 280, .9)
                     + t(150, 140, "72 saat", "middle", "tb") + t(150, 170, "kolay ulaşılan yerde", "middle", "ts"),
                     "Kapının yanında duran afet çantası; ilk 72 saat")
    c["adim-1"] = svg("ADIM 1 · KOY",
                      sise(90, 280, 1.2) + sise(150, 280, 1.2) + "".join(kutu(x, 200, 60, 80, 6) + cizgi(x, 216, x + 60, 216, "ls") for x in (240, 320))
                      + kutu(420, 210, 120, 70, 10) + t(120, 320, "su", "middle", "ts") + t(320, 320, "konserve", "middle", "ts") + t(480, 320, "kuru gıda", "middle", "ts"),
                      "İçme suyu, konserve ve bozulmayan gıda")
    c["adim-2"] = svg("ADIM 2 · EKLE",
                      kutu(80, 110, 200, 150, 12) + yol("M160 150 h40 v30 h30 v40 h-30 v30 h-40 v-30 h-30 v-40 h30 z", "l")
                      + kutu(360, 140, 70, 120, 8) + kutu(355, 120, 80, 24, 4) + kutu(460, 170, 90, 60, 4, "ls")
                      + t(180, 300, "ilk yardım çantası", "middle", "ts") + t(395, 300, "ilaçlar", "middle", "ts") + t(505, 300, "sağlık kaydı", "middle", "ts"),
                      "İlk yardım çantası, ilaçlar, sağlık kayıtları")
    c["adim-3"] = svg("ADIM 3 · KOPYALA",
                      "".join(kutu(70 + i * 22, 80 + i * 18, 150, 190, 4) for i in range(3)) + "".join(cizgi(140, y, 240, y, "ls") for y in (150, 180, 210, 240))
                      + kutu(360, 160, 180, 90, 8) + daire(450, 205, 24, "ls") + t(180, 316, "kimlik, tapu, poliçe kopyası", "middle", "ts")
                      + t(450, 300, "biraz nakit", "middle", "ts"),
                      "Belgelerin fotokopileri ve biraz nakit")
    c["adim-4"] = svg("ADIM 4 · IŞIK",
                      fener(150, 120, 1.2) + kutu(330, 70, 180, 110, 10) + daire(380, 125, 30, "ls") + cizgi(430, 100, 490, 100, "ls") + cizgi(470, 70, 500, 30)
                      + kutu(90, 220, 40, 80, 6) + kutu(100, 210, 20, 10, 2) + kutu(250, 210, 120, 80, 10) + cizgi(370, 250, 400, 250)
                      + t(150, 180, "el feneri", "middle", "ts") + t(420, 210, "pilli radyo", "middle", "ts") + t(110, 325, "pil", "middle", "ts")
                      + t(310, 325, "powerbank", "middle", "ts"),
                      "El feneri, pilli radyo, yedek pil, powerbank")
    c["adim-5"] = svg("ADIM 5 · ARAÇ",
                      duduk(120, 100, .9) + yol("M260 70 L400 70 L420 90 L260 90 Z", "l f") + kutu(240, 90, 80, 22, 8)
                      + daire(470, 90, 18) + daire(520, 90, 18) + cizgi(480, 105, 560, 190) + cizgi(510, 105, 440, 190)
                      + kutu(70, 210, 120, 80, 4) + cizgi(240, 260, 380, 200) + daire(470, 250, 40) + daire(470, 250, 18, "ls")
                      + t(100, 150, "düdük", "middle", "ts") + t(330, 140, "çakı", "middle", "ts") + t(500, 220, "makas", "middle", "ts")
                      + t(130, 320, "kâğıt", "middle", "ts") + t(310, 300, "kalem", "middle", "ts") + t(470, 320, "koli bandı", "middle", "ts"),
                      "Düdük, çakı, makas, kâğıt, kalem, koli bandı")
    c["adim-6"] = svg("ADIM 6 · GİYSİ",
                      yol("M60 120 L100 100 Q130 115 160 100 L200 120 L185 150 L170 142 V260 H90 V142 L75 150 Z", "l f")
                      + yol("M250 110 h30 v100 q0 20 30 30 h20 v26 h-50 q-30 0 -30 -30 z", "l f")
                      + yol("M400 90 Q440 70 480 90 L520 280 H360 Z", "l f") + kutu(380, 240, 160, 30, 6, "ls")
                      + t(130, 300, "giysi", "middle", "ts") + t(290, 300, "çorap", "middle", "ts") + t(440, 300, "yağmurluk, battaniye", "middle", "ts"),
                      "Giysi, çorap, yağmurluk, battaniye")
    c["adim-7"] = svg("ADIM 7 · HİJYEN",
                      kutu(60, 170, 120, 70, 30) + kutu(240, 80, 30, 120, 6) + kutu(234, 60, 42, 26, 4, "ls")
                      + yol("M340 220 L460 100", "l") + kutu(450, 80, 20, 40, 4, "ls") + kutu(380, 220, 160, 70, 8)
                      + t(120, 270, "sabun", "middle", "ts") + t(255, 230, "dezenfektan", "middle", "ts") + t(400, 170, "diş fırçası", "start", "ts")
                      + t(460, 320, "ıslak mendil, maske", "middle", "ts"),
                      "Sabun, dezenfektan, diş fırçası, ıslak mendil, maske")
    return c


KARTLAR = {
    "hayatta_kalma/ates-yakma": ates_yakma,
    "hayatta_kalma/su-aritma": su_aritma,
    "hayatta_kalma/deprem-aninda": deprem_aninda,
    "hayatta_kalma/enkaz-altinda": enkaz_altinda,
    "hayatta_kalma/gecici-barinak": gecici_barinak,
    "hayatta_kalma/soguk-isinma": soguk_isinma,
    "hayatta_kalma/yon-bulma": yon_bulma,
    "hayatta_kalma/yardim-sinyali": yardim_sinyali,
    "hayatta_kalma/yiyecek-saklama": yiyecek_saklama,
    "hayatta_kalma/afet-cantasi": afet_cantasi,
}


def main():
    toplam = 0
    for kimlik, uret in KARTLAR.items():
        kat, ad = kimlik.split("/")
        klasor = KOK / kat / "gorseller" / ad
        klasor.mkdir(parents=True, exist_ok=True)
        for eski in klasor.glob("*.svg"):
            eski.unlink()
        for anahtar, icerik in uret().items():
            (klasor / f"{anahtar}.svg").write_text(icerik, encoding="utf-8")
            toplam += 1
    print(f"{toplam} çizim yazıldı")


if __name__ == "__main__":
    main()
