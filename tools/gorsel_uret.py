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


# ------------------------------------------------------------------ yiyecek parçaları
def sogutucu(x, y, w=200, h=110, ic=None, acik=False, yazi=None):
    """buzlu soğutucu kap; (x,y) sol alt köşe. ic: 'dolu' | 'yari' | 'eriyen' buz küplerini gösterir."""
    g = kutu(x, y - h, w, h, 10)
    if ic:
        sinir = {"dolu": y - h + 12, "yari": y - h / 2, "eriyen": y - h / 2 + 10}[ic]
        k = 22
        for cy in range(int(y - 12 - k), int(sinir) - 1, -(k + 6)):
            for cx in range(int(x + 12), int(x + w - 12 - k) + 1, k + 8):
                g += f'<rect x="{cx}" y="{cy}" width="{k}" height="{k}" rx="3" fill="#e9f3ff" fill-opacity=".18" class="ls"/>'
        if ic == "eriyen":
            g += f'<rect class="suf" x="{x + 4}" y="{y - 22}" width="{w - 8}" height="18"/>'
    kapak = kutu(x - 8, y - h - 22, w + 16, 24, 6) + kutu(x + w / 2 - 24, y - h - 32, 48, 10, 4, "ls")
    if acik == "sol":      # menteşe solda, kapak sağa doğru açılır
        kapak = f'<g transform="rotate(-28 {x - 8} {y - h})">{kapak}</g>'
    elif acik:
        kapak = f'<g transform="rotate(28 {x + w + 8} {y - h})">{kapak}</g>'
    g += kapak
    if yazi:
        g += t(x + w / 2, y - h / 2 + 7, yazi, "middle")
    return g


def konserve(x, y, s=1.0, hal=None, acik=False, yazi=None):
    """konserve kutusu; (x,y) taban ortası. hal: sisik | sizinti | pas | ezik"""
    r, ry, b = 30 * s, 8 * s, 80 * s
    if hal == "sisik":
        g = yol(f"M{x - r} {y - b} Q{x - r - 12 * s} {y - b / 2} {x - r} {y} Q{x} {y + 22 * s} {x + r} {y} "
                f"Q{x + r + 12 * s} {y - b / 2} {x + r} {y - b} Q{x} {y - b - 30 * s} {x - r} {y - b} Z", "l f")
        g += yol(f"M{x - r} {y - b} Q{x} {y - b + 8 * s} {x + r} {y - b}", "ls")
        return g + (t(x, y - b / 2 + 6, yazi, "middle", "ts") if yazi else "")
    if hal == "ezik":
        sol = f"L{x - r} {y - b * 0.7} L{x - r + 14 * s} {y - b * 0.55} L{x - r + 4 * s} {y - b * 0.38} L{x - r} {y - ry}"
    else:
        sol = f"L{x - r} {y - ry}"
    g = f'<path class="l f" d="M{x - r} {y - b} {sol} A{r} {ry} 0 0 0 {x + r} {y - ry} V{y - b} Z"/>'
    g += f'<ellipse class="l f" cx="{x}" cy="{y - b}" rx="{r}" ry="{ry}"/>'
    g += "".join(yol(f"M{x - r} {y - b * k} A{r} {ry} 0 0 0 {x + r} {y - b * k}", "ls") for k in (0.3, 0.75) if hal != "ezik" or k > 0.5)
    if acik:
        g += f'<ellipse class="l f" cx="{x - r * 0.6}" cy="{y - b - 30 * s}" rx="{r}" ry="{ry}" transform="rotate(-35 {x - r} {y - b})"/>'
        g += f'<ellipse class="suf" cx="{x}" cy="{y - b}" rx="{r - 4}" ry="{ry - 2}"/>'
    if hal == "sizinti":
        g += "".join(damla(x + dx * s, y - dy * s, .8 * s) for dx, dy in ((r / s + 6, 40), (r / s + 10, 16)))
        g += f'<ellipse class="suf" cx="{x + 30 * s}" cy="{y + 4}" rx="{34 * s}" ry="{6 * s}"/>'
    if hal == "pas":
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y - dy * s}" r="{rr * s}" fill="#c9783a" fill-opacity=".85"/>'
                     for dx, dy, rr in ((-14, 20, 6), (-4, 30, 4), (12, 54, 7), (18, 22, 4), (-18, 60, 5), (4, 66, 3), (-8, 44, 3)))
    if yazi:
        g += t(x, y - b / 2 + 2, yazi, "middle", "ts")
    return g


def damla(x, y, s=1.0):
    return f'<path class="suf" stroke="#7fd3ff" stroke-width="2" d="M{x} {y - 14 * s} Q{x + 8 * s} {y - 2 * s} {x} {y + 2 * s} Q{x - 8 * s} {y - 2 * s} {x} {y - 14 * s}Z"/>'


def et(x, y, s=1.0):
    """et parçası (kemikli); (x,y) merkez"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y + dy * s:.1f}"
    return (yol(f"M{P(-60, 0)} Q{P(-40, -50)} {P(20, -40)} Q{P(70, -30)} {P(60, 10)} Q{P(40, 50)} {P(-20, 40)} Q{P(-70, 35)} {P(-60, 0)} Z", "l f")
            + daire(x + 0 * s, y + 0 * s, 12 * s, "ls") + yol(f"M{P(-44, 4)} Q{P(-30, -30)} {P(18, -24)}", "ls"))


def sut(x, y, s=1.0):
    """süt kutusu; (x,y) taban ortası"""
    w, h = 50 * s, 90 * s
    return (kutu(x - w / 2, y - h, w, h, 2) + yol(f"M{x - w / 2} {y - h} L{x - w / 2 + 8 * s} {y - h - 24 * s} H{x + w / 2 - 8 * s} L{x + w / 2} {y - h}", "l f")
            + kutu(x - 6 * s, y - h - 34 * s, 12 * s, 10 * s, 1, "ls") + t(x, y - h / 2 + 6, "SÜT", "middle", "ts"))


def cuval(x, y, s=1.0, acik=False, yazi=None):
    """çuval / paket; (x,y) taban ortası"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(-50, 0)} Q{P(-62, 60)} {P(-36, 110)} L{P(36, 110)} Q{P(62, 60)} {P(50, 0)} Z", "l f")
    if acik:
        g += yol(f"M{P(-36, 110)} L{P(-48, 128)} M{P(36, 110)} L{P(50, 130)}", "l")
        g += f'<ellipse cx="{x}" cy="{y - 112 * s}" rx="{34 * s}" ry="{7 * s}" fill="#e9f3ff" fill-opacity=".45"/>'
    else:
        g += yol(f"M{P(-36, 110)} Q{P(0, 126)} {P(36, 110)} M{P(-10, 110)} L{P(0, 130)} L{P(10, 110)}", "ls")
    return g + (t(x, y - 50 * s, yazi, "middle", "ts") if yazi else "")


def kavanoz(x, y, s=1.0):
    """kapağı sıkı kavanoz; (x,y) taban ortası"""
    w, h = 80 * s, 100 * s
    return (yol(f"M{x - w / 2 + 6 * s} {y - h} Q{x - w / 2} {y - h + 14 * s} {x - w / 2} {y - h + 26 * s} V{y - 8 * s} Q{x - w / 2} {y} {x - w / 2 + 10 * s} {y} "
                f"H{x + w / 2 - 10 * s} Q{x + w / 2} {y} {x + w / 2} {y - 8 * s} V{y - h + 26 * s} Q{x + w / 2} {y - h + 14 * s} {x + w / 2 - 6 * s} {y - h} Z", "l f")
            + f'<rect x="{x - w / 2 + 4 * s}" y="{y - h * 0.62}" width="{w - 8 * s}" height="{h * 0.62 - 4 * s}" fill="#e9f3ff" fill-opacity=".22"/>'
            + kutu(x - w / 2 + 2 * s, y - h - 18 * s, w - 4 * s, 20 * s, 4)
            + "".join(cizgi(x + dx * s, y - h - 14 * s, x + dx * s, y - h - 2 * s, "ls") for dx in (-24, -12, 0, 12, 24)))


def bocek(x, y, s=1.0):
    g = "".join(f'<ellipse class="ls f" cx="{x + dx * s}" cy="{y}" rx="{rx * s}" ry="{ry * s}"/>' for dx, rx, ry in ((-12, 6, 5), (0, 5, 4), (13, 8, 6)))
    g += "".join(cizgi(x + dx * s, y, x + (dx + ex) * s, y + ey * s, "ls") for dx in (-2, 2, 6) for ex, ey in ((-6, 10), (-6, -10)))
    return g


def gunes(x, y, r=28):
    import math
    isin = "".join(cizgi(x + (r + 8) * math.cos(a), y + (r + 8) * math.sin(a), x + (r + 22) * math.cos(a), y + (r + 22) * math.sin(a), "ls")
                   for a in (i * math.pi / 4 for i in range(8)))
    return f'<circle class="a" cx="{x}" cy="{y}" r="{r}"/>' + isin


