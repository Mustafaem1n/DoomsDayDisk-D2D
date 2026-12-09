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


# ================================================================== TAMİR · gaz parçaları
SARI = 'style="stroke:#ffd27a;stroke-width:{w};fill:none;stroke-linecap:round"'


def kol_ciz(x1, y1, x2, y2, w=9):
    """sarı vana kolu"""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {SARI.format(w=w)}/>'


def koku(x, y, n=3, ara=22, boy=60):
    """gaz kokusu: yukarı kıvrılan sarı kesikli dalgalar"""
    return "".join(f'<path d="M{x + i * ara} {y} q-10 -{boy / 4} 0 -{boy / 2} t0 -{boy / 2}" '
                   f'style="stroke:#ffd27a;stroke-width:3;fill:none;stroke-linecap:round;stroke-dasharray:6 6"/>'
                   for i in range(n))


def boru_vana(x, y, s=1.0, kapali=True, uzun=110):
    """yatay boru üstünde küresel vana; kapalı: kol boruya dik, açık: kol boruyla aynı yönde"""
    r = 9 * s
    g = kutu(x - uzun * s, y - r, 2 * uzun * s, 2 * r, 0)
    g += kutu(x - 20 * s, y - 16 * s, 40 * s, 32 * s, 5)
    g += f'<circle cx="{x}" cy="{y - 16 * s}" r="{5 * s}" fill="#ffd27a"/>'
    if kapali:
        g += kol_ciz(x, y - 16 * s, x, y - 78 * s, 10 * s)
    else:
        g += kol_ciz(x, y - 18 * s, x + 66 * s, y - 22 * s, 10 * s)
    return g


def sayac(x, y, s=1.0):
    """gaz sayacı; (x,y) alt orta, alttan iki boru çıkar"""
    g = kutu(x - 55 * s, y - 130 * s, 110 * s, 130 * s, 8)
    g += kutu(x - 36 * s, y - 112 * s, 72 * s, 28 * s, 3, "ls")
    g += "".join(cizgi(x - 26 * s + i * 17 * s, y - 104 * s, x - 26 * s + i * 17 * s, y - 92 * s, "ls") for i in range(4))
    g += daire(x, y - 48 * s, 18 * s, "ls")
    g += cizgi(x - 30 * s, y, x - 30 * s, y + 30 * s) + cizgi(x + 30 * s, y, x + 30 * s, y + 30 * s)
    return g


def dugme(x, y, s=1.0):
    """duvardaki ışık düğmesi; (x,y) orta"""
    return (kutu(x - 34 * s, y - 50 * s, 68 * s, 100 * s, 10) + kutu(x - 14 * s, y - 28 * s, 28 * s, 56 * s, 6, "ls")
            + cizgi(x - 14 * s, y, x + 14 * s, y, "ls"))


def fis(x, y, s=1.0):
    """fiş; (x,y) gövde alt orta, kablo aşağı"""
    return (kutu(x - 26 * s, y - 50 * s, 52 * s, 50 * s, 10) + cizgi(x - 12 * s, y - 50 * s, x - 12 * s, y - 78 * s)
            + cizgi(x + 12 * s, y - 50 * s, x + 12 * s, y - 78 * s) + yol(f"M{x} {y} q0 30 30 40", "ls"))


def cakmak(x, y, s=1.0):
    """çakmak, alevli; (x,y) alt orta"""
    return (kutu(x - 18 * s, y - 80 * s, 36 * s, 80 * s, 6) + kutu(x - 18 * s, y - 100 * s, 36 * s, 20 * s, 2, "ls")
            + alev(x, y - 104 * s, .5 * s))


def mum(x, y, s=1.0):
    return kutu(x - 12 * s, y - 70 * s, 24 * s, 70 * s, 3) + cizgi(x, y - 70 * s, x, y - 80 * s, "ls") + alev(x, y - 80 * s, .4 * s)


def pencere(x, y, w=150, h=170, acik=True):
    """pencere; (x,y) sol üst. acik=True: sağ kanat dışarı açılmış"""
    g = kutu(x, y, w, h, 0) + cizgi(x + w / 2, y, x + w / 2, y + h, "ls")
    if acik:
        g += yol(f"M{x + w / 2} {y} L{x + w * 0.86} {y + h * 0.12} V{y + h * 0.88} L{x + w / 2} {y + h}", "l f")
    return g


def kapi(x, y, w=110, h=200, acik=True):
    """kapı; (x,y) sol alt. açıkken kanat sağa açılır"""
    g = yol(f"M{x} {y} V{y - h} H{x + w} V{y}", "l")
    if acik:
        g += f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="#06223f" fill-opacity=".85"/>'
        g += yol(f"M{x + w} {y} L{x + w * 1.45} {y + 6} V{y - h - 14} L{x + w} {y - h} Z", "l f")
    else:
        g += kutu(x, y - h, w, h, 0) + daire(x + w - 16, y - h / 2, 5, "ls")
    return g


def asansor(x, y, s=1.0):
    """asansör kapısı; (x,y) alt orta"""
    return (kutu(x - 50 * s, y - 150 * s, 100 * s, 150 * s, 0) + cizgi(x, y - 150 * s, x, y)
            + yol(f"M{x - 10 * s} {y - 170 * s} l10 -14 l10 14 Z M{x - 10 * s} {y - 186 * s}", "ls"))


def tup(x, y, s=1.0, regulator=True):
    """LPG tüpü; (x,y) taban ortası. regulator=True: üstte regülatör ve hortum"""
    g = kutu(x - 48 * s, y - 150 * s, 96 * s, 150 * s, 30 * s)
    g += cizgi(x - 48 * s, y - 50 * s, x + 48 * s, y - 50 * s, "ls")
    g += kutu(x - 9 * s, y - 172 * s, 18 * s, 22 * s, 2)                         # tüp vanası
    g += yol(f"M{x - 38 * s} {y - 150 * s} V{y - 196 * s} M{x + 38 * s} {y - 150 * s} V{y - 196 * s}", "l")   # yaka
    if regulator:
        g += kutu(x - 26 * s, y - 196 * s, 52 * s, 24 * s, 7)
        g += kol_ciz(x - 22 * s, y - 202 * s, x + 18 * s, y - 214 * s, 8 * s)
        g += yol(f"M{x + 26 * s} {y - 184 * s} q60 0 64 70 t40 90", "l")
    return g


def regulator(x, y, s=1.0):
    """tüpten ayrılmış regülatör ve hortum ucu"""
    return (kutu(x - 26 * s, y - 12 * s, 52 * s, 24 * s, 7) + kol_ciz(x - 22 * s, y - 18 * s, x + 18 * s, y - 30 * s, 8 * s)
            + yol(f"M{x + 26 * s} {y} q50 0 54 50", "l"))


def supurge(x, y, s=1.0):
    """süpürge, sapı sola yatık; (x,y) fırçanın yere değdiği orta"""
    g = cizgi(x - 90 * s, y - 200 * s, x, y - 40 * s)
    g += yol(f"M{x - 18 * s} {y - 46 * s} L{x + 16 * s} {y - 34 * s} L{x + 40 * s} {y} L{x - 40 * s} {y} Z", "l f")
    g += "".join(cizgi(x + d * s, y - 6 * s, x + d * s * 1.1, y, "ls") for d in (-28, -14, 0, 14, 28))
    return g


def gaz_tabakasi(x1, x2, y, h=34):
    """yere çökmüş ağır gaz"""
    return (f'<path d="M{x1} {y} V{y - h} q20 -10 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 H{x2} V{y} Z" '
            f'fill="#ffd27a" fill-opacity=".18"/>')


def kirik_boru(x, y, s=1.0):
    """yerden çıkan, kırılmış gaz borusu; (x,y) zemin"""
    g = yol(f"M{x - 140 * s} {y - 10 * s} H{x - 14 * s} L{x - 6 * s} {y - 24 * s} L{x - 16 * s} {y - 30 * s} H{x - 140 * s}", "l f")
    g += yol(f"M{x + 140 * s} {y - 10 * s} H{x + 16 * s} L{x + 8 * s} {y - 18 * s} L{x + 18 * s} {y - 30 * s} H{x + 140 * s}", "l f")
    return g


def gaz_kokusu():
    c = {}
    c["uyari"] = svg("UYARI · GAZ KOKUSU",
                     zemin(300) + sayac(130, 230, 1.1) + koku(60, 180, 3) + koku(180, 150, 2)
                     + cakmak(330, 290, 1.1) + yasak(330, 205, 85)
                     + t(440, 110, "kıvılcım", "start", "tb") + t(440, 145, "patlatabilir", "start")
                     + t(440, 200, "tamir etme:", "start", "ts") + t(440, 226, "kapat, havalandır,", "start", "ts")
                     + t(440, 252, "uzaklaş", "start", "ts"),
                     "Gaz kokusu varken küçük bir kıvılcım bile patlamaya yol açabilir")
    c["adim-1"] = svg("ADIM 1 · ATEŞ YAKMA",
                      zemin(300) + cakmak(180, 296, 1.3) + mum(300, 296, 1.3) + yasak(240, 190, 105)
                      + koku(450, 270, 3, 26, 120)
                      + t(240, 330, "kibrit, çakmak, sigara, mum yok", "middle", "ts"),
                      "Gaz kokarken kibrit, çakmak, sigara ve mum yakılmaz")
    c["adim-2"] = svg("ADIM 2 · DÜĞMEYE DOKUNMA",
                      dugme(110, 160, 1.3) + carpi(110, 270, 18)
                      + fis(300, 200, 1.3) + carpi(300, 290, 18)
                      + buzdolabi(440, 260, 100, 190) + carpi(490, 290, 18)
                      + t(110, 330, "açma, kapatma", "middle", "ts") + t(300, 330, "fişe dokunma", "middle", "ts")
                      + t(490, 330, "kapağı açma", "middle", "ts"),
                      "Işık düğmesine, fişe ve buzdolabı kapağına dokunulmaz")
    c["adim-3"] = svg("ADIM 3 · VANAYI KAPAT",
                      cizgi(W / 2, 30, W / 2, 280, "k")
                      + boru_vana(150, 200, 1.1, kapali=False, uzun=115) + t(150, 270, "açık", "middle")
                      + t(150, 296, "kol boruyla aynı yönde", "middle", "ts")
                      + boru_vana(450, 200, 1.1, kapali=True, uzun=115) + t(450, 270, "kapalı", "middle")
                      + t(450, 296, "kol boruya dik", "middle", "ts") + tik(540, 90)
                      + egri_ok("M210 90 Q300 40 380 90")
                      + t(300, 330, "sayaçtaki ve cihazlardaki vanalar", "middle", "ts"),
                      "Gaz vanası: kol boruya dik durunca kapalıdır")
    c["adim-4"] = svg("ADIM 4 · AÇ",
                      zemin(300) + pencere(60, 70, 160, 170) + kapi(330, 300, 110, 210)
                      + koku(110, 200, 2) + koku(370, 230, 2)
                      + ok(200, 120, 280, 70) + ok(480, 160, 570, 120)
                      + t(140, 280, "pencereler", "middle", "ts") + t(385, 330, "kapılar", "middle", "ts"),
                      "Kapılar ve pencereler açılıyor, gaz dışarı çıkıyor")
    c["adim-5"] = svg("ADIM 5 · ÇIK",
                      zemin(300) + bina(40, 300, 170, 220) + koku(90, 180, 3)
                      + kisi(300, 300, 1.1, "yan") + ok(340, 200, 410, 200)
                      + asansor(510, 300, .9) + yasak(510, 230, 62)
                      + t(300, 60, "komşuları uyar", "middle", "ts") + t(510, 330, "asansöre binme", "middle", "ts"),
                      "Herkes binadan çıkıyor, asansör kullanılmıyor")
    c["adim-6"] = svg("ADIM 6 · ARA",
                      zemin(300) + bina(30, 300, 130, 200) + koku(60, 190, 3)
                      + ok(180, 250, 330, 250, "ls", True) + t(255, 235, "uzakta", "middle", "ts")
                      + telefon(420, 290, 1.7, "187") + dalga(480, 180, 3, 22)
                      + t(300, 330, "gaz kokan yerde telefonla konuşma", "middle", "ts"),
                      "Gaz kokmayan güvenli bir yerden 187 aranıyor")
    c["tup-gaz-kokuyorsa-1"] = svg("TÜP 1 · KAPAT",
                                   zemin(300) + tup(220, 300, 1.2) + koku(330, 200, 2)
                                   + etiket(234, 56, 360, 60, "regülatör kolu") + etiket(231, 98, 360, 110, "tüp vanası")
                                   + t(470, 200, "ikisinden biri", "middle", "ts") + t(470, 224, "kapalı olsun", "middle", "ts"),
                                   "Tüpün vanası ya da regülatörün kolu kapatılıyor")
    c["tup-gaz-kokuyorsa-2"] = svg("TÜP 2 · ÇIKAR",
                                   zemin(300) + kapi(30, 300, 100, 220) + regulator(270, 100, 1)
                                   + tup(450, 298, .95, regulator=False) + ok(220, 240, 370, 240)
                                   + gunes(560, 60, 20) + t(440, 330, "açık havaya", "middle", "ts")
                                   + t(280, 180, "regülatörü ayır", "middle", "ts"),
                                   "Regülatör tüpten ayrılıyor, tüp açık havaya çıkarılıyor")
    c["tup-gaz-kokuyorsa-3"] = svg("TÜP 3 · SÜPÜR",
                                   gaz_tabakasi(20, 470, 300, 40) + zemin(300) + kapi(470, 300, 90, 210)
                                   + supurge(320, 300, 1.1) + ok(370, 270, 460, 270)
                                   + t(150, 140, "tüp gazı havadan ağır:", "middle", "ts") + t(150, 166, "yere ve çukurlara çöker", "middle", "ts")
                                   + ok(150, 190, 150, 245, "ls"),
                                   "Yere çöken tüp gazı süpürgeyle açık kapıdan dışarı süpürülüyor")
    c["tup-gaz-kokuyorsa-4"] = svg("TÜP 4 · HABER VER",
                                   zemin(300) + telefon(170, 290, 1.6, "BAYİ") + dalga(225, 190, 3, 22)
                                   + cizgi(W / 2, 40, W / 2, 280, "k")
                                   + kisi(450, 300, 1, "asagi") + t(450, 70, "başı ağrıyan,", "middle", "ts")
                                   + t(450, 94, "midesi bulanan?", "middle", "ts") + agac(560, 300, .7)
                                   + t(450, 330, "dışarı çıkar", "middle", "ts"),
                                   "Tüp bayisine haber veriliyor, fenalaşan kişi dışarı çıkarılıyor")
    c["sokakta-kokuyorsa-ya-da-boru-hasarliysa"] = svg("SOKAKTA · BORU HASARI",
                                   zemin(300) + kirik_boru(270, 300, .8) + koku(248, 262, 3, 20, 90)
                                   + kisi(470, 300, 1.1, "yan") + araba(20, 300, .5) + carpi(75, 235, 16)
                                   + t(270, 330, "dokunma, uzak tut", "middle", "ts")
                                   + t(470, 60, "uyar", "middle") + t(470, 90, "187", "middle", "tb"),
                                   "Hasarlı gaz borusuna dokunulmuyor, insanlar ve araçlar uzak tutuluyor, 187 aranıyor")
    return c


# ================================================================== TAMİR · elektrik parçaları
def pano(x, y, s=1.0, kapali=True):
    """sigorta kutusu; (x,y) alt orta. Solda büyük ana şalter, sağda dört sigorta. kapali: kollar aşağıda"""
    w, h = 250 * s, 150 * s
    g = kutu(x - w / 2, y - h, w, h, 6)
    g += cizgi(x - w / 2 + 14 * s, y - h + 30 * s, x + w / 2 - 14 * s, y - h + 30 * s, "ls")
    def anahtar(cx, gen):
        top, boy = y - h + 46 * s, 80 * s
        k = kutu(cx - gen / 2, top, gen, boy, 4, "ls")
        ky = top + boy * (0.56 if kapali else 0.08)
        return k + f'<rect x="{cx - gen * 0.3}" y="{ky}" width="{gen * 0.6}" height="{boy * 0.36}" rx="3" fill="#ffd27a"/>'
    g += anahtar(x - w / 2 + 44 * s, 50 * s)
    g += "".join(anahtar(x - 30 * s + i * 42 * s, 28 * s) for i in range(4))
    return g


def priz(x, y, s=1.0):
    """duvar prizi; (x,y) orta"""
    return (kutu(x - 40 * s, y - 40 * s, 80 * s, 80 * s, 12) + daire(x, y, 26 * s, "ls")
            + f'<circle cx="{x - 10 * s}" cy="{y}" r="{4 * s}" fill="#e9f3ff"/><circle cx="{x + 10 * s}" cy="{y}" r="{4 * s}" fill="#e9f3ff"/>')


def kivilcim(x, y, s=1.0):
    """sarı kıvılcım yıldızı"""
    import math
    pts = " ".join(f"{x + (22 if i % 2 == 0 else 8) * s * math.cos(i * math.pi / 5 - math.pi / 2):.1f},"
                   f"{y + (22 if i % 2 == 0 else 8) * s * math.sin(i * math.pi / 5 - math.pi / 2):.1f}" for i in range(10))
    return f'<polygon points="{pts}" fill="#ffd27a"/>'


def simsek(x, y, s=1.0):
    """şimşek / elektrik işareti; (x,y) üst"""
    return (f'<path d="M{x + 10 * s} {y} L{x - 30 * s} {y + 80 * s} H{x} L{x - 14 * s} {y + 150 * s} L{x + 36 * s} {y + 56 * s} '
            f'H{x + 6 * s} L{x + 24 * s} {y} Z" fill="#ffd27a" stroke="#ffd27a" stroke-width="3" stroke-linejoin="round"/>')


def birikinti(x, y, w=160, h=22):
    return f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" class="suf"/>' + \
        f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" class="su" style="stroke-width:2"/>'


def kopuk_kablo(x, y, h=200, ux=None, uy=None):
    """direk ve ondan sarkıp yere düşen kablo; (x,y) direk dibi, (ux,uy) kablonun ucu"""
    ux = x + 140 if ux is None else ux
    uy = y - 4 if uy is None else uy
    return (cizgi(x, y, x, y - h) + cizgi(x - 24, y - h + 16, x + 24, y - h + 16)
            + yol(f"M{x + 24} {y - h + 16} Q{x + 70} {y - h + 40} {(x + ux) / 2 + 20} {y - h / 2} T{ux} {uy}", "l")
            + kivilcim(ux, uy - 6, .9))


def ampul(x, y, s=1.0):
    """ampul; (x,y) duy alt orta"""
    return (yol(f"M{x - 14 * s} {y - 30 * s} C{x - 14 * s} {y - 50 * s} {x - 40 * s} {y - 60 * s} {x - 40 * s} {y - 90 * s} "
                f"A40 40 0 1 1 {x + 40 * s} {y - 90 * s} C{x + 40 * s} {y - 60 * s} {x + 14 * s} {y - 50 * s} {x + 14 * s} {y - 30 * s} Z", "l f")
            + kutu(x - 14 * s, y - 30 * s, 28 * s, 30 * s, 3, "ls"))


def damlalar(x, y, n=3, ara=26):
    return "".join(f'<path d="M{x + i * ara} {y + (i % 2) * 14} q-8 12 0 18 q8 -6 0 -18z" class="suf" style="stroke:#7fd3ff;stroke-width:2"/>'
                   for i in range(n))


def elektrik_salter():
    c = {}
    c["uyari"] = svg("UYARI · ELEKTRİK",
                     zemin(300) + birikinti(270, 300, 200) + kopuk_kablo(110, 300, 210, 270, 296)
                     + t(420, 110, "görünmez", "start", "tb") + t(420, 150, "su + kablo", "start") + t(420, 178, "öldürebilir", "start")
                     + t(420, 230, "tamir etme:", "start", "ts") + t(420, 256, "şalteri kapat,", "start", "ts") + t(420, 282, "uzak dur", "start", "ts"),
                     "Direkten kopup su birikintisine düşen kablo: elektrik görünmez, öldürebilir")
    c["adim-1"] = svg("ADIM 1 · KURU MU BAK",
                      zemin(300) + birikinti(150, 300, 180) + kisi(150, 298, 1.2, "asagi") + damlalar(90, 120) + damlalar(190, 130)
                      + pano(440, 220, .8) + yasak(440, 160, 115)
                      + t(150, 330, "ıslaksan, sudaysan", "middle", "ts") + t(440, 330, "şaltere dokunma", "middle", "ts"),
                      "Islaksan ya da suyun içindeysen şaltere ve elektrikli hiçbir şeye dokunma")
    c["adim-2"] = svg("ADIM 2 · FİŞLERİ ÇEK",
                      priz(170, 170, 1.4) + ok(260, 170, 360, 170) + fis(450, 210, 1.4).replace("", "")
                      + t(300, 310, "elektrikli aletleri fişten çek", "middle", "ts"),
                      "Elektrikli aletler fişten çekiliyor")
    c["adim-3"] = svg("ADIM 3 · ŞALTERİ KAPAT",
                      pano(330, 270, 1.2) + ok(90, 130, 90, 220) + t(90, 110, "kolu indir", "middle")
                      + etiket(233, 150, 250, 50, "ana şalter") + etiket(445, 150, 470, 50, "sigortalar")
                      + t(330, 315, "sigorta kutusu", "middle", "ts"),
                      "Sigorta kutusunda ana şalterin ve sigortaların kolu aşağı indirilmiş")
    c["adim-4"] = svg("ADIM 4 · FENERLE BAK",
                      ampul(130, 260, 1.1) + carpi(130, 150, 30)
                      + fener(320, 190, 1.4) + '<path d="M384 150 L580 90 L580 290 L384 230 Z" fill="#ffd27a" fill-opacity=".18"/>'
                      + t(130, 310, "lamba yakma", "middle", "ts") + t(400, 310, "pilli fener kullan", "middle", "ts")
                      + t(480, 60, "gaz da olabilir", "middle", "ts"),
                      "Elektrikli lamba yerine pilli fener kullanılıyor")
    c["adim-5"] = svg("ADIM 5 · UZAK DUR",
                      zemin(300) + birikinti(230, 300, 170) + kopuk_kablo(80, 300, 200, 230, 296)
                      + ok(340, 240, 440, 240, "l", True) + t(390, 225, "uzak", "middle")
                      + kisi(510, 300, 1.1, "yan"),
                      "Kopmuş kablodan ve ona değen su birikintisinden uzak durulur")
    c["adim-6"] = svg("ADIM 6 · BİLDİR",
                      zemin(300) + kopuk_kablo(80, 300, 200, 220, 296) + telefon(420, 290, 1.7, "186") + dalga(480, 180, 3, 22)
                      + t(300, 330, "kopmuş kablo, devrilmiş direk, yanan pano", "middle", "ts"),
                      "Kopmuş kablo için 186 aranıyor")
    c["elektrik-carptiysa-1"] = svg("ÇARPTIYSA 1 · DOKUNMA",
                                    zemin(300) + priz(70, 200, .9) + yol("M70 240 Q90 300 150 292 L170 290", "l") + kivilcim(170, 284, .8)
                                    + yatan(190, 298, 1.3) + el(450, 150, 1.2, ayna=True) + yasak(420, 100, 70)
                                    + t(420, 210, "çıplak elle", "middle", "ts") + t(420, 234, "dokunma", "middle", "ts"),
                                    "Akıma bağlı kişiye çıplak elle dokunulmaz")
    c["elektrik-carptiysa-2"] = svg("ÇARPTIYSA 2 · KES",
                                    pano(170, 260, .95) + ok(110, 80, 110, 140) + t(170, 300, "şalteri indir", "middle", "ts")
                                    + cizgi(330, 60, 330, 280, "k") + t(330, 40, "ya da", "middle", "ts")
                                    + priz(430, 170, 1) + ok(480, 170, 550, 170) + t(470, 300, "fişi çek", "middle", "ts"),
                                    "Şalter indiriliyor ya da fiş çekiliyor")
    c["elektrik-carptiysa-3"] = svg("ÇARPTIYSA 3 · KESEMİYORSAN",
                                    zemin(300) + yatan(40, 298, 1) + yol("M30 250 Q100 250 120 292", "l") + kivilcim(122, 286, .7)
                                    + kisi(250, 300, 1.1, "yan") + cizgi(210, 180, 130, 270, "l") + t(150, 140, "kuru tahta", "middle", "ts")
                                    + cizgi(W / 2 + 40, 40, W / 2 + 40, 300, "k")
                                    + kopuk_kablo(400, 300, 200, 540, 296) + yasak(480, 170, 80)
                                    + t(480, 330, "direk kablosunda asla", "middle", "ts"),
                                    "Ev elektriğinde kablo kuru tahtayla uzaklaştırılır; direk kablosunda asla")
    c["elektrik-carptiysa-4"] = svg("ÇARPTIYSA 4 · ARA",
                                    telefon(220, 280, 1.8, "112") + dalga(290, 170, 3, 26)
                                    + t(450, 160, "nefes almıyorsa", "middle") + t(450, 190, "hemen söyle", "middle"),
                                    "112 aranıyor; kişi nefes almıyorsa hemen söylenir")
    c["sel-ya-da-depremden-sonra-eve-donunce"] = svg("SEL SONRASI · EVE DÖNÜNCE",
                                    sel_suyu(270, 20, 400, 30) + zemin(300) + priz(110, 240, .8) + carpi(110, 240, 30)
                                    + kapi(200, 300, 90, 210) + kisi(470, 300, 1.1, "yan") + fener(470, 190, .55)
                                    + yasak(250, 190, 60)
                                    + t(430, 330, "su geçirmez ayakkabı, fener", "middle", "ts") + t(130, 60, "dönebilirsiniz", "middle", "ts")
                                    + t(130, 84, "denmeden girme", "middle", "ts"),
                                    "Su basmış eve girilmez, suyun altındaki prize dokunulmaz")
    return c


# ================================================================== TAMİR · su borusu parçaları
def patlak_boru(x, y, s=1.0, fiskir=True, uzun=150):
    """yatay boru, ortası çatlak; fiskir=True: çatlaktan su fışkırır"""
    r = 10 * s
    g = kutu(x - uzun * s, y - r, uzun * s - 8 * s, 2 * r, 0) + kutu(x + 8 * s, y - r, uzun * s - 8 * s, 2 * r, 0)
    g += yol(f"M{x - 8 * s} {y - r} l6 6 l-6 6 l6 8 M{x + 8 * s} {y - r} l-6 6 l6 6 l-6 8", "ls")
    if fiskir:
        g += "".join(yol(f"M{x} {y - r} q{dx * s} {-50 * s} {dx * 2 * s} {-20 * s}", "su") for dx in (-40, -16, 16, 40))
        g += "".join(yol(f"M{x} {y + r} q{dx * s} {30 * s} {dx * 1.4 * s} {60 * s}", "su") for dx in (-20, 20))
    return g


def musluk(x, y, s=1.0, akiyor=True):
    """duvardan çıkan musluk; (x,y) duvar bağlantısı, ağız sağda aşağı"""
    g = kutu(x, y - 10 * s, 70 * s, 20 * s, 4) + yol(f"M{x + 70 * s} {y - 10 * s} q24 0 24 24 v14 h-20 v-10 q0 -8 -6 -8", "l f")
    g += kutu(x + 26 * s, y - 34 * s, 20 * s, 24 * s, 2, "ls") + cizgi(x + 14 * s, y - 38 * s, x + 58 * s, y - 38 * s)
    if akiyor:
        g += "".join(cizgi(x + 78 * s + i * 6 * s, y + 32 * s, x + 78 * s + i * 6 * s, y + 110 * s, "su") for i in range(3))
    return g


def kova(x, y, s=1.0, dolu=True):
    """kova; (x,y) taban ortası"""
    g = ""
    if dolu:
        g += f'<path d="M{x - 44 * s} {y - 60 * s} L{x - 36 * s} {y} H{x + 36 * s} L{x + 44 * s} {y - 60 * s} Z" class="suf"/>'
    g += yol(f"M{x - 50 * s} {y - 80 * s} L{x - 36 * s} {y} H{x + 36 * s} L{x + 50 * s} {y - 80 * s}", "l")
    g += yol(f"M{x - 50 * s} {y - 80 * s} Q{x} {y - 140 * s} {x + 50 * s} {y - 80 * s}", "ls")
    return g


def kombi(x, y, s=1.0):
    """duvar kombisi; (x,y) alt orta"""
    g = kutu(x - 60 * s, y - 160 * s, 120 * s, 160 * s, 10) + kutu(x - 40 * s, y - 50 * s, 80 * s, 26 * s, 4, "ls")
    g += alev(x, y - 70 * s, .5 * s)
    g += "".join(cizgi(x + d * s, y, x + d * s, y + 30 * s) for d in (-36, -12, 12, 36))
    return g


def havlu(x, y, w=150, h=24):
    """yerde katlanmış havlu; (x,y) sol alt"""
    return (kutu(x, y - h, w, h, 6) + "".join(cizgi(x + i, y - h, x + i, y, "ls") for i in range(20, int(w), 30)))


def musluk_vana(x, y, s=1.0):
    """musluk tipi (çark) vana, yatay boruda; üstte saat yönünde ok"""
    g = kutu(x - 110 * s, y - 9 * s, 220 * s, 18 * s, 0) + kutu(x - 20 * s, y - 16 * s, 40 * s, 32 * s, 5)
    g += cizgi(x, y - 16 * s, x, y - 44 * s) + f'<ellipse cx="{x}" cy="{y - 50 * s}" rx="{40 * s}" ry="{10 * s}" style="stroke:#ffd27a;stroke-width:6;fill:none"/>'
    g += egri_ok(f"M{x - 50 * s} {y - 80 * s} A{60 * s} {26 * s} 0 0 1 {x + 52 * s} {y - 78 * s}", "l")
    return g


def sicak_torba(x, y, s=1.0):
    """sıcak su torbası, boruya sarılmış; (x,y) orta"""
    return (kutu(x - 50 * s, y - 34 * s, 100 * s, 68 * s, 18) + kutu(x - 12 * s, y - 50 * s, 24 * s, 16 * s, 3, "ls")
            + sicak(x - 26 * s, y - 70 * s, 3))


def buz(x, y, s=1.0):
    """boru üstündeki buz parçaları"""
    return "".join(f'<path d="M{x + dx * s} {y} l{6 * s} {-14 * s} l{6 * s} {14 * s}z" fill="#e9f3ff" fill-opacity=".7"/>' for dx in (-60, -30, 0, 30, 60))


def su_borusu():
    c = {}
    c["uyari"] = svg("UYARI · SU BORUSU",
                     zemin(300) + patlak_boru(170, 120, 1, uzun=150) + sel_suyu(280, 20, 380, 20)
                     + priz(330, 240, .7) + yasak(330, 240, 46)
                     + t(440, 110, "önce elektrik", "start") + t(440, 140, "sonra vana", "start")
                     + t(440, 190, "boruyla", "start", "ts") + t(440, 214, "en son uğraş", "start", "ts"),
                     "Patlayan borudan yere su yayılıyor: önce elektrik, sonra ana vana")
    c["adim-1"] = svg("ADIM 1 · ELEKTRİĞE BAK",
                      zemin(300) + sel_suyu(275, 20, 260, 25) + priz(140, 200, .9) + carpi(140, 200, 34)
                      + cizgi(W / 2, 40, W / 2, 290, "k")
                      + pano(460, 240, .75) + ok(338, 140, 338, 200) + t(450, 290, "kuruysan şalteri indir", "middle", "ts")
                      + t(140, 330, "suya değen prize dokunma", "middle", "ts"),
                      "Suya değen prize dokunulmaz; kuru yerden şalter indirilir")
    c["adim-2"] = svg("ADIM 2 · ANA VANAYI KAPAT",
                      sayac(110, 200, .8) + cizgi(86, 224, 86, 260) + boru_vana(150, 280, .75, kapali=True, uzun=70)
                      + t(110, 70, "su sayacının yanında", "middle", "ts")
                      + cizgi(W / 2 + 10, 40, W / 2 + 10, 300, "k")
                      + musluk_vana(450, 250, 1) + t(450, 300, "saat yönünde sonuna kadar", "middle", "ts")
                      + t(150, 330, "kollu: kol boruya dik", "middle", "ts"),
                      "Ana su vanası kapatılıyor: kollu vanada kol boruya dik, çark vanada saat yönünde")
    c["adim-3"] = svg("ADIM 3 · KOMBİYİ KAPAT",
                      kombi(220, 240, 1.2) + carpi(220, 120, 26) + t(420, 150, "ısıtma", "start") + t(420, 180, "ve kombi", "start")
                      + t(420, 210, "kapalı", "start", "ts"),
                      "Kombi ve ısıtma kapatılıyor")
    c["adim-4"] = svg("ADIM 4 · MUSLUKLARI AÇ",
                      zemin(300) + musluk(100, 120, 1.3) + kova(215, 298, 1.1)
                      + t(440, 120, "borudaki su boşalsın", "middle", "ts") + t(440, 170, "kovaya biriktir:", "middle")
                      + t(440, 200, "tuvalet, el yıkama", "middle", "ts") + t(440, 250, "bitince kapat", "middle", "ts"),
                      "Musluk açık, akan su kovada biriktiriliyor")
    c["adim-5"] = svg("ADIM 5 · SİL",
                      zemin(300) + sel_suyu(285, 20, 320, 14) + havlu(340, 298, 180) + el(430, 262, .9, ayna=True)
                      + t(300, 120, "havlu ve bezle topla", "middle"),
                      "Yerdeki su havlu ve bezle toplanıyor")
    c["adim-6"] = svg("ADIM 6 · HABER VER",
                      telefon(180, 290, 1.7, "185") + dalga(240, 180, 3, 22)
                      + t(420, 130, "vana çalışmıyor,", "middle", "ts") + t(420, 156, "sokakta boru patladı", "middle", "ts")
                      + t(420, 220, "ya da tesisatçı", "middle"),
                      "Vana çalışmıyorsa ya da sokaktaki boru patladıysa 185 aranıyor")
    c["boru-donduysa-1"] = svg("DONDUYSA 1 · KAPAT",
                               boru_vana(300, 220, 1.4, kapali=True, uzun=150) + buz(410, 208, 1) + _kar_tanesi(520, 90, 34)
                               + t(220, 300, "ana vana kapalı", "middle", "ts"),
                               "Boru donduysa önce ana vana kapatılıyor")
    c["boru-donduysa-2"] = svg("DONDUYSA 2 · AÇ",
                               zemin(300) + musluk(120, 130, 1.3) + t(420, 140, "yakındaki soğuk", "middle") + t(420, 170, "musluğu aç", "middle")
                               + t(420, 220, "basınç azalsın", "middle", "ts"),
                               "Yakındaki soğuk su musluğu açılıyor")
    c["boru-donduysa-3"] = svg("DONDUYSA 3 · YAVAŞ ISIT",
                               kutu(40, 211, 520, 18, 0) + buz(120, 209, 1) + sicak_torba(330, 220, 1.3)
                               + t(300, 300, "sıcak su torbası ya da sıcak havlu", "middle", "ts")
                               + alev(520, 110, .5) + yasak(520, 90, 34),
                               "Donmuş boru sıcak su torbasıyla yavaş ısıtılıyor; alev yok")
    c["boru-donduysa-4"] = svg("DONDUYSA 4 · YOKLA",
                               kutu(40, 181, 520, 18, 0) + el(300, 260, 1) + kutu(255, 200, 90, 26, 6, "ls")
                               + tik(470, 90) + t(300, 310, "kuru bezle yokla, sızıntı yoksa vanayı aç", "middle", "ts"),
                               "Çözülen boru kuru bezle yoklanıyor")
    c["depremden-ya-da-selden-sonra"] = svg("DEPREM, SEL SONRASI",
                                    boru_vana(140, 120, .7, kapali=True, uzun=90) + t(140, 170, "su vanası da kapalı", "middle", "ts")
                                    + bardak(420, 170, 1.2, bulanik=True) + t(420, 230, "şebeke suyu kirli olabilir", "middle", "ts")
                                    + t(420, 254, "içmeden önce arıt", "middle", "ts")
                                    + kova(140, 300, .8) + carpi(140, 230, 18) + t(140, 330, "kova suyunu içme", "middle", "ts"),
                                    "Depremden sonra su vanası da kapatılır; şebeke suyu arıtılmadan içilmez")
    return c


# ================================================================== TAMİR · ip ve düğüm parçaları
IP1, IP2 = "#e9f3ff", "#ffd27a"


def ip(d, renk=IP1, kalin=9):
    """ip: arkasında zemin renginde hale var, böylece sonra çizilen ip üstten geçiyor görünür"""
    return (f'<path d="{d}" style="stroke:#0f3d6e;stroke-width:{kalin + 8};fill:none;stroke-linecap:round;stroke-linejoin:round"/>'
            f'<path d="{d}" style="stroke:{renk};stroke-width:{kalin};fill:none;stroke-linecap:round;stroke-linejoin:round"/>')


def govde(x, y1=30, y2=300, w=60):
    """ağaç gövdesi / direk, dikey"""
    return (kutu(x - w / 2, y1, w, y2 - y1, 6) + yol(f"M{x - 10} {y1 + 40} v30 M{x + 12} {y1 + 120} v40 M{x - 6} {y1 + 200} v30", "ls"))