def sicak(x, y, n=3):
    """sıcaklık dalgaları, yukarı"""
    return "".join(yol(f"M{x + i * 22} {y} q-8 -10 0 -20 t0 -20", "ls") for i in range(n))


def cadir(x, y, w=220, h=150):
    """çadır; (x,y) taban ortası"""
    return (yol(f"M{x - w / 2} {y} L{x} {y - h} L{x + w / 2} {y} Z", "l f")
            + yol(f"M{x - 34} {y} L{x} {y - h * 0.62} L{x + 34} {y}", "l")
            + f'<path d="M{x - 32} {y - 1} L{x} {y - h * 0.6} L{x + 32} {y - 1} Z" fill="#06223f" fill-opacity=".85"/>')


def kasa(x, y, w=140, h=60):
    """tahta kasa; (x,y) sol alt"""
    return kutu(x, y - h, w, h, 2) + "".join(cizgi(x, y - h + k * h / 3, x + w, y - h + k * h / 3, "ls") for k in (1, 2)) + \
        cizgi(x + 10, y - h, x + 10, y, "ls") + cizgi(x + w - 10, y - h, x + w - 10, y, "ls")


def buyutec(x, y, r=50):
    return daire(x, y, r, "l") + f'<circle cx="{x}" cy="{y}" r="{r - 4}" fill="#e9f3ff" fill-opacity=".06"/>' + \
        cizgi(x + r * 0.72, y + r * 0.72, x + r * 1.5, y + r * 1.5, "y")


def yiyecek_saklama():
    c = {}
    c["uyari"] = svg("UYARI · YİYECEK",
                     yol("M80 90 Q150 70 175 140 L188 175 L175 182 Q183 210 165 228 Q150 262 95 252", "l") + daire(140, 135, 5, "ls")
                     + yol("M188 150 q14 -6 22 2 M190 138 q20 -10 32 0", "ls")
                     + f'<ellipse class="l f" cx="230" cy="200" rx="22" ry="12"/>' + cizgi(250, 198, 320, 190) + yasak(190, 180, 105)
                     + t(190, 315, "tadına, kokusuna bakma", "middle", "ts")
                     + kutu(410, 130, 100, 140, 6) + kutu(400, 110, 120, 22, 4) + "".join(cizgi(x, 150, x, 250, "ls") for x in (435, 460, 485))
                     + t(460, 315, "emin değilsen at", "middle", "ts"),
                     "Bozulmayı tadına ya da kokusuna bakarak anlayamazsın; emin değilsen at")
    c["adim-1"] = svg("ADIM 1 · SIRAYLA YE",
                      no(50, 60, "1") + t(80, 66, "önce", "start") + et(110, 200, .8) + sut(215, 260, .9)
                      + t(150, 310, "et, süt, pişmiş yemek", "middle", "ts")
                      + ok(272, 190, 322, 190)
                      + no(350, 60, "2") + t(380, 66, "sonra", "start") + konserve(395, 260, .9) + konserve(460, 260, .9) + cuval(530, 260, .7)
                      + t(460, 310, "kuru ve konserve", "middle", "ts"),
                      "Önce et, süt ve pişmiş yemek; sonra kuru ve konserve yiyecek")
    c["adim-2"] = svg("ADIM 2 · GÖLGEYE KOY",
                      cizgi(200, 30, 200, H - 50, "k") + cizgi(400, 30, 400, H - 50, "k")
                      + '<ellipse cx="100" cy="282" rx="90" ry="10" class="dm"/>' + zemin(280, 20, 185) + cizgi(42, 280, 46, 150) + '<ellipse class="l f" cx="105" cy="110" rx="82" ry="42"/>'
                      + sogutucu(75, 278, 110, 62) + tik(100, 40, .8) + t(100, 322, "gölgede", "middle", "ts")
                      + zemin(280, 215, 385) + sogutucu(245, 278, 110, 62)
                      + yol("M232 220 Q300 200 368 220 L372 262 Q366 270 360 262 L356 230 Q300 216 244 230 L240 262 Q234 270 228 262 Z", "l")
                      + "".join(cizgi(x, 226, x - 4, 248, "ls") for x in (270, 300, 330))
                      + tik(300, 40, .8) + t(300, 322, "gölge yoksa ört", "middle", "ts")
                      + zemin(280, 415, 580) + gunes(530, 90) + sogutucu(440, 278, 110, 62) + sicak(470, 180) + carpi(440, 50, 16)
                      + t(500, 322, "güneşte", "middle", "ts"),
                      "Soğutucu kap ağaç gölgesinde ya da üstü örtülü; güneşte bırakılmaz")
    c["adim-3"] = svg("ADIM 3 · AZ AÇ",
                      zemin(290) + sogutucu(60, 288, 190, 110, acik=True, yazi="İÇECEK")
                      + sise(110, 196, .55) + sise(150, 192, .6) + sise(190, 196, .55)
                      + egri_ok("M120 70 q40 -30 80 0", "ls") + t(160, 40, "sık açılır", "middle", "ts")
                      + sogutucu(350, 288, 190, 110, yazi="YİYECEK") + tik(445, 120, 1)
                      + t(445, 325, "kapağı kapalı kalsın", "middle", "ts"),
                      "İçecekler ayrı kapta; yiyecek kabının kapağı kapalı")
    c["adim-4"] = svg("ADIM 4 · DOLDUR",
                      iki_panel(sogutucu(55, 270, 190, 140, ic="dolu") + t(150, 315, "dolu: uzun süre soğuk", "middle", "ts"),
                                sogutucu(355, 270, 190, 140, ic="yari") + t(450, 315, "yarı boş: çabuk ısınır", "middle", "ts"), sol_ok=True),
                      "Dolu soğutucu kap soğuğu daha uzun tutar")
    c["adim-5"] = svg("ADIM 5 · BUZU YENİLE",
                      sogutucu(50, 290, 230, 140, ic="eriyen", acik="sol")
                      + damla(90, 170) + damla(240, 175) + etiket(150, 278, 120, 318, "eriyen buz", c="ts")
                      + kutu(410, 130, 140, 120, 8) + t(480, 120, "BUZ", "middle")
                      + "".join(f'<rect x="{x}" y="{y}" width="26" height="26" rx="3" fill="#e9f3ff" fill-opacity=".2" class="ls"/>'
                                for x, y in ((425, 150), (460, 152), (497, 148), (430, 190), (468, 194), (505, 190)))
                      + egri_ok("M400 190 Q350 120 300 175") + t(480, 290, "hemen yenisini koy", "middle", "ts"),
                      "Buz erimeye başlayınca hemen yeni buz koy")
    c["adim-6"] = svg("ADIM 6 · SAATİ SAY",
                      cizgi(300, 30, 300, H - 50, "k")
                      + saat(150, 150, 75, (0.43, -0.25), (0, -0.8)) + t(150, 270, "2 saat", "middle", "tb")
                      + t(150, 305, "soğuktan çıkan et, süt, yemek", "middle", "ts")
                      + gunes(345, 80, 22) + t(400, 86, "32 °C üstü", "start")
                      + saat(450, 175, 60, (0.25, -0.43), (0, -0.8)) + t(450, 270, "1 saat", "middle", "tb"),
                      "Soğuktan çıkan bozulabilir yiyecek 2 saat içinde; 32 derecenin üstünde 1 saat içinde yenir")
    c["adim-7"] = svg("ADIM 7 · AÇIK KONSERVE",
                      konserve(150, 270, 1.6, acik=True) + t(150, 315, "açtığını hemen ye", "middle", "ts")
                      + saat(440, 170, 60) + yasak(440, 170, 90) + t(440, 315, "bekletme", "middle", "ts"),
                      "Soğutma yoksa açılan konserve bekletilmeden yenir")
    k = "KURU YİYECEK"
    c["kuru-yiyecegi-sakla-1"] = svg(f"{k} 1 · SERİN TUT",
                                     iki_panel(zemin(280, 30, 270) + cadir(150, 280, 230, 160) + konserve(140, 278, .45) + konserve(162, 278, .45)
                                               + t(150, 318, "serin, kuru, karanlık", "middle", "ts"),
                                               zemin(280, 330, 570) + gunes(540, 135, 24) + konserve(410, 278, .9) + konserve(470, 278, .9) + sicak(410, 170)
                                               + t(450, 318, "güneş alan yer", "middle", "ts"), sol_ok=True),
                                     "Kuru ve konserve yiyecek çadırın içinde serin ve karanlıkta; güneşte değil")
    c["kuru-yiyecegi-sakla-2"] = svg(f"{k} 2 · YERDEN KALDIR",
                                     iki_panel(zemin(280, 30, 270) + kasa(80, 280, 140, 70) + konserve(115, 210, .75) + konserve(165, 210, .75) + cuval(205, 210, .45)
                                               + t(150, 318, "kasanın üstünde", "middle", "ts"),
                                               yol("M320 230 Q450 310 580 230", "l") + '<path class="suf" d="M352 248 Q450 300 548 248 Z"/>'
                                               + yol("M370 256 q20 -8 40 0 t40 0 t40 0 t40 0", "su") + konserve(430, 280, .8) + konserve(480, 276, .8)
                                               + t(450, 318, "su basan çukur", "middle", "ts"), sol_ok=True),
                                     "Yiyecek kasanın üstünde, yerden yüksekte; su basan çukurda değil")
    c["kuru-yiyecegi-sakla-3"] = svg(f"{k} 3 · SIKI KAPAT",
                                     cuval(130, 280, 1.1, acik=True, yazi="UN") + t(130, 318, "açılmış paket", "middle", "ts")
                                     + ok(225, 190, 330, 190)
                                     + kavanoz(420, 280, 1.5) + t(420, 318, "kapağı sıkı kap", "middle", "ts")
                                     + egri_ok("M352 92 q-14 -22 6 -34", "ls") + egri_ok("M488 92 q14 -22 -6 -34", "ls")
                                     + bocek(545, 250) + carpi(545, 250, 18) + bocek(550, 140) + carpi(550, 140, 18),
                                     "Açılmış un, şeker, kuru meyve kapağı sıkı kavanoza aktarılır; böcek giremez")
    c["kuru-yiyecegi-sakla-4"] = svg(f"{k} 4 · TARİH YAZ",
                                     kutu(50, 262, 500, 14, 2) + cizgi(64, 276, 64, 296) + cizgi(536, 276, 536, 296)
                                     + "".join(konserve(x, 262, 1.05) + kutu(x - 26, 262 - 54, 52, 24, 3, "ls f") + t(x, 262 - 36, d, "middle", "ts")
                                               for x, d in ((120, "03.26"), (240, "07.26"), (360, "10.26"), (480, "12.26")))
                                     + t(120, 120, "ÖNDE", "middle") + egri_ok("M120 130 q0 20 0 30", "ls")
                                     + t(130, 322, "eskisi: önce bunu ye", "middle", "ts") + t(480, 322, "yenisi: arkada", "middle", "ts"),
                                     "Yiyeceklerin üstüne tarih yazılır; eskisi önde durur, önce o yenir")
    c["kuru-yiyecegi-sakla-5"] = svg(f"{k} 5 · ARA ARA BAK",
                                     kavanoz(230, 290, 1.7) + damla(200, 210, .9) + damla(260, 190, .9) + bocek(235, 250, .9)
                                     + buyutec(245, 215, 85)
                                     + etiket(260, 190, 420, 130, "nem") + etiket(250, 252, 420, 240, "haşere izi"),
                                     "Kavanozda nem ya da haşere izi var mı, ara ara kontrol edilir")
    c["evde-elektrik-kesildiyse"] = svg("EVDE ELEKTRİK KESİLDİYSE",
                                        buzdolabi(40, 290, 110, 200, dondurucu=False) + tik(95, 60, .9)
                                        + t(95, 322, "kapalı tut", "middle", "ts")
                                        + saat(235, 150, 48, (0.5, 0), (0, -0.8)) + t(235, 240, "4 saat", "middle", "tb")
                                        + t(235, 268, "buzdolabı", "middle", "ts") + cizgi(330, 40, 330, H - 50, "k")
                                        + kutu(370, 110, 80, 150, 8) + '<rect x="374" y="114" width="72" height="142" fill="#e9f3ff" fill-opacity=".25"/>'
                                        + t(410, 290, "dolu: ~48 sa", "middle", "ts")
                                        + kutu(480, 110, 80, 150, 8) + '<rect x="484" y="188" width="72" height="68" fill="#e9f3ff" fill-opacity=".25"/>'
                                        + t(520, 290, "yarı: 24 sa", "middle", "ts") + t(465, 80, "dondurucu", "middle", "ts"),
                                        "Elektrik kesilince kapak açılmaz; buzdolabı 4 saat, dolu dondurucu 48, yarı dolu 24 saat")
    cel = lambda x, y: carpi(x + 62, y - 82, 10)
    c["bunlari-at"] = svg("BUNLARI AT",
                          cizgi(200, 20, 200, 320, "k") + cizgi(400, 20, 400, 320, "k") + cizgi(20, 170, 580, 170, "k")
                          + konserve(100, 125, .85, hal="sisik") + cel(100, 125) + t(100, 158, "şişmiş", "middle", "ts")
                          + konserve(285, 125, .85, hal="sizinti") + cel(300, 125) + t(300, 158, "sızdıran", "middle", "ts")
                          + konserve(500, 125, .85, hal="pas") + cel(500, 125) + t(500, 158, "çok paslı", "middle", "ts")
                          + konserve(100, 285, .85, hal="ezik") + cel(100, 285) + t(100, 318, "ezik, mührü bozuk", "middle", "ts")
                          + et(300, 232, .55) + damla(275, 272, .8) + damla(325, 276, .8) + t(300, 318, "buzu erimiş et", "middle", "ts") + cel(300, 285)
                          + '<path class="suf" d="M430 272 Q500 258 570 272 V292 H430 Z"/>' + konserve(500, 285, .8)
                          + yol("M430 272 q17 -8 35 0 t35 0 t35 0 t35 0", "su") + cel(500, 285) + t(500, 318, "sel suyu değmiş", "middle", "ts"),
                          "At: şişmiş, sızdıran, çok paslı, ezik konserve; buzu erimiş et; sel suyu değmiş yiyecek")
    return c