def camadan_bitmis(cx, cy, s=1.0):
    """iki ilmeği birbirine geçmiş camadan bağı; beyaz ip solda açılır, sarı ip sağda"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    a = f"M{P(-250, -30)} H{P(30, -30)[:0]}{cx + 30 * s:.1f} A{26 * s} {26 * s} 0 0 1 {P(30, 22)} H{P(-160, 22)}"
    b = f"M{P(250, -4)} H{cx - 30 * s:.1f} A{26 * s} {26 * s} 0 0 0 {P(-30, 48)} H{P(160, 48)}"
    ust = f"M{P(-60, 22)} H{P(-10, 22)}"          # beyaz alt kol, sarının dönüşünün üstünden geçer
    return ip(a) + ip(b, IP2) + ip(ust)


def emniyet(x, y, r=9):
    """ip ucundaki tek düğüm (emniyet)"""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0f3d6e" stroke="#e9f3ff" stroke-width="3"/>'


def ip_dugum():
    c = {}
    c["uyari"] = svg("UYARI · DÜĞÜM",
                     govde(120) + ip("M150 150 C260 150 300 170 560 170") + ip("M90 150 H150", IP1)
                     + saat(430, 90, 34) + t(330, 250, "düğüm zamanla gevşer", "start")
                     + t(330, 280, "sık sık kontrol et", "start", "ts") + t(330, 310, "insan asma, tırmanma", "start", "ts"),
                     "Düğüm zamanla gevşer, sık sık kontrol edilir; insan taşımak için kullanılmaz")
    c["adim-1"] = svg("ADIM 1 · SEÇ",
                      ip("M40 80 H120") + ip("M200 80 H120", IP2) + t(230, 88, "iki ipi birleştir: camadan", "start")
                      + kutu(60, 130, 40, 90, 4) + ip("M140 175 C100 150 60 150 60 175 C60 200 100 200 140 175 H200")
                      + t(230, 183, "ağaca halka: izbarço", "start")
                      + kutu(60, 240, 40, 80, 4) + ip("M100 270 H200") + t(230, 278, "gergin bağla: volta ve", "start")
                      + t(230, 304, "iki yarım kroze", "start"),
                      "İşe göre düğüm seç: birleştirmek, halka, gergin bağlamak")
    c["adim-2"] = svg("ADIM 2 · SIK VE UÇ BIRAK",
                      ip("M40 170 H220") + ip("M380 170 H560") + f'<ellipse cx="300" cy="170" rx="80" ry="40" fill="#0f3d6e" stroke="#e9f3ff" stroke-width="4"/>'
                      + ip("M330 196 Q400 240 470 236") + emniyet(470, 236)
                      + ok(120, 110, 40, 110) + ok(480, 110, 560, 110) + t(300, 100, "iki ucundan çek", "middle")
                      + ok(340, 290, 470, 290, "ls", True) + t(405, 325, "en az 10 cm", "middle", "ts"),
                      "Düğüm iki ucundan çekilerek sıkılıyor, en az 10 cm uç bırakılıyor")
    c["adim-3"] = svg("ADIM 3 · KONTROL ET",
                      zemin(300) + cadir(170, 298, 240, 150) + ip("M290 298 L170 148") + govde(470, 100, 300, 50)
                      + ip("M170 148 L446 150") + el(380, 250, .9) + saat(80, 80, 30)
                      + t(330, 60, "gün içinde yokla", "start") + t(330, 88, "gevşediyse yeniden bağla", "start", "ts"),
                      "Branda ya da çadır ipi gün içinde yoklanıyor")
    c["adim-4"] = svg("ADIM 4 · KORU",
                      kaya(240, 300, 260, 150) + ip("M60 80 L240 150 L380 300") + kutu(200, 134, 70, 30, 4, "ls")
                      + t(130, 200, "bez, karton", "middle", "ts") + etiket(235, 150, 150, 180, "", sol=True)
                      + t(470, 120, "gergin ip", "middle") + t(470, 150, "kolay kesilir", "middle", "ts"),
                      "Gergin ip keskin kenara değiyorsa araya bez konuyor")
    c["camadan-bagi-1"] = svg("CAMADAN 1 · DOLA",
                              ip("M40 210 H230 C290 210 300 160 330 120", IP2) + ip("M560 210 H370 C310 210 300 160 270 120")
                              + egri_ok("M250 100 Q300 60 350 100") + t(150, 180, "sağdaki uç üstten", "middle", "ts")
                              + t(450, 260, "bir kez dola", "middle", "ts"),
                              "İki uç birbirinin üstünden geçirilip bir kez dolanıyor")
    c["camadan-bagi-2"] = svg("CAMADAN 2 · TERS DOLA",
                              ip("M40 250 H230 C290 250 300 210 300 190 C300 160 240 140 240 110", IP2)
                              + ip("M560 250 H370 C310 250 300 210 300 190 C300 160 360 140 360 110")
                              + egri_ok("M360 80 Q300 40 240 80") + t(300, 30, "bu kez ters yönde", "middle", "ts")
                              + t(450, 300, "soldaki uç üstten", "middle", "ts"),
                              "Uçlar ters yönde ikinci kez dolanıyor")
    c["camadan-bagi-3"] = svg("CAMADAN 3 · SIK VE YOKLA",
                              camadan_bitmis(300, 150, 1) + emniyet(140, 172) + emniyet(460, 198)
                              + tik(520, 70) + t(300, 280, "iki ilmek birbirine geçmiş,", "middle", "ts")
                              + t(300, 306, "uçlara tek düğüm", "middle", "ts"),
                              "Bitmiş camadan bağı: iki ilmek birbirine geçmiş, uçlarda tek düğüm")
    c["izbarco-bagi-1"] = svg("İZBARÇO 1 · DOLAŞTIR",
                              govde(120) + ip("M560 170 H150 M90 170 H60") + ip("M60 170 C40 170 40 220 60 220 H260")
                              + egri_ok("M300 260 Q200 290 120 250") + t(420, 100, "ucu ağacın", "middle", "ts") + t(420, 124, "çevresinden dolaştır", "middle", "ts"),
                              "İpin ucu ağacın çevresinden dolaştırılıyor")
    c["izbarco-bagi-2"] = svg("İZBARÇO 2 · HALKA YAP",
                              govde(80) + ip("M560 120 H380 C330 120 320 170 350 190 C380 210 410 170 380 150 C360 140 340 145 330 150 L110 150")
                              + ip("M50 150 C30 150 30 230 60 230 H250")
                              + daire(365, 165, 48, "k") + t(470, 230, "küçük halka", "middle")
                              + t(470, 260, "uç tarafı üstte", "middle", "ts"),
                              "Ana ipin üstünde küçük bir halka yapılıyor")
    c["izbarco-bagi-3"] = svg("İZBARÇO 3 · GEÇİR",
                              govde(60) + ip("M580 110 H400 C360 110 350 160 375 180 C405 200 430 160 400 140 C385 132 370 136 360 142 L90 142")
                              + ip("M30 142 C10 142 10 230 40 230 H330 C370 230 390 200 385 170 C380 120 440 80 470 110 C490 130 440 150 410 150", IP2)
                              + t(470, 270, "halkadan çık, arkadan dolan,", "middle", "ts") + t(470, 294, "aynı halkadan geri gir", "middle", "ts"),
                              "Uç halkadan çıkıyor, ana ipin arkasından dolanıp halkaya geri giriyor")
    c["izbarco-bagi-4"] = svg("İZBARÇO 4 · SIK VE YOKLA",
                              govde(90) + ip("M580 150 H380") + ip("M60 150 C30 150 30 250 70 250 H340 C380 250 400 200 380 160 C365 130 350 140 340 150 H120")
                              + f'<circle cx="375" cy="165" r="22" fill="#0f3d6e" stroke="#e9f3ff" stroke-width="4"/>'
                              + ip("M365 182 L330 215") + emniyet(330, 215) + tik(520, 80)
                              + t(470, 230, "halka daralmaz", "middle") + t(470, 260, "uç halkanın içinde", "middle", "ts"),
                              "Bitmiş izbarço: ağacın çevresinde daralmayan halka, uç içeride")
    c["volta-ve-iki-yarim-kroze-1"] = svg("KROZE 1 · SAR",
                                          govde(150) + ip("M560 160 H180") + ip("M120 160 H100") + ip("M100 160 C80 160 80 200 100 200 H200")
                                          + ip("M200 200 C220 200 220 240 200 240 H120")
                                          + t(420, 230, "bir buçuk tur", "middle") + t(420, 260, "sarımlar binmesin", "middle", "ts"),
                                          "İp ağaca bir buçuk tur sarılıyor")
    c["volta-ve-iki-yarim-kroze-2"] = svg("KROZE 2 · İLK KROZE",
                                          govde(110) + ip("M560 150 H140") + ip("M80 150 C60 150 60 210 80 210 H260 C300 210 310 170 290 150 C270 130 250 160 260 200 L280 240")
                                          + t(430, 230, "ana ipin üstünden,", "middle", "ts") + t(430, 254, "altından, halkadan", "middle", "ts"),
                                          "Uç ana ipin çevresinden dolanıp ilk yarım kroze yapılıyor")
    c["volta-ve-iki-yarim-kroze-3"] = svg("KROZE 3 · İKİNCİ KROZE",
                                          govde(110) + ip("M560 150 H140") + ip("M80 150 C60 150 60 210 80 210 H200 C240 210 250 170 230 150 C210 130 190 160 200 190")
                                          + ip("M215 205 H300 C340 205 350 170 330 150 C310 130 290 160 300 200 L330 250") + emniyet(330, 250)
                                          + ok(400, 110, 250, 110, "ls") + t(470, 90, "ağaca doğru it", "middle", "ts")
                                          + ok(340, 290, 400, 290, "ls", True) + t(470, 296, "10 cm uç", "start", "ts") + tik(520, 180),
                                          "İkinci yarım kroze yapılıp ağaca doğru itilerek sıkılıyor")
    return c


# ================================================================== TAMİR · araçtan şarj parçaları
def garaj(x, y, w=260, h=170, kapi=True):
    """garaj; (x,y) sol alt"""
    g = yol(f"M{x} {y} V{y - h} L{x + w / 2} {y - h - 50} L{x + w} {y - h} V{y}", "l")
    if kapi:
        g += "".join(cizgi(x + 20, y - h + 20 + i * 22, x + w - 20, y - h + 20 + i * 22, "ls") for i in range(2))
    return g


def egzoz(x, y, s=1.0):
    """arka egzozdan çıkan gaz; (x,y) egzoz ucu, gaz sola gider"""
    return "".join(yol(f"M{x} {y + i * 6} q{-15 * s} {-10 * s} {-30 * s} 0 t{-30 * s} 0", "ls") for i in range(2))


def kucuk_tel(x, y, s=1.0, pil=0.2):
    """küçük cep telefonu, pil göstergeli; (x,y) alt orta"""
    w, h = 70 * s, 124 * s
    g = kutu(x - w / 2, y - h, w, h, 10) + cizgi(x - 10 * s, y - 10 * s, x + 10 * s, y - 10 * s, "ls")
    bx, by, bw, bh = x - 20 * s, y - h + 36 * s, 40 * s, 20 * s
    g += kutu(bx, by, bw, bh, 3, "ls") + kutu(bx + bw, by + 6 * s, 4 * s, 8 * s, 0, "ls")
    renk = "#ff5a52" if pil < 0.3 else "#5fe08a"
    g += f'<rect x="{bx + 3 * s}" y="{by + 3 * s}" width="{(bw - 6 * s) * pil}" height="{bh - 6 * s}" fill="{renk}"/>'
    return g


def adaptor(x, y, s=1.0):
    """çakmaklık şarj aleti, yatay; (x,y) uç (prize giren taraf) solda"""
    return (kutu(x, y - 14 * s, 60 * s, 28 * s, 6) + kutu(x + 60 * s, y - 20 * s, 34 * s, 40 * s, 6)
            + cizgi(x - 10 * s, y, x, y) + kutu(x + 68 * s, y - 6 * s, 18 * s, 12 * s, 2, "ls"))


def aku(x, y, s=1.0):
    """araç aküsü; (x,y) alt orta"""
    w, h = 130 * s, 80 * s
    return (kutu(x - w / 2, y - h, w, h, 4) + kutu(x - 46 * s, y - h - 12 * s, 18 * s, 12 * s, 2) + kutu(x + 28 * s, y - h - 12 * s, 18 * s, 12 * s, 2)
            + t(x - 37 * s, y - h + 30 * s, "−", "middle") + t(x + 37 * s, y - h + 30 * s, "+", "middle"))


def telefon_arac_sarj():
    c = {}
    c["uyari"] = svg("UYARI · ARAÇTAN ŞARJ",
                     zemin(300) + garaj(40, 300, 300, 180, kapi=False) + araba(80, 300, 1) + co_bulut(140, 150, .6) + yasak(190, 210, 125)
                     + t(380, 120, "motor çalışırken", "start") + t(380, 150, "garajda kalma", "start")
                     + t(380, 200, "karbonmonoksit", "start", "ts") + t(380, 224, "görünmez, kokusuz", "start", "ts"),
                     "Garajda motoru çalışan araba: karbonmonoksit")
    c["adim-1"] = svg("ADIM 1 · İDARELİ KULLAN",
                      kucuk_tel(140, 260, 1.6, pil=.25)
                      + t(290, 110, "ekran ışığını kıs", "start") + t(290, 160, "uçak modu", "start")
                      + t(290, 210, "uygulamaları kapat", "start") + t(290, 260, "görüşmeler kısa", "start"),
                      "Telefonun pili idareli kullanılıyor")
    c["adim-2"] = svg("ADIM 2 · AÇIĞA ÇIKAR",
                      zemin(300) + garaj(20, 300, 200, 150) + ok(230, 240, 300, 240)
                      + araba(320, 300, .95) + egzoz(320, 282) + gunes(560, 50, 20)
                      + t(440, 330, "açık, havadar yer", "middle", "ts"),
                      "Araba garajdan açık ve havadar bir yere çıkarılıyor")
    c["adim-3"] = svg("ADIM 3 · TAK",
                      kutu(40, 140, 140, 120, 14) + daire(110, 200, 30, "ls") + adaptor(110, 200, 1.2)
                      + yol("M223 200 Q300 200 330 250 T420 270", "l") + kucuk_tel(470, 300, 1.2, pil=.4)
                      + t(110, 300, "12 V priz ya da USB", "middle", "ts"),
                      "Telefon araç şarj aletiyle çakmaklığa takılıyor")
    c["adim-4"] = svg("ADIM 4 · MOTORU ÇALIŞTIR",
                      zemin(300) + araba(80, 300, 1.1) + egzoz(80, 280) + ok(330, 230, 400, 230, "ls")
                      + aku(470, 290, 1) + tik(470, 150)
                      + t(300, 70, "uzun şarj: motor çalışırken", "middle") + t(300, 330, "motor kapalıysa akü biter", "middle", "ts"),
                      "Uzun şarj motor çalışırken yapılıyor, akü boşalmıyor")
    c["adim-5"] = svg("ADIM 5 · ÇIKAR",
                      kutu(40, 140, 140, 120, 14) + daire(110, 200, 30, "ls") + adaptor(240, 200, 1.2)
                      + ok(220, 140, 300, 140) + kucuk_tel(470, 280, 1.2, pil=1)
                      + t(300, 310, "şarj bitince prizden çek", "middle", "ts"),
                      "Şarj bitince şarj aleti prizden çekiliyor")
    c["adim-6"] = svg("ADIM 6 · HABER DİNLE",
                      kutu(130, 130, 220, 110, 10) + kutu(150, 150, 110, 40, 4, "ls") + daire(300, 185, 26, "ls")
                      + dalga(360, 185, 3, 26) + t(240, 280, "araba radyosu", "middle", "ts")
                      + t(470, 120, "haberler,", "middle") + t(470, 150, "duyurular", "middle"),
                      "Araba radyosundan haberler dinleniyor")
    return c


# ================================================================== TAMİR · lastik parçaları
def teker_on(x, y, r=110, sira=False, bijon=True):
    """tekerlek önden; (x,y) merkez. sira=True: bijonlarda çapraz sıkma sırası"""
    import math
    g = daire(x, y, r, "l f") + daire(x, y, r * .62, "l") + daire(x, y, r * .14, "ls")
    if bijon:
        sira_no = {0: 1, 2: 2, 4: 3, 1: 4, 3: 5}
        for k in range(5):
            a = -math.pi / 2 + k * 2 * math.pi / 5
            bx, by = x + r * .34 * math.cos(a), y + r * .34 * math.sin(a)
            g += daire(bx, by, r * .07, "ls")
            if sira:
                g += t(x + r * .5 * math.cos(a), y + r * .5 * math.sin(a) + 6, str(sira_no[k]), "middle", "nt")
    return g


def bijon_anahtari(x, y, s=1.0, aci=-30):
    """L biçimli bijon anahtarı; (x,y) lokma ucu"""
    return (f'<g transform="rotate({aci} {x} {y})">' + kutu(x - 12 * s, y - 12 * s, 24 * s, 24 * s, 4)
            + cizgi(x, y, x + 170 * s, y) + cizgi(x + 170 * s, y, x + 170 * s, y + 40 * s) + "</g>")


def kriko(x, y, s=1.0, h=70):
    """makaslı kriko; (x,y) taban ortası, h yüksekliği"""
    h *= s
    return (kutu(x - 40 * s, y - 8 * s, 80 * s, 8 * s, 2) + kutu(x - 26 * s, y - h - 8 * s, 52 * s, 8 * s, 2)
            + yol(f"M{x - 30 * s} {y - 8 * s} L{x - 6 * s} {y - h / 2 - 4 * s} L{x - 30 * s} {y - h} "
                  f"M{x + 30 * s} {y - 8 * s} L{x + 6 * s} {y - h / 2 - 4 * s} L{x + 30 * s} {y - h}", "l")
            + cizgi(x - 50 * s, y - h / 2 - 4 * s, x + 60 * s, y - h / 2 - 4 * s, "ls"))


def reflektor(x, y, s=1.0):
    """reflektör üçgeni; (x,y) taban ortası"""
    return (yol(f"M{x - 40 * s} {y - 6 * s} L{x} {y - 76 * s} L{x + 40 * s} {y - 6 * s} Z", "l f")
            + f'<path d="M{x - 26 * s} {y - 14 * s} L{x} {y - 60 * s} L{x + 26 * s} {y - 14 * s} Z" style="stroke:#ff5a52;stroke-width:6;fill:none;stroke-linejoin:round"/>'
            + cizgi(x - 30 * s, y, x + 30 * s, y))


def takoz(x, y, s=1.0, yon=1):
    """tekerleğe dayanan takoz; (x,y) zeminde tekerleğe değen köşe, yon=1 takoz sağda"""
    return yol(f"M{x} {y} L{x + yon * 44 * s} {y} L{x} {y - 30 * s} Z", "l f")


def dortlu(x, y):
    """dörtlü flaşör işareti"""
    return (f'<path d="M{x} {y - 30} L{x + 34} {y + 28} L{x - 34} {y + 28} Z" style="stroke:#ffd27a;stroke-width:5;fill:none;stroke-linejoin:round"/>'
            + f'<path d="M{x} {y - 10} L{x + 16} {y + 18} L{x - 16} {y + 18} Z" style="stroke:#ffd27a;stroke-width:4;fill:none;stroke-linejoin:round"/>')


def lastik_degistirme():
    c = {}
    c["uyari"] = svg("UYARI · KRİKO",
                     zemin(300) + araba(60, 262, 1.3) + kriko(118, 300, 1, 44) + el(260, 300, .9) + yasak(250, 255, 60)
                     + t(420, 120, "kriko kayabilir", "start") + t(420, 160, "altına hiçbir", "start", "ts")
                     + t(420, 184, "yerini sokma", "start", "ts"),
                     "Krikoyla kaldırılmış arabanın altına el sokulmuyor")
    c["adim-1"] = svg("ADIM 1 · GÜVENLİ YER",
                      cizgi(20, 230, 580, 230, "k") + zemin(300) + araba(200, 300, 1) + dortlu(480, 120)
                      + t(300, 120, "düz, sert zemin", "middle") + t(300, 150, "trafikten uzak", "middle", "ts")
                      + t(480, 190, "dörtlüler", "middle", "ts"),
                      "Araba trafikten uzak, düz ve sert zeminde; dörtlüler yanıyor")
    c["adim-2"] = svg("ADIM 2 · SABİTLE",
                      kutu(60, 90, 90, 90, 10) + t(105, 158, "P", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:56px"')
                      + t(105, 215, "ya da geri vites", "middle", "ts")
                      + yol("M230 200 L300 110", "l") + kutu(215, 196, 40, 30, 6) + t(265, 250, "el freni", "middle", "ts")
                      + zemin(300, 360, 580) + kisi(480, 298, 1, "asagi") + t(470, 80, "yolcular insin,", "middle", "ts")
                      + t(470, 104, "yoldan uzakta", "middle", "ts"),
                      "Vites P'de, el freni çekili, yolcular yoldan uzakta")
    c["adim-3"] = svg("ADIM 3 · UYAR VE TAKOZLA",
                      zemin(300) + reflektor(70, 300, .9) + ok(130, 240, 250, 240, "ls", True) + t(190, 225, "~30 m", "middle")
                      + araba(280, 300, 1.1) + takoz(491, 300, .8) + takoz(453, 300, .8, -1)
                      + etiket(505, 290, 470, 140, "takoz, taş") + t(390, 330, "değişen tekerleğin çaprazına", "middle", "ts"),
                      "Reflektör yaklaşık 30 m arkada, çapraz tekerleğe takoz")
    c["adim-4"] = svg("ADIM 4 · GEVŞET",
                      zemin(300) + teker_on(190, 190, 110) + bijon_anahtari(190, 152, 1, -20)
                      + egri_ok("M120 60 A90 90 0 0 0 80 140", "l") + t(470, 120, "yarım tur", "middle")
                      + t(470, 150, "saat yönünün tersine", "middle", "ts") + t(470, 200, "araba yerdeyken,", "middle", "ts")
                      + t(470, 224, "sökme", "middle", "ts"),
                      "Araba yerdeyken bijonlar yarım tur gevşetiliyor")
    c["adim-5"] = svg("ADIM 5 · KALDIR",
                      zemin(300) + araba(80, 266, 1.3) + kutu(152, 288, 76, 12, 2, "ls") + kriko(190, 288, 1, 38)
                      + etiket(190, 250, 210, 60, "kriko noktası, metal gövde") + etiket(220, 294, 300, 330, "yumuşak zeminde tahta")
                      + ok(480, 200, 480, 130) + t(480, 230, "tekerlek yerden", "middle", "ts") + t(480, 254, "kalkana dek", "middle", "ts"),
                      "Kriko kılavuzdaki noktada, altında tahta; tekerlek yerden kalkıyor")
    c["adim-6"] = svg("ADIM 6 · DEĞİŞTİR",
                      teker_on(170, 180, 120, sira=True) + t(170, 330, "elle, çapraz sırayla", "middle", "ts")
                      + zemin(300, 360, 580) + f'<ellipse cx="470" cy="290" rx="100" ry="14" class="l f"/>'
                      + t(470, 250, "patlak tekeri yatır", "middle", "ts") + t(470, 120, "göbekte çamur,", "middle", "ts")
                      + t(470, 144, "çakıl kalmasın", "middle", "ts"),
                      "Yedek tekerlek takılıyor, bijonlar çapraz sırayla sıkılıyor")
    c["adim-7"] = svg("ADIM 7 · İNDİR VE SIK",
                      zemin(300) + teker_on(190, 190, 110, sira=True) + bijon_anahtari(190, 152, 1, -20)
                      + egri_ok("M80 140 A90 90 0 0 1 120 60", "l")
                      + t(470, 120, "yere değince", "middle") + t(470, 150, "çapraz sırayla sık", "middle", "ts")
                      + t(470, 200, "her bijonu", "middle", "ts") + t(470, 224, "iki kez yokla", "middle", "ts"),
                      "Tekerlek yere değince bijonlar çapraz sırayla anahtarla sıkılıyor")
    c["adim-8"] = svg("ADIM 8 · YAVAŞ GİT",
                      zemin(300) + araba(60, 300, 1.2) + daire(279, 281, 15, "l f") + ok(360, 250, 450, 250)
                      + t(470, 120, "en çok 80 km/sa", "middle") + t(470, 160, "ilk fırsatta lastikçi", "middle", "ts")
                      + t(150, 80, "küçük yedek: kısa yol", "middle", "ts"),
                      "Küçük yedek lastikle yavaş gidiliyor")
    c["yedek-yoksa-ya-da-yardim-cagiracaksan"] = svg("YEDEK YOKSA",
                      kutu(60, 140, 160, 110, 8) + t(140, 205, "tamir kiti", "middle", "ts") + t(140, 280, "talimata uy", "middle", "ts")
                      + telefon(330, 280, 1.4, "") + t(330, 200, "?", "middle", "tb")
                      + t(470, 120, "yer, marka,", "middle", "ts") + t(470, 144, "model, plaka", "middle", "ts")
                      + zemin(300, 400, 580) + kisi(520, 298, .8) + t(470, 330, "yoldan uzakta bekle", "middle", "ts"),
                      "Yedek yoksa tamir kiti; yardım çağırırken bilgiler hazır, yoldan uzakta bekleniyor")
    return c


# ================================================================== TAMİR · bant ve kelepçe parçaları
def bant_rulo(x, y, r=40):
    """bant rulosu, ucu sarkık; (x,y) merkez"""
    return (daire(x, y, r, "l f") + daire(x, y, r * .5, "ls")
            + yol(f"M{x + r} {y} L{x + r + 50} {y + 20} L{x + r + 44} {y + 36} L{x + r - 6} {y + 18}", "ls f"))


def boru_yatay(x1, x2, y, r=16):
    return kutu(x1, y - r, x2 - x1, 2 * r, 0)


def bant_sarim(x, y, w=120, r=16):
    """boruya sarılmış bant; (x,y) sarımın sol orta"""
    g = f'<rect x="{x}" y="{y - r - 4}" width="{w}" height="{2 * r + 8}" rx="4" fill="#9cc9ff" fill-opacity=".35" stroke="#e9f3ff" stroke-width="2"/>'
    g += "".join(cizgi(x + i, y - r - 4, x + i + 14, y + r + 4, "ls") for i in range(10, int(w) - 10, 18))
    return g


def kelepce(x, y, r=16):
    """boru üstünde hortum kelepçesi; (x,y) boru ekseni"""
    return (f'<rect x="{x - 7}" y="{y - r - 6}" width="14" height="{2 * r + 12}" rx="3" fill="#0f3d6e" stroke="#ffd27a" stroke-width="3"/>'
            + kutu(x - 10, y - r - 26, 20, 20, 3) + daire(x, y - r - 16, 5, "ls"))


def lastik_yama(x, y, w=140, r=16):
    """boruya sarılmış iç lastik parçası"""
    return f'<rect x="{x}" y="{y - r - 7}" width="{w}" height="{2 * r + 14}" rx="8" fill="#06223f" stroke="#e9f3ff" stroke-width="3"/>'


def damla_sizinti(x, y):
    return "".join(yol(f"M{x + dx} {y} q{dx / 3} 20 {dx / 2} 46", "su") for dx in (-14, 0, 14)) + damlalar(x - 20, y + 56, 2, 30)


def direk_kirik(x1, x2, y, kirik=True):
    """yatay çadır direği; ortası kırık"""
    m = (x1 + x2) / 2
    if not kirik:
        return kutu(x1, y - 7, x2 - x1, 14, 7)
    return (kutu(x1, y - 7, m - x1 - 6, 14, 7) + f'<rect x="{m + 6}" y="{y - 7}" width="{x2 - m - 6}" height="14" rx="7" class="l f" transform="rotate(8 {m + 6} {y})"/>'
            + yol(f"M{m - 6} {y - 8} l4 6 l-4 4 l4 6", "ls"))


def bant_kelepce():
    c = {}
    c["uyari"] = svg("UYARI · GEÇİCİ ONARIM",
                     boru_yatay(40, 280, 120) + bant_sarim(110, 120, 100) + kelepce(105, 120) + kelepce(215, 120) + saat(330, 120, 30)
                     + t(380, 128, "zaman kazandırır", "start")
                     + tup(110, 310, .55, regulator=False) + yasak(110, 250, 62) + pano(270, 300, .45) + yasak(270, 266, 62)
                     + t(380, 240, "gaz ve elektrik", "start", "ts") + t(380, 264, "bantlanmaz", "start", "ts"),
                     "Bant ve kelepçe yalnızca zaman kazandırır; gaz ve elektrik bantlanmaz")
    c["adim-1"] = svg("ADIM 1 · NEYE BAK",
                      tup(90, 300, .5, regulator=False) + carpi(90, 170, 20) + pano(240, 300, .45) + carpi(240, 210, 20)
                      + cizgi(340, 40, 340, 300, "k")
                      + boru_vana(470, 220, .9, kapali=True, uzun=110) + t(470, 280, "su: önce vana", "middle", "ts")
                      + t(165, 330, "gaz, elektrik: onarma", "middle", "ts"),
                      "Gaz ve elektrik onarılmaz; su borusunda önce vana kapatılır")
    c["adim-2"] = svg("ADIM 2 · KURULA",
                      boru_yatay(40, 560, 200) + kutu(220, 150, 150, 40, 8, "ls") + ok(240, 130, 350, 130, "l", True)
                      + t(300, 280, "bant kuru yüzeye tutar", "middle", "ts"),
                      "Bant sarılacak yer bezle silinip kurulanıyor")
    c["adim-3"] = svg("ADIM 3 · TAŞIR SAR",
                      boru_yatay(40, 560, 180) + bant_sarim(180, 180, 240) + daire(300, 180, 6, "ls")
                      + ok(180, 250, 290, 250, "ls", True) + ok(310, 250, 420, 250, "ls", True)
                      + t(300, 290, "hasarın iki yanından taşsın", "middle", "ts") + t(300, 120, "delik", "middle", "ts"),
                      "Bant hasarın iki yanından taşacak şekilde sarılıyor")
    c["adim-4"] = svg("ADIM 4 · KALICISINI YAPTIR",
                      saat(150, 160, 60) + t(150, 270, "bir iki gün tutsa da", "middle", "ts")
                      + t(430, 150, "ilk fırsatta", "middle") + t(430, 180, "kalıcı onarım", "middle"),
                      "Geçici onarım bir iki gün tutsa da kalıcı onarım yaptırılıyor")
    c["sizdiran-boru-ya-da-hortum-1"] = svg("BORU 1 · KAPAT",
                      boru_vana(300, 200, 1.4, kapali=True, uzun=170) + t(300, 290, "önce suyu kes", "middle"),
                      "Sızdıran boruda önce vana kapatılıyor")
    c["sizdiran-boru-ya-da-hortum-2"] = svg("BORU 2 · KÜÇÜK DELİK",
                      boru_yatay(40, 560, 170) + bant_sarim(210, 170, 180) + kelepce(205, 170) + kelepce(395, 170)
                      + bant_rulo(90, 80, 32) + t(300, 290, "birkaç kat bant, iki uca kelepçe", "middle", "ts"),
                      "Küçük deliğe birkaç kat bant sarılıp iki ucu kelepçeyle sıkılıyor")
    c["sizdiran-boru-ya-da-hortum-3"] = svg("BORU 3 · BÜYÜK DELİK",
                      boru_yatay(40, 280, 150) + damla_sizinti(160, 166)
                      + daire(450, 140, 70, "l f") + daire(450, 140, 50, "l") + cizgi(450, 70, 450, 90, "ls")
                      + t(450, 250, "iç lastik ya da hortum", "middle", "ts") + t(450, 274, "parçası kes", "middle", "ts"),
                      "Büyük delik için bisiklet iç lastiğinden parça kesiliyor")
    c["sizdiran-boru-ya-da-hortum-4"] = svg("BORU 4 · KELEPÇELE",
                      boru_yatay(40, 560, 170) + lastik_yama(190, 170, 220) + kelepce(205, 170) + kelepce(300, 170) + kelepce(395, 170)
                      + t(300, 280, "iki uca ve araya kelepçe", "middle", "ts"),
                      "Lastik yama üç kelepçeyle sıkılıyor")
    c["sizdiran-boru-ya-da-hortum-5"] = svg("BORU 5 · AÇ VE BAK",
                      boru_yatay(40, 560, 180) + lastik_yama(220, 180, 160) + kelepce(235, 180) + kelepce(365, 180)
                      + buyutec(300, 260, 34) + tik(470, 90) + t(160, 90, "suyu yavaşça aç", "middle", "ts"),
                      "Su yavaşça açılıp sızıntı kontrol ediliyor")
    c["kirik-cadir-diregi-ya-da-sap-1"] = svg("DİREK 1 · HİZALA",
                      direk_kirik(60, 540, 180) + ok(120, 120, 250, 120, "ls") + ok(480, 120, 350, 120, "ls")
                      + t(300, 280, "iki ucu düz getir", "middle", "ts"),
                      "Kırık direğin iki ucu hizalanıyor")
    c["kirik-cadir-diregi-ya-da-sap-2"] = svg("DİREK 2 · KILIF GEÇİR",
                      direk_kirik(60, 540, 150, kirik=False) + yol("M294 143 l4 6 l-4 4", "ls")
                      + kutu(230, 136, 140, 28, 6, "ls") + ok(180, 110, 240, 110, "ls") + t(300, 100, "kılıf", "middle", "ts")
                      + cizgi(60, 240, 540, 240, "k") + direk_kirik(60, 540, 280, kirik=False) + kutu(200, 290, 200, 10, 4)
                      + t(300, 330, "kılıf yoksa: düz çubuk ya da kazık", "middle", "ts"),
                      "Tamir kılıfı kırığın üstüne kaydırılıyor; yoksa yanına çubuk konuyor")
    c["kirik-cadir-diregi-ya-da-sap-3"] = svg("DİREK 3 · SAR",
                      direk_kirik(60, 540, 180, kirik=False) + kutu(230, 166, 140, 28, 6, "ls") + bant_sarim(210, 180, 60, 14)
                      + bant_sarim(330, 180, 60, 14) + bant_rulo(480, 270, 30) + tik(120, 80)
                      + t(300, 280, "oynamasın", "middle", "ts"),
                      "Kılıfın iki ucu bantla direğe sıkıca sarılıyor")
    return c


# ================================================================== TAMİR · kırık cam parçaları
def cerceve(x, y, w=200, h=220):
    """pencere çerçevesi; (x,y) sol üst"""
    return kutu(x - 10, y - 10, w + 20, h + 20, 2) + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#06223f" stroke="#e9f3ff" stroke-width="2"/>'


def kirik_cam(x, y, w=200, h=220, delik=True):
    """kırık cam: çatlak çizgileri ve ortada delik"""
    cx, cy = x + w * .55, y + h * .45
    g = "".join(cizgi(cx, cy, x + px * w, y + py * h, "ls") for px, py in ((0, .2), (.3, 0), (1, .1), (1, .7), (.7, 1), (.1, 1), (0, .6)))
    if delik:
        g += f'<path d="M{cx - 30} {cy - 10} L{cx - 6} {cy - 34} L{cx + 26} {cy - 14} L{cx + 20} {cy + 26} L{cx - 14} {cy + 30} Z" fill="#0f3d6e" stroke="#e9f3ff" stroke-width="2"/>'
    return g


def cam_parca(x, y, s=1.0):
    return f'<path d="M{x} {y} l{18 * s} {-30 * s} l{14 * s} {28 * s} Z" fill="#9cc9ff" fill-opacity=".4" stroke="#e9f3ff" stroke-width="2"/>'


def gozluk(x, y, s=1.0):
    return (daire(x - 26 * s, y, 20 * s, "l") + daire(x + 26 * s, y, 20 * s, "l") + cizgi(x - 6 * s, y, x + 6 * s, y)
            + cizgi(x - 46 * s, y - 4 * s, x - 66 * s, y - 14 * s) + cizgi(x + 46 * s, y - 4 * s, x + 66 * s, y - 14 * s))


def naylon(x, y, w, h):
    """pencereyi örten yarı saydam naylon; kenarları taşar"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#e9f3ff" fill-opacity=".22" stroke="#e9f3ff" stroke-width="2" stroke-dasharray="10 6"/>'


def bant_seridi(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="stroke:#9cc9ff;stroke-width:14;stroke-opacity:.7;stroke-linecap:butt"/>'


def merdiven(x, y, h=220):
    return cizgi(x, y, x + 30, y - h) + cizgi(x + 60, y, x + 90, y - h) + "".join(
        cizgi(x + 30 * k / 6, y - h * k / 6, x + 60 + 30 * k / 6, y - h * k / 6, "ls") for k in range(1, 6))


def kirik_cam_kart():
    c = {}
    c["uyari"] = svg("UYARI · KIRIK CAM",
                     cerceve(60, 50, 200, 220) + kirik_cam(60, 50, 200, 220) + cam_parca(120, 300) + cam_parca(200, 296, .8)
                     + zemin(300, 20, 300) + t(330, 110, "kalan parçalar", "start") + t(330, 140, "düşüp kesebilir", "start")
                     + t(330, 190, "eldiven, ayakkabı", "start", "ts") + t(330, 214, "hasarlı binaya girme", "start", "ts"),
                     "Kırık pencere: çerçevede kalan parçalar düşüp kesebilir")
    c["adim-1"] = svg("ADIM 1 · ÖNCE BAK",
                      cerceve(60, 50, 200, 220) + kirik_cam(60, 50, 200, 220) + ok(160, 270, 160, 320, "ls") + cam_parca(150, 322, .6)
                      + yasak(450, 170, 90) + kisi(450, 280, .9)
                      + t(450, 325, "düşüyorsa yaklaşma", "middle", "ts"),
                      "Cam hâlâ düşüyorsa ya da sallanıyorsa yaklaşılmaz")
    c["adim-2"] = svg("ADIM 2 · KORUN",
                      el(130, 290, 1.3) + t(130, 330, "kalın eldiven", "middle", "ts")
                      + gozluk(300, 160, 1.2) + t(300, 230, "gözlük", "middle", "ts")
                      + yol("M410 280 L410 230 L450 230 L470 270 L540 280 L540 300 L410 300 Z", "l f") + cizgi(410, 300, 540, 300, "l")
                      + t(475, 330, "kalın taban", "middle", "ts"),
                      "Kalın eldiven, gözlük ve kalın tabanlı ayakkabı")
    c["adim-3"] = svg("ADIM 3 · GEVŞEK CAMI AL",
                      zemin(300) + supurge(160, 300, 1) + cam_parca(220, 298, .7) + cam_parca(250, 298, .5)
                      + kutu(380, 200, 150, 100, 4) + cam_parca(430, 230, .7) + t(455, 180, "sağlam kutu", "middle", "ts")
                      + t(300, 330, "ince poşet değil", "middle", "ts"),
                      "Kırık cam süpürülüp sağlam bir kutuya konuyor")
    c["adim-4"] = svg("ADIM 4 · KAPAT",
                      cerceve(150, 50, 200, 220) + naylon(120, 20, 260, 280) + yol("M120 300 q-20 0 -20 -20", "ls")
                      + t(470, 120, "naylon ya da branda", "middle", "ts") + t(470, 150, "pencerenin tamamını", "middle", "ts")
                      + t(470, 200, "ışık geçer,", "middle", "ts") + t(470, 224, "yağmur geçmez", "middle", "ts"),
                      "Pencere kalın naylonla tamamen kapatılıyor")
    c["adim-5"] = svg("ADIM 5 · SABİTLE",
                      cerceve(150, 50, 200, 220) + naylon(120, 20, 260, 280)
                      + bant_seridi(120, 30, 380, 30) + bant_seridi(120, 290, 380, 290) + bant_seridi(130, 20, 130, 300) + bant_seridi(370, 20, 370, 300)
                      + t(480, 120, "kenarları", "middle", "ts") + t(480, 144, "sıkıca bantla", "middle", "ts")
                      + t(480, 200, "çıta varsa çak", "middle", "ts") + ruzgar(440, [250, 280], ""),
                      "Naylonun kenarları rüzgâra dayanacak şekilde bantlanıyor")
    c["adim-6"] = svg("ADIM 6 · KONTRPLAK",
                      cerceve(150, 50, 200, 220) + kutu(130, 30, 240, 260, 2) + "".join(cizgi(140, y, 360, y, "ls") for y in (90, 160, 230))
                      + "".join(daire(px, py, 6, "ls") for px in (145, 355) for py in (45, 160, 275))
                      + t(480, 130, "naylondan", "middle", "ts") + t(480, 154, "daha güvenli", "middle", "ts")
                      + t(480, 210, "çerçeveye sabitle", "middle", "ts"),
                      "Pencere kontrplakla kapatılıp çerçeveye sabitleniyor")
    c["cam-yalnizca-catladiysa-1"] = svg("ÇATLAK 1 · BANTLA",
                      cerceve(150, 50, 200, 220) + kirik_cam(150, 50, 200, 220, delik=False)
                      + bant_seridi(170, 80, 330, 250) + bant_seridi(330, 80, 170, 250) + bant_seridi(160, 165, 340, 165)
                      + t(470, 130, "şeffaf koli bandı", "middle", "ts") + t(470, 154, "iki yüze, çapraz", "middle", "ts"),
                      "Çatlak camın iki yüzüne çapraz şeffaf bant yapıştırılıyor")
    c["cam-yalnizca-catladiysa-2"] = svg("ÇATLAK 2 · DEĞİŞTİR",
                      cerceve(80, 50, 180, 200) + kirik_cam(80, 50, 180, 200, delik=False) + ok(290, 150, 340, 150)
                      + cerceve(370, 50, 180, 200) + tik(460, 150)
                      + t(300, 310, "bant geçici: cam yine değişmeli", "middle", "ts"),
                      "Bantlanan çatlak cam yine de değiştirilmeli")
    return c


def branda(x, y, w, h, halka=True):
    """branda: kenarında takviye şeridi, köşelerde halka"""
    g = kutu(x, y, w, h, 6) + f'<rect x="{x + 12}" y="{y + 12}" width="{w - 24}" height="{h - 24}" rx="3" fill="none" stroke="#9cc9ff" stroke-width="2" stroke-dasharray="4 5"/>'
    if halka:
        g += "".join(daire(px, py, 7, "ls") for px in (x + 12, x + w - 12) for py in (y + 12, y + h - 12))
    return g


def yirtik(x, y, l=120):
    """yatay, tırtıklı yırtık çizgisi; (x,y) sol uç"""
    n = 8
    d = f"M{x} {y}" + "".join(f" L{x + l * k / n:.1f} {y + (7 if k % 2 else -7)}" for k in range(1, n + 1))
    return yol(d, "y")


def yama_besgen(x, y, w, h):
    """üstü sivri (su akıtan) yama; içinde kesik çizgi dikiş"""
    d = lambda i: (f"M{x + i} {y + h * .32 + i * .4} L{x + w / 2} {y + i * 1.2} L{x + w - i} {y + h * .32 + i * .4} "
                   f"L{x + w - i} {y + h - i} L{x + i} {y + h - i} Z")
    return yol(d(0), "l f") + f'<path d="{d(10)}" style="fill:none;stroke:#e9f3ff;stroke-width:2.5;stroke-dasharray:6 5"/>'


def igne(x, y, s=1.0):
    """iğne ve ipliği; (x,y) iğne ucu"""
    return (cizgi(x, y, x + 70 * s, y - 70 * s) + f'<ellipse cx="{x + 64 * s}" cy="{y - 64 * s}" rx="5" ry="2.5" transform="rotate(-45 {x + 64 * s} {y - 64 * s})" fill="#0f3d6e" stroke="#e9f3ff" stroke-width="1.5"/>'
            + yol(f"M{x + 64 * s} {y - 64 * s} q30 -10 40 20 t30 30", "ls"))


def tas_bagi(x, y, s=1.0):
    """taşa sarılmış branda köşesi ve arkasından bağlanan ip; (x,y) taş merkezi"""
    g = yol(f"M{x - 150 * s} {y - 80 * s} L{x - 30 * s} {y - 34 * s} M{x - 150 * s} {y + 80 * s} L{x - 30 * s} {y + 34 * s}", "l")
    g += f'<path d="M{x - 150 * s} {y - 80 * s} L{x - 30 * s} {y - 34 * s} L{x - 30 * s} {y + 34 * s} L{x - 150 * s} {y + 80 * s} Z" fill="#e9f3ff" fill-opacity=".08"/>'
    g += f'<ellipse class="l f" cx="{x - 4 * s}" cy="{y}" rx="{40 * s}" ry="{36 * s}"/>' + daire(x - 4 * s, y, 22 * s, "k")
    g += yol(f"M{x + 34 * s} {y - 12 * s} L{x + 52 * s} {y - 6 * s} L{x + 52 * s} {y + 6 * s} L{x + 34 * s} {y + 12 * s}", "l f")
    g += ip(f"M{x + 46 * s} {y - 14 * s} q10 14 0 28 q-10 -14 0 -28 M{x + 50 * s} {y} L{x + 170 * s} {y}", IP1, 7)
    return g


def civi_pul(x, y, s=1.0):
    """çivi ve altında şişe kapağı; (x,y) kapak üstü ortası"""
    return (cizgi(x, y - 10 * s, x, y + 50 * s) + cizgi(x - 12 * s, y - 10 * s, x + 12 * s, y - 10 * s)
            + yol(f"M{x - 22 * s} {y + 12 * s} L{x - 18 * s} {y} L{x + 18 * s} {y} L{x + 22 * s} {y + 12 * s}", "l"))


def cadir_branda():
    c = {}
    c["uyari"] = svg("UYARI · ÇADIR VE BRANDA",
                     branda(40, 50, 250, 170) + yirtik(95, 135, 140) + ruzgar(60, [260, 292], "")
                     + alev(450, 150, .9) + yasak(450, 115, 62)
                     + t(450, 220, "yapıştırıcı yanıcı:", "middle", "ts") + t(450, 244, "ateşten, sobadan uzak", "middle", "ts")
                     + t(450, 310, "önce brandayı ger", "middle"),
                     "Gevşek branda rüzgârda yırtılır; yapıştırıcı yanıcıdır, ateşten uzak tutulur")
    c["adim-1"] = svg("ADIM 1 · BÜYÜMESİNİ DURDUR",
                      zemin(300) + cizgi(80, 300, 80, 80) + cizgi(520, 300, 520, 80)
                      + yol("M80 100 Q300 130 520 100 L520 200 Q300 230 80 200 Z", "l f") + yirtik(240, 160, 120)
                      + ok(250, 60, 120, 60, "ls") + ok(350, 60, 480, 60, "ls") + t(300, 66, "ger", "middle", "ts")
                      + t(300, 270, "gevşek kenarı bağla", "middle", "ts"),
                      "Branda iki yana gerilip gevşek kenar bağlanıyor")
    c["adim-2"] = svg("ADIM 2 · TEMİZLE, KURULA",
                      branda(50, 50, 300, 210, halka=False) + yirtik(130, 155, 140) + havlu(170, 235, 120, 26) + egri_ok("M170 200 q60 -16 120 0", "ls") + damla(110, 120, .9) + damla(300, 110, .8)
                      + t(480, 130, "ıslak ve tozlu", "middle", "ts") + t(480, 154, "yüzeye bant tutmaz", "middle", "ts"),
                      "Yırtığın çevresi temizlenip kurulanıyor")
    c["adim-3"] = svg("ADIM 3 · İKİ YÜZDEN BANTLA",
                      branda(40, 60, 250, 180, halka=False) + yirtik(95, 150, 140)
                      + f'<rect x="75" y="125" width="180" height="50" rx="14" fill="#9cc9ff" fill-opacity=".55"/>'
                      + t(165, 280, "dış yüz", "middle", "ts")
                      + branda(320, 60, 250, 180, halka=False) + yirtik(375, 150, 140)
                      + f'<rect x="355" y="125" width="180" height="50" rx="14" fill="#9cc9ff" fill-opacity=".55"/>'
                      + t(445, 280, "iç yüz", "middle", "ts") + t(300, 320, "yırtığı her yönden aşsın, köşeler yuvarlak", "middle", "ts"),
                      "Yırtığın iç ve dış yüzüne, yırtığı aşan köşeleri yuvarlak bant yapıştırılıyor")
    c["adim-4"] = svg("ADIM 4 · KÜÇÜK DELİK",
                      branda(60, 60, 280, 200, halka=False) + daire(200, 160, 4, "l") + daire(200, 160, 26, "k")
                      + yol("M260 110 L300 70 L330 82 L292 124 Z", "l f") + cizgi(262, 112, 212, 150, "ls")
                      + t(470, 140, "bir damla", "middle", "ts") + t(470, 164, "yapıştırıcı ya da macun", "middle", "ts")
                      + t(470, 210, "deliği bir parmak aşsın", "middle", "ts"),
                      "İğne deliği kadar delik bir damla yapıştırıcıyla kapatılıyor")
    c["adim-5"] = svg("ADIM 5 · BANT GEÇİCİDİR",
                      gunes(110, 110, 30)
                      + branda(220, 60, 200, 160, halka=False)
                      + f'<rect x="250" y="120" width="140" height="40" rx="12" fill="#9cc9ff" fill-opacity=".3"/>'
                      + yol("M250 128 q10 -16 24 -4", "ls") + ok(440, 140, 490, 140) + yama_besgen(500, 90, 80, 100)
                      + t(320, 270, "güneşte ve yağmurda bozulur:", "middle", "ts") + t(320, 296, "fırsat bulunca yamayla değiştir", "middle", "ts"),
                      "Bant güneşte ve yağmurda bozulur, sonra yamayla değiştirilir")
    c["yama-dik-1"] = svg("YAMA 1 · KES",
                          cadir_kesit(200, 300, 380, 260) + yama_besgen(165, 160, 70, 80)
                          + egri_ok("M200 150 q30 0 40 20", "ls") + t(290, 110, "su üstünden akar", "start", "ts")
                          + t(470, 170, "hasarı her yönden", "middle", "ts") + t(470, 194, "~7 cm aşsın", "middle", "ts")
                          + t(470, 240, "üstü sivri", "middle", "ts"),
                          "Yama hasarı 7 cm aşacak, üstü çatı gibi sivri kesiliyor")
    c["yama-dik-2"] = svg("YAMA 2 · KENARI KIVIR",
                          yol("M120 120 L220 60 L320 120 L320 280 L120 280 Z", "l f")
                          + f'<path d="M145 130 L220 85 L295 130 L295 255 L145 255 Z" fill="none" stroke="#9cc9ff" stroke-width="2" stroke-dasharray="8 6"/>'
                          + egri_ok("M320 200 q30 0 20 -30", "ls") + egri_ok("M120 200 q-30 0 -20 -30", "ls")
                          + t(470, 170, "kenarları ~2 cm", "middle", "ts") + t(470, 194, "içe katla", "middle", "ts"),
                          "Yamanın kenarları 2 cm içe katlanıyor")
    c["yama-dik-3"] = svg("YAMA 3 · DİK",
                          branda(40, 40, 360, 270, halka=False) + yama_besgen(140, 90, 150, 170) + igne(250, 240, .8)
                          + t(500, 150, "katlı kenarın", "middle", "ts") + t(500, 174, "hemen içinden", "middle", "ts")
                          + t(500, 220, "sonunda 2–3 cm", "middle", "ts") + t(500, 244, "üst üste dik", "middle", "ts"),
                          "Yama katlı kenarın içinden sık dikişle dikiliyor")
    c["yama-dik-4"] = svg("YAMA 4 · NAYLON BRANDA",
                          f'<rect x="60" y="80" width="200" height="160" fill="#e9f3ff" fill-opacity=".14" stroke="#e9f3ff" stroke-width="2"/>'
                          + f'<rect x="200" y="80" width="200" height="160" fill="#e9f3ff" fill-opacity=".14" stroke="#e9f3ff" stroke-width="2"/>'
                          + f'<path d="M205 80 V240 M255 80 V240" style="fill:none;stroke:#e9f3ff;stroke-width:2.5;stroke-dasharray:6 5"/>'
                          + ok(230, 280, 230, 248, "ls") + t(230, 306, "üst üste bindir", "middle", "ts")
                          + t(510, 140, "dikiş sızdırır:", "middle", "ts") + t(510, 164, "katla, dik", "middle", "ts")
                          + t(510, 210, "ya da bantla", "middle", "ts"),
                          "Naylon branda parçaları üst üste bindirilip dikiliyor")
    c["kose-ya-da-halka-koptuysa-1"] = svg("KÖŞE 1 · TAŞ BAĞI",
                                           tas_bagi(260, 170, 1.1)
                                           + etiket(256, 170, 300, 290, "pürüzsüz taş, en az 3 cm")
                                           + t(500, 100, "ipi taşın arkasından", "middle", "ts") + t(500, 124, "boğarak bağla", "middle", "ts"),
                                           "Branda köşesi yuvarlak bir taşa sarılıp ip arkasından bağlanıyor")
    c["kose-ya-da-halka-koptuysa-2"] = svg("KÖŞE 2 · DELİĞİ ŞERİTTEN AÇ",
                                           branda(40, 70, 220, 190, halka=False) + f'<rect x="40" y="70" width="26" height="190" fill="#9cc9ff" fill-opacity=".3"/>' + daire(53, 160, 7, "l") + ip("M53 160 Q30 220 24 300", IP1, 6) + tik(160, 160)
                                           + branda(330, 70, 220, 190, halka=False) + f'<rect x="330" y="70" width="26" height="190" fill="#9cc9ff" fill-opacity=".3"/>' + daire(400, 160, 7, "l") + yasak(400, 160, 34)
                                           + t(150, 300, "şeridin içinden", "middle", "ts") + t(440, 300, "şeridin dışından değil", "middle", "ts"),
                                           "Delik kenardaki takviye şeridinin içinden açılıyor, dışından değil")
    c["kose-ya-da-halka-koptuysa-3"] = svg("KÖŞE 3 · YÜKÜ YAY",
                                           kutu(40, 110, 260, 36, 4) + f'<rect x="40" y="96" width="260" height="14" fill="#e9f3ff" fill-opacity=".14" stroke="#e9f3ff" stroke-width="2"/>'
                                           + civi_pul(80, 82) + civi_pul(170, 82) + civi_pul(260, 82)
                                           + ok(84, 200, 166, 200, "ls", iki=True) + t(125, 230, "en fazla 30 cm", "middle", "ts")
                                           + t(460, 120, "çivinin altına", "middle", "ts") + t(460, 144, "pul ya da şişe kapağı", "middle", "ts")
                                           + t(460, 200, "ya da brandayı", "middle", "ts") + t(460, 224, "çıtaya sarıp çak", "middle", "ts"),
                                           "Çivinin altına kapak konuyor, bağlantılar en fazla 30 cm arayla")
    return c


def ev(x, y, w=140, h=110, aci=0, catlak=False, cati_cokuk=False):
    """küçük ev: gövde, çatı, kapı; (x,y) taban ortası; aci: derece eğim"""
    sol, ust = x - w / 2, y - h
    cati = (f"M{sol - 12} {ust} Q{x} {ust + 34} {x + w / 2 + 12} {ust}" if cati_cokuk
            else f"M{sol - 12} {ust} L{x} {ust - h * .55} L{x + w / 2 + 12} {ust}")
    g = kutu(sol, ust, w, h) + yol(cati + (f" L{x} {ust - h * .55} Z" if not cati_cokuk else ""), "l")
    if cati_cokuk:
        g += yol(f"M{sol - 12} {ust} L{sol + 10} {ust - h * .4} M{x + w / 2 + 12} {ust} L{x + w / 2 - 10} {ust - h * .4}", "ls")
    g += kutu(x - 16, y - 50, 32, 50, 0, "ls") + kutu(sol + 14, ust + 18, 26, 26, 0, "ls")
    if catlak:
        g += yol(f"M{x + 34} {ust + 10} l-10 22 l14 16 l-12 26", "y")
    return f'<g transform="rotate({aci} {x} {y})">{g}</g>' if aci else g


def kolon(x, y, w=44, h=200, catlak=True):
    """kolon ve üstünde kiriş; (x,y) taban sol"""
    g = kutu(x, y - h, w, h) + kutu(x - 50, y - h - 30, w + 100, 30)
    if catlak:
        g += yol(f"M{x} {y - h * .55} L{x + w * .4} {y - h * .48} L{x + w * .55} {y - h * .38} L{x + w} {y - h * .3}", "y")
    return g


def maske(x, y, s=1.0):
    return (yol(f"M{x - 40 * s} {y - 16 * s} Q{x} {y - 34 * s} {x + 40 * s} {y - 16 * s} L{x + 34 * s} {y + 18 * s} Q{x} {y + 34 * s} {x - 34 * s} {y + 18 * s} Z", "l f")
            + cizgi(x - 40 * s, y - 16 * s, x - 70 * s, y - 30 * s, "ls") + cizgi(x + 40 * s, y - 16 * s, x + 70 * s, y - 30 * s, "ls")
            + cizgi(x - 24 * s, y, x + 24 * s, y, "ls") + cizgi(x - 20 * s, y + 12 * s, x + 20 * s, y + 12 * s, "ls"))


def isik(x, y, l=110):
    return f'<path d="M{x} {y - 14} L{x + l} {y - 46} L{x + l} {y + 46} L{x} {y + 14} Z" fill="#ffd27a" fill-opacity=".18"/>'


def hucre(x, y, govde, yazi):
    """işaret ızgarası hücresi: 190x150; (x,y) sol üst"""
    return kutu(x, y, 190, 150, 8, "ls") + govde + t(x + 95, y + 138, yazi, "middle", "ts")


def hasarli_bina():
    c = {}
    c["uyari"] = svg("UYARI · HASARLI BİNA",
                     zemin(300) + f'<g transform="rotate(5 150 300)">{bina(70, 300, 160, 240, hasar=True)}</g>'
                     + kisi(380, 300, .9) + yasak(380, 215, 62)
                     + t(530, 120, "girme", "middle") + t(530, 150, "artçı yıkabilir", "middle", "ts")
                     + t(530, 174, "eşya için bile", "middle", "ts"),
                     "Hasarlı binaya girilmez; artçı deprem binayı yıkabilir")
    c["adim-1"] = svg("ADIM 1 · BEKLE",
                      zemin(300) + bina(60, 300, 160, 230, hasar=True) + saat(360, 150, 56)
                      + t(360, 250, "sarsıntılar bitene kadar", "middle", "ts") + t(360, 274, "yaklaşma", "middle", "ts")
                      + t(500, 140, "artçı", "middle") + t(500, 166, "mutlaka gelir", "middle", "ts"),
                      "Sarsıntılar tamamen bitene kadar beklenir")
    c["adim-2"] = svg("ADIM 2 · UZAKTAN BAK",
                      zemin(300) + bina(40, 300, 150, 240, hasar=True)
                      + f'<rect x="192" y="200" width="110" height="98" fill="#ff5a52" fill-opacity=".12"/>' + carpi(247, 250, 18)
                      + "".join(f'<path class="ls" d="M{px} {py} l8 -6 l6 10 z"/>' for px, py in ((206, 150), (236, 110), (270, 170)))
                      + kisi(470, 300, .9) + tik(540, 200) + egri_ok("M430 160 Q330 100 210 130", "ls")
                      + t(247, 330, "duvar dibi değil", "middle", "ts") + t(470, 330, "uzaktan, dolaşarak", "middle", "ts"),
                      "Bina duvar dibine girmeden, uzaktan dolaşılarak incelenir")
    c["adim-3"] = svg("ADIM 3 · İŞARETLERİ ARA",
                      zemin(300) + kolon(120, 300, 50, 230) + buyutec(160, 160, 60)
                      + t(440, 120, "eğik bina, çöken çatı,", "middle", "ts") + t(440, 146, "kolonda çatlak,", "middle", "ts")
                      + t(440, 172, "sıkışan kapı ...", "middle", "ts") + t(440, 230, "biri yeterli: girme", "middle"),
                      "Kolonda çatlak gibi tehlike işaretleri aranır; biri bile varsa girilmez")
    c["adim-4"] = svg("ADIM 4 · KOKLA, DİNLE",
                      zemin(300) + bina(40, 300, 150, 230) + koku(110, 250, 3) + t(220, 120, "tıss", "start", "ts")
                      + egri_ok("M300 260 H400") + kisi(440, 300, .8) + telefon(530, 300, 1, "187"),
                      "Gaz kokusu ya da tıslama varsa uzaklaşılıp 187 aranır")
    c["adim-5"] = svg("ADIM 5 · HASAR TESPİTİ",
                      kutu(80, 40, 170, 280, 16) + kutu(96, 70, 138, 210, 4, "ls")
                      + t(165, 100, "e-Devlet", "middle", "ts")
                      + "".join(kutu(108, 116 + i * 32, 114, 22, 3, "ls") for i in range(5))
                      + t(440, 140, "hasartespit.csb.gov.tr", "middle", "ts") + t(440, 190, "sonuç çıkana kadar", "middle", "ts")
                      + t(440, 214, "binayı kullanma", "middle", "ts"),
                      "Binanın hasar durumu e-Devlet'ten sorgulanır")
    sinif = [("hasarsız, az", "kullanılabilir", "tik"), ("orta", "yalnız eşya", "canta"), ("ağır", "yetkiliye sor", "soru"), ("acil yıkılacak, yıkık", "girme", "yasak")]
    satir = ""
    for i, (ad, ne, isaret) in enumerate(sinif):
        yy = 60 + i * 66
        satir += t(60, yy + 30, ad, "start") + t(380, yy + 30, ne, "start", "ts") + cizgi(40, yy + 52, 560, yy + 52, "k")
        satir += {"tik": tik(330, yy + 22, .8), "canta": canta(330, yy + 50, .42), "soru": t(330, yy + 36, "?", "middle", "tb"), "yasak": yasak(330, yy + 24, 20)}[isaret]
    c["adim-6"] = svg("ADIM 6 · SONUCA UY", satir, "Hasar sınıfına göre: az hasarlı kullanılır, orta hasarlıdan yalnız eşya alınır, ağır hasarlı için yetkiliye sorulur, yıkığa girilmez")
    c["hasar-tespit-sonucu-ne-demek"] = svg("HASAR SINIFLARI", satir, "Hasar tespit sınıfları ve ne anlama geldikleri")
    izg = (hucre(5, 10, ev(100, 116, 80, 50, aci=8), "eğik bina")
           + hucre(205, 10, ev(300, 116, 80, 50, cati_cokuk=True), "çöken çatı")
           + hucre(405, 10, kolon(478, 120, 30, 64), "kolonda çatlak")
           + hucre(5, 170, kutu(60, 190, 80, 90, 0) + kutu(80, 215, 40, 40, 0, "ls") + yol("M80 215 l-20 -18 M120 215 l18 -16 M80 255 l-18 20 M120 255 l20 18", "y"), "köşeden çatlak")
           + hucre(205, 170, kapi(260, 290, 70, 100, acik=False) + yol("M290 230 l10 0 M298 224 l0 12", "ls") + yasak(330, 210, 16), "sıkışan kapı")
           + hucre(405, 170, cizgi(420, 250, 580, 250) + yol("M470 250 l10 14 l-6 8 l12 16", "y") + ev(530, 248, 50, 36), "zeminde yarık"))
    c["girme-bu-isaretlerden-biri-yeterli"] = svg("GİRME · BİRİ YETERLİ", f'<g transform="translate(0 12)">{izg}</g>',
                                                  "Eğik bina, çöken çatı, kolonda çatlak, köşeden yayılan çatlak, sıkışan kapı, zeminde yarık: biri varsa girilmez")
    c["esya-almak-icin-girmen-gerekiyorsa-1"] = svg("EŞYA 1 · YALNIZ GİRME",
                      zemin(300) + bina(250, 300, 200, 230) + kapi(300, 300, 70, 120, acik=True) + kisi(140, 300, .9) + kisi(335, 300, .7)
                      + t(140, 330, "dışarıda bekleyen", "middle", "ts"),
                      "İçeri giren kişi için dışarıda biri bekliyor")
    c["esya-almak-icin-girmen-gerekiyorsa-2"] = svg("EŞYA 2 · KORUN",
                      yol("M40 290 L40 240 L80 240 L100 280 L170 290 L170 310 L40 310 Z", "l f") + t(105, 334, "kalın taban", "middle", "ts")
                      + el(240, 300, 1.1) + t(240, 334, "eldiven", "middle", "ts")
                      + maske(360, 260, .9) + t(360, 334, "toz maskesi", "middle", "ts")
                      + fener(470, 110, .8) + isik(508, 110, 70) + t(500, 60, "dışarıda yak", "middle", "ts")
                      + mum(500, 270, .8) + yasak(500, 240, 40) + t(500, 310, "mum, çakmak yok", "middle", "ts"),
                      "Kalın tabanlı ayakkabı, eldiven, toz maskesi; fener dışarıda yakılır, mum ve çakmak kullanılmaz")
    c["esya-almak-icin-girmen-gerekiyorsa-3"] = svg("EŞYA 3 · KAPIYI ZORLAMA",
                      zemin(300) + kutu(60, 60, 240, 240, 0) + kapi(130, 300, 100, 190, acik=False) + yol("M240 70 l-12 30 l16 20 l-14 30", "y")
                      + yasak(180, 200, 40) + t(450, 130, "bina kapıya", "middle", "ts") + t(450, 154, "yaslanıyor olabilir", "middle", "ts")
                      + t(450, 210, "başka giriş bul", "middle", "ts") + t(450, 234, "ya da vazgeç", "middle", "ts"),
                      "Sıkışmış kapı zorlanmaz; bina ona yaslanıyor olabilir")
    c["esya-almak-icin-girmen-gerekiyorsa-4"] = svg("EŞYA 4 · SARKANDAN UZAK",
                      zemin(300) + cizgi(40, 60, 40, 300) + cizgi(400, 60, 400, 300) + yol("M40 60 Q220 150 400 60", "l")
                      + damla(220, 130, .8) + f'<rect x="150" y="160" width="140" height="138" fill="#ff5a52" fill-opacity=".12"/>' + carpi(220, 230, 18)
                      + kisi(500, 300, .9) + tik(560, 180)
                      + t(220, 330, "sarkan tavanın altına girme", "middle", "ts"),
                      "Sarkan tavanın altına girilmez")
    c["esya-almak-icin-girmen-gerekiyorsa-5"] = svg("EŞYA 5 · KISA TUT",
                      kutu(60, 60, 150, 240, 4) + cizgi(135, 60, 135, 300, "ls") + yol("M135 60 L180 80 V280 L135 300", "l f")
                      + kutu(80, 120, 40, 30, 3, "ls") + ok(120, 150, 150, 210, "ls") + t(135, 330, "dolabı yavaş aç", "middle", "ts")
                      + canta(330, 280, .8) + ok(390, 200, 470, 200) + kapi(480, 300, 80, 170, acik=True)
                      + t(420, 330, "gerekeni al, hemen çık", "middle", "ts"),
                      "Dolap yavaş açılır, gerekenler alınıp hemen çıkılır")
    return c


# ------------------------------------------------------------------ ilk yardım
KAN = "#ff5a52"


def kan_yara(x, y, s=1.0):
    """kanayan yara: kırmızı leke ve damlalar; (x,y) yara merkezi"""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{22 * s}" ry="{9 * s}" fill="{KAN}"/>'
            + "".join(f'<path d="M{x + dx} {y + 14 * s + dy} q5 8 0 12 q-5 -4 0 -12z" fill="{KAN}"/>' for dx, dy in ((-10, 0), (8, 10), (0, 24))))


def fiskirma(x, y, s=1.0):
    """fışkıran kan yayları"""
    return "".join(f'<path d="M{x} {y} q{14 * k * s} -{50 * s} {34 * k * s} -{30 * s}" style="stroke:{KAN};stroke-width:5;fill:none;stroke-linecap:round;stroke-dasharray:10 8"/>'
                   for k in (-1, .3, 1.2))


def ped(x, y, w=90, h=26, kanli=0.0):
    """katlanmış bez ya da gazlı bez; (x,y) sol üst; kanli: 0–1 arası ıslaklık"""
    g = kutu(x, y, w, h, 4)
    if kanli:
        g += f'<rect x="{x + w * (1 - kanli) / 2}" y="{y + h * .3}" width="{w * kanli}" height="{h * .5}" rx="4" fill="{KAN}" fill-opacity=".75"/>'
    return g + cizgi(x + 6, y + h / 2, x + w - 6, y + h / 2, "ls") if not kanli else g


def bastiran_el(x, y, s=1.0):
    """yukarıdan bastıran el (bilek yukarıda); (x,y) avuç altı"""
    return f'<g transform="rotate(180 {x} {y})">{el(x, y + 104 * s, s)}</g>'


def turnike_bant(x, y1, y2, cubuk=True):
    """kola bağlı turnike bandı; (x) bant ortası, y1–y2 bant boyu"""
    g = f'<rect x="{x - 13}" y="{y1}" width="26" height="{y2 - y1}" rx="4" fill="#ffd27a" fill-opacity=".85" stroke="#ffd27a" stroke-width="2"/>'
    if cubuk:
        g += cizgi(x, y1 - 34, x, y1 + 10, "l") + daire(x, y1 - 4, 7, "l f")
    return g


def kagit_saat(x, y, yazi="14:05"):
    """saat yazılmış kâğıt; (x,y) sol üst"""
    return (kutu(x, y, 150, 100, 4) + t(x + 75, y + 38, "TURNİKE", "middle", "ts") + t(x + 75, y + 76, yazi, "middle", "tb"))


def ciddi_kanama():
    c = {}
    K = lambda: kol(60, 230, 1.2)                 # omuz x=60, el ~x=506; üst kenar ~y=170
    c["uyari"] = svg("UYARI · CİDDİ KANAMA",
                     kol(30, 240, 1.0) + kan_yara(260, 214) + fiskirma(260, 205)
                     + t(510, 110, "dakikalar içinde", "middle", "ts") + t(510, 134, "öldürebilir", "middle", "ts")
                     + t(510, 200, "112 · bastır", "middle"),
                     "Fışkıran kanama dakikalar içinde öldürebilir; 112 aranır ve hemen bastırılır")
    c["adim-1"] = svg("ADIM 1 · 112'Yİ ARA",
                      telefon(200, 290, 1.4, "112") + "".join(yol(f"M{270 + i * 22} {170 - i * 6} q{16 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ls") for i in range(3))
                      + t(450, 150, "hoparlöre al", "middle", "ts") + t(450, 190, "görevliyi dinle", "middle", "ts"),
                      "112 aranır, telefon hoparlöre alınır")
    c["adim-2"] = svg("ADIM 2 · BASTIR",
                      K() + kan_yara(330, 192) + ped(285, 160, 90, 26) + bastiran_el(330, 158, 1.0)
                      + ok(450, 40, 450, 110) + t(470, 70, "iki elle, sıkıca", "start", "ts")
                      + t(300, 320, "bez yoksa kumaş, o da yoksa elle", "middle", "ts"),
                      "Yaranın üstüne temiz bez konup iki elle sıkıca bastırılıyor")
    c["adim-3"] = svg("ADIM 3 · BIRAKMA",
                      K() + ped(285, 160, 90, 26, kanli=.8) + ped(280, 130, 100, 28) + ok(330, 60, 330, 120)
                      + t(330, 46, "üstüne bir bez daha", "middle", "ts")
                      + t(470, 300, "ıslanan bezi kaldırma", "middle", "ts"),
                      "Kanla ıslanan bez kaldırılmadan üstüne ikinci bez konuyor")
    c["adim-4"] = svg("ADIM 4 · SAR",
                      kol(60, 230, 1.2, bandaj=True) + t(300, 320, "kanama yavaşlayınca sıkıca sar", "middle", "ts"),
                      "Bez sargıyla sıkıca sarılıyor")
    c["adim-5"] = svg("ADIM 5 · TURNİKE",
                      K() + kan_yara(390, 194) + turnike_bant(300, 166, 234)
                      + ok(312, 270, 384, 270, "ls", iki=True) + t(348, 296, "5–7 cm", "middle", "ts")
                      + t(150, 110, "kol ya da bacak:", "middle", "ts") + t(150, 134, "kanama durana kadar sık", "middle", "ts")
                      + t(470, 110, "eklemin üstüne", "middle", "ts") + t(470, 134, "bağlama", "middle", "ts"),
                      "Turnike yaranın 5–7 cm üstüne, eklem dışına bağlanıyor")
    c["adim-6"] = svg("ADIM 6 · SAATİ YAZ",
                      kagit_saat(120, 110) + saat(420, 160, 56, (0.1, -0.6), (0.05, 0.8))
                      + t(300, 300, "kâğıdı yaralının üstüne koy", "middle", "ts"),
                      "Turnikenin bağlandığı saat kâğıda yazılıp yaralının üstüne konuyor")
    c["adim-7"] = svg("ADIM 7 · ÖRT, BEKLE",
                      zemin(290) + yatan(120, 290, 2.0)
                      + yol("M150 262 Q260 236 330 262 L330 282 L150 282 Z", "l f")
                      + turnike_bant(370, 262, 290, cubuk=False) + kisi(500, 290, .9)
                      + t(300, 330, "üstünü ört, turnike açıkta kalsın", "middle", "ts"),
                      "Yaralının üstü örtülüyor, turnike açıkta; ekip gelene kadar başında bekleniyor")
    c["turnike-yoksa-1"] = svg("TURNİKE YOKSA 1 · MALZEME",
                      f'<rect x="60" y="120" width="260" height="70" rx="6" fill="#e9f3ff" fill-opacity=".12" stroke="#e9f3ff" stroke-width="3"/>'
                      + ok(340, 120, 340, 190, "ls", iki=True) + t(352, 162, "8–10 cm", "start", "ts")
                      + t(190, 230, "eşarp, kravat, üçgen sargı", "middle", "ts")
                      + yol("M510 120 q30 20 0 40 q-30 20 0 40 q30 20 0 40", "ls") + yasak(510, 160, 52)
                      + t(510, 268, "ip, tel değil", "middle", "ts"),
                      "Geniş, esnemeyen kumaş kullanılır; ip ya da tel kullanılmaz")
    T1 = lambda: K() + kan_yara(400, 194) + turnike_bant(300, 166, 234, cubuk=False) + daire(300, 160, 10, "l f")
    c["turnike-yoksa-2"] = svg("TURNİKE YOKSA 2 · SAR, DÜĞÜMLE",
                      T1() + t(300, 320, "yaranın üstünden sar, düğüm at", "middle", "ts"),
                      "Kumaş yaranın üstünden uzva sarılıp düğümleniyor")
    c["turnike-yoksa-3"] = svg("TURNİKE YOKSA 3 · ÇUBUK",
                      T1() + cizgi(240, 150, 360, 150, "l") + daire(300, 146, 9, "l f")
                      + t(300, 110, "kalem, çatal, tahta", "middle", "ts") + t(300, 320, "çubuğu koy, bir düğüm daha at", "middle", "ts"),
                      "Düğümün üstüne çubuk konup ikinci düğüm atılıyor")
    c["turnike-yoksa-4"] = svg("TURNİKE YOKSA 4 · ÇEVİR",
                      T1() + cizgi(240, 150, 360, 150, "l") + egri_ok("M250 110 A60 30 0 0 1 360 120", "l")
                      + t(300, 320, "kanama durana kadar çevir, sonra durdur", "middle", "ts"),
                      "Çubuk kanama durana kadar çevriliyor")
    c["turnike-yoksa-5"] = svg("TURNİKE YOKSA 5 · SABİTLE",
                      T1() + cizgi(300, 100, 300, 160, "l") + f'<rect x="286" y="96" width="28" height="12" rx="3" fill="#ffd27a"/>'
                      + t(300, 320, "çubuğu dönmeyecek şekilde bağla", "middle", "ts"),
                      "Çubuk dönmeyecek şekilde sabitleniyor")
    c["kendine"] = svg("KENDİNE",
                      K() + kan_yara(330, 192) + ped(285, 160, 90, 26) + bastiran_el(330, 158, 1.0)
                      + telefon(520, 140, .7, "112") + t(140, 110, "tüm gücünle bastır", "middle", "ts")
                      + t(300, 320, "başın dönerse otur ya da uzan", "middle", "ts"),
                      "Kendi yarana tüm gücünle bastır, 112'yi ara, başın dönerse otur")
    c["baskasina"] = svg("BAŞKASINA",
                      zemin(290) + yatan(80, 290, 1.8) + el(450, 260, 1.0)
                      + f'<path d="M420 262 Q450 120 490 262 Z" fill="#e9f3ff" fill-opacity=".18" stroke="#e9f3ff" stroke-width="2" stroke-dasharray="6 5"/>'
                      + t(455, 328, "eldiven ya da poşet", "middle", "ts") + t(200, 200, "yatır, sakinleştir", "middle", "ts"),
                      "Eldiven ya da poşetle korunup yaralı sırtüstü yatırılıyor")
    return c