# ------------------------------------------------------------------ karbonmonoksit parçaları
def cadir_kesit(x, y, w=300, h=200, kapi_acik=False):
    """çadır, içi görünür (yalnız dış çizgi); (x,y) taban ortası"""
    g = f'<path d="M{x - w / 2} {y} L{x} {y - h} L{x + w / 2} {y} Z" fill="#e9f3ff" fill-opacity=".06"/>'
    g += yol(f"M{x - w / 2} {y} L{x} {y - h} L{x + w / 2} {y}")
    if kapi_acik:
        g += yol(f"M{x + w * 0.18} {y} L{x + w * 0.42} {y - h * 0.12} L{x + w * 0.5} {y}", "l f")
    return g


def mangal(x, y, s=1.0, yanik=True):
    """mangal; (x,y) ayakların değdiği zemin ortası"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(-50, 50)} Q{P(0, 10)} {P(50, 50)} Z", "l f") + yol(f"M{P(-30, 30)} L{P(-42, 0)} M{P(30, 30)} L{P(42, 0)}", "l")
    if yanik:
        g += "".join(f'<ellipse cx="{x + dx * s}" cy="{y - 52 * s}" rx="{9 * s}" ry="{5 * s}" fill="#ff8a3d"/>' for dx in (-24, -8, 8, 24))
        g += alev(x - 10 * s, y - 54 * s, .35 * s) + alev(x + 14 * s, y - 54 * s, .3 * s)
    return g


def co_bulut(x, y, s=1.0):
    return (f'<path class="dm" d="M{x - 60 * s} {y} c-20 0 -24 -34 0 -38 c4 -30 50 -34 60 -10 c16 -20 54 -10 50 16 '
            f'c24 4 20 32 -4 32 z" transform="translate(0 0)"/>'
            + t(x, y - 12 * s, "CO", "middle", "tb").replace('class="tb"', 'class="tb" style="fill:#0f3d6e"'))


def jenerator(x, y, s=1.0):
    """jeneratör; (x,y) taban ortası"""
    w, h = 110 * s, 70 * s
    return (kutu(x - w / 2, y - h, w, h, 6) + cizgi(x - w / 2 - 6, y - h - 10, x + w / 2 + 6, y - h - 10)
            + cizgi(x - w / 2, y - h, x - w / 2 - 6, y - h - 10) + cizgi(x + w / 2, y - h, x + w / 2 + 6, y - h - 10)
            + daire(x - 18 * s, y - h / 2, 16 * s, "ls") + kutu(x + 8 * s, y - h / 2 - 10 * s, 30 * s, 20 * s, 2, "ls")
            + yol(f"M{x + w / 2} {y - 20 * s} h14 q10 0 14 -10", "ls"))


def soba(x, y, s=1.0):
    """odun/kömür sobası, borulu; (x,y) taban ortası"""
    w, h = 90 * s, 120 * s
    return (kutu(x - w / 2, y - h, w, h, 8) + kutu(x - w / 2 + 14 * s, y - h + 50 * s, w - 28 * s, 40 * s, 4, "ls")
            + cizgi(x - w / 2 + 10, y, x - w / 2 + 10, y + 0) + kutu(x - 14 * s, y - h - 120 * s, 28 * s, 120 * s, 0)
            + kutu(x - 14 * s, y - h - 120 * s, 120 * s, 26 * s, 0))


def dedektor(x, y, r=40):
    return (daire(x, y, r, "l f") + daire(x, y, r * 0.6, "ls") + t(x, y + 7, "CO", "middle")
            + dalga(x + r * 0.6, y, 3, r * 0.9) + dalga(x - r * 0.6, y, 3, r * 0.9, -1))


def ay(x, y, r=26):
    return yol(f"M{x} {y - r} A{r} {r} 0 1 0 {x} {y + r} A{r * 0.6} {r} 0 0 1 {x} {y - r} Z", "l f")


def karbonmonoksit():
    c = {}
    c["uyari"] = svg("UYARI · KARBONMONOKSİT",
                     zemin(300) + cadir_kesit(260, 300, 420, 240) + yatan(110, 298, .95) + mangal(330, 298, .9)
                     + co_bulut(290, 140, .9) + yasak(260, 200, 115)
                     + t(500, 120, "görünmez", "middle") + t(500, 150, "kokusuz", "middle") + t(500, 180, "uyurken öldürür", "middle", "ts"),
                     "Çadırda yanan mangalla uyuyan kişi: karbonmonoksit görünmez ve kokusuz")
    c["adim-1"] = svg("ADIM 1 · FARK ET",
                      kisi(170, 300, 1.4, "yukari") + yol("M130 66 q20 -14 40 0 q20 14 40 0 M120 52 q30 -20 60 0 q30 20 60 0", "ls")
                      + etiket(205, 92, 300, 70, "baş ağrısı") + etiket(190, 110, 300, 120, "baş dönmesi") + etiket(175, 160, 300, 170, "bulantı, halsizlik")
                      + t(300, 250, "grip sanma", "start") + kisi(520, 300, .6, "yukari")
                      + t(520, 160, "yanındakilerde", "middle", "ts") + t(520, 182, "de var mı?", "middle", "ts"),
                      "Baş ağrısı, baş dönmesi, bulantı, halsizlik: karbonmonoksit olabilir")
    c["adim-2"] = svg("ADIM 2 · AÇ",
                      zemin(300) + cadir_kesit(240, 300, 360, 220, kapi_acik=True) + co_bulut(230, 190, .7)
                      + ok(330, 250, 450, 250) + ok(330, 210, 450, 190, "ls") + ok(340, 280, 460, 290, "ls")
                      + t(470, 120, "girişi hemen aç", "middle") + t(470, 148, "önce aç, sonra gir", "middle", "ts"),
                      "Çadırın girişi açılıyor, kirli hava dışarı çıkıyor")
    c["adim-3"] = svg("ADIM 3 · ÇIK",
                      zemin(300) + cadir_kesit(140, 300, 240, 180, kapi_acik=True) + co_bulut(130, 210, .55)
                      + kisi(330, 300, 1.1, "yan") + ok(380, 200, 470, 200) + agac(520, 300, 1.1) + gunes(560, 60, 20)
                      + t(420, 330, "açık havaya", "middle", "ts"),
                      "Herkes çadırdan açık havaya çıkıyor")
    c["adim-4"] = svg("ADIM 4 · ARA",
                      telefon(220, 280, 1.8) + dalga(300, 170, 3, 26)
                      + t(450, 160, "belirti olmasa", "middle") + t(450, 190, "bile ara", "middle"),
                      "112'yi ara, belirti olmasa bile")
    c["adim-5"] = svg("ADIM 5 · YATIR",
                      zemin(280) + yatan(160, 278, 1.6) + agac(500, 280, 1.2) + gunes(80, 70, 20)
                      + etiket(260, 252, 230, 150, "düz yere yatır", sol=True) + t(300, 325, "gereksiz hareket ettirme", "middle", "ts"),
                      "Açık havada düz yere yatırılmış kişi; hareket ettirilmiyor")
    c["korun-1"] = svg("KORUN 1 · DIŞARIDA TUT",
                       zemin(290) + cadir_kesit(150, 290, 240, 170) + yatan(80, 288, .7)
                       + mangal(430, 288, .9) + jenerator(525, 288, .55)
                       + ok(290, 250, 400, 250, "ls", True) + t(345, 235, "uzakta", "middle", "ts") + tik(460, 70)
                       + t(150, 325, "uyuduğun yer", "middle", "ts") + t(490, 325, "ocak, mangal: dışarıda", "middle", "ts"),
                       "Ocak, mangal ve jeneratör uyunan çadırın dışında ve uzağında")
    c["korun-2"] = svg("KORUN 2 · MANGALLA ISITMA",
                       zemin(300) + cadir_kesit(300, 300, 440, 250) + mangal(300, 298, 1.3) + yasak(300, 210, 100)
                       + t(300, 330, "mavi alevle yanıyor olsa bile içeri alma", "middle", "ts"),
                       "Çadırın içinde mangal yok")
    c["korun-3"] = svg("KORUN 3 · JENERATÖR UZAKTA",
                       zemin(290) + cadir_kesit(130, 290, 200, 150) + jenerator(480, 288, 1)
                       + ok(240, 250, 410, 250, "l", True) + t(325, 235, "en az 6 m", "middle", "tb")
                       + duman(520, 200, 2, 20, 60),
                       "Jeneratör çadırdan ve pencerelerden en az 6 metre uzakta")
    c["korun-4"] = svg("KORUN 4 · SOBA",
                       zemin(300) + soba(150, 300, 1.1) + ay(330, 90) + t(380, 98, "uyumadan önce", "start")
                       + t(380, 150, "yakıt koyma", "start", "ts") + t(380, 180, "sık havalandır", "start", "ts")
                       + t(380, 210, "lodosta, uyurken söndür", "start", "ts") + carpi(150, 210, 22),
                       "Soba: uyumadan önce yakıt koyma, sık havalandır, uyurken söndür")
    c["korun-5"] = svg("KORUN 5 · HAVA YOLU",
                       zemin(300) + cadir_kesit(300, 300, 420, 240) + yatan(220, 298, .9)
                       + kutu(282, 70, 36, 20, 4, "ls") + egri_ok("M300 120 Q300 60 360 30", "su")
                       + egri_ok("M560 280 Q480 280 440 270", "su") + t(400, 30, "kirli hava çıkar", "start", "ts") + t(480, 328, "temiz hava girer", "middle", "ts"),
                       "Çadırda temiz hava girişi ve üstte kirli hava çıkışı")
    c["korun-6"] = svg("KORUN 6 · DEDEKTÖR",
                       zemin(300) + yatan(150, 298, 1.2) + dedektor(450, 150, 50) + t(450, 250, "pilli, çalışır halde", "middle", "ts"),
                       "Uyunan yerde pilli karbonmonoksit dedektörü")
    return c


# ------------------------------------------------------------------ sel, yangın, hijyen, kene parçaları
def sel_suyu(y, x1=20, x2=W - 20, derin=40):
    """akan sel suyu; üst yüzey y"""
    d = f"M{x1} {y} " + " ".join(f"q15 -10 30 0 t30 0" for _ in range(int((x2 - x1) / 60))) + f" V{y + derin} H{x1} Z"
    return f'<path class="suf" d="{d}"/>' + yol(f"M{x1} {y} " + " ".join("q15 -10 30 0 t30 0" for _ in range(int((x2 - x1) / 60))), "su")


def akinti(x, y, n=3):
    return "".join(yol(f"M{x} {y + i * 18} q20 -8 40 0 t40 0", "su") for i in range(n))


def araba(x, y, s=1.0):
    """yandan araba; (x,y) teker altı sol"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (yol(f"M{P(0, 20)} L{P(0, 50)} L{P(40, 54)} L{P(70, 86)} L{P(150, 86)} L{P(185, 54)} L{P(220, 50)} L{P(220, 20)} Z", "l f")
            + yol(f"M{P(78, 80)} L{P(108, 80)} L{P(108, 58)} L{P(52, 56)} Z M{P(116, 80)} L{P(146, 80)} L{P(172, 56)} L{P(116, 58)} Z", "ls")
            + daire(x + 45 * s, y - 18 * s, 18 * s, "l f") + daire(x + 175 * s, y - 18 * s, 18 * s, "l f"))