SARI_D = "#ffd27a"


def yatan_govde(x, y, s=1.0):
    """sırtüstü yatan kişi, yandan, gövdeli; baş solda. (x,y) zemin, baş merkezinin altı.
    göğüs noktası: (x + 90*s, y - 54*s)"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (daire(x, y - 28 * s, 26 * s, "l f")
            + yol(f"M{P(26, 12)} L{P(34, 4)} L{P(240, 4)} Q{P(250, 30)} {P(240, 50)} L{P(120, 56)} Q{P(60, 58)} {P(40, 40)} Z", "l f")
            + yol(f"M{P(240, 8)} L{P(420, 4)} M{P(240, 40)} L{P(420, 20)}", "l"))


def basan(hx, hy, zy, s=1.0):
    """diz çökmüş, kolları düz bası yapan kişi, yandan (yüz sola). (hx,hy) eller, zy zemin"""
    om = (hx, hy - 96 * s)
    kalca = (hx + 62 * s, zy - 74 * s)
    diz = (hx + 50 * s, zy)
    ayak = (hx + 130 * s, zy)
    return (daire(om[0] - 6 * s, om[1] - 30 * s, 17 * s, "l f")
            + yol(f"M{om[0]} {om[1]} L{kalca[0]} {kalca[1]} L{diz[0]} {diz[1]} L{ayak[0]} {ayak[1]}")
            + cizgi(om[0], om[1], hx, hy - 6, "l")
            + kutu(hx - 16 * s, hy - 10 * s, 32 * s, 12 * s, 4, "l f"))


def gogus_ust(cx, cy, s=1.0, el_izi=False):
    """üstten göğüs: omuzlar, gövde, göğüs kemiği; (cx,cy) göğüs ortası"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    g = daire(cx, cy - 150 * s, 32 * s, "l f")
    g += yol(f"M{P(-110, -100)} Q{P(0, -125)} {P(110, -100)} L{P(85, 120)} L{P(-85, 120)} Z", "l f")
    g += f'<path d="M{P(0, -95)} L{P(0, 25)}" style="stroke:#9cc9ff;stroke-width:3;stroke-dasharray:6 5"/>'
    g += "".join(yol(f"M{P(-12, k)} q-40 6 -62 26 M{P(12, k)} q40 6 62 26", "ls") for k in (-70, -40, -10))
    if el_izi:
        g += f'<ellipse cx="{cx}" cy="{cy + 6 * s}" rx="{24 * s}" ry="{18 * s}" fill="{SARI_D}" fill-opacity=".85"/>'
    return g


def bas_profil(x, y, s=1.0, geri=True):
    """yan profilde yatan kişinin başı (yüz yukarı); (x,y) ensenin zemine değdiği yer"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(0, 0)} Q{P(-70, 10)} {P(-60, 80)} Q{P(-40, 140)} {P(30, 130)} L{P(40, 118)} L{P(54, 112)} L{P(46, 100)} "
            f"L{P(50, 88)} L{P(44, 80)} Q{P(50, 60)} {P(70, 40)} L{P(110, 20)}", "l")
    g += cizgi(x + 16 * s, y - 10 * s, x + 150 * s, y - 4 * s, "l")
    if geri:
        g += egri_ok(f"M{P(-60, 150)} q-30 -30 -20 -70", "ls")
    return g


def oed(x, y, s=1.0):
    """şok cihazı; (x,y) sol alt"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (kutu(x, y - 110 * s, 150 * s, 110 * s, 14) + t(x + 75 * s, y - 64 * s, "OED", "middle", "t")
            + f'<path d="M{P(78, 98)} L{P(64, 78)} L{P(78, 78)} L{P(66, 58)} " style="stroke:{SARI_D};stroke-width:4;fill:none" transform="translate(0 {48 * s})"/>'
            + daire(x + 120 * s, y - 86 * s, 10 * s, "ls"))


def ped_yap(x, y, w=56, h=40, aci=0):
    return f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="8" fill="{SARI_D}" fill-opacity=".8" stroke="{SARI_D}" transform="rotate({aci} {x} {y})"/>'


def cpr_yetiskin():
    c = {}
    Z = 300
    sahne = lambda: zemin(Z) + basan(160, Z - 54, Z) + yatan_govde(70, Z, 1.0) + kutu(144, Z - 64, 32, 12, 4, "l f")
    c["uyari"] = svg("UYARI · KALP DURMASI",
                     sahne() + t(470, 100, "cevap yok", "middle", "ts") + t(470, 124, "normal nefes yok", "middle", "ts")
                     + t(470, 170, "112 · hemen bas", "middle"),
                     "Cevap vermeyen ve normal nefes almayan kişiye hemen 112 ve kalp masajı")
    c["adim-1"] = svg("ADIM 1 · GÜVENLİĞE BAK",
                      kisi(140, 300, 1.1) + buyutec(300, 150, 56)
                      + t(470, 110, "trafik", "middle", "ts") + t(470, 140, "elektrik", "middle", "ts")
                      + t(470, 170, "yıkılma", "middle", "ts") + t(470, 200, "gaz", "middle", "ts"),
                      "Yaklaşmadan önce tehlike olup olmadığına bakılır")
    c["adim-2"] = svg("ADIM 2 · SESLEN",
                      zemin(Z) + yatan_govde(70, Z, 1.0) + el(200, 236, .7)
                      + kutu(250, 70, 200, 60, 20) + yol("M290 130 L270 168 L320 130", "l f") + cizgi(290, 130, 320, 130, "ls")
                      + t(350, 108, "İyi misin?", "middle"),
                      "Omzuna dokunup yüksek sesle seslenilir")
    c["adim-3"] = svg("ADIM 3 · 112, ŞOK CİHAZI",
                      telefon(130, 290, 1.3, "112") + "".join(yol(f"M{200 + i * 20} {170 - i * 6} q{14 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ls") for i in range(3))
                      + oed(380, 280, 1.0) + t(455, 316, "varsa getirt", "middle", "ts") + t(150, 330, "hoparlöre al", "middle", "ts"),
                      "112 aranır, hoparlöre alınır, şok cihazı getirtilir")
    c["adim-4"] = svg("ADIM 4 · NEFESE BAK",
                      zemin(Z) + bas_profil(150, Z, 1.2) + "".join(yol(f"M{230 + i * 16} {130 - i * 4} q12 20 0 40", "ls") for i in range(3))
                      + saat(470, 130, 44, (0, -.6), (.5, -.2)) + t(470, 210, "10 saniye", "middle")
                      + t(470, 250, "hırıltılı, seyrek ya da yok:", "middle", "ts") + t(470, 274, "kalbi durmuş say", "middle", "ts"),
                      "Baş geri çene yukarı, 10 saniye nefese bakılır")
    c["adim-5"] = svg("ADIM 5 · BAS",
                      sahne() + ok(120, Z - 120, 120, Z - 60, "ls") + t(112, Z - 130, "5–6 cm", "end", "ts")
                      + t(470, 120, "göğsün ortası", "middle", "ts") + t(470, 170, "dakikada", "middle", "ts") + t(470, 204, "100–120", "middle", "tb"),
                      "Göğsün ortasına 5–6 cm derinlikte, dakikada 100–120 kez basılır")
    c["adim-6"] = svg("ADIM 6 · 30'A 2",
                      t(180, 190, "30", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:110px"')
                      + t(180, 250, "bası", "middle", "ts") + ok(280, 160, 340, 160)
                      + t(420, 190, "2", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:110px"')
                      + t(420, 250, "nefes", "middle", "ts")
                      + t(300, 310, "nefes veremiyorsan ara vermeden bas", "middle", "ts"),
                      "30 basıdan sonra 2 nefes; nefes verilemiyorsa ara vermeden bası")
    c["adim-7"] = svg("ADIM 7 · DURMA",
                      kisi(160, 290, 1.0) + kisi(340, 290, 1.0) + ok(200, 150, 300, 150, "ls", iki=True)
                      + t(250, 130, "yorulunca değiş", "middle", "ts")
                      + t(470, 150, "ekip gelene", "middle", "ts") + t(470, 174, "ya da kendine", "middle", "ts") + t(470, 198, "gelene kadar", "middle", "ts"),
                      "Ekip gelene kadar durmadan sürdürülür, yorulunca yer değiştirilir")
    c["nasil-basilir-1"] = svg("BASI 1 · YER",
                      gogus_ust(220, 190, 1.0, el_izi=True)
                      + etiket(244, 196, 330, 120, "göğüs kemiğinin alt yarısı")
                      + t(470, 250, "göğsün tam ortası", "middle", "ts"),
                      "El topuğu göğüs kemiğinin alt yarısına, göğsün ortasına konur")
    c["nasil-basilir-2"] = svg("BASI 2 · ELLER",
                      f'<ellipse cx="220" cy="200" rx="80" ry="48" class="l f"/>' + f'<ellipse cx="220" cy="170" rx="80" ry="48" class="l f"/>'
                      + "".join(cizgi(160 + k * 30, 140, 170 + k * 30, 220, "ls") for k in range(5))
                      + f'<ellipse cx="220" cy="232" rx="34" ry="14" fill="{SARI_D}" fill-opacity=".85"/>'
                      + t(430, 150, "parmaklar kenetli", "middle", "ts") + t(430, 180, "kaburgaya değmesin", "middle", "ts")
                      + t(220, 290, "el topuğu", "middle", "ts"),
                      "Eller üst üste, parmaklar kenetli; yalnızca el topuğu basar")
    c["nasil-basilir-3"] = svg("BASI 3 · DURUŞ",
                      sahne() + f'<path d="M160 60 V250" style="stroke:{SARI_D};stroke-width:2;stroke-dasharray:6 6"/>'
                      + t(470, 120, "omuzlar ellerin", "middle", "ts") + t(470, 144, "tam üstünde", "middle", "ts")
                      + t(470, 190, "kollar düz", "middle", "ts"),
                      "Omuzlar ellerin tam üstünde, kollar dirsekten bükülmeden")
    c["nasil-basilir-4"] = svg("BASI 4 · DERİNLİK, HIZ",
                      yol("M60 220 Q200 150 340 220", "l") + yol("M60 220 Q200 200 340 220", "k")
                      + ok(200, 150, 200, 196) + t(220, 130, "5–6 cm", "start")
                      + t(470, 170, "saniyede", "middle", "ts") + t(470, 210, "~2 bası", "middle", "tb"),
                      "Göğüs 5–6 cm iner; saniyede yaklaşık 2 bası")
    c["nasil-basilir-5"] = svg("BASI 5 · BIRAK",
                      yol("M60 220 Q200 150 340 220", "l") + ok(200, 230, 200, 170)
                      + t(470, 150, "göğüs tamamen", "middle", "ts") + t(470, 174, "yukarı çıksın", "middle", "ts")
                      + t(470, 230, "yaslanma", "middle"),
                      "Her basıdan sonra göğüs tamamen yukarı çıkar; üstüne yaslanılmaz")
    c["nasil-nefes-verilir-1"] = svg("NEFES 1 · HAVA YOLU",
                      zemin(Z) + bas_profil(250, Z, 1.4) + el(150, 120, .6) + ok(330, 200, 330, 150, "ls")
                      + t(470, 120, "alından bastır,", "middle", "ts") + t(470, 144, "çeneyi kaldır", "middle", "ts"),
                      "Bir el alında, iki parmak çenede; baş geriye")
    c["nasil-nefes-verilir-2"] = svg("NEFES 2 · AĞZA BAK",
                      zemin(Z) + bas_profil(250, Z, 1.4, geri=False) + buyutec(340, 120, 40)
                      + t(470, 230, "görünen bir şey", "middle", "ts") + t(470, 254, "varsa çıkar", "middle", "ts"),
                      "Ağza bakılır, görünen cisim çıkarılır")
    c["nasil-nefes-verilir-3"] = svg("NEFES 3 · BURNU KAPAT",
                      zemin(Z) + bas_profil(250, Z, 1.4, geri=False) + yol("M300 120 l20 -24 M330 128 l20 -18", "l")
                      + daire(312, 124, 14, "k")
                      + t(470, 210, "baş ve işaret", "middle", "ts") + t(470, 234, "parmağıyla sık", "middle", "ts"),
                      "Burun baş ve işaret parmağıyla kapatılır")
    c["nasil-nefes-verilir-4"] = svg("NEFES 4 · ÜFLE",
                      zemin(Z) + bas_profil(200, Z, 1.2, geri=False) + egri_ok("M330 60 Q300 70 270 96", "l")
                      + ok(420, 270, 420, 220, "ls") + t(430, 200, "göğüs kalksın", "start", "ts")
                      + t(470, 110, "1 saniye", "middle") + t(470, 140, "fazla üfleme", "middle", "ts"),
                      "Göğsü kalkacak kadar 1 saniyede üflenir")
    c["nasil-nefes-verilir-5"] = svg("NEFES 5 · İKİNCİ NEFES",
                      t(150, 180, "2.", "middle", "tb") + t(150, 220, "nefes", "middle", "ts") + ok(210, 170, 300, 170)
                      + t(380, 180, "bas", "middle", "tb") + t(300, 290, "göğüs kalkmıyorsa beklemeden basmaya dön", "middle", "ts"),
                      "İkinci nefesten sonra basmaya dönülür")
    c["sok-cihazi-oed-gelince-1"] = svg("OED 1 · AÇ",
                      oed(120, 250, 1.4) + "".join(yol(f"M{350 + i * 20} {130 - i * 6} q{14 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ls") for i in range(3))
                      + t(500, 160, "sesli", "middle", "ts") + t(500, 184, "komutlara uy", "middle", "ts"),
                      "Şok cihazı açılır, sesli komutlara uyulur")
    c["sok-cihazi-oed-gelince-2"] = svg("OED 2 · PEDLER",
                      gogus_ust(220, 190, 1.0) + ped_yap(170, 120, aci=-10) + ped_yap(280, 240, aci=-60)
                      + t(450, 150, "çıplak, kuru göğüs", "middle", "ts") + t(450, 180, "resimdeki yerlere", "middle", "ts")
                      + t(450, 230, "birbirine değmesin", "middle", "ts"),
                      "Pedler çıplak ve kuru göğse resimdeki yerlere yapıştırılır")
    c["sok-cihazi-oed-gelince-3"] = svg("OED 3 · DOKUNMA",
                      zemin(Z) + yatan_govde(70, Z, 1.0) + ped_yap(160, Z - 60, 30, 20) + oed(400, Z, .8)
                      + cizgi(160, Z - 60, 400, Z - 40, "ls") + el(330, 160, .7) + yasak(345, 120, 46)
                      + t(300, 60, "kimse dokunmasın!", "middle"),
                      "Cihaz incelerken ve şok verirken kimse dokunmaz")
    c["sok-cihazi-oed-gelince-4"] = svg("OED 4 · DEVAM ET",
                      sahne() + ped_yap(150, Z - 64, 30, 20) + t(470, 120, "şoktan sonra", "middle", "ts")
                      + t(470, 144, "hemen bas", "middle") + t(470, 190, "cihaz ne derse", "middle", "ts") + t(470, 214, "onu yap", "middle", "ts"),
                      "Şoktan sonra hemen basmaya dönülür")
    c["kendine-gelirse"] = svg("KENDİNE GELİRSE",
                      zemin(Z) + daire(140, Z - 34, 24, "l f") + yol(f"M160 {Z - 20} L330 {Z - 30} L360 {Z - 4} M250 {Z - 26} L250 {Z - 70} L290 {Z - 60}", "l")
                      + yol(f"M330 {Z - 30} L420 {Z - 50} L430 {Z - 4}", "l") + tik(500, 140)
                      + t(300, 120, "yan yatır, başında kal", "middle", "ts") + t(300, 150, "pedleri çıkarma", "middle", "ts"),
                      "Kendine gelen kişi yan yatırılır, pedler çıkarılmaz")
    return c


def bebek(x, y, s=1.0):
    """sırtüstü yatan bebek, yandan; baş solda, (x,y) zemin. göğüs: (x + 58*s, y - 34*s)"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (daire(x, y - 22 * s, 21 * s, "l f")
            + yol(f"M{P(20, 6)} Q{P(30, 40)} {P(70, 38)} Q{P(118, 36)} {P(124, 14)} Q{P(120, 0)} {P(70, 0)} L{P(26, 0)} Z", "l f")
            + yol(f"M{P(118, 22)} q20 -10 34 6 M{P(116, 10)} q22 -2 36 14", "l"))


def iki_parmak(x, y, s=1.0):
    """yukarıdan inen iki parmak (orta ve yüzük); (x,y) parmak uçları"""
    return (kutu(x - 14 * s, y - 70 * s, 12 * s, 70 * s, 6) + kutu(x + 2 * s, y - 66 * s, 12 * s, 66 * s, 6)
            + kutu(x - 24 * s, y - 120 * s, 48 * s, 52 * s, 14))


def tek_el_basan(hx, hy, zy, s=1.0):
    """tek elle bası yapan diz çökmüş kişi; öbür el çocuğun alnında (çizilmez)"""
    return basan(hx, hy, zy, s)


def cpr_cocuk_bebek():
    c = {}
    Z = 300
    cocuk_sahne = lambda: zemin(Z) + basan(150, Z - 36, Z, .85) + yatan_govde(90, Z, .66) + kutu(136, Z - 44, 28, 10, 4, "l f")
    bebek_sahne = lambda: zemin(Z) + bebek(120, Z, 1.6) + iki_parmak(214, Z - 56, .9)
    c["uyari"] = svg("UYARI · ÇOCUK, BEBEK",
                     cocuk_sahne() + t(470, 100, "önce 2 nefes", "middle") + t(470, 136, "sonra 30 bası", "middle")
                     + t(470, 190, "iri çocukta:", "middle", "ts") + t(470, 214, "yetişkin kartı", "middle", "ts"),
                     "Cevap vermeyen çocuğa önce 2 nefes, sonra 30 bası")
    c["adim-1"] = svg("ADIM 1 · GÜVENLİĞE BAK",
                      kisi(140, 300, 1.1) + buyutec(300, 150, 56)
                      + t(470, 140, "sen ve çocuk", "middle", "ts") + t(470, 164, "güvende mi?", "middle", "ts"),
                      "Yaklaşmadan önce tehlike olup olmadığına bakılır")
    c["adim-2"] = svg("ADIM 2 · UYANDIRMAYI DENE",
                      zemin(Z) + yatan_govde(40, Z, .66) + el(130, Z - 50, .5) + t(130, 120, "çocuk: dokun, seslen", "middle", "ts")
                      + bebek(360, Z, 1.2) + el(470, 190, .5) + el(510, 190, .5, ayna=True)
                      + "".join(yol(f"M{490 + dx} 110 l{dx / 4} -16", "ls") for dx in (-20, 0, 20))
                      + t(470, 80, "bebek: alkışla", "middle", "ts"),
                      "Çocuğa dokunup seslenilir, bebekte alkışlanır")
    c["adim-3"] = svg("ADIM 3 · YARDIM ÇAĞIR",
                      kisi(120, 300, 1.0, "yukari") + t(120, 120, "yardım edin!", "middle", "ts")
                      + telefon(320, 290, 1.1, "112") + oed(420, 280, .9) + t(487, 316, "varsa getirsin", "middle", "ts"),
                      "Yüksek sesle yardım istenir, biri 112'yi arar ve şok cihazı getirir")
    c["adim-4"] = svg("ADIM 4 · NEFESE BAK",
                      zemin(Z) + bas_profil(150, Z, 1.0) + "".join(yol(f"M{215 + i * 16} {170 - i * 4} q12 20 0 40", "ls") for i in range(3))
                      + saat(460, 130, 44, (0, -.6), (.5, -.2)) + t(460, 210, "10 saniye", "middle")
                      + t(460, 250, "görünen cismi çıkar", "middle", "ts"),
                      "Sert yere yatırılır, ağza bakılır, baş geri çene yukarı, 10 saniye nefese bakılır")
    c["adim-5"] = svg("ADIM 5 · 2 NEFES",
                      t(200, 200, "2", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:120px"')
                      + t(200, 250, "nefes", "middle", "ts")
                      + t(430, 150, "göğüs kalkacak kadar", "middle", "ts") + t(430, 180, "her biri 1 saniye", "middle", "ts"),
                      "Göğsü kalkacak kadar 2 nefes verilir")
    c["adim-6"] = svg("ADIM 6 · 30 BASI",
                      cocuk_sahne() + ok(108, Z - 100, 108, Z - 52, "ls") + t(100, Z - 110, "göğsün 1/3'ü", "end", "ts")
                      + t(470, 140, "dakikada", "middle", "ts") + t(470, 176, "100–120", "middle", "tb"),
                      "Göğüs kemiğinin alt yarısına, göğsün üçte biri kadar, dakikada 100–120 bası")
    c["adim-7"] = svg("ADIM 7 · 30'A 2 SÜRDÜR",
                      t(150, 170, "30 + 2", "middle", "tb") + egri_ok("M240 160 q60 -60 120 0", "l")
                      + t(450, 170, "× 5 tur", "middle", "tb")
                      + t(300, 260, "yalnızsan 5 turdan sonra", "middle", "ts") + t(300, 286, "112'yi kendin ara", "middle", "ts"),
                      "30 bası ve 2 nefes sürdürülür; yalnızsan 5 turdan sonra 112 aranır")
    c["cocukta-1-8-yas-1"] = svg("ÇOCUK 1 · NEFES",
                      zemin(Z) + bas_profil(230, Z, 1.1, geri=False) + daire(292, Z - 154, 12, "k") + egri_ok("M380 70 Q340 80 300 116", "l")
                      + t(470, 210, "burnunu kapat,", "middle", "ts") + t(470, 234, "ağzını kapatıp üfle", "middle", "ts"),
                      "Çocukta burun kapatılır, ağız ağızla kapatılıp üflenir")
    c["cocukta-1-8-yas-2"] = svg("ÇOCUK 2 · TEK EL",
                      cocuk_sahne() + t(470, 130, "tek elin topuğu", "middle", "ts") + t(470, 154, "parmaklar göğse değmesin", "middle", "ts")
                      + t(470, 210, "iri çocukta iki el", "middle", "ts"),
                      "Çocukta tek elin topuğuyla bası; iri çocukta iki el")
    c["cocukta-1-8-yas-3"] = svg("ÇOCUK 3 · DERİNLİK",
                      yol("M60 220 Q200 160 340 220", "l") + yol("M60 220 Q200 208 340 220", "k")
                      + ok(200, 160, 200, 204) + t(220, 140, "~5 cm", "start", "tb"),
                      "Çocukta yaklaşık 5 cm derinlik")
    c["bebekte-1-yasindan-kucuk-1"] = svg("BEBEK 1 · BAŞ",
                      zemin(Z) + bas_profil(230, Z, .9, geri=False) + egri_ok("M150 140 q-14 -10 -10 -30", "ls")
                      + t(450, 140, "hafifçe geri", "middle") + t(450, 176, "çok itme", "middle", "ts"),
                      "Bebekte baş yalnızca hafifçe geri itilir")
    c["bebekte-1-yasindan-kucuk-2"] = svg("BEBEK 2 · AĞIZ VE BURUN",
                      zemin(Z) + bas_profil(230, Z, .9, geri=False) + f'<ellipse cx="270" cy="{Z - 118}" rx="34" ry="26" class="k"/>'
                      + egri_ok("M370 80 Q330 90 290 110", "l")
                      + t(450, 200, "ağız ve burun birlikte,", "middle", "ts") + t(450, 224, "hafifçe üfle", "middle", "ts"),
                      "Bebekte ağız ve burun birlikte kapatılıp hafifçe üflenir")
    c["bebekte-1-yasindan-kucuk-3"] = svg("BEBEK 3 · YER",
                      gogus_ust(220, 190, .8) + daire(180, 160, 6, "l f") + daire(260, 160, 6, "l f")
                      + f'<path d="M170 160 H270" style="stroke:#ffd27a;stroke-width:2;stroke-dasharray:6 5"/>'
                      + f'<ellipse cx="220" cy="176" rx="16" ry="12" fill="#ffd27a" fill-opacity=".85"/>'
                      + t(440, 160, "meme başları hattının", "middle", "ts") + t(440, 184, "ortası", "middle", "ts"),
                      "Bebekte bası yeri meme başlarını birleştiren çizginin ortası")
    c["bebekte-1-yasindan-kucuk-4"] = svg("BEBEK 4 · İKİ PARMAK",
                      bebek_sahne() + t(470, 130, "orta ve yüzük", "middle", "ts") + t(470, 154, "parmağıyla", "middle", "ts")
                      + t(470, 210, "~4 cm", "middle", "tb"),
                      "Bebekte orta ve yüzük parmağıyla yaklaşık 4 cm bası")
    c["sok-cihazi-oed-gelince-1"] = svg("OED 1 · AÇ",
                      oed(120, 250, 1.4) + "".join(yol(f"M{350 + i * 20} {130 - i * 6} q{14 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ls") for i in range(3))
                      + t(500, 160, "sesli", "middle", "ts") + t(500, 184, "komutlara uy", "middle", "ts"),
                      "Şok cihazı açılır, sesli komutlara uyulur")
    c["sok-cihazi-oed-gelince-2"] = svg("OED 2 · PED SEÇ",
                      ped_yap(120, 140, 90, 64) + t(120, 220, "8 yaş üstü:", "middle", "ts") + t(120, 244, "yetişkin pedi", "middle", "ts")
                      + ped_yap(360, 140, 60, 44) + t(360, 220, "8 yaş altı, bebek:", "middle", "ts") + t(360, 244, "çocuk pedi", "middle", "ts")
                      + t(300, 300, "çocuk pedi yoksa yetişkin pedi", "middle", "ts"),
                      "8 yaş üstünde yetişkin, altında çocuk pedi; çocuk pedi yoksa yetişkin pedi")
    c["sok-cihazi-oed-gelince-3"] = svg("OED 3 · ÖN VE ARKA",
                      zemin(Z) + yatan_govde(120, Z, .9) + ped_yap(200, Z - 54, 40, 16) + ped_yap(200, Z - 2, 40, 10)
                      + etiket(200, Z - 54, 300, 120, "göğsün önü") + etiket(200, Z - 2, 300, 200, "sırt, kürek kemikleri arası"),
                      "Pedler değecekse biri göğsün önüne, öbürü sırta yapıştırılır")
    c["sok-cihazi-oed-gelince-4"] = svg("OED 4 · DOKUNMA",
                      zemin(Z) + yatan_govde(70, Z, .8) + oed(400, Z, .8) + el(330, 160, .7) + yasak(345, 120, 46)
                      + t(300, 60, "kimse dokunmasın, sonra bas", "middle"),
                      "Cihaz incelerken ve şok verirken kimse dokunmaz, sonra bası sürer")
    c["kendine-gelirse"] = svg("KENDİNE GELİRSE",
                      zemin(Z) + daire(140, Z - 30, 20, "l f") + yol(f"M156 {Z - 18} L290 {Z - 26} L316 {Z - 4} M220 {Z - 22} L220 {Z - 60} L254 {Z - 52}", "l")
                      + yol(f"M290 {Z - 26} L370 {Z - 42} L380 {Z - 4}", "l") + tik(500, 140)
                      + t(300, 120, "yan yatır, başında kal", "middle", "ts") + t(300, 150, "nefesini izle", "middle", "ts"),
                      "Kendine gelen çocuk yan yatırılır, nefesi izlenir")
    return c


def ayakta_kisi(x, y, s=1.0, egim=0):
    """ayakta kişi, yandan (yüz sağa); (x,y) ayakların ortası zeminde. egim: omuzların öne kayması (px).
    döner: (svg, omuz, kalca, bas)"""
    kalca = (x, y - 100 * s)
    omuz = (x + egim * s, y - 178 * s)
    dx, dy = omuz[0] - kalca[0], omuz[1] - kalca[1]
    u = (dx * dx + dy * dy) ** .5
    bas = (omuz[0] + dx / u * 26 * s, omuz[1] + dy / u * 26 * s)
    g = (yol(f"M{x - 16 * s} {y} L{kalca[0]} {kalca[1]} L{x + 16 * s} {y}")
         + cizgi(kalca[0], kalca[1], omuz[0], omuz[1]) + daire(bas[0], bas[1], 16 * s, "l f"))
    return g, omuz, kalca, bas


def bogaz_eller(omuz, bas, s=1.0):
    """iki el boğazda (boğulma işareti)"""
    bx, by = bas[0] + 4 * s, bas[1] + 20 * s
    return (yol(f"M{omuz[0]} {omuz[1] + 6 * s} L{omuz[0] + 22 * s} {omuz[1] + 30 * s} L{bx} {by}")
            + daire(bx, by, 6 * s, "l f"))


def yumruk(x, y, r=9):
    return daire(x, y, r, "l f") + cizgi(x - r * .6, y - 2, x + r * .4, y - 2, "ls")


def hy_kol(*noktalar):
    return yol("M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in noktalar))


def sirt_vurusu_sahne(Z=300):
    """öne eğik boğulan (sağda) ve yanında, eliyle sırtına vuran kurtarıcı (solda)"""
    v, vo, vk, vb = ayakta_kisi(340, Z, 1.0, egim=80)
    r, ro, rk, rb = ayakta_kisi(250, Z, 1.0, egim=8)
    sirt = (vo[0] - (vo[0] - vk[0]) * .3, vo[1] - (vo[1] - vk[1]) * .3 - 9)  # kürek kemikleri arası, sırtın üstü
    g = r + v + bogaz_eller(vo, vb)
    g += hy_kol(ro, (ro[0] + 50, ro[1] + 56), (vo[0] + 10, vo[1] + 34))       # göğsü destekleyen kol
    g += hy_kol(ro, (ro[0] + 40, ro[1] - 30), (sirt[0] - 4, sirt[1] - 8))     # vuran kol
    g += kutu(sirt[0] - 16, sirt[1] - 8, 30, 12, 5, "l f")
    g += egri_ok(f"M{sirt[0] - 10} {sirt[1] - 70} q24 10 16 46", "ls")
    return g, sirt


def karin_basisi_sahne(Z=300):
    """hafif öne eğik boğulan (sağda), arkasından kollarıyla saran kurtarıcı"""
    v, vo, vk, vb = ayakta_kisi(330, Z, 1.0, egim=22)
    r, ro, rk, rb = ayakta_kisi(282, Z, 1.0, egim=10)
    yx, yy = vk[0] + 24, vk[1] - 30                                           # yumruk: göbekle göğüs kemiği arası
    g = r + v + bogaz_eller(vo, vb)
    g += hy_kol(ro, (ro[0] + 12, ro[1] + 52), (yx - 6, yy + 2))
    g += yumruk(yx, yy)
    return g, (yx, yy)


def kol_bebek_yuzustu(Z=300):
    """kurtarıcının kolunda yüzüstü bebek, baş sağda ve aşağıda"""
    g = yol("M120 250 L400 274", "l")                                         # ön kol
    g += yol("M120 262 L400 286", "ls")
    g += yol("M396 266 q22 -6 26 -30 M404 278 q26 -4 30 -26", "ls")           # çeneyi tutan parmaklar
    g += yol("M170 236 Q180 206 240 204 Q320 206 340 232 Q300 248 240 246 Q190 248 170 236 Z", "l f")  # gövde
    g += yol("M180 238 q-30 0 -46 -16 M186 230 q-34 -10 -44 -30", "l")       # bacaklar
    g += daire(372, 246, 26, "l f")
    return g


def kol_bebek_sirtustu(Z=300):
    """kurtarıcının kolunda sırtüstü bebek, baş solda ve aşağıda"""
    g = yol("M160 290 L460 262", "l") + yol("M160 302 L460 274", "ls")
    g += f'<g transform="rotate(-6 300 270)">{bebek(170, 276, 1.5)}</g>'
    return g


def sandalye(x, y, s=1.0):
    """yandan sandalye; (x,y) arka ayak zeminde, sırt sola"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return yol(f"M{P(0, 0)} L{P(0, 150)} M{P(0, 70)} L{P(80, 70)} L{P(80, 0)}", "l")


def hava_yolu_tikanmasi():
    c = {}
    Z = 300
    c["uyari"] = svg("UYARI · BOĞULMA",
                      cizgi(W / 2, 30, W / 2, H - 50, "k")
                      + ayakta_kisi(140, 280, .9)[0] + "".join(yol(f"M{180 + i * 14} {130 - i * 6} q10 16 0 32", "ls") for i in range(3))
                      + tik(150, 48) + t(150, 318, "öksürüyor: dokunma", "middle", "ts")
                      + (lambda k: k[0] + bogaz_eller(k[1], k[3], .9))(ayakta_kisi(430, 280, .9))
                      + carpi(450, 48, 16) + t(450, 318, "nefes yok: sırt + karın", "middle", "ts"),
                      "Öksürebilen kişiye dokunulmaz; nefes alamayana sırt vuruşu ve karın basısı yapılır")
    c["adim-1"] = svg("ADIM 1 · SOR",
                      zemin(Z) + (lambda k: k[0] + bogaz_eller(k[1], k[3]))(ayakta_kisi(330, Z, 1.0, egim=10))
                      + kisi(150, Z, 1.15, "yan")
                      + kutu(60, 34, 230, 46, 14) + t(175, 64, "Boğuluyor musun?", "middle", "ts")
                      + t(470, 100, "öksürüyorsa", "middle", "ts") + t(470, 124, "öksürmeye devam", "middle", "ts"),
                      "Boğuluyor musun diye sorulur; öksürebiliyorsa öksürmeye devam eder")
    sv, sirt = sirt_vurusu_sahne(Z)
    c["adim-2"] = svg("ADIM 2 · 5 SIRT VURUŞU",
                      zemin(Z) + sv + t(522, 90, "5 ×", "middle", "tb")
                      + t(522, 130, "elin topuğuyla", "middle", "ts") + t(522, 154, "kürek kemikleri", "middle", "ts")
                      + t(522, 178, "arasına", "middle", "ts"),
                      "Öne eğilen kişinin kürek kemikleri arasına elin topuğuyla 5 kez vurulur")
    kb, yu = karin_basisi_sahne(Z)
    c["adim-3"] = svg("ADIM 3 · 5 KARIN BASISI",
                      zemin(Z) + kb + egri_ok(f"M{yu[0] + 50} {yu[1] + 18} Q{yu[0] + 30} {yu[1] + 10} {yu[0] + 16} {yu[1] - 14}", "l")
                      + t(500, 90, "5 ×", "middle", "tb") + t(500, 130, "içeri ve yukarı", "middle", "ts")
                      + t(130, 120, "yumruk: göbek ile", "middle", "ts") + t(130, 144, "göğüs kemiği arası", "middle", "ts"),
                      "Arkadan sarılıp yumruk göbekle göğüs kemiği arasına konur, içeri ve yukarı 5 kez çekilir")
    c["adim-4"] = svg("ADIM 4 · 112",
                      telefon(200, 280, 1.4, "112") + t(420, 150, "çıkmadıysa", "middle", "ts") + t(420, 180, "112'yi ara", "middle")
                      + t(420, 214, "ya da arat", "middle", "ts"),
                      "Cisim çıkmadıysa 112 aranır ya da aratılır")
    c["adim-5"] = svg("ADIM 5 · SIRAYLA SÜRDÜR",
                      t(150, 170, "5 sırt", "middle", "tb") + t(450, 170, "5 karın", "middle", "tb")
                      + egri_ok("M240 140 Q300 90 360 140", "l") + egri_ok("M360 196 Q300 246 240 196", "l")
                      + t(300, 300, "çıkana ya da bayılana kadar", "middle", "ts"),
                      "Cisim çıkana ya da kişi bayılana kadar 5 sırt vuruşu ve 5 karın basısı sırayla sürer")
    c["adim-6"] = svg("ADIM 6 · BAYILIRSA",
                      zemin(Z) + basan(210, Z - 50, Z, 1.0) + yatan_govde(120, Z, .9) + kutu(194, Z - 60, 32, 12, 4, "l f")
                      + t(470, 110, "sert yere yatır", "middle", "ts") + t(470, 146, "kalp masajı", "middle")
                      + t(470, 176, "kartına geç", "middle", "ts"),
                      "Bayılan kişi sert yere yatırılır, kalp masajına başlanır")
    c["adim-7"] = svg("ADIM 7 · DOKTORA GÖRÜNSÜN",
                      zemin(Z) + kisi(150, Z, 1.2) + tik(150, 60)
                      + kutu(340, 110, 160, 190, 8) + kutu(400, 230, 40, 70, 2) + cizgi(420, 140, 420, 196, "y") + cizgi(392, 168, 448, 168, "y")
                      + t(300, 330, "karın basısı iç organları incitebilir", "middle", "ts"),
                      "Cisim çıksa bile karın basısı yapılan kişi doktora görünür")
    c["bebekte-1-yasindan-kucuk-1"] = svg("BEBEK 1 · TERS YATIR",
                      kol_bebek_yuzustu(Z) + ok(470, 170, 470, 250, "ls") + t(470, 150, "baş aşağıda", "middle", "ts")
                      + t(200, 120, "çeneyi parmaklarınla tut", "middle", "ts"),
                      "Bebek ön kolun üstüne yüzüstü yatırılır, çenesi tutulur, başı gövdesinden aşağıda")
    c["bebekte-1-yasindan-kucuk-2"] = svg("BEBEK 2 · 5 SIRT VURUŞU",
                      kol_bebek_yuzustu(Z) + bastiran_el(270, 196, .7) + egri_ok("M200 70 q40 0 56 40", "ls")
                      + t(500, 110, "5 ×", "middle", "tb") + t(500, 150, "avucun alt kısmıyla", "middle", "ts"),
                      "Avucun alt kısmıyla kürek kemiklerinin arasına 5 kez vurulur")
    c["bebekte-1-yasindan-kucuk-3"] = svg("BEBEK 3 · ÇEVİR, BAK",
                      kol_bebek_sirtustu(Z) + egri_ok("M300 120 Q360 60 420 120", "l") + egri_ok("M420 120 Q360 180 300 120", "ls")
                      + t(110, 100, "ağzına bak", "middle", "ts") + t(110, 124, "görüneni çıkar", "middle", "ts"),
                      "Bebek öbür kola sırtüstü çevrilir, ağzına bakılır, görünen cisim çıkarılır")
    c["bebekte-1-yasindan-kucuk-4"] = svg("BEBEK 4 · 5 GÖĞÜS BASISI",
                      kol_bebek_sirtustu(Z) + iki_parmak(262, 226, .8)
                      + t(500, 110, "5 ×", "middle", "tb") + t(500, 150, "iki parmakla", "middle", "ts")
                      + t(500, 174, "göğüs kemiğinin", "middle", "ts") + t(500, 198, "alt kısmı", "middle", "ts"),
                      "Başı aşağıda kalan bebeğin göğüs kemiğinin alt kısmına iki parmakla 5 kez basılır")
    c["bebekte-1-yasindan-kucuk-5"] = svg("BEBEK 5 · SÜRDÜR",
                      t(150, 150, "5 sırt", "middle", "tb") + t(450, 150, "5 göğüs", "middle", "tb")
                      + egri_ok("M240 120 Q300 70 360 120", "l") + egri_ok("M360 176 Q300 226 240 176", "l")
                      + t(300, 280, "112'yi arat", "middle", "ts") + t(300, 308, "bayılırsa: bebek kalp masajı", "middle", "ts"),
                      "Cisim çıkana kadar 5 sırt vuruşu ve 5 göğüs basısı; 112 aratılır, bayılırsa kalp masajı")
    ki, ko, kk, kbs = ayakta_kisi(300, Z, 1.0, egim=78)
    c["kendine"] = svg("KENDİNE",
                      zemin(Z) + sandalye(360, Z, 1.0) + ki + hy_kol(ko, (ko[0] + 20, ko[1] + 50), (400, Z - 150))
                      + egri_ok("M270 100 q60 0 82 40", "ls")
                      + t(140, 80, "yumrukla bastır ya da", "middle", "ts") + t(140, 104, "sandalye sırtına", "middle", "ts")
                      + t(140, 128, "karnınla yüklen", "middle", "ts"),
                      "Kendine karın basısı yapılır ya da karın sandalye sırtına bastırılır")
    ci, co, ck, cb = ayakta_kisi(110, Z, .62, egim=10)
    yi, yo, yk, yb = ayakta_kisi(440, Z, 1.0, egim=12)
    c["baskasina"] = svg("BAŞKASINA",
                      cizgi(W / 2, 30, W / 2, H - 50, "k") + zemin(Z, 20, 280) + zemin(Z, 320, 580)
                      + ci + yol(f"M60 {Z} L80 {Z} L72 {Z - 60} L40 {Z - 70} M40 {Z - 70} L60 {Z - 140} L120 {Z - 80}") + daire(64, Z - 164, 15, "l f")
                      + t(150, 60, "çocukta diz çök", "middle", "ts")
                      + ayakta_kisi(392, Z, 1.0, egim=10)[0] + yi
                      + yol(f"M{yk[0]} {yk[1]} Q{yk[0] + 80} {yk[1] - 40} {yo[0] + 6} {yo[1] + 40}", "l")
                      + hy_kol((402, Z - 172), (430, Z - 140), (yo[0] + 22, yo[1] + 22)) + yumruk(yo[0] + 24, yo[1] + 22)
                      + t(450, 60, "hamile: göğüs basısı", "middle", "ts"),
                      "Çocukta arkasında diz çökülür; hamile ya da çok kilolu kişide göğüs basısı yapılır")
    return c


YANIK_R = "#ff8a5c"


def yanik_iz(x, y, s=1.0, kabarcik=True):
    """kızarık yanık alanı ve su toplamış kabarcıklar; (x,y) orta"""
    g = f'<ellipse cx="{x}" cy="{y}" rx="{30 * s}" ry="{12 * s}" fill="{YANIK_R}" fill-opacity=".55" stroke="{YANIK_R}" stroke-width="2"/>'
    if kabarcik:
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y + dy * s}" r="{4 * s}" fill="#e9f3ff" fill-opacity=".7"/>' for dx, dy in ((-12, -2), (4, 3), (16, -3)))
    return g


def krem_tup(x, y, s=1.0):
    """krem ya da diş macunu tüpü, yatay; (x,y) sol orta"""
    return (yol(f"M{x} {y - 22 * s} L{x + 110 * s} {y - 14 * s} L{x + 110 * s} {y + 14 * s} L{x} {y + 22 * s} Z", "l f")
            + kutu(x + 110 * s, y - 10 * s, 24 * s, 20 * s, 3) + cizgi(x + 10 * s, y - 22 * s, x + 10 * s, y + 22 * s, "ls"))


def buz(x, y, s=1.0):
    """iki buz küpü"""
    return (f'<rect x="{x}" y="{y}" width="{40 * s}" height="{40 * s}" rx="6" class="ls" fill="#7fd3ff" fill-opacity=".25" transform="rotate(-12 {x} {y})"/>'
            + f'<rect x="{x + 36 * s}" y="{y + 10 * s}" width="{40 * s}" height="{40 * s}" rx="6" class="ls" fill="#7fd3ff" fill-opacity=".25" transform="rotate(10 {x + 36 * s} {y + 10 * s})"/>')


def film(x, y, w, h):
    """yanığın üstüne serilmiş şeffaf streç film ya da bez"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#e9f3ff" fill-opacity=".2" stroke="#e9f3ff" stroke-width="2" stroke-dasharray="6 5"/>'


def ortu(x, y, w, h):
    """battaniye: dalgalı kenarlı örtü"""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#9cc9ff" fill-opacity=".28" stroke="#9cc9ff" stroke-width="2.5"/>'
            + "".join(cizgi(x + i, y + 8, x + i, y + h - 8, "ls") for i in range(24, int(w) - 10, 34)))


def tisort(x, y, s=1.0):
    """tişört; (x,y) yaka ortası"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y + dy * s:.1f}"
    return yol(f"M{P(-20, 0)} L{P(-60, 14)} L{P(-86, 52)} L{P(-60, 66)} L{P(-48, 48)} L{P(-48, 140)} L{P(48, 140)} L{P(48, 48)} "
               f"L{P(60, 66)} L{P(86, 52)} L{P(60, 14)} L{P(20, 0)} Q{P(0, 18)} {P(-20, 0)} Z", "l f")


def yuzuklu_el(x, y, s=1.0):
    """yüzüklü el; (x,y) bilek"""
    return el(x, y, s) + f'<rect x="{x - 12 * s:.1f}" y="{y - 64 * s:.1f}" width="{20 * s:.1f}" height="{8 * s:.1f}" rx="3" fill="{SARI_D}"/>'


def su_kol(Z=260, mx=250, my=100, s=1.0):
    """musluk altında yanık kol"""
    return kol(40, Z, s) + yanik_iz(334, Z - 26, 1.0) + musluk(mx, my, 1.0)


def yanik():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · YANIK",
                      cizgi(W / 2 + 60, 30, W / 2 + 60, H - 50, "k")
                      + kol(-60, 270, .9) + yanik_iz(220, 248) + musluk(150, 110) + tik(60, 60)
                      + t(150, 316, "20 dakika serin su", "middle", "ts")
                      + krem_tup(400, 120, .9) + buz(430, 200, .9) + yasak(470, 180, 92)
                      + t(480, 316, "buz, krem, macun yok", "middle", "ts"),
                      "Yanık en az 20 dakika serin akan suyla soğutulur; buz, krem, diş macunu sürülmez")
    c["adim-1"] = svg("ADIM 1 · ALEVİ SÖNDÜR",
                      zemin(Z) + yatan(110, Z, 1.9) + ortu(150, Z - 64, 240, 60) + alev(470, Z, .8)
                      + egri_ok("M200 110 Q270 60 340 110", "l") + egri_ok("M340 150 Q270 190 200 150", "ls")
                      + t(470, 80, "koşturma", "middle", "ts") + t(470, 104, "sar, yuvarla", "middle"),
                      "Alev alan kişi koşturulmaz; battaniyeyle sarılıp yerde yuvarlanır")
    k, ko, kk, kb = ayakta_kisi(170, Z, 1.0)
    c["adim-2"] = svg("ADIM 2 · NEFESİNE BAK",
                      zemin(Z) + k + duman(kb[0] + 26, kb[1] - 4, 2, 18, 50)
                      + t(330, 100, "ses kısık, öksürük,", "start", "ts") + t(330, 124, "zor nefes, isli balgam", "start", "ts")
                      + ok(380, 150, 380, 196, "ls") + telefon(360, 290, .9, "112") + t(470, 250, "hemen", "start"),
                      "Sesi kısık, öksürüyor ya da zor nefes alıyorsa solunum yolu yanmış olabilir: hemen 112")
    c["adim-3"] = svg("ADIM 3 · 20 DAKİKA SOĞUT",
                      su_kol() + saat(510, 110, 42, (0, -.6), (0, 1)) + t(510, 190, "20 dk", "middle", "tb")
                      + t(300, 320, "serin, yavaş akan su · yoksa şişe ya da ıslak havlu", "middle", "ts"),
                      "Yanık bölge en az 20 dakika serin, yavaş akan suyun altında tutulur")
    c["adim-4"] = svg("ADIM 4 · TAKILARI ÇIKAR",
                      yuzuklu_el(140, 290, 1.6) + ok(200, 160, 300, 120, "ls")
                      + f'<rect x="320" y="104" width="30" height="12" rx="4" fill="{SARI_D}"/>' + saat(420, 110, 26) + yol("M396 110 h-20 M444 110 h20", "l")
                      + t(430, 200, "şişmeden çıkar", "middle") + t(430, 236, "yapışan giysiyi çekme,", "middle", "ts")
                      + t(430, 260, "çevresinden kes", "middle", "ts"),
                      "Yüzük, saat ve yapışmamış giysiler şişme başlamadan çıkarılır")
    c["adim-5"] = svg("ADIM 5 · GEVŞEK ÖRT",
                      kol(40, 250) + yanik_iz(334, 224, 1.0) + film(270, 186, 140, 76)
                      + t(340, 120, "temiz bez ya da streç film", "middle", "ts") + t(340, 300, "sıkı sarma, üstüne ser", "middle", "ts"),
                      "Soğutulan yanık temiz bezle ya da streç filmle gevşekçe örtülür")
    c["adim-6"] = svg("ADIM 6 · ÜŞÜTME",
                      zemin(Z) + yatan(70, Z, 2.1) + ortu(118, Z - 60, 190, 56) + yanik_iz(368, Z - 20, .6) + musluk(282, 150, 1.0)
                      + t(180, 120, "yalnız yanık yeri", "middle", "ts") + t(180, 144, "soğut", "middle", "ts")
                      + t(500, 200, "üstünü", "middle", "ts") + t(500, 224, "ört", "middle", "ts"),
                      "Geniş yanıkta yalnızca yanık bölge soğutulur, kişinin üstü örtülür")
    c["adim-7"] = svg("ADIM 7 · 112",
                      su_kol(260, 200) + telefon(500, 260, 1.0, "112")
                      + t(500, 100, "ararken soğutmayı", "middle", "ts") + t(500, 124, "bırakma", "middle", "ts"),
                      "Büyük ya da derin yanıkta 112 aranır, bu sırada soğutma sürer")
    c["kimyasal-yanikta-1"] = svg("KİMYASAL 1 · ELİNİ KORU",
                      el(200, 280, 1.4) + f'<path d="M150 282 Q200 80 260 282 Z" fill="#e9f3ff" fill-opacity=".18" stroke="#e9f3ff" stroke-width="2" stroke-dasharray="6 5"/>'
                      + sise(430, 290, 1.2) + t(430, 120, "!", "middle", "tb")
                      + t(200, 320, "eldiven ya da poşet", "middle", "ts"),
                      "Kimyasala çıplak elle dokunulmaz, eldiven ya da poşet geçirilir")
    c["kimyasal-yanikta-2"] = svg("KİMYASAL 2 · GİYSİYİ ÇIKAR",
                      tisort(190, 90, 1.2) + f'<ellipse cx="210" cy="200" rx="34" ry="22" fill="{YANIK_R}" fill-opacity=".5"/>'
                      + ok(320, 170, 440, 170) + yuzuklu_el(510, 260, 1.0)
                      + t(300, 320, "bulaşmış giysi ve takıları çıkar", "middle", "ts"),
                      "Kimyasal bulaşmış giysiler ve takılar çıkarılır")
    c["kimyasal-yanikta-3"] = svg("KİMYASAL 3 · BOL SUYLA YIKA",
                      su_kol() + saat(510, 110, 42, (0, -.6), (.87, .5)) + t(510, 190, "15–20 dk", "middle", "tb")
                      + t(300, 320, "bol, yavaş akan suyla nazikçe", "middle", "ts"),
                      "Kimyasal değen bölge en az 15–20 dakika bol, yavaş akan suyla yıkanır")
    c["kimyasal-yanikta-4"] = svg("KİMYASAL 4 · ÖRT, 112",
                      kol(20, 250, .9) + yanik_iz(290, 226, .9) + film(230, 190, 130, 72) + telefon(500, 270, 1.0, "112"),
                      "Yanığın üstü örtülür ve 112 aranır")
    c["elektrik-yaniginda-1"] = svg("ELEKTRİK 1 · AKIMI KES",
                      pano(170, 270, .8) + ok(40, 120, 40, 200) + t(160, 316, "şalteri indir", "middle", "ts")
                      + cizgi(W / 2, 30, W / 2, H - 50, "k")
                      + kopuk_kablo(350, 290, 190, 470, 286) + yol("M560 160 L470 270", "l") + kutu(552, 140, 14, 30, 3)
                      + t(450, 316, "yoksa kuru tahta çubuk", "middle", "ts"),
                      "Önce şalter indirilir; kesilemiyorsa kişi kuru tahta çubukla kablodan ayrılır")
    c["elektrik-yaniginda-2"] = svg("ELEKTRİK 2 · NEFESİNE BAK",
                      zemin(Z) + bas_profil(170, Z, 1.0) + "".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ls") for i in range(3))
                      + t(460, 120, "nefes yoksa", "middle", "ts") + t(460, 156, "kalp masajı", "middle"),
                      "Nefes alıp almadığına bakılır; almıyorsa kalp masajına başlanır")
    c["elektrik-yaniginda-3"] = svg("ELEKTRİK 3 · SU DÖKME",
                      kova(170, 270, 1.1) + yasak(170, 210, 100) + zemin(Z, 330, 580) + yatan(360, Z, 1.3) + yasak(470, 240, 60)
                      + t(170, 330, "su dökme", "middle", "ts") + t(470, 330, "kıpırdatma", "middle", "ts"),
                      "Elektrik yanığında kişiye su dökülmez, kişi kıpırdatılmaz")
    c["elektrik-yaniginda-4"] = svg("ELEKTRİK 4 · ÖRT, 112",
                      kol(20, 250, .9) + yanik_iz(330, 230, .6, False) + film(290, 200, 90, 60) + telefon(500, 270, 1.0, "112")
                      + t(220, 120, "küçük görünür,", "middle", "ts") + t(220, 144, "içeride derin olabilir", "middle", "ts"),
                      "Elektrik yanığı temiz bezle örtülür ve 112 aranır; içeride derin olabilir")
    c["kendine"] = svg("KENDİNE",
                      su_kol() + yuzuklu_el(520, 300, .9) + carpi(520, 190, 14)
                      + t(140, 80, "geç kaldıysan da soğut", "middle", "ts") + t(140, 104, "ilk 3 saat işe yarar", "middle", "ts"),
                      "Kendi yanığını hemen akan suyla soğut, yüzüğünü çıkar; ilk 3 saat içinde soğutmak hâlâ işe yarar")
    c["baskasina"] = svg("BAŞKASINA",
                      zemin(Z) + bebek(120, Z, 1.6) + ortu(150, Z - 80, 150, 76) + yanik_iz(330, Z - 30, .5, False)
                      + damlalar(306, 214) + t(460, 120, "yalnız yanık yeri", "middle", "ts") + t(460, 144, "soğut, gövdesi", "middle", "ts")
                      + t(460, 168, "sıcak kalsın", "middle", "ts") + t(460, 230, "doktora götür", "middle"),
                      "Bebekte yalnızca yanık bölge soğutulur, gövde sıcak tutulur, doktora götürülür")
    return c