def tepe(x1, x2, y, h):
    return yol(f"M{x1} {y} Q{(x1 + x2) / 2} {y - h * 2} {x2} {y}", "l f")


def cop_kutusu(x, y, s=1.0):
    """kapaklı çöp kutusu; (x,y) taban ortası"""
    w, h = 80 * s, 100 * s
    return (kutu(x - w / 2, y - h, w, h, 4) + kutu(x - w / 2 - 8 * s, y - h - 16 * s, w + 16 * s, 16 * s, 3)
            + "".join(cizgi(x + dx * s, y - h + 14 * s, x + dx * s, y - 12 * s, "ls") for dx in (-18, 0, 18)))


def kurek(x, y, s=1.0):
    """kürek; (x,y) ağız ucu"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (yol(f"M{P(0, 0)} Q{P(-22, 20)} {P(-14, 48)} L{P(14, 56)} Q{P(30, 30)} {P(0, 0)} Z", "l f")
            + cizgi(x + 0 * s, y - 52 * s, x + 30 * s, y - 160 * s) + cizgi(x + 18 * s, y - 160 * s, x + 44 * s, y - 158 * s))


def cukur(x, y, w=140, d=60, dolu=False):
    """zeminde çukur kesiti; (x,y) ağız ortası"""
    g = f'<path d="M{x - w / 2} {y} L{x - w / 2 + 10} {y + d} H{x + w / 2 - 10} L{x + w / 2} {y} Z" fill="#06223f"/>'
    g += yol(f"M{x - w / 2} {y} L{x - w / 2 + 10} {y + d} H{x + w / 2 - 10} L{x + w / 2} {y}")
    if dolu:
        g += f'<path d="M{x - w / 2 + 4} {y + 2} L{x - w / 2 + 12} {y + d - 2} H{x + w / 2 - 12} L{x + w / 2 - 4} {y + 2} Z" fill="#8a6a44" fill-opacity=".8"/>'
    return g


def sabun(x, y, s=1.0):
    g = kutu(x - 40 * s, y - 26 * s, 80 * s, 26 * s, 10)
    g += "".join(daire(x + dx * s, y - dy * s, r * s, "ls") for dx, dy, r in ((-24, 44, 9), (2, 58, 12), (28, 42, 7), (-6, 84, 6)))
    return g


def el(x, y, s=1.0, ayna=False):
    """basit el silueti (avuç ve dört parmak); (x,y) bilek"""
    k = -1 if ayna else 1
    P = lambda dx, dy: f"{x + k * dx * s:.1f} {y - dy * s:.1f}"
    return (yol(f"M{P(-18, 0)} L{P(-22, 40)} L{P(-26, 84)} Q{P(-20, 92)} {P(-14, 84)} L{P(-10, 56)} L{P(-8, 96)} Q{P(-1, 104)} {P(6, 96)} "
                f"L{P(6, 58)} L{P(12, 92)} Q{P(19, 98)} {P(24, 90)} L{P(20, 54)} L{P(30, 80)} Q{P(37, 84)} {P(40, 76)} L{P(32, 40)} "
                f"L{P(46, 36)} Q{P(54, 26)} {P(44, 20)} L{P(24, 18)} L{P(18, 0)}", "l f"))


def bidon(x, y, s=1.0):
    """musluklu su bidonu; (x,y) taban ortası"""
    w, h = 90 * s, 120 * s
    return (kutu(x - w / 2, y - h, w, h, 10) + kutu(x - 14 * s, y - h - 14 * s, 28 * s, 14 * s, 3)
            + f'<rect class="suf" x="{x - w / 2 + 4}" y="{y - h * 0.6}" width="{w - 8}" height="{h * 0.6 - 4}"/>'
            + kutu(x + w / 2, y - 34 * s, 22 * s, 10 * s, 2) + cizgi(x + w / 2 + 16 * s, y - 24 * s, x + w / 2 + 16 * s, y - 16 * s, "su"))


def kene(x, y, s=1.0):
    """kene, üstten; (x,y) gövde merkezi"""
    g = "".join(yol(f"M{x + a * 10 * s} {y + b * 4 * s} q{a * 18 * s} {(-14 + b * 8) * s} {a * 30 * s} {(-4 + b * 16) * s}", "ls")
                for a in (-1, 1) for b in (-1.5, -0.5, 0.5, 1.5))
    g += f'<ellipse class="l f" cx="{x}" cy="{y + 6 * s}" rx="{18 * s}" ry="{24 * s}"/>'
    g += f'<ellipse class="l f" cx="{x}" cy="{y - 24 * s}" rx="{8 * s}" ry="{8 * s}"/>' + cizgi(x, y - 32 * s, x, y - 40 * s, "ls")
    return g


def cimbiz(x, y, s=1.0):
    """cımbız; (x,y) uç"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return yol(f"M{P(-3, 0)} L{P(-14, 120)} Q{P(0, 132)} {P(14, 120)} L{P(3, 0)}", "l")