TAHTA = "#c8a26a"


def boru_uzuv(d, w=26):
    """kalın, kenarı çizgili uzuv (kol, bacak); d: orta çizgi yolu"""
    return (f'<path d="{d}" style="stroke:#e9f3ff;stroke-width:{w};fill:none;stroke-linecap:round;stroke-linejoin:round"/>'
            f'<path d="{d}" style="stroke:#0f3d6e;stroke-width:{w - 7};fill:none;stroke-linecap:round;stroke-linejoin:round"/>')


def tahta(x, y, w, h=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{TAHTA}" fill-opacity=".85" stroke="{TAHTA}" stroke-width="2"/>'


def serit(x, y1, y2):
    """sargı şeridi, dikey"""
    return f'<rect x="{x - 7}" y="{y1}" width="14" height="{y2 - y1}" rx="3" fill="#e9f3ff" fill-opacity=".55" class="ls"/>'


def kemik(x, y, s=1.0, aci=-35):
    """deriden çıkan kemik ucu"""
    return (f'<g transform="rotate({aci} {x} {y})"><rect x="{x}" y="{y - 6 * s}" width="{40 * s}" height="{12 * s}" fill="#f4efe2" stroke="#e9f3ff" stroke-width="2"/>'
            f'<path d="M{x + 40 * s} {y - 8 * s} l8 4 l-4 5 l6 6 l-10 1 Z" fill="#f4efe2" stroke="#e9f3ff" stroke-width="2"/></g>')


def govde_on(cx=300, cy=80, s=1.0):
    """önden gövde ve baş; (cx,cy) boyun"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    return (daire(cx, cy - 30 * s, 28 * s, "l f")
            + yol(f"M{P(-80, 30)} Q{P(0, 14)} {P(80, 30)} L{P(68, 250)} L{P(-68, 250)} Z", "l f")
            + boru_uzuv(f"M{P(76, 40)} L{P(92, 150)} L{P(96, 230)}", 26))       # sağlam kol (izleyenin sağı)


def bukuk_kol(cx=300, cy=80, s=1.0):
    """yaralı kol dirsekten bükülü, el göğsün alt kısmında (izleyenin solu)"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    return boru_uzuv(f"M{P(-76, 40)} L{P(-90, 156)} L{P(30, 128)}", 28) + daire(cx + 40 * s, cy + 124 * s, 14 * s, "l f")


def aski_ucgen(cx=300, cy=80, s=1.0, acik=False):
    """üçgen askı; acik=True ise alt uç henüz sarkıyor"""
    P = lambda dx, dy: f"{cx + dx * s:.1f},{cy + dy * s:.1f}"
    if acik:
        return f'<polygon points="{P(66, 24)} {P(-104, 172)} {P(0, 250)}" fill="{SARI_D}" fill-opacity=".35" stroke="{SARI_D}" stroke-width="2.5"/>'
    return (f'<polygon points="{P(66, 24)} {P(-104, 172)} {P(46, 150)}" fill="{SARI_D}" fill-opacity=".45" stroke="{SARI_D}" stroke-width="2.5"/>'
            + f'<path d="M{P(46, 150).replace(",", " ")} L{P(-62, 24).replace(",", " ")}" style="stroke:{SARI_D};stroke-width:14;stroke-opacity:.6;stroke-linecap:round"/>'
            + f'<circle cx="{cx - 40 * s}" cy="{cy + 6 * s}" r="{9 * s}" fill="{SARI_D}"/>')


def bacaklar_ust(x=60, y=190, w=420):
    """üstten iki bacak: kalça solda, ayaklar sağda; y: iki bacağın ortası"""
    g = kutu(x, y - 52, w, 40, 18) + kutu(x, y + 12, w, 40, 18)
    g += f'<ellipse cx="{x + w + 14}" cy="{y - 32}" rx="18" ry="24" class="l f"/>' + f'<ellipse cx="{x + w + 14}" cy="{y + 32}" rx="18" ry="24" class="l f"/>'
    g += daire(x + w * .48, y - 32, 10, "ls") + daire(x + w * .48, y + 32, 10, "ls")    # dizler
    return g


def dolgu(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#9cc9ff" fill-opacity=".35" stroke="#9cc9ff" stroke-width="2" stroke-dasharray="6 4"/>'


def sekiz(x, y, s=1.0):
    """sekiz şeklinde bağ"""
    return f'<path d="M{x} {y} c{20 * s} {-30 * s} {20 * s} {30 * s} 0 0 c{-20 * s} {-30 * s} {-20 * s} {30 * s} 0 0" style="stroke:#e9f3ff;stroke-width:5;fill:none"/>'.replace("c", " c")


def ayakkabi(x, y, s=1.0):
    """yandan ayakkabı; (x,y) topuk altı"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (yol(f"M{P(0, 0)} L{P(170, 0)} Q{P(186, 24)} {P(150, 40)} L{P(80, 70)} L{P(40, 100)} L{P(0, 100)} Z", "l f")
            + "".join(yol(f"M{P(58 + i * 16, 82 - i * 10)} l{30 * s} {10 * s}", "ls") for i in range(3)))


def kirik_cikik():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · KIRIK, ÇIKIK",
                      boru_uzuv("M40 190 L250 170 L380 240", 34) + daire(400, 252, 20, "l f")
                      + egri_ok("M420 140 Q470 180 430 220", "l") + yasak(430, 180, 64)
                      + t(130, 280, "düzeltme, oturtma", "middle") + t(130, 306, "bulduğun gibi sabitle", "middle", "ts"),
                      "Kırık ya da çıkık yer düzeltilmez, yerine oturtulmaz; bulunduğu gibi sabitlenir")
    c["adim-1"] = svg("ADIM 1 · ÖNCE HAYATİ OLAN",
                      zemin(Z) + yatan_govde(80, Z, .9) + "".join(yol(f"M{40 + i * 14} {Z - 80 - i * 6} q10 16 0 32", "ls") for i in range(3))
                      + kan_yara(380, Z - 14, 1.0) + t(70, 120, "nefes?", "middle") + t(400, 200, "kanama?", "middle"),
                      "Önce nefes alıp almadığına ve ciddi kanama olup olmadığına bakılır")
    c["adim-2"] = svg("ADIM 2 · KIPIRDATMA",
                      zemin(Z) + yatan_govde(80, Z, .9) + ortu(160, Z - 66, 300, 62)
                      + t(300, 110, "bulduğun yerde bırak", "middle") + t(300, 140, "üstünü ört, sıcak tut", "middle", "ts"),
                      "Yaralı bulunduğu yerde bırakılır, üstü örtülüp sıcak tutulur")
    c["adim-3"] = svg("ADIM 3 · TAKILARI ÇIKAR",
                      yuzuklu_el(140, 290, 1.6) + ok(200, 160, 300, 120, "ls")
                      + f'<rect x="320" y="104" width="30" height="12" rx="4" fill="{SARI_D}"/>' + saat(420, 110, 26) + yol("M396 110 h-20 M444 110 h20", "l")
                      + t(430, 210, "şişince çıkmaz", "middle"),
                      "Yüzük, saat ve bilezik şişme başlamadan çıkarılır")
    c["adim-4"] = svg("ADIM 4 · AÇIK YARAYI ÖRT",
                      kol(40, 250) + kemik(250, 206, 1.0) + kan_yara(240, 214, .6) + film(196, 140, 120, 96)
                      + egri_ok("M420 120 Q360 120 320 170", "ls") + yasak(380, 140, 40)
                      + t(300, 300, "temiz bezle ört · içeri itme, üstüne bastırma", "middle", "ts"),
                      "Açık yara temiz bezle örtülür; dışarı çıkan kemik içeri itilmez, üstüne bastırılmaz")
    c["adim-5"] = svg("ADIM 5 · TESPİT ET",
                      dolgu(54, 226, 330, 12) + tahta(50, 238, 340, 14) + kol(40, 226) + "".join(serit(x, 176, 260) for x in (90, 200, 320))
                      + t(410, 140, "eklemden ekleme", "middle") + t(410, 300, "parmaklar açıkta, sıkma", "middle", "ts")
                      + t(140, 120, "tahta, karton, gazete", "middle", "ts"),
                      "Kırık, altındaki ve üstündeki eklemi içine alan sert bir malzemeyle, dolgu konarak, sıkmadan sabitlenir")
    c["adim-6"] = svg("ADIM 6 · DOLAŞIMA BAK",
                      el(180, 300, 1.8) + ok(180, 60, 180, 100, "l") + saat(430, 120, 40) + t(430, 200, "2 saniyede", "middle", "ts")
                      + t(430, 226, "pembeleşmeli", "middle") + t(430, 290, "soğuk, mor: gevşet, 112", "middle", "ts"),
                      "Parmak ucuna bastırılır, bırakınca 2 saniyede pembeleşmeli; soğuk ya da morsa bağ gevşetilip 112 aranır")
    c["adim-7"] = svg("ADIM 7 · SOĞUK, 112",
                      kol(40, 250) + buz(230, 160, .8) + film(214, 150, 110, 70) + saat(420, 100, 36, (0, -.6), (0, 1))
                      + t(420, 166, "en fazla 20 dk", "middle", "ts") + telefon(530, 300, 1.0, "112")
                      + t(270, 300, "buzu beze sar", "middle", "ts"),
                      "Beze sarılı buz en fazla 20 dakika tutulur, 112 aranır")
    c["kol-askisi-1"] = svg("ASKI 1 · ÜÇGEN KATLA",
                      kutu(60, 90, 160, 160, 4) + yol("M60 90 L220 250", "k") + ok(250, 170, 330, 170)
                      + f'<polygon points="360,90 540,250 360,250" fill="{SARI_D}" fill-opacity=".4" stroke="{SARI_D}" stroke-width="2.5"/>'
                      + t(300, 310, "eşarp, tişört ya da havlu", "middle", "ts"),
                      "Üçgen sargı yoksa eşarp, tişört ya da havlu üçgen katlanır")
    c["kol-askisi-2"] = svg("ASKI 2 · KOLUN ALTINA",
                      govde_on(300, 80, .85) + aski_ucgen(300, 80, .85, acik=True) + bukuk_kol(300, 80, .85)
                      + cizgi(212, 226, 130, 302, "ls") + t(130, 324, "sivri uç dirsekte", "middle", "ts"),
                      "Kol dirsekten bükülür, üçgen kolun altına konur; sivri ucu dirsek tarafında")
    c["kol-askisi-3"] = svg("ASKI 3 · BOYUNDA DÜĞÜMLE",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85)
                      + etiket(266, 85, 140, 50, "düğüm", True, "ts") + etiket(334, 185, 420, 280, "parmaklar görünsün", False, "ts"),
                      "Askının iki ucu boyunda düğümlenir, parmaklar açıkta kalır")
    c["kol-askisi-4"] = svg("ASKI 4 · GÖVDEYE BAĞLA",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85)
                      + f'<rect x="226" y="190" width="148" height="28" rx="6" fill="#e9f3ff" fill-opacity=".4" class="ls"/>'
                      + t(500, 250, "sallanmasın", "middle", "ts"),
                      "Askıdaki kol geniş bir bezle gövdeye bağlanır")
    c["bacakta-1"] = svg("BACAK 1 · ARAYA DOLGU",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + etiket(260, 190, 300, 300, "battaniye, giysi", False, "ts"),
                      "İki bacağın arasına battaniye ya da katlanmış giysi konur")
    c["bacakta-2"] = svg("BACAK 2 · ŞERİTLERİ GEÇİR",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + "".join(serit(x, 120, 260) for x in (262, 450))
                      + ok(262, 80, 262, 112, "ls") + ok(450, 80, 450, 112, "ls")
                      + t(360, 300, "kaldırmadan, diz ve bilek altından", "middle", "ts"),
                      "Şeritler bacak kaldırılmadan diz ve bileğin altındaki boşluktan geçirilir")
    c["bacakta-3"] = svg("BACAK 3 · TAHTA",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + dolgu(30, 122, 460, 14) + tahta(20, 102, 480, 18)
                      + t(260, 80, "dış yana · yoksa sağlam bacak destek", "middle", "ts"),
                      "Dolgulu tahta bacağın dış yanına konur; yoksa sağlam bacak destek olur")
    c["bacakta-4"] = svg("BACAK 4 · BAĞLA",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + dolgu(30, 122, 460, 14) + tahta(20, 102, 480, 18)
                      + "".join(serit(x, 98, 260) + daire(x, 108, 7, "l f") for x in (110, 210, 330, 430))
                      + sekiz(510, 190, 1.2) + t(300, 300, "ayaklardan başla, düğümler tahtada", "middle", "ts"),
                      "Ayaklardan başlanarak bağlanır, düğümler tahtanın üstünde, bilekler sekiz şeklinde")
    c["bacakta-5"] = svg("BACAK 5 · AYAKKABI",
                      ayakkabi(120, 250, 1.6) + egri_ok("M300 90 q30 -20 60 0", "ls")
                      + t(460, 160, "çıkarma", "middle") + t(460, 196, "bağcığı gevşet", "middle", "ts"),
                      "Ayak bileği yaralıysa ayakkabı çıkarılmaz, bağcıkları gevşetilir")
    c["cikikta"] = svg("ÇIKIKTA",
                      govde_on(220, 70, .9) + bukuk_kol(220, 70, .9) + aski_ucgen(220, 70, .9)
                      + t(470, 130, "bulduğun gibi", "middle", "ts") + t(470, 154, "sabitle", "middle")
                      + t(470, 220, "yerine oturtma", "middle", "ts"),
                      "Çıkık eklem bulunduğu gibi sabitlenir, omuz çıkığında kol askıya alınır, yerine oturtulmaz")
    c["kendine"] = svg("KENDİNE",
                      govde_on(200, 70, .9) + bukuk_kol(200, 70, .9) + aski_ucgen(200, 70, .9)
                      + t(450, 110, "havlu ya da tişörtle", "middle", "ts") + t(450, 134, "askı yap", "middle")
                      + t(450, 200, "bacaksa basma", "middle", "ts") + t(450, 224, "araç kullanma", "middle", "ts"),
                      "Kendi kolunu havlu ya da tişörtle askıya al; bacaksa basma, araç kullanma")
    k, ko, kk, kb = ayakta_kisi(110, Z, 1.0, egim=-24)
    c["baskasina"] = svg("BAŞKASINA",
                      zemin(Z) + yatan_govde(200, Z, .8) + k + hy_kol(ko, (ko[0] + 50, ko[1] + 60), (196, Z - 40))
                      + ok(330, 140, 230, 140, "l") + t(400, 110, "tehlike varsa", "middle", "ts") + t(400, 170, "omuzlarından sürükle", "middle", "ts"),
                      "Kalça ya da uyluk yaralısı ancak tehlike varsa, giysisinin omuzlarından tutularak sürüklenir")
    return c


def ust_kisi(uzak_kol, yakin_kol, uzak_bacak, yakin_bacak, bas=(90, 170), govde=(118, 132, 176, 76)):
    """üstten sırt üstü (ya da yan) yatan kişi: baş solda, sen alttasın (yakın taraf).
    kollar ve bacaklar: orta çizgi nokta listeleri"""
    p = lambda pts: "M" + " L".join(f"{a} {b}" for a, b in pts)
    g = "".join(boru_uzuv(p(u), 26) for u in (uzak_bacak, yakin_bacak))
    g += kutu(*govde, 30)
    g += "".join(boru_uzuv(p(u), 22) for u in (uzak_kol, yakin_kol))
    g += daire(bas[0], bas[1], 26, "l f")
    return g


UZ_KOL = [(140, 140), (210, 124), (280, 120)]
YK_KOL = [(140, 200), (210, 216), (280, 220)]
UZ_BCK = [(290, 152), (380, 150), (470, 150)]
YK_BCK = [(290, 188), (380, 190), (470, 190)]
UZ_KOL_GOGUS = [(140, 140), (205, 166), (150, 196)]
UZ_BCK_KIVRIK = [(290, 152), (372, 108), (420, 158)]
YK_KOL_YUKARI = [(140, 200), (80, 214), (20, 214)]


def sen_isareti(x=300, y=312):
    return t(x, y, "▲ sen buradasın, diz çök", "middle", "ts")


def yan_yatis_ust(x=0, y=0, s=1.0):
    """üstten yan yatış pozisyonu (yüzü alta, sana dönük)"""
    g = (boru_uzuv(f"M{290} {170} L{380} {168} L{470} {184}", 26)                 # alttaki bacak, hafif bükük
         + boru_uzuv(f"M{290} {182} L{360} {240} L{440} {226}", 26)                # üstteki bacak, öne destek
         + boru_uzuv("M140 186 L80 200 L20 200", 22)                               # uzatılmış alt kol
         + kutu(118, 146, 176, 50, 24)
         + boru_uzuv("M160 150 L210 196 L150 214", 22)                             # üst kol
         + daire(92, 188, 26, "l f"))
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>' if (x or y or s != 1.0) else g


def yan_govde(x, y, s=1.0, ayak_yukari=False):
    """yandan sırt üstü yatan kişi; ayak_yukari: bacaklar bir kutu üstünde"""
    g = yatan_govde(x, y, s)
    if ayak_yukari:
        g = (daire(x, y - 28 * s, 26 * s, "l f")
             + yol(f"M{x + 26 * s} {y - 12 * s} L{x + 34 * s} {y - 4 * s} L{x + 240 * s} {y - 4 * s} Q{x + 250 * s} {y - 30 * s} {x + 240 * s} {y - 50 * s} "
                   f"L{x + 120 * s} {y - 56 * s} Q{x + 60 * s} {y - 58 * s} {x + 40 * s} {y - 40 * s} Z", "l f")
             + yol(f"M{x + 240 * s} {y - 8 * s} L{x + 420 * s} {y - 70 * s} M{x + 240 * s} {y - 40 * s} L{x + 420 * s} {y - 96 * s}", "l"))
    return g


def seker_kup(x, y, s=1.0):
    return "".join(kutu(x + dx * s, y + dy * s, 30 * s, 30 * s, 4, "ls f") for dx, dy in ((0, 0), (34, 0), (17, -32)))


def bilinc_kaybi():
    c = {}
    Z = 290
    ust = lambda uk=UZ_KOL, yk=YK_KOL, ub=UZ_BCK, yb=YK_BCK: ust_kisi(uk, yk, ub, yb)
    c["uyari"] = svg("UYARI · BİLİNÇ KAYBI",
                      cizgi(W / 2, 30, W / 2, H - 50, "k")
                      + zemin(250, 20, 280) + yatan_govde(40, 250, .55) + carpi(150, 70, 18)
                      + t(150, 300, "sırt üstü: dil, kusmuk tıkar", "middle", "ts")
                      + f'<g transform="translate(330 70) scale(.42)">{yan_yatis_ust()}</g>' + tik(450, 60)
                      + t(450, 300, "nefes alıyorsa: yan yatır", "middle", "ts"),
                      "Cevap vermeyen ama nefes alan kişi yan yatırılır; sırt üstü kalırsa nefes yolu tıkanabilir")
    c["adim-1"] = svg("ADIM 1 · SESLEN",
                      zemin(Z) + yatan_govde(250, Z, .7) + el(320, Z - 34, .5)
                      + kutu(200, 60, 190, 46, 14) + t(295, 90, "İyi misin?", "middle")
                      + telefon(90, 270, 1.0, "112") + t(90, 110, "cevap yoksa", "middle", "ts"),
                      "Omzuna dokunup seslenilir; cevap vermiyorsa 112 aranır")
    c["adim-2"] = svg("ADIM 2 · NEFESİNE BAK",
                      zemin(Z) + bas_profil(170, Z, 1.0) + "".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ls") for i in range(3))
                      + t(460, 110, "normal nefes?", "middle") + t(460, 160, "yok ya da hırıltılı:", "middle", "ts")
                      + t(460, 186, "kalp masajı", "middle"),
                      "Normal nefes alıp almadığına bakılır; yoksa ya da hırıltılıysa kalp masajı")
    c["adim-3"] = svg("ADIM 3 · KAZADAYSA KIPIRDATMA",
                      zemin(Z) + yatan_govde(80, Z, .9) + egri_ok("M200 150 Q260 100 320 150", "l") + yasak(260, 130, 50)
                      + t(470, 100, "düştü, çarptı:", "middle", "ts") + t(470, 130, "bulduğun gibi", "middle"),
                      "Düşme ya da kaza sonrası nefes alan kişi kıpırdatılmaz")
    c["adim-4"] = svg("ADIM 4 · YAN YATIR",
                      yan_yatis_ust() + t(470, 90, "nefes alıyorsa", "middle", "ts") + sen_isareti(),
                      "Nefes alan kişi yan yatırılır")
    c["adim-5"] = svg("ADIM 5 · GEVŞET",
                      ust() + kutu(276, 138, 16, 64, 3, "ls") + f'<rect x="276" y="138" width="16" height="64" fill="{SARI_D}" fill-opacity=".6"/>'
                      + gozluk(470, 100, 1.2) + ok(400, 100, 440, 100, "ls")
                      + t(300, 312, "yaka, kemer; gözlüğü çıkar", "middle", "ts"),
                      "Sıkan yaka ve kemer gevşetilir, gözlük çıkarılır")
    c["adim-6"] = svg("ADIM 6 · SICAK TUT",
                      zemin(Z) + yatan_govde(60, Z, .9) + ortu(120, Z - 66, 300, 62) + kisi(520, Z, 1.0)
                      + t(300, 110, "üstünü ört, yanından ayrılma", "middle", "ts"),
                      "Üstü örtülüp sıcak tutulur, yanından ayrılınmaz")
    c["adim-7"] = svg("ADIM 7 · NEFESİ İZLE",
                      saat(140, 150, 56, (.5, -.5), (0, -1)) + "".join(yol(f"M{260 + i * 20} {120 - i * 6} q14 30 0 60", "ls") for i in range(3))
                      + t(450, 130, "birkaç dakikada bir", "middle", "ts") + t(450, 190, "durursa:", "middle", "ts")
                      + t(450, 222, "kalp masajı", "middle"),
                      "Birkaç dakikada bir nefese bakılır; durursa sırt üstü çevrilip kalp masajına başlanır")
    c["yan-yatirma-1"] = svg("YAN 1 · DİZ ÇÖK",
                      ust() + f'<path d="M80 272 H520" style="stroke:{SARI_D};stroke-width:4;stroke-dasharray:10 8"/>' + sen_isareti(),
                      "Çevrileceği tarafa, yaralının yanına diz çökülür")
    c["yan-yatirma-2"] = svg("YAN 2 · UZAK EL OMUZA",
                      ust(uk=UZ_KOL_GOGUS) + egri_ok("M290 112 Q250 150 215 180", "ls") + sen_isareti()
                      + t(480, 80, "uzak eli yakın omuza", "middle", "ts"),
                      "Uzaktaki kol göğsün üstünden getirilip eli yakın omzun üstüne konur")
    c["yan-yatirma-3"] = svg("YAN 3 · UZAK DİZ",
                      ust(uk=UZ_KOL_GOGUS, ub=UZ_BCK_KIVRIK) + sen_isareti() + t(470, 80, "dik açıyla kıvır", "middle", "ts"),
                      "Uzaktaki bacak dizden dik açıyla kıvrılır")
    c["yan-yatirma-4"] = svg("YAN 4 · YAKIN KOL YUKARI",
                      ust(uk=UZ_KOL_GOGUS, ub=UZ_BCK_KIVRIK, yk=YK_KOL_YUKARI) + egri_ok("M230 260 Q120 270 60 236", "ls") + sen_isareti()
                      + t(470, 80, "baş hizasına uzat", "middle", "ts"),
                      "Yakın kol omuzdan yukarı, baş hizasına uzatılır")
    c["yan-yatirma-5"] = svg("YAN 5 · TEK HAMLEDE ÇEVİR",
                      ust(uk=UZ_KOL_GOGUS, ub=UZ_BCK_KIVRIK, yk=YK_KOL_YUKARI) + daire(150, 126, 9, "l f") + daire(300, 140, 9, "l f")
                      + egri_ok("M150 100 Q120 60 70 60", "ls").replace("", "") + egri_ok("M520 70 Q560 170 520 260", "l")
                      + t(470, 60, "omuz + kalça", "middle", "ts") + sen_isareti(),
                      "Uzaktaki omuz ve kalçadan tutulup tek hamlede kendine doğru çevrilir")
    c["yan-yatirma-6"] = svg("YAN 6 · BACAKLAR DESTEK",
                      yan_yatis_ust() + etiket(380, 238, 470, 290, "üst bacak öne", False, "ts") + etiket(430, 172, 400, 96, "alt bacak hafif bükük", True, "ts"),
                      "Üstteki bacak kalça ve dizden bükülüp öne destek olur, alttaki hafif bükülü kalır")
    c["yan-yatirma-7"] = svg("YAN 7 · BAŞ KOLUN ÜSTÜNDE",
                      yan_yatis_ust() + etiket(80, 202, 120, 290, "ağzı aşağıda", False, "ts") + egri_ok("M60 240 q4 30 -10 50", "su")
                      + t(470, 80, "kusarsa akıp gitsin", "middle", "ts"),
                      "Baş uzatılan kolun üstüne konur, yüzü hafif yere dönük, ağzı aşağıda")
    c["boyun-ya-da-sirt-yaralanmasi-olabilirse"] = svg("BOYUN, SIRT",
                      ust() + f'<path d="M40 170 H520" style="stroke:{SARI_D};stroke-width:3;stroke-dasharray:8 6"/>'
                      + el(40, 120, .55) + el(40, 220, .55, True)
                      + t(300, 60, "bulduğun gibi bırak", "middle") + t(300, 312, "kusarsa baş, boyun, gövde tek parça çevir", "middle", "ts"),
                      "Boyun ya da sırt yaralanması şüphesinde kıpırdatılmaz; kusarsa baş, boyun ve gövde tek parça çevrilir")
    c["bayilmada"] = svg("BAYILMADA",
                      zemin(Z) + yan_govde(60, Z, .9, ayak_yukari=True) + kutu(410, Z - 70, 110, 70, 6)
                      + ok(560, Z, 560, Z - 70, "ls", iki=True) + t(575, Z - 80, "30 cm", "end", "ts")
                      + t(260, 110, "sırt üstü, ayaklar yukarı", "middle"),
                      "Bayılan kişi sırt üstü yatırılıp ayakları 30 cm kaldırılır")
    c["seker-hastasiysa"] = svg("ŞEKER HASTASIYSA",
                      seker_kup(80, 160, 1.4) + bardak(250, 250, 1.1) + saat(440, 130, 40) + t(440, 200, "15 dk", "middle", "tb")
                      + t(300, 300, "uyanık ve yutabiliyorsa · bilinci kapalıysa ağzına hiçbir şey", "middle", "ts"),
                      "Uyanık ve yutabilen şeker hastasına şeker ya da şekerli içecek verilir; 15 dakikada düzelmezse tekrarlanır")
    c["nobet-sara-geciriyorsa"] = svg("NÖBET",
                      zemin(Z) + kutu(30, Z - 22, 90, 22, 10) + yatan_govde(60, Z - 6, .9)
                      + "".join(yol(f"M{180 + i * 60} {Z - 90} l8 -12 l8 12", "ls") for i in range(4))
                      + el(470, 170, .7) + yasak(480, 130, 52)
                      + t(150, 100, "başının altına yumuşak", "middle", "ts") + t(480, 230, "tutma, ağzına sokma", "middle", "ts"),
                      "Nöbette başın altına yumuşak bir şey konur; kişi tutulmaz, ağzına bir şey sokulmaz")
    c["kendine"] = svg("KENDİNE",
                      zemin(Z) + kutu(150, Z - 70, 90, 70, 6)
                      + yol(f"M200 {Z - 70} L290 {Z - 110} L280 {Z - 20} L300 {Z}", "l")                       # uyluk, kaval
                      + yol(f"M200 {Z - 70} Q230 {Z - 160} 290 {Z - 150}", "l") + daire(296, Z - 124, 18, "l f")   # öne eğik gövde, baş dizlerde
                      + yol(f"M240 {Z - 140} L300 {Z - 90}", "l")
                      + t(470, 110, "başın dönüyorsa", "middle", "ts") + t(470, 140, "uzan ya da otur,", "middle", "ts")
                      + t(470, 170, "başını dizlere eğ", "middle"),
                      "Bayılacak gibiysen uzan ya da otur, başını dizlerinin arasına eğ")
    c["baskasina"] = svg("BAŞKASINA",
                      f'<g transform="translate(0 20) scale(.8)">{yan_yatis_ust()}</g>' + saat(480, 110, 40) + t(480, 190, "30 dk", "middle", "tb")
                      + t(480, 230, "öbür yana çevir", "middle", "ts"),
                      "Yan yatış 30 dakikadan uzun sürerse öbür yana çevrilir")
    return c


def beton_blok(x, y, w, h):
    """taranmış beton blok; (x,y) sol üst"""
    tarama = "".join(cizgi(x + i, y + h, x + i + h, y, "ls") for i in range(-int(h) + 14, int(w), 22))
    return (f'<clipPath id="bb{x}{y}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            + kutu(x, y, w, h, 3) + f'<g clip-path="url(#bb{x}{y})" opacity=".55">{tarama}</g>' + kutu(x, y, w, h, 3, "l"))


def ezik_sahne(Z=290, kalkik=False):
    """yerde yatan, bacakları beton blok altında kalan kişi"""
    g = zemin(Z) + yatan_govde(60, Z, .9)
    g += beton_blok(310, Z - 110 if kalkik else Z - 54, 150, 52)
    return g


def kalp_sekil(x, y, s=1.0):
    return yol(f"M{x} {y + 30 * s} C{x - 40 * s} {y} {x - 30 * s} {y - 26 * s} {x} {y - 10 * s} "
               f"C{x + 30 * s} {y - 26 * s} {x + 40 * s} {y} {x} {y + 30 * s} Z", "l f")


def bobrek(x, y, s=1.0):
    return yol(f"M{x} {y - 26 * s} C{x + 30 * s} {y - 30 * s} {x + 30 * s} {y + 30 * s} {x} {y + 26 * s} "
               f"C{x - 16 * s} {y + 22 * s} {x - 6 * s} {y + 6 * s} {x - 10 * s} {y} C{x - 6 * s} {y - 6 * s} {x - 16 * s} {y - 22 * s} {x} {y - 26 * s} Z", "l f")


def idrar_bardak(x, y, renk, s=1.0):
    return (f'<path d="M{x - 25 * s} {y - 56 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 25 * s} {y - 56 * s} Z" fill="{renk}" fill-opacity=".8"/>'
            + yol(f"M{x - 28 * s} {y - 80 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 28 * s} {y - 80 * s}", "l"))


def ezilme():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · EZİLME",
                      ezik_sahne(Z) + t(300, 90, "ağrısı olmayabilir,", "middle", "ts") + t(300, 118, "yine de hastaneye", "middle")
                      + t(300, 150, "ezilmeye turnike yok", "middle", "ts"),
                      "Ezilen kişinin ağrısı olmayabilir; yine de hastaneye ulaştırılır, ezilmeye turnike bağlanmaz")
    c["adim-1"] = svg("ADIM 1 · ÖNCE GÜVENLİK",
                      zemin(Z) + bina(60, Z, 160, 220, hasar=True) + kivilcim(280, 240, 1.2) + duman(330, 250, 3, 24, 80)
                      + t(490, 110, "yıkılma, gaz,", "middle", "ts") + t(490, 136, "kablo varsa", "middle", "ts") + t(490, 170, "yaklaşma", "middle"),
                      "Yıkılma, gaz kokusu ya da kopuk kablo varsa yaklaşılmaz")
    c["adim-2"] = svg("ADIM 2 · 112",
                      telefon(200, 280, 1.4, "112") + t(420, 140, "yerini söyle,", "middle", "ts") + t(420, 170, "kaç kişi sıkıştı", "middle"),
                      "112 aranır; yer ve sıkışan kişi sayısı söylenir")
    c["adim-3"] = svg("ADIM 3 · NEFESİNE BAK",
                      zemin(Z) + bas_profil(170, Z, 1.0) + "".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ls") for i in range(3))
                      + t(460, 120, "nefes yoksa", "middle", "ts") + t(460, 156, "kalp masajı", "middle"),
                      "Bilincine ve nefesine bakılır; nefes yoksa kalp masajı")
    c["adim-4"] = svg("ADIM 4 · YÜKÜ KALDIR",
                      ezik_sahne(Z, kalkik=True) + ok(385, 170, 385, 100, "l") + ok(440, 170, 440, 100, "l")
                      + t(160, 90, "güvenliyse, hemen", "middle") + t(160, 120, "göğüs, karın: hiç bekleme", "middle", "ts"),
                      "Güvenliyse yük olabildiğince çabuk kaldırılır")
    c["adim-5"] = svg("ADIM 5 · KANAMAYA BASTIR",
                      kol(40, 250) + kan_yara(330, 222) + ped(285, 190, 90, 26) + bastiran_el(330, 188, 1.0)
                      + t(150, 110, "temiz bezle bastır", "middle", "ts") + t(390, 300, "turnike: yalnız durmayan kanamada", "middle", "ts"),
                      "Kanayan yere temiz bezle bastırılır; turnike yalnızca durmayan, hayatı tehdit eden kanamada")
    c["adim-6"] = svg("ADIM 6 · KIPIRDATMA, ÖRT",
                      zemin(Z) + yatan_govde(60, Z, .9) + ortu(110, Z - 66, 190, 62) + egri_ok("M360 200 Q400 160 440 200", "l") + yasak(400, 190, 44)
                      + t(300, 100, "ezilen bacağı oynatma, sıcak tut", "middle", "ts"),
                      "Ezilen kol ya da bacak kıpırdatılmaz, yaralı örtülüp sıcak tutulur")
    c["adim-7"] = svg("ADIM 7 · HASTANEYE",
                      zemin(Z) + kisi(150, Z, 1.2) + tik(150, 60)
                      + kutu(340, 110, 160, 190, 8) + kutu(400, 230, 40, 70, 2) + cizgi(420, 140, 420, 196, "y") + cizgi(392, 168, 448, 168, "y")
                      + t(300, 330, "iyi görünse de mutlaka", "middle", "ts"),
                      "Ezilen kişi iyi görünse de mutlaka hastaneye ulaştırılır")
    c["bilmen-gereken"] = svg("BİLMEN GEREKEN",
                      zemin(Z, 20, 300) + yol(f"M40 {Z - 8} L260 {Z - 8} L260 {Z - 34} L40 {Z - 34} Z", "l f") + beton_blok(110, Z - 90, 110, 56)
                      + egri_ok(f"M240 {Z - 60} Q320 140 380 120", "k") + egri_ok(f"M240 {Z - 40} Q340 220 420 230", "k")
                      + kalp_sekil(440, 110, 1.2) + bobrek(470, 230, 1.2)
                      + t(150, 80, "yük kalkınca", "middle", "ts") + t(150, 106, "kana karışır", "middle", "ts"),
                      "Sıkışan kasta biriken zararlı maddeler yük kalkınca kana karışıp kalbi ve böbreği bozabilir")
    c["kendine"] = svg("KENDİNE",
                      idrar_bardak(160, 260, "#f6e27a", 1.4) + tik(160, 90)
                      + idrar_bardak(360, 260, "#8a4a1c", 1.4) + carpi(360, 90, 18)
                      + t(160, 316, "normal", "middle", "ts") + t(360, 316, "az, koyu (çay rengi)", "middle", "ts")
                      + t(520, 170, "sağlık", "middle", "ts") + t(520, 194, "ekibine", "middle", "ts") + t(520, 218, "söyle", "middle"),
                      "İdrar azaldıysa ya da çay rengine döndüyse hemen sağlık ekibine söylenir")
    tek = beton_blok(30, 210, 170, 70) + kisi(250, 290, .9, "yan") + zemin(290, 20, 280)
    cok = (zemin(290, 320, 580) + beton_blok(340, 104, 220, 40)
           + "".join(kisi(x, 290, .9, "yukari") for x in (370, 450, 530)))
    c["baskasina"] = svg("BAŞKASINA",
                      iki_panel(tek, cok) + t(150, 320, "tek başına zorlama", "middle", "ts") + t(450, 320, "yardım çağır", "middle", "ts"),
                      "Tek başına kaldırılamayacak yük zorlanmaz, yardım çağrılır")
    return c


SOGUK_M = "#9cc9ff"


def titreme(x, y, h=120):
    """bedenin iki yanında titreme çizgileri; (x,y) göğüs ortası"""
    return "".join(yol(f"M{x + d} {y - h / 2} l6 10 l-6 10 l6 10 l-6 10 l6 10", "ls") for d in (-44, 40))


def cikolata(x, y, w=80, h=46):
    return kutu(x, y, w, h, 4) + "".join(cizgi(x + i, y, x + i, y + h, "ls") for i in range(20, w, 20)) + cizgi(x, y + h / 2, x + w, y + h / 2, "ls")


def koltuk_alti_kisi(x, y, s=1.0):
    """önden ayakta kişi, elleri koltuk altlarında (kollar göğüste çaprazlanmış)"""
    h = lambda v: y - v * s
    return (daire(x, h(146), 14 * s, "l f") + cizgi(x, h(132), x, h(68))
            + yol(f"M{x - 20 * s} {y} L{x} {h(68)} L{x + 20 * s} {y}")
            + yol(f"M{x - 18 * s} {h(118)} L{x + 10 * s} {h(98)} L{x + 22 * s} {h(112)}")
            + yol(f"M{x + 18 * s} {h(118)} L{x - 10 * s} {h(100)} L{x - 22 * s} {h(112)}"))


def donuk_el(x, y, s=1.0, kabarcik=False):
    """parmak uçları donmuş (açık mavi) el; (x,y) bilek"""
    uc = "".join(f'<ellipse cx="{x + dx * s:.1f}" cy="{y - dy * s:.1f}" rx="{7 * s:.1f}" ry="{11 * s:.1f}" fill="{SOGUK_M}" fill-opacity=".75"/>'
                 for dx, dy in ((-20, 84), (-1, 94), (18, 88), (35, 76)))
    g = el(x, y, s) + uc
    if kabarcik:
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y - dy * s}" r="{4 * s}" fill="#e9f3ff" fill-opacity=".8"/>' for dx, dy in ((-2, 60), (14, 54)))
    return g


def hipotermi():
    c = {}
    Z = 290
    tk, to, tkk, tb = ayakta_kisi(150, Z, 1.0)
    c["uyari"] = svg("UYARI · HİPOTERMİ",
                      zemin(Z) + tk + titreme(150, 160) + _kar_tanesi(60, 70, 18) + _kar_tanesi(250, 50, 14)
                      + t(150, 330, "titreme, peltek konuşma, uyku", "middle", "ts")
                      + alev(450, 250, 1.0) + yasak(450, 210, 64) + t(450, 120, "yavaşça ısıt", "middle"),
                      "Durmayan titreme, peltek konuşma ve uyku hali hipotermi belirtisidir; kişi yavaşça ısıtılır")
    c["adim-1"] = svg("ADIM 1 · 112",
                      telefon(200, 280, 1.4, "112") + _kar_tanesi(420, 140, 30) + t(420, 230, "üşüyen kişi:", "middle", "ts") + t(420, 260, "hemen ara", "middle"),
                      "112 aranır")
    c["adim-2"] = svg("ADIM 2 · SOĞUKTAN ÇIKAR",
                      zemin(Z) + ruzgar(30, (90, 130), "") + yatan_govde(40, Z, .55) + ok(285, 200, 372, 200)
                      + ev(470, Z, 150, 130) + t(470, 52, "içeri, rüzgârsız", "middle", "ts")
                      + t(150, 330, "çok üşüdüyse yürütme, nazikçe taşı", "middle", "ts"),
                      "Kişi içeri ya da rüzgâr almayan yere götürülür; çok üşümüşse yürütülmez, nazikçe taşınır")
    c["adim-3"] = svg("ADIM 3 · YERDEN AYIR",
                      zemin(Z) + ortu(50, Z - 22, 440, 22) + yatan_govde(80, Z - 22, .9)
                      + etiket(470, Z - 12, 520, 200, "battaniye, mont, karton", True, "ts"),
                      "Kişinin altına battaniye, mont ya da karton serilerek soğuk zeminden ayrılır")
    c["adim-4"] = svg("ADIM 4 · ISLAK GİYSİYİ ÇIKAR",
                      tisort(150, 80, 1.1) + damlalar(110, 250) + damlalar(160, 262) + ok(260, 170, 340, 170) + tisort(450, 80, 1.1) + tik(450, 60)
                      + t(150, 320, "ıslak", "middle", "ts") + t(450, 320, "kuru, bol", "middle", "ts"),
                      "Islak giysi nazikçe çıkarılır, kuru ve bol giysi giydirilir")
    c["adim-5"] = svg("ADIM 5 · BAŞI DAHİL ÖRT",
                      zemin(Z) + yatan_govde(80, Z, .9) + ortu(110, Z - 66, 330, 62)
                      + f'<path d="M80 {Z - 50} A24 24 0 0 1 128 {Z - 50} Z" fill="{SOGUK_M}" fill-opacity=".5" stroke="{SOGUK_M}" stroke-width="2.5"/>'
                      + t(300, 120, "battaniye, uyku tulumu", "middle", "ts") + etiket(104, Z - 68, 160, 160, "başı ve boynu da", False, "ts"),
                      "Battaniye ya da uyku tulumuyla sarılır, baş ve boyun da örtülür")
    c["adim-6"] = svg("ADIM 6 · ILIK, ŞEKERLİ",
                      bardak(170, 270, 1.4) + duman(150, 140, 3, 18, 50) + cikolata(320, 200, 110, 60)
                      + t(300, 90, "uyanık ve yutabiliyorsa", "middle", "ts") + t(300, 320, "alkol yok", "middle", "ts"),
                      "Tamamen uyanık ve yutabiliyorsa ılık, alkolsüz, şekerli içecek ve şekerli yiyecek verilir")
    c["adim-7"] = svg("ADIM 7 · UYANIK TUT",
                      zemin(Z) + yatan_govde(220, Z, .7) + ortu(250, Z - 52, 230, 50) + kisi(110, Z, 1.1, "yan")
                      + kutu(60, 50, 200, 46, 14) + t(160, 80, "konuşmaya devam", "middle", "ts"),
                      "Yanında kalınır, konuşarak uyanık tutulur")
    c["bilinci-kapanirsa"] = svg("BİLİNCİ KAPANIRSA",
                      zemin(Z) + bas_profil(170, Z, 1.0) + f'<g opacity=".45">{"".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ls") for i in range(2))}</g>'
                      + t(450, 100, "nefes yavaş olabilir:", "middle", "ts") + t(450, 130, "dikkatle bak", "middle")
                      + t(450, 200, "yoksa kalp masajı,", "middle", "ts") + t(450, 226, "ölü sanma", "middle"),
                      "Bilinci kapanan kişinin nefesine dikkatle bakılır; yoksa kalp masajı yapılır, ölü sanılmaz")
    c["donmada-1"] = svg("DONMA 1 · SICAK, KURU YER",
                      _kar_tanesi(110, 150, 40) + ok(170, 150, 268, 150) + ev(390, 250, 180, 150)
                      + t(300, 310, "önce hipotermiye bak", "middle", "ts"),
                      "Sıcak ve kuru bir yere alınır, önce hipotermiye bakılır")
    c["donmada-2"] = svg("DONMA 2 · TAKILARI ÇIKAR",
                      donuk_el(160, 300, 1.6) + f'<rect x="{160 - 12 * 1.6:.1f}" y="{300 - 64 * 1.6:.1f}" width="32" height="12" rx="4" fill="{SARI_D}"/>'
                      + ok(250, 170, 340, 130, "ls") + f'<rect x="360" y="112" width="30" height="12" rx="4" fill="{SARI_D}"/>'
                      + t(450, 210, "yüzük, eldiven,", "middle", "ts") + t(450, 236, "ıslak çorap", "middle", "ts"),
                      "Yüzük, eldiven, ıslak çorap ve ayakkabı çıkarılır")
    c["donmada-3"] = svg("DONMA 3 · OVMA, KOLTUK ALTI",
                      zemin(Z) + koltuk_alti_kisi(150, Z, 1.4) + tik(150, 50)
                      + donuk_el(440, 260, 1.0) + yol("M380 160 l30 -10 l-30 -10 M500 160 l-30 -10 l30 -10", "l") + yasak(440, 160, 70)
                      + t(440, 66, "ovma", "middle") + t(150, 330, "ellerini koltuk altına", "middle", "ts"),
                      "Donan yer ovulmaz; eller koltuk altına konarak kendiliğinden ısınması sağlanır")
    c["donmada-4"] = svg("DONMA 4 · ZORLA AÇMA",
                      donuk_el(170, 300, 1.6) + ok(300, 230, 300, 120, "l") + t(310, 110, "yukarı kaldır", "start", "ts")
                      + t(450, 230, "doğal duruşunda", "middle", "ts") + t(450, 260, "zorla açma", "middle"),
                      "El ve ayak doğal duruşunda bırakılır, zorla açılmaz, mümkünse yukarı kaldırılır")
    c["donmada-5"] = svg("DONMA 5 · PATLATMA, ÖRT",
                      donuk_el(200, 300, 1.6, kabarcik=True) + "".join(kutu(200 + dx * 1.6, 300 - 70 * 1.6, 6, 30, 2, "ls") for dx in (-12, 8, 26))
                      + film(150, 170, 140, 130) + t(450, 160, "kabarcığı patlatma", "middle", "ts") + t(450, 196, "temiz, kuru bez", "middle")
                      + t(450, 226, "parmak aralarına da", "middle", "ts"),
                      "Su toplamış yerler patlatılmaz, temiz kuru bezle örtülür, parmak aralarına bez konur")
    c["donmada-6"] = svg("DONMA 6 · YENİDEN DONMASIN",
                      el(180, 300, 1.6) + film(130, 150, 120, 160) + _kar_tanesi(420, 150, 34) + carpi(420, 150, 44)
                      + t(420, 250, "sarılı ve sıcak tut", "middle", "ts") + t(420, 280, "kullanma", "middle"),
                      "Isınan bölge kullanılmaz, yeniden donmasın diye sarılı ve sıcak tutulur")
    c["kendine"] = svg("KENDİNE",
                      zemin(Z) + koltuk_alti_kisi(170, Z, 1.4) + titreme(170, 190, 80)
                      + t(430, 110, "titreme durmuyorsa", "middle", "ts") + t(430, 140, "kuru, rüzgârsız yere", "middle")
                      + t(430, 200, "elleri koltuk altına", "middle", "ts") + t(430, 230, "alkol, sigara yok", "middle", "ts"),
                      "Titremen durmuyorsa kuru, rüzgârsız bir yere geç, ellerini koltuk altına sok")
    c["baskasina"] = svg("BAŞKASINA",
                      zemin(Z) + bebek(100, Z, 1.6) + ortu(130, Z - 78, 160, 74)
                      + t(450, 100, "bebek: soğuk, gevşek,", "middle", "ts") + t(450, 126, "sessiz, emmiyor", "middle", "ts")
                      + t(450, 200, "sarılarak ısıt", "middle") + t(450, 236, "sarsma, nazik ol", "middle", "ts"),
                      "Bebekte hipotermi: soğuk, gevşek, sessiz, emmiyor; vücut ısısıyla sarılarak ısıtılır")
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
    "tamir/gaz-kokusu": gaz_kokusu,
    "tamir/elektrik-salter": elektrik_salter,
    "tamir/su-borusu": su_borusu,
    "tamir/ip-dugum": ip_dugum,
    "tamir/telefon-arac-sarj": telefon_arac_sarj,
    "tamir/lastik-degistirme": lastik_degistirme,
    "tamir/bant-kelepce": bant_kelepce,
    "tamir/kirik-cam": kirik_cam_kart,
    "tamir/cadir-branda": cadir_branda,
    "tamir/hasarli-bina": hasarli_bina,
    "ilk_yardim/ciddi-kanama": ciddi_kanama,
    "ilk_yardim/cpr-yetiskin": cpr_yetiskin,
    "ilk_yardim/cpr-cocuk-bebek": cpr_cocuk_bebek,
    "ilk_yardim/hava-yolu-tikanmasi": hava_yolu_tikanmasi,
    "ilk_yardim/yanik": yanik,
    "ilk_yardim/kirik-cikik": kirik_cikik,
    "ilk_yardim/bilinc-kaybi": bilinc_kaybi,
    "ilk_yardim/ezilme": ezilme,
    "ilk_yardim/hipotermi": hipotermi,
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
    "tamir/gaz-kokusu": lambda: ikon(
        boru_vana(300, 300, 2.3, kapali=True, uzun=120) + koku(110, 250, 2, 36, 170) + koku(440, 250, 2, 36, 170),
        "Gaz vanası kapalı, gaz kokusu"),
    "tamir/elektrik-salter": lambda: ikon(
        pano(250, 360, 1.5) + simsek(500, 70, 1.4), "Sigorta kutusu ve elektrik işareti"),
    "tamir/su-borusu": lambda: ikon(
        patlak_boru(300, 260, 2, uzun=140), "Patlayan su borusu"),
    "tamir/ip-dugum": lambda: ikon(camadan_bitmis(300, 190, 1.1).replace("stroke-width:9", "stroke-width:13").replace("stroke-width:17", "stroke-width:22"), "Camadan bağı"),
    "tamir/telefon-arac-sarj": lambda: ikon(
        araba(30, 370, 1.4) + yol("M340 250 Q400 250 420 200", "l") + kucuk_tel(470, 230, 1.4, pil=.5),
        "Arabadan telefon şarjı"),
    "tamir/lastik-degistirme": lambda: ikon(teker_on(230, 210, 150) + bijon_anahtari(230, 160, 1.3, -25), "Tekerlek ve bijon anahtarı"),
    "tamir/bant-kelepce": lambda: ikon(
        boru_yatay(30, 570, 260, 26) + bant_sarim(170, 260, 260, 26) + kelepce(170, 260, 26) + kelepce(430, 260, 26) + bant_rulo(300, 110, 60),
        "Bant ve kelepçe sarılmış boru"),
    "tamir/kirik-cam": lambda: ikon(cerceve(180, 60, 240, 300) + kirik_cam(180, 60, 240, 300), "Kırık pencere camı"),
    "tamir/cadir-branda": lambda: ikon(branda(110, 80, 380, 260) + yirtik(170, 190, 140) + yama_besgen(360, 140, 90, 110), "Yırtık branda ve yama"),
    "tamir/hasarli-bina": lambda: ikon(zemin(380, 40, 560) + f'<g transform="rotate(6 220 380)">{bina(140, 380, 160, 280, hasar=True)}</g>' + yasak(430, 230, 90), "Hasarlı bina: girme"),
    "ilk_yardim/ciddi-kanama": lambda: ikon(kol(40, 280, 1.35) + kan_yara(400, 246, 1.3) + turnike_bant(300, 208, 286), "Kolda kanama ve turnike"),
    "ilk_yardim/cpr-yetiskin": lambda: ikon(zemin(360, 30, 570) + basan(192, 292, 360, 1.25) + yatan_govde(80, 360, 1.25) + kutu(172, 279.5, 40, 15, 4, "l f"), "Kalp masajı"),
    "ilk_yardim/cpr-cocuk-bebek": lambda: ikon(zemin(330, 40, 560) + bebek(150, 330, 2.6) + iki_parmak(301, 242, 1.4), "Bebeğe kalp masajı"),
    "ilk_yardim/hava-yolu-tikanmasi": lambda: ikon(zemin(330, 40, 560) + (lambda k: k[0] + bogaz_eller(k[1], k[3], 1.3))(ayakta_kisi(300, 330, 1.3, egim=14)), "Boğulma: eller boğazda"),
    "ilk_yardim/yanik": lambda: ikon(kol(-40, 300, 1.3) + yanik_iz(380, 268, 1.6) + musluk(300, 90, 1.4), "Yanık kol musluk altında"),
    "ilk_yardim/kirik-cikik": lambda: ikon(govde_on(300, 80, 1.1) + bukuk_kol(300, 80, 1.1) + aski_ucgen(300, 80, 1.1), "Kol askısı"),
    "ilk_yardim/bilinc-kaybi": lambda: ikon(f'<g transform="translate(20 40) scale(1.0)">{yan_yatis_ust()}</g>', "Yan yatış pozisyonu"),
    "ilk_yardim/ezilme": lambda: ikon(zemin(320, 40, 560) + yatan_govde(60, 320, 1.0) + beton_blok(330, 250, 170, 66), "Beton altında kalan bacak"),
    "ilk_yardim/hipotermi": lambda: ikon(zemin(330, 40, 560) + ayakta_kisi(300, 330, 1.4)[0] + titreme(300, 160, 150) + _kar_tanesi(120, 80, 30) + _kar_tanesi(480, 110, 24), "Soğukta titreyen kişi"),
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