def yilan(x, y, s=1.0):
    """yerde kıvrılan yılan; (x,y) kuyruk ucu"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(0, 0)} C{P(40, 30)} {P(80, -20)} {P(120, 10)} S{P(190, 40)} {P(230, 30)}", "l").replace('class="l"', 'class="l" style="stroke-width:16;stroke:#e9f3ff"')
    g += yol(f"M{P(0, 0)} C{P(40, 30)} {P(80, -20)} {P(120, 10)} S{P(190, 40)} {P(230, 30)}", "l").replace('class="l"', 'class="l" style="stroke-width:9;stroke:#0f3d6e"')
    g += f'<ellipse class="l f" cx="{x + 248 * s}" cy="{y - 34 * s}" rx="{22 * s}" ry="{13 * s}"/>' + daire(x + 256 * s, y - 38 * s, 2.5 * s, "ls")
    g += yol(f"M{P(270, 34)} l{10 * s} {-4 * s} m{-10 * s} {4 * s} l{10 * s} {4 * s}", "y").replace('class="y"', 'class="y" style="stroke-width:3"')
    return g


def akrep(x, y, s=1.0):
    """akrep, üstten; (x,y) gövde merkezi"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y + dy * s:.1f}"
    g = "".join(yol(f"M{P(a * 12, b)} l{a * 26 * s} {(b / 3 - 6) * s} l{a * 8 * s} {14 * s}", "ls") for a in (-1, 1) for b in (-10, 0, 10, 20))
    g += f'<ellipse class="l f" cx="{x}" cy="{y + 4 * s}" rx="{16 * s}" ry="{30 * s}"/>'
    for a in (-1, 1):
        g += yol(f"M{P(a * 8, -24)} L{P(a * 30, -50)} L{P(a * 22, -70)}", "l")
        g += f'<ellipse class="l f" cx="{x + a * 24 * s}" cy="{y - 82 * s}" rx="{10 * s}" ry="{14 * s}"/>'
    g += yol(f"M{P(0, 34)} q{0} {30 * s} {20 * s} {50 * s} q{24 * s} {20 * s} {40 * s} {-6 * s} q{12 * s} {-24 * s} {-6 * s} {-30 * s}", "l")
    g += yol(f"M{P(54, 48)} l{-10 * s} {-8 * s}", "y").replace('class="y"', 'class="y" style="stroke-width:4"')
    return g


def kol(x, y, s=1.0, bandaj=False):
    """yatay uzanmış kol (omuz solda, el sağda); (x,y) kolun alt çizgisi sol"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(0, 0)} L{P(300, 6)} Q{P(330, 0)} {P(350, 10)} L{P(372, 14)} Q{P(382, 26)} {P(368, 36)} L{P(330, 40)} L{P(300, 46)} L{P(0, 50)} Z", "l f")
    if bandaj:
        g += "".join(f'<rect x="{x + bx * s}" y="{y - 52 * s}" width="{12 * s}" height="{56 * s}" fill="#e9f3ff" fill-opacity=".35" class="ls"/>'
                     for bx in range(120, 280, 18))
    return g


def isaret_nokta(x, y, r=8):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ff5a52"/>'


# ------------------------------------------------------------------ yeni kartlar
def sel_aninda():
    c = {}
    c["uyari"] = svg("UYARI · SEL",
                     sel_suyu(240, 20, 580, 90) + kisi(200, 300, 1.1) + akinti(300, 270) + yasak(200, 200, 100)
                     + etiket(560, 240, 500, 120, "15–20 cm", sol=True) + t(450, 170, "akan su devirir", "middle", "ts"),
                     "Hızla akan 15–20 santimlik sel suyu insanı devirebilir; sel suyuna girme")
    c["adim-1"] = svg("ADIM 1 · YÜKSEĞE ÇIK",
                      sel_suyu(270, 20, 330, 60) + tepe(300, 580, 300, 120) + kisi(450, 180, .8) + egri_ok("M200 250 Q300 170 400 160")
                      + t(150, 200, "talimat bekleme", "middle", "ts") + tik(560, 70),
                      "Su yükselirken talimat beklemeden tepeye, yüksek yere çık")
    c["adim-2"] = svg("ADIM 2 · UZAK DUR",
                      yol("M20 140 L180 140 L250 300 L350 300 L420 140 L580 140", "l") + '<path class="suf" d="M235 270 L250 300 L350 300 L365 270 Z"/>'
                      + akinti(255, 280, 1) + t(300, 250, "dere yatağı", "middle", "ts") + carpi(300, 200, 22)
                      + kisi(500, 140, .7) + ok(450, 175, 570, 175, "ls") + t(510, 205, "uzaklaş", "middle", "ts"),
                      "Dere yatağı, hendek ve vadiden uzaklaş")
    c["adim-3"] = svg("ADIM 3 · ÇANTANI AL",
                      canta(150, 290, 1.4) + t(150, 325, "afet çantası", "middle", "ts")
                      + kutu(330, 110, 90, 140, 6) + "".join(kutu(345, 125 + i * 38, 60, 26, 3, "ls") for i in range(3)) + t(375, 280, "sigorta", "middle", "ts")
                      + daire(500, 180, 40, "l f") + cizgi(470, 180, 530, 180) + t(500, 260, "gaz vanası", "middle", "ts")
                      + t(430, 60, "zamanın varsa kapat", "middle"),
                      "Afet çantasını al; zaman varsa elektrik sigortasını ve gaz vanasını kapat")
    c["adim-4"] = svg("ADIM 4 · ARACI BIRAK",
                      sel_suyu(250, 20, 400, 60) + araba(70, 300, 1.05) + carpi(180, 120, 22)
                      + tepe(380, 590, 300, 90) + kisi(500, 210, .7) + ok(310, 200, 440, 170)
                      + t(150, 330, "su kaplı yola girme", "middle", "ts") + t(490, 330, "arızalanırsa terk et", "middle", "ts"),
                      "Su kaplı yola araçla girme; araç arızalanırsa terk edip yükseğe çık")
    c["adim-5"] = svg("ADIM 5 · AÇIK ALAN",
                      tepe(60, 560, 310, 120) + kisi(250, 214, .7) + agac(330, 194, .8) + bulut(140, 70) + bulut(470, 60)
                      + yol("M300 40 l-16 34 h16 l-14 32", "a").replace('class="a"', 'class="a" style="fill:none;stroke:#ffd27a;stroke-width:4"')
                      + t(470, 140, "tepeye çık,", "middle", "ts") + t(470, 162, "en yüksek nokta olma", "middle", "ts"),
                      "Açık alanda tepeye çık ama en yüksek nokta sen olma")
    c["adim-6"] = svg("ADIM 6 · FENER",
                      iki_panel(fener(150, 180, 1.4) + yol("M210 160 L290 120 L290 240 L210 200 Z", "ls") + t(150, 300, "pilli fener", "middle", "ts"),
                                kutu(436, 150, 28, 120, 4) + alev(450, 148, .6) + t(450, 300, "mum", "middle", "ts"), sol_ok=True),
                      "Işık için pilli fener doğru, mum yanlış")
    c["sel-gectikten-sonra"] = svg("SEL GEÇTİKTEN SONRA",
                                   bina(40, 300, 160, 200, hasar=True) + t(120, 330, "hasara bak", "middle", "ts")
                                   + yol("M260 300 L300 220 L330 260 L360 210", "l") + alev(300, 210, .3) + yasak(310, 250, 60) + t(310, 330, "kopuk kablo", "middle", "ts")
                                   + sise(480, 300, 1.2) + t(480, 330, "şişe suyu", "middle", "ts") + t(300, 50, "\"geri dönün\" denmeden dönme", "middle"),
                                   "Sel sonrası: hasar kontrolü, kopuk kabloya dokunma, şişe suyu")
    return c


def orman_yangini():
    c = {}
    orman = lambda x0, n, s=.8: "".join(agac(x0 + i * 60, 300, s) for i in range(n))
    alevler = lambda x0, n: "".join(alev(x0 + i * 50, 300 - (i % 2) * 6, .9 + (i % 2) * .3) for i in range(n))
    c["uyari"] = svg("UYARI · ORMAN YANGINI",
                     zemin(300) + orman(40, 4) + alevler(60, 4) + duman(80, 150, 4, 50, 110)
                     + kisi(470, 300, 1) + ok(500, 220, 580, 220) + t(470, 90, "tahliye denince", "middle") + t(470, 118, "beklemeden çık", "middle"),
                     "Orman yanarken tahliye denince beklemeden çık")
    c["adim-1"] = svg("ADIM 1 · HABER VER",
                      orman(40, 3, .7) + alev(100, 300, .8) + duman(80, 200, 2, 40, 80) + zemin(300, 20, 240)
                      + telefon(400, 270, 1.6) + dalga(470, 175, 3, 24) + t(400, 310, "yer ve ne yanıyor", "middle", "ts"),
                      "Yangını görünce 112'yi ara, yeri ve ne yandığını söyle")
    c["adim-2"] = svg("ADIM 2 · TAHLİYEYE UY",
                      zemin(300) + alevler(40, 3) + duman(50, 180, 3, 50, 90) + kisi(330, 300, 1, "yan") + kisi(400, 300, .8, "yan")
                      + ok(440, 220, 570, 220) + t(450, 90, "tereddüt etme", "middle"),
                      "Tahliye talimatında tereddüt etmeden çık")
    c["adim-3"] = svg("ADIM 3 · DUMANDAN KORUN",
                      zemin(300) + '<rect class="dm" x="20" y="30" width="560" height="140"/>'
                      + cok_kisi(330, 296, 1.4, kol="yere") + kutu(386, 228, 34, 20, 6, "ls f").replace('class="ls f"', 'class="ls f" style="fill:#7fd3ff;fill-opacity:.6"')
                      + etiket(404, 238, 480, 200, "ıslak bez") + ok(440, 280, 540, 280, "ls") + t(300, 325, "eğil, gerekirse sürün", "middle", "ts"),
                      "Duman üstte; ağzı burnu ıslak bezle kapatıp eğilerek ilerle")
    c["adim-4"] = svg("ADIM 4 · YOLDA DİKKAT",
                      zemin(290) + araba(200, 290, 1) + '<rect class="dm" x="300" y="110" width="280" height="180"/>'
                      + duman(380, 200, 3, 50, 80) + t(200, 120, "görüş kapanır,", "middle") + t(200, 148, "çok yavaş git", "middle"),
                      "Duman görüşü kapatır; araçla çok yavaş git")
    c["adim-5"] = svg("ADIM 5 · DUR, YAT, YUVARLAN",
                      zemin(300) + no(70, 60, "1") + kisi(110, 300, .9) + no(250, 60, "2") + yatan(230, 298, .8)
                      + no(440, 60, "3") + yatan(400, 298, .8) + egri_ok("M420 250 q40 -40 80 0", "ls") + t(300, 330, "koşma", "middle", "ts"),
                      "Giysin tutuşursa: dur, yere yat, yuvarlan")
    c["adim-6"] = svg("ADIM 6 · YANIĞI SOĞUT",
                      kol(60, 250, .9) + '<ellipse cx="290" cy="228" rx="34" ry="12" fill="#ff8a3d" fill-opacity=".7"/>'
                      + "".join(cizgi(x, 60, x, 200, "su") for x in (270, 290, 310)) + kutu(240, 30, 100, 30, 4) + t(290, 320, "hemen soğuk su", "middle", "ts"),
                      "Yanan yeri hemen soğuk suya tut")
    c["dumanli-bolgedeysen"] = svg("DUMANLI BÖLGEDEYSEN",
                                   '<rect class="dm" x="20" y="30" width="560" height="270"/>' + bina(170, 300, 260, 200)
                                   + t(300, 330, "içeride kal, kapı ve pencere kapalı", "middle", "ts"),
                                   "Dumanlı bölgede içeride kal, kapı ve pencereler kapalı")
    return c


def tuvalet_hijyen():
    c = {}
    c["uyari"] = svg("UYARI · HİJYEN",
                     sabun(160, 260, 1.4) + el(330, 300, 1.2) + el(450, 300, 1.2, ayna=True)
                     + "".join(cizgi(x, 60, x, 150, "su") for x in (370, 390, 410)) + t(300, 330, "elini sık sık sabunla yıka", "middle", "ts"),
                     "Elini sık sık sabunla yıka")
    c["adim-1"] = svg("ADIM 1 · YER SEÇ",
                      zemin(290) + yol("M20 270 q40 -10 80 0 t80 0", "su") + t(100, 250, "dere, kuyu", "middle", "ts")
                      + ok(200, 230, 420, 230, "l", True) + t(310, 215, "uzakta", "middle")
                      + cukur(480, 290, 120, 50) + kurek(540, 288, .7),
                      "Tuvalet çukuru dereden ve kuyudan uzakta")
    c["adim-2"] = svg("ADIM 2 · KAZ",
                      zemin(180) + cukur(300, 180, 120, 130) + ok(240, 160, 360, 160, "ls", True) + t(300, 145, "30 cm", "middle")
                      + ok(390, 180, 390, 310, "ls", True) + t(400, 255, "1–1,5 m", "start") + kurek(150, 178, 1),
                      "Hendek: 30 santim en, 1–1,5 metre derinlik")
    c["adim-3"] = svg("ADIM 3 · ÖRT",
                      zemin(240) + cukur(250, 240, 160, 80) + f'<path d="M190 300 Q250 284 310 300 L310 316 H190 Z" fill="#8a6a44"/>'
                      + kurek(380, 236, .9) + egri_ok("M360 150 Q300 120 270 210", "ls") + kutu(150, 220, 200, 14, 3) + t(250, 60, "üstünü toprakla ört", "middle")
                      + t(250, 90, "ağzını kapalı tut", "middle", "ts"),
                      "Her kullanımdan sonra toprakla ört, çukurun ağzı kapalı")
    c["adim-4"] = svg("ADIM 4 · YIKA",
                      sabun(110, 280, 1.1) + el(260, 290, 1.1) + el(360, 290, 1.1, ayna=True) + "".join(cizgi(x, 60, x, 160, "su") for x in (295, 310, 325))
                      + t(500, 110, "tuvaletten sonra", "middle", "ts") + t(500, 140, "bez değiştirince", "middle", "ts")
                      + t(500, 170, "yemekten önce", "middle", "ts") + t(500, 200, "yemek hazırlarken", "middle", "ts"),
                      "Tuvaletten sonra, bez değiştirince, yemekten ve hazırlamadan önce el yıkanır")
    c["adim-5"] = svg("ADIM 5 · SABUN YOKSA",
                      sise(220, 290, 1.4, dolu=False) + kutu(196, 160, 48, 36, 4, "ls") + t(220, 186, "%60", "middle", "ts")
                      + el(380, 290, 1.1) + t(220, 325, "en az %60 alkollü", "middle", "ts"),
                      "Sabun yoksa en az yüzde 60 alkollü el dezenfektanı")
    c["adim-6"] = svg("ADIM 6 · UZAKTA YIKAN",
                      zemin(290) + yol("M20 270 q40 -10 80 0 t80 0", "su") + t(90, 250, "içme suyu", "middle", "ts")
                      + ok(190, 230, 400, 230, "l", True) + t(295, 215, "en az 50 m", "middle", "tb")
                      + kutu(440, 240, 120, 50, 8) + '<rect class="suf" x="444" y="250" width="112" height="36"/>' + t(500, 325, "yıkanma, çamaşır", "middle", "ts"),
                      "Yıkanma ve çamaşır içme suyundan en az 50 metre uzakta")
    c["adim-7"] = svg("ADIM 7 · KAPAT",
                      cop_kutusu(160, 290, 1.3) + t(160, 325, "çöp kapalı", "middle", "ts")
                      + zemin(250, 300, 580) + cukur(440, 250, 160, 70, dolu=True) + t(440, 190, "dolmaya yakınken", "middle", "ts")
                      + t(440, 214, "toprakla kapat", "middle", "ts"),
                      "Çöp kapalı; tuvalet çukuru dolmaya yakınken toprakla kapatılır")
    return c


def kene_yilan_akrep():
    c = {}
    c["uyari"] = svg("UYARI · KENE, YILAN",
                     kene(140, 170, 1.6) + el(140, 320, .8) + yasak(140, 200, 100)
                     + kol(300, 230, .7) + cizgi(430, 170, 470, 250, "y") + yasak(460, 210, 90)
                     + t(140, 330, "çıplak elle dokunma", "middle", "ts") + t(460, 330, "kesme, emme, turnike yok", "middle", "ts"),
                     "Keneye çıplak elle dokunma; yılan ısırığını kesme, emme, turnike yapma")
    c["adim-1"] = svg("KENE 1 · ÖRTÜN",
                      kisi(180, 300, 1.6) + yol("M148 300 L150 250 M212 300 L210 250", "l") + kutu(140, 280, 24, 20, 3, "ls") + kutu(196, 280, 24, 20, 3, "ls")
                      + etiket(205, 290, 300, 290, "paça çorabın içinde") + etiket(180, 150, 300, 150, "açık renk giysi")
                      + f'<rect x="380" y="230" width="180" height="40" fill="#e9f3ff" fill-opacity=".55"/>' + t(470, 220, "açık renkli örtü", "middle", "ts"),
                      "Açık renkli, vücudu örten giysi; paçalar çorap içinde; açık renkli örtü")
    c["adim-2"] = svg("KENE 2 · KONTROL ET",
                      kisi(300, 310, 1.9, "yan")
                      + isaret_nokta(318, 40) + isaret_nokta(300, 52) + isaret_nokta(268, 92) + isaret_nokta(332, 92)
                      + isaret_nokta(300, 180) + isaret_nokta(284, 248) + isaret_nokta(316, 248)
                      + t(80, 60, "kulak arkası, ense,", "start", "ts") + t(80, 82, "saç dibi", "start", "ts") + t(400, 100, "koltuk altı", "start", "ts")
                      + t(400, 190, "kasık", "start", "ts") + t(400, 255, "diz arkası", "start", "ts"),
                      "Kene kontrolü: kulak arkası, ense, saç dibi, koltuk altı, kasık, diz arkası")
    c["adim-3"] = svg("KENE 3 · ÇIKAR",
                      zemin(260, 60, 540) + kene(300, 226, 1.3) + cimbiz(300, 214, 1.2) + ok(380, 200, 380, 80)
                      + t(400, 150, "yukarı, ezmeden", "start", "ts") + etiket(296, 214, 240, 110, "cilde en yakın yer", sol=True)
                      + t(300, 310, "eldiven, bez, poşet ya da cımbız", "middle", "ts"),
                      "Keneyi cımbız ya da bariyerle, cilde en yakın yerden tutup yukarı çekerek çıkar")
    c["adim-4"] = svg("KENE 4 · 10 GÜN İZLE",
                      kutu(90, 80, 220, 200, 8) + "".join(cizgi(90 + i * 44, 80, 90 + i * 44, 280, "ls") for i in range(1, 5))
                      + "".join(cizgi(90, 80 + j * 50, 310, 80 + j * 50, "ls") for j in range(1, 4)) + t(200, 310, "10 gün", "middle", "tb")
                      + t(440, 120, "ateş, halsizlik", "middle", "ts") + t(440, 145, "ağrı, bulantı, ishal", "middle", "ts")
                      + ok(440, 170, 440, 220) + t(440, 250, "sağlık kuruluşu", "middle"),
                      "Kene sonrası 10 gün içinde ateş, halsizlik olursa sağlık kuruluşuna git")
    c["yilan-isirirsa-1"] = svg("YILAN 1 · ZEHİRLİ SAY",
                                zemin(290) + yilan(130, 270, 1.2) + t(300, 90, "her ısırık zehirli sayılır", "middle"),
                                "Her yılan ısırığını zehirli kabul et")
    c["yilan-isirirsa-2"] = svg("YILAN 2 · YATIR",
                                zemin(280) + yatan(160, 278, 1.6) + t(300, 100, "hareket ettirme, sakinleştir", "middle"),
                                "Isırılan kişiyi yatır, hareket ettirme")
    c["yilan-isirirsa-3"] = svg("YILAN 3 · ÇIKAR",
                                kol(40, 240, 1) + daire(330, 210, 18, "l") + kutu(240, 194, 40, 52, 6) + daire(260, 220, 12, "ls")
                                + ok(260, 180, 260, 90) + ok(330, 180, 380, 100) + t(300, 320, "yüzük, saat, sıkı giysi", "middle", "ts"),
                                "Yüzüğü ve saati çıkar")
    c["yilan-isirirsa-4"] = svg("YILAN 4 · SAR",
                                kol(40, 240, 1, bandaj=True) + isaret_nokta(200, 216, 6) + t(300, 320, "gevşek bandaj, dolaşım kesilmesin", "middle", "ts")
                                + yasak(500, 120, 50) + cizgi(470, 120, 530, 120, "l") + t(500, 70, "turnike yok", "middle", "ts"),
                                "Kol üstünde dolaşımı engellemeyen bandaj; turnike yok")
    c["yilan-isirirsa-5"] = svg("YILAN 5 · ARA",
                                telefon(200, 280, 1.8) + dalga(280, 170, 3, 26) + yatan(350, 290, .9) + kisi(550, 300, .8)
                                + t(450, 100, "ekip gelene kadar", "middle", "ts") + t(450, 124, "yanında kal", "middle", "ts"),
                                "112'yi ara, ekip gelene kadar yanında kal")
    c["akrep-sokarsa-1"] = svg("AKREP 1 · SAKİNLEŞTİR",
                               akrep(140, 180, 1.2) + kol(260, 250, .8) + t(420, 100, "sokulan yeri", "middle") + t(420, 128, "hareket ettirme", "middle"),
                               "Akrep sokmasında sakinleştir, sokulan yeri hareket ettirme")
    c["akrep-sokarsa-2"] = svg("AKREP 2 · YIKA",
                               kol(40, 250, .9) + sabun(470, 140, .9) + "".join(cizgi(x, 60, x, 200, "su") for x in (270, 290, 310)) + kutu(240, 30, 100, 30, 4)
                               + t(300, 320, "su ve sabunla", "middle", "ts"),
                               "Sokulan yeri su ve sabunla yıka")
    c["akrep-sokarsa-3"] = svg("AKREP 3 · SOĞUT",
                               kol(40, 250, .9) + kutu(250, 170, 90, 50, 8, "l f") + "".join(kutu(262 + i * 24, 182, 16, 16, 2, "ls") for i in range(3))
                               + saat(480, 140, 50, (0.5, 0), (0, 0.8)) + t(480, 230, "15 dakika", "middle", "tb"),
                               "Akrep sokmasında 15 dakika soğuk uygula")
    c["akrep-sokarsa-4"] = svg("AKREP 4 · SAR VE ARA",
                               kol(20, 250, .85, bandaj=True) + telefon(480, 290, 1.4) + t(200, 320, "gevşek bandaj", "middle", "ts"),
                               "Dolaşımı engellemeyen bandaj sar, 112'yi ara")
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
    "hayatta_kalma/karbonmonoksit": karbonmonoksit,
    "hayatta_kalma/sel-aninda": sel_aninda,
    "hayatta_kalma/orman-yangini": orman_yangini,
    "hayatta_kalma/tuvalet-hijyen": tuvalet_hijyen,
    "hayatta_kalma/kene-yilan-akrep": kene_yilan_akrep,
}


# ================================================================== LİSTE İKONLARI
# Liste ekranındaki karolar için kartın ana temasını gösteren tek çizim (ikon.svg). Yazı yok.
IW, IH = 600, 420


def ikon(govde: str, aciklama: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {IW} {IH}" role="img" aria-label="{aciklama}">'
            f"<title>{aciklama}</title>{STIL}<style>.l{{stroke-width:7}}.ls{{stroke-width:4.5}}</style>{TANIM}"
            f'<rect width="{IW}" height="{IH}" fill="#0f3d6e"/><rect width="{IW}" height="{IH}" fill="url(#iz)"/>'
            f'<rect width="{IW}" height="{IH}" fill="url(#iz5)"/>{govde}</svg>')


def _kar_tanesi(x, y, r):
    import math
    g = ""
    for i in range(3):
        a = i * math.pi / 3
        dx, dy = r * math.cos(a), r * math.sin(a)
        g += cizgi(x - dx, y - dy, x + dx, y + dy)
        for k in (-1, 1):
            ux, uy = x + k * dx * .62, y + k * dy * .62
            yon = a if k > 0 else a + math.pi
            for b in (yon + 0.8, yon - 0.8):
                g += cizgi(ux, uy, ux + r * .3 * math.cos(b), uy + r * .3 * math.sin(b), "l")
    return g


IKONLAR = {
    "hayatta_kalma/ates-yakma": lambda: ikon(
        '<rect class="l f" x="150" y="318" width="300" height="34" rx="17" transform="rotate(10 300 335)"/>'
        '<rect class="l f" x="150" y="318" width="300" height="34" rx="17" transform="rotate(-10 300 335)"/>'
        + alev(300, 320, 3.6), "Ateş"),
    "hayatta_kalma/su-aritma": lambda: ikon(
        tencere(300, 330, 2.1, kapak=False) + duman(225, 150, 3, 75, 110) + alev(240, 385, .7) + alev(300, 388, .8) + alev(360, 385, .7),
        "Kaynayan su"),
    "hayatta_kalma/deprem-aninda": lambda: ikon(
        zemin(340, 60, 540) + cok_kisi(330, 336, 2.4) + yol("M120 120 q-20 40 0 80 M90 100 q-30 60 0 120", "ls") + yol("M510 120 q20 40 0 80 M540 100 q30 60 0 120", "ls"),
        "Çök, kapan, tutun"),
    "hayatta_kalma/enkaz-altinda": lambda: ikon(
        '<rect class="l f" x="60" y="120" width="300" height="48" transform="rotate(-8 210 144)"/>'
        '<rect class="l f" x="250" y="90" width="300" height="48" transform="rotate(12 400 114)"/>'
        '<rect class="l f" x="70" y="300" width="460" height="52"/>'
        + duduk(270, 245, 1.8) + dalga(370, 245, 3, 36),
        "Enkaz altında düdük"),
    "hayatta_kalma/gecici-barinak": lambda: ikon(
        zemin(350, 40, 560) + cizgi(150, 350, 150, 110) + cizgi(450, 350, 450, 200)
        + '<path d="M150 120 L520 350 L150 350 Z" fill="#e9f3ff" fill-opacity=".14"/>' + yol("M150 120 L520 350", "l")
        + cizgi(150, 120, 450, 200, "ls") + cizgi(450, 200, 520, 350, "ls"),
        "Brandadan geçici barınak"),
    "hayatta_kalma/soguk-isinma": lambda: ikon(
        _kar_tanesi(230, 210, 130)
        + kutu(440, 70, 50, 240, 25) + daire(465, 330, 40, "l f") + '<rect x="456" y="230" width="18" height="100" fill="#7fd3ff"/>'
        + '<circle cx="465" cy="330" r="30" fill="#7fd3ff"/>' + "".join(cizgi(490, y, 505, y, "ls") for y in (110, 150, 190, 230)),
        "Soğuk: kar tanesi ve termometre"),
    "hayatta_kalma/yon-bulma": lambda: ikon(
        daire(300, 220, 160, "l f") + daire(300, 220, 140, "ls")
        + yol("M300 90 L328 220 L300 350 L272 220 Z", "l") + '<path d="M300 90 L328 220 L272 220 Z" fill="#ff5a52"/>'
        + "".join(cizgi(300 + 150 * a, 220 + 150 * b, 300 + 162 * a, 220 + 162 * b) for a, b in ((1, 0), (-1, 0))),
        "Pusula"),
    "hayatta_kalma/yardim-sinyali": lambda: ikon(
        fener(190, 230, 2.2) + '<path d="M300 185 L560 90 L560 370 L300 275 Z" fill="#ffd27a" fill-opacity=".22"/>'
        + yol("M300 185 L560 90 M300 275 L560 370", "ls") + t(450, 248, "SOS", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:64px"'),
        "Fenerle SOS işareti"),
    "hayatta_kalma/yiyecek-saklama": lambda: ikon(
        zemin(360, 40, 560) + konserve(130, 356, 1.7) + konserve(225, 356, 1.3) + sogutucu(290, 356, 250, 170, ic="dolu"),
        "Konserve ve buzlu soğutucu kap"),
    "hayatta_kalma/sel-aninda": lambda: ikon(
        tepe(330, 590, 300, 110) + kisi(460, 192, .9) + sel_suyu(260, 10, 360, 160) + akinti(60, 300, 3)
        + bina(60, 290, 120, 160), "Sel: su yükselirken tepeye çıkan kişi"),
    "hayatta_kalma/orman-yangini": lambda: ikon(
        zemin(370, 20, 580) + "".join(agac(80 + i * 110, 370, 1.1) for i in range(5))
        + "".join(alev(90 + i * 105, 372, 1.6 + (i % 2) * .6) for i in range(5)) + duman(120, 160, 4, 110, 140), "Orman yangını"),
    "hayatta_kalma/tuvalet-hijyen": lambda: ikon(
        sabun(170, 330, 2) + el(370, 380, 1.5) + el(490, 380, 1.5, ayna=True)
        + "".join(cizgi(x, 40, x, 200, "su") for x in (410, 430, 450)), "Sabunla el yıkama"),
    "hayatta_kalma/kene-yilan-akrep": lambda: ikon(
        kene(110, 190, 1.8) + akrep(470, 210, 1.4) + yilan(60, 380, 1.4), "Kene, akrep ve yılan"),
    "hayatta_kalma/karbonmonoksit": lambda: ikon(
        zemin(370, 40, 560) + cadir_kesit(300, 370, 460, 300) + mangal(300, 368, 1.5) + co_bulut(300, 200, 1.3),
        "Çadırda mangal ve karbonmonoksit bulutu"),
    "hayatta_kalma/afet-cantasi": lambda: ikon(canta(230, 380, 2.3) + duduk(470, 180, 1.1) + fener(480, 330, 1.1), "Afet çantası: çanta, düdük, fener"),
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
        if kimlik in IKONLAR:
            (klasor / "ikon.svg").write_text(IKONLAR[kimlik](), encoding="utf-8")
            toplam += 1
    print(f"{toplam} çizim yazıldı")


if __name__ == "__main__":
    main()
