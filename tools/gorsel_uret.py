"""Kart çizimlerini (düz renkli, kalın konturlu SVG) üretir.

Çalıştırma (kök klasörden):  python3 tools/gorsel_uret.py
Çıktı: content/kartlar/<kategori>/gorseller/<kart>/<anahtar>.svg

Anahtarlar:
  uyari                 → kartın uyarı kutusu
  adim-N                → "Hemen yap" bölümünün N. adımı
  <bolum>-N             → başka numaralı bölümün N. adımı (ör. kaynatamiyorsan-camasir-suyuyla-2)
  <bolum>               → madde işaretli bölümün tek çizimi (ör. disaridaysan)
<bolum>, bölüm başlığının küçük harfli, Türkçe karaktersiz, tireli halidir
(basit moddaki slug() ile aynı kural).

Görsel dil (bütün çizimlerde aynı):
  zemin rengi = bölüm (ilk yardım kırmızı, hayatta kalma yeşil, tamir sarı), uyarı ekranı hep kırmızı
  mavi ok = hareket · kırmızı halka/çarpı = yapma · yeşil tik = doğru · koyu iki uçlu çizgi = ölçü
  yardım eden yeşil, yaralı (kendine kartlarında sen) gri giyer
Çizimin içine yalnızca ölçü, süre ve ayırt edici ad yazılır; kart metni tekrarlanmaz.

Yardımcı dosyalar: gorsel_ozel.py (elle kurulmuş sahneler), kadraj.json (sahneyi çerçeveye
oturtan ölçek ve kaydırma; kaydı olmayan çizim 1:1 basılır).

Kural: çizim yalnızca kartta yazanı gösterir; kartta olmayan bir yöntem çizilmez.
Kart metni değişirse ilgili çizim de gözden geçirilmeli.
"""
from __future__ import annotations

import json
from pathlib import Path

from gorsel_ozel import S as OZEL

KOK = Path(__file__).resolve().parent.parent / "content" / "kartlar"
W, H = 600, 340          # sahne alanı
HT = 420                 # toplam yükseklik
UST = 42                 # sahne bu kadar aşağı kaydırılır (üstte boşluk)

# ------------------------------------------------------------------ renkler
INK = "#14212b"                                   # kalın kontur ve yazı
TEN, TEN2, SAC = "#eeb084", "#d98f60", "#4a2c1c"  # ten, ten gölgesi, saç
YARDIM, YARALI = "#12806f", "#8fa1b3"             # yardım eden hep yeşil, yaralı hep gri giyer
PANTOLON, KOYU = "#3d5266", "#3a4650"
KAN, KOYU_KIRMIZI = "#d31f35", "#a51226"          # kan, yasak, tehlike
OK_RENK = "#1457d9"                               # hareket oku: her yerde aynı mavi
YESIL = "#1b9e4b"                                 # doğru işareti
SARI_R, TURUNCU, BATTANIYE = "#ffb703", "#ff7a1a", "#f2c14e"
SU, SU2, SEL = "#4db5e8", "#2a93cc", "#8a7a5c"
METAL, METAL2, TAS = "#cfd8dc", "#90a4ae", "#a7afb3"
ODUN, YAPRAK, ARABA, BRANDA, BANT = "#a06a3c", "#5fae6b", "#3aa39a", "#3f8fb5", "#9aa7b0"

# bölüm zemini: (açık, koyu daire). Kart ekranındaki bölüm renkleriyle uyumlu (app/web/basit)
ZEMIN_RENK = {"ilk_yardim": ("#ffe0d6", "#ffc9ba"), "hayatta_kalma": ("#cdebdf", "#a9dbc8"),
              "tamir": ("#ffe9a6", "#ffd763"), "uyari": ("#ffc4b8", "#ffab9b"), "gece": ("#22335a", "#2f4576")}
TOPRAK = {"ilk_yardim": "#f3ab98", "hayatta_kalma": "#7fbfa4", "tamir": "#e0b04a"}
# sahnenin kadraja oturması: {"kategori/kart/anahtar": [ölçek, x, y]}. Kaydı olmayan sahne olduğu gibi çizilir.
KADRAJ_DOSYA = Path(__file__).with_name("kadraj.json")
KADRAJ = json.loads(KADRAJ_DOSYA.read_text(encoding="utf-8")) if KADRAJ_DOSYA.is_file() else {}
KADRAJ_YERI = "@KADRAJ@"  # svg() bırakır, main() doldurur
_KAT = "ilk_yardim"      # çizilen kartın bölümü; main() ayarlar

STIL = f"""<style>
.l{{stroke:{INK};stroke-width:6;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.ls{{stroke:{INK};stroke-width:4;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.k{{stroke:{INK};stroke-width:4;fill:none;stroke-dasharray:10 9;stroke-linecap:round;opacity:.6}}
.kesik{{stroke:{INK};stroke-width:4;stroke-dasharray:9 8}}
.ayrac{{stroke:{INK};stroke-width:5}}
.olcu{{stroke:{INK};stroke-width:6;stroke-linecap:round}}
.f{{fill:#fff}}
text{{paint-order:stroke;stroke:#fff;stroke-width:6;stroke-linejoin:round}}
.t{{fill:{INK};font:800 25px system-ui,-apple-system,sans-serif}}
.tb{{fill:{INK};font:900 40px system-ui,-apple-system,sans-serif}}
.ts{{fill:{INK};font:700 22px system-ui,-apple-system,sans-serif}}
.nt{{fill:#fff;stroke:none;font:900 23px system-ui,-apple-system,sans-serif}}
.no{{fill:{INK}}}
.beyaz{{stroke:#fff;stroke-width:5;fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:.85}}
.catlak{{stroke:{KAN};stroke-width:8;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.dil{{stroke:{KAN};stroke-width:4;fill:none;stroke-linecap:round}}
.su{{stroke:{SU2};stroke-width:7;fill:none;stroke-linecap:round}}
.suf{{fill:{SU}}}
.y{{stroke:{KAN};stroke-width:8;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.dm{{fill:#8b949b;fill-opacity:.78}}
.gece{{fill:#fff;stroke:none;font:800 26px system-ui,-apple-system,sans-serif}}
.ses{{stroke:{OK_RENK};stroke-width:9;fill:none;stroke-linecap:round;animation:nab 1.4s ease-out infinite}}
.sicak{{stroke:{TURUNCU};stroke-width:8;fill:none;stroke-linecap:round;animation:nab 1.8s ease-out infinite}}
.duman{{stroke:#fff;stroke-width:12;fill:none;stroke-linecap:round;animation:nab 2.2s ease-out infinite}}
.koku{{stroke:#b07a00;stroke-width:9;fill:none;stroke-linecap:round;animation:nab 2.2s ease-out infinite}}
.titre{{stroke:{OK_RENK};stroke-width:6;fill:none;stroke-linecap:round;stroke-linejoin:round;animation:sars .25s linear infinite alternate}}
.titrek{{animation:tit .5s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}}
.kivil{{animation:nab .7s steps(2) infinite}}
.aksu{{animation:aksu .6s linear infinite}}
@keyframes nab{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
@keyframes tit{{to{{transform:scale(1.06,.93)}}}}
@keyframes sars{{to{{transform:translateX(4px)}}}}
@keyframes aksu{{to{{stroke-dashoffset:-34}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""

TANIM = f"""<defs>
<marker id="ob" viewBox="0 0 40 40" refX="16" refY="20" markerUnits="userSpaceOnUse" markerWidth="46" markerHeight="46" orient="auto"><path d="M10 4L34 20L10 36Z" fill="#fff" stroke="#fff" stroke-width="7" stroke-linejoin="round"/></marker>
<marker id="ok" viewBox="0 0 40 40" refX="16" refY="20" markerUnits="userSpaceOnUse" markerWidth="46" markerHeight="46" orient="auto"><path d="M10 4L34 20L10 36Z" fill="{OK_RENK}"/></marker>
</defs>"""


# ------------------------------------------------------------------ çizim dili
def _dolgu(renk):
    return f' style="fill:{renk}"' if renk else ""


def _ok_yolu(d, c="l"):
    """mavi hareket oku; beyaz kenarlı olduğu için her zeminde seçilir"""
    k = 13 if c == "l" else 10
    return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{k + 9}" stroke-linecap="round" marker-end="url(#ob)"/>'
            f'<path d="{d}" fill="none" stroke="{OK_RENK}" stroke-width="{k}" stroke-linecap="round" marker-end="url(#ok)"/>')


def _olcu_ucu(x1, y1, x2, y2, b=12):
    """ölçü çizgisinin iki ucundaki dik çentikler"""
    u = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 or 1
    nx, ny = -(y2 - y1) / u * b, (x2 - x1) / u * b
    return "".join(f'<path class="olcu" d="M{x - nx:.1f} {y - ny:.1f}L{x + nx:.1f} {y + ny:.1f}"/>' for x, y in ((x1, y1), (x2, y2)))


def uzuv_yol(d, w, renk, kenar=4.5):
    """kalın, konturlu uzuv ya da çubuk; d: orta çizgi yolu"""
    s = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return f'<path d="{d}" {s} stroke="{INK}" stroke-width="{w + 2 * kenar:.1f}"/><path d="{d}" {s} stroke="{renk}" stroke-width="{w:.1f}"/>'


def uzuv(cizgiler, w, renk, ayri=False):
    """bir ya da daha çok kırık çizgiden uzuv; aynı kalınlıktakiler tek parça gibi birleşir"""
    d = ["M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in c) for c in cizgiler]
    kenar = 3.2 if w < 10 else 4.5
    return "".join(uzuv_yol(x, w, renk, kenar) for x in d) if ayri else uzuv_yol("".join(d), w, renk, kenar)


def birlesik(parcalar, renk, kenar=4.5):
    """farklı kalınlıkta çizgilerden tek siluet: önce bütün konturlar, sonra bütün dolgular"""
    s = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    d = [("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in c), w) for c, w in parcalar]
    return ("".join(f'<path d="{x}" {s} stroke="{INK}" stroke-width="{w + 2 * kenar:.1f}"/>' for x, w in d)
            + "".join(f'<path d="{x}" {s} stroke="{renk}" stroke-width="{w:.1f}"/>' for x, w in d))


def kafa(x, y, r, yon=0, aci=0, sac=None, goz="acik", keyifsiz=False):
    """baş. yon: 0 önden · 1 sağa · -1 sola bakar · "yatay" sırtüstü, yüz yukarı, tepe solda
    · "ust" üstten bakışla sırtüstü, tepe solda · "yan_yatis" üstten bakışla yan yatmış, yüz aşağıda"""
    k = max(2.6, r * .15)
    kont = 'stroke-linecap="round" stroke-linejoin="round" fill="none"'
    cz = lambda d: f'<path d="{d}" {kont} stroke="{INK}" stroke-width="{k:.1f}"/>'
    g = f'<circle r="{r:.1f}" fill="{TEN}" stroke="{INK}" stroke-width="{max(4, min(6, r * .3)):.1f}"/>'
    n = lambda *a: " ".join(f"{v * r:.1f}" for v in a)
    sac_yan = f'<path d="M{n(.3, -.98)}C{n(-.5, -1.25)} {n(-1.2, -.5)} {n(-1, .2)}C{n(-.95, .5)} {n(-.8, .65)} {n(-.6, .8)}C{n(-.62, .3)} {n(-.5, .1)} {n(-.3, -.1)}C{n(-.25, -.45)} {n(.4, -.35)} {n(.72, -.72)}C{n(.62, -.88)} {n(.45, -.95)} {n(.3, -.98)}Z" fill="{SAC}" stroke="{INK}" stroke-width="{k * .8:.1f}" stroke-linejoin="round"/>'
    sac_on = f'<path d="M{n(-1, .1)}C{n(-1.15, -.8)} {n(-.5, -1.15)} {n(0, -1.1)}C{n(.5, -1.15)} {n(1.15, -.8)} {n(1, .1)}C{n(.85, -.2)} {n(.75, -.35)} {n(.6, -.5)}C{n(.2, -.3)} {n(-.4, -.3)} {n(-.7, -.5)}C{n(-.85, -.3)} {n(-.9, -.1)} {n(-1, .1)}Z" fill="{SAC}" stroke="{INK}" stroke-width="{k * .8:.1f}" stroke-linejoin="round"/>'
    bebek_sac = cz(f"M{n(-.1, -.95)}q{n(.1, .35)} {n(.35, .2)}")
    if yon == 0:
        gz = (cz(f"M{n(-.4, .15)}v.1M{n(.4, .15)}v.1") if goz == "acik" else cz(f"M{n(-.55, .15)}q{n(.15, .14)} {n(.3, 0)}M{n(.25, .15)}q{n(.15, .14)} {n(.3, 0)}"))
        g += (bebek_sac if sac == "bebek" else sac_on) + gz + cz(f"M{n(-.22, .62 if keyifsiz else .55)}q{n(.22, -.16 if keyifsiz else .12)} {n(.44, 0)}")
        don = aci
    elif yon in (1, -1):
        g += sac_yan + cz(f"M{n(.5, .02)}v.1M{n(.42, .55)}h{n(.3)}")
        don = aci
    elif yon == "yatay":                        # profil, yüz yukarı: sağa bakan baş 90° geriye yatmış
        g += (bebek_sac if sac == "bebek" else sac_yan) + cz(f"M{n(.5, -.08)}v{n(.24)}M{n(.62, .5)}h{n(.2)}")
        don = -90 + aci
    elif yon == "ust":
        g += sac_on + cz(f"M{n(-.55, .15)}q{n(.15, .14)} {n(.3, 0)}M{n(.25, .15)}q{n(.15, .14)} {n(.3, 0)}M{n(-.18, .55)}h{n(.36)}")
        don = -90 + aci
    else:
        g += sac_yan + cz(f"M{n(.5, -.08)}v{n(.24)}M{n(.62, .5)}h{n(.2)}")
        return f'<g transform="translate({x:.1f} {y:.1f}) rotate({-90 + aci}) scale(-1 1)">{g}</g>'
    ayna = " scale(-1 1)" if yon == -1 else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({don:.0f}){ayna}">{g}</g>'


def svg(baslik: str, govde: str, aciklama: str, zemin_renk: str | None = None) -> str:
    """Bir adımın çizimi. baslik yalnızca kaynakta iz sürmek için; çizimin içine yazılmaz (ekranda zaten var)."""
    kat = "uyari" if baslik.startswith("UYARI") else _KAT
    acik, koyu = ZEMIN_RENK[zemin_renk or kat]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HT}" role="img" aria-label="{aciklama}">'
        f"<title>{aciklama}</title>{STIL}{TANIM}"
        f'<rect x="-600" width="{W + 1200}" height="{HT}" fill="{acik}"/><circle cx="300" cy="210" r="190" fill="{koyu}"/>'
        f'<g class="sahne" transform="{KADRAJ_YERI}">{govde}</g></svg>'
    )


# ------------------------------------------------------------------ temel parçalar
def t(x, y, s, a="start", c="t"):
    return f'<text x="{x}" y="{y}" class="{c}" text-anchor="{a}">{s}</text>'


def cizgi(x1, y1, x2, y2, c="l"):
    return f'<line class="{c}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'


def ok(x1, y1, x2, y2, c="l", iki=False):
    """hareket oku (mavi). iki=True: iki uçlu ölçü çizgisi (koyu)"""
    if iki:
        return f'<line class="olcu" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>' + _olcu_ucu(x1, y1, x2, y2)
    return _ok_yolu(f"M{x1} {y1}L{x2} {y2}", c)


def egri_ok(d, c="l"):
    return _ok_yolu(d, c)


def yol(d, c="l", renk=None):
    return f'<path class="{c}" d="{d}"{_dolgu(renk)}/>'


def daire(x, y, r, c="l", renk=None):
    return f'<circle class="{c}" cx="{x}" cy="{y}" r="{r}"{_dolgu(renk)}/>'


def kutu(x, y, w, h, rx=0, c="l f", renk=None):
    return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"{_dolgu(renk)}/>'


def etiket(x1, y1, x2, y2, yazi, sol=False, c="t"):
    return (cizgi(x1, y1, x2, y2, "ls") + f'<circle cx="{x1}" cy="{y1}" r="6" fill="{INK}"/>'
            + t(x2 + (-8 if sol else 8), y2 + 7, yazi, "end" if sol else "start", c))


def no(x, y, n):
    return f'<circle class="no" cx="{x}" cy="{y}" r="20"/>' + t(x, y + 8, n, "middle", "nt")


def yasak(x, y, r):
    d = r * 0.7071
    s = f'<circle cx="{x}" cy="{y}" r="{r}"/><path d="M{x - d:.1f} {y - d:.1f}L{x + d:.1f} {y + d:.1f}"/>'
    k = max(9, min(20, r * .16))
    return (f'<g fill="none" stroke="#fff" stroke-width="{k + 9:.0f}">{s}</g>'
            f'<g fill="none" stroke="{KAN}" stroke-width="{k:.0f}">{s}</g>')


def carpi(x, y, r=20):
    r = max(r, 18) * 1.25
    k = r * .42
    return (f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{KAN}" stroke="#fff" stroke-width="5"/>'
            f'<path d="M{x - k:.1f} {y - k:.1f}L{x + k:.1f} {y + k:.1f}M{x - k:.1f} {y + k:.1f}L{x + k:.1f} {y - k:.1f}" stroke="#fff" stroke-width="{r * .27:.1f}" stroke-linecap="round"/>')


def tik(x, y, s=1.0):
    r = max(18, 26 * s)
    return (f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{YESIL}" stroke="#fff" stroke-width="5"/>'
            f'<path d="M{x - r * .45:.1f} {y + r * .03:.1f}l{r * .32:.1f} {r * .34:.1f}l{r * .58:.1f} {-r * .68:.1f}" fill="none" stroke="#fff" '
            f'stroke-width="{r * .25:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')


def alev(x, y, s=1.0):
    """iki renkli, hafifçe titreyen alev; (x,y) taban ortası"""
    return (f'<g transform="translate({x} {y}) scale({s})"><g class="titrek">'
            f'<path d="M0 0C-32 -5 -36 -36 -12 -66C-8 -50 4 -48 3 -78C34 -52 36 -8 0 0Z" fill="{TURUNCU}" stroke="{INK}" stroke-width="{min(6 / s, 10):.1f}" stroke-linejoin="round"/>'
            f'<path d="M0 -5C-15 -8 -15 -24 -2 -40C13 -26 15 -9 0 -5Z" fill="#ffd23f"/></g></g>')


def zemin(y, x1=20, x2=W - 20):
    """zemin: çizginin altı dolu toprak rengi. Tam genişlikte kenarlara taşar."""
    if x1 == 20 and x2 == W - 20:
        x1, x2 = -500, W + 500
    x1, x2 = -500 if x1 <= 40 else x1, W + 500 if x2 >= 560 else x2   # yarım panelde de zemin kenara dayanır
    boy = 600
    return (f'<g class="tasar"><rect x="{x1}" y="{y}" width="{x2 - x1}" height="{boy}" fill="{TOPRAK[_KAT]}"/>'
            f'<path class="l" d="M{x1} {y}H{x2}"/></g>')


def ruzgar(x, ys, yazi="RÜZGÂR"):
    return "".join(egri_ok(f"M{x} {y} q30 -14 60 0 t56 0") for y in ys) + (t(x, ys[0] - 26, yazi) if yazi else "")


def dalga(x, y, n=3, r0=18, yon=1):
    """ses dalgası yayları; yon=1 sağa"""
    return "".join(
        f'<path class="ses" style="animation-delay:{i * .2:.1f}s" d="M{x + yon * (r0 + i * 18) * 0.5} {y - (r0 + i * 18) * 0.85} '
        f'A{r0 + i * 18} {r0 + i * 18} 0 0 {1 if yon > 0 else 0} {x + yon * (r0 + i * 18) * 0.5} {y + (r0 + i * 18) * 0.85}"/>'
        for i in range(n))


def duman(x, y, n=3, ara=30, boy=70):
    return "".join(f'<path class="duman" style="animation-delay:{i * .25:.2f}s" d="M{x + i * ara} {y} c-14 -{boy / 4} 14 -{boy / 4 * 1.4} 0 -{boy / 2} '
                   f'c-14 -{boy / 4} 14 -{boy / 4 * 1.4} 0 -{boy / 2}"/>' for i in range(n))


def bulut(x, y, yazi="", renk="#c3ccd2"):
    return (yol(f"M{x - 34} {y + 6} c-22 -2 -24 -34 0 -36 c2 -28 40 -32 50 -10 c18 -14 46 -2 40 20 "
                f"c22 4 18 34 -4 34 z", "l f", renk) + (t(x + 10, y - 6, yazi, "middle") if yazi else ""))


def saat(x, y, r=40, akrep=(0, -0.5), yelkovan=(0.6, 0)):
    cent = "".join(cizgi(x + r * 0.78 * c, y + r * 0.78 * s, x + r * .9 * c, y + r * .9 * s, "ls")
                   for c, s in ((0, -1), (1, 0), (0, 1), (-1, 0)))
    return (daire(x, y, r, "l f") + cent + cizgi(x, y, x + r * akrep[0], y + r * akrep[1])
            + f'<line x1="{x}" y1="{y}" x2="{x + r * yelkovan[0]}" y2="{y + r * yelkovan[1]}" stroke="{KAN}" stroke-width="5" stroke-linecap="round"/>'
            + f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>')


# ------------------------------------------------------------------ figürler
def kisi(x, y, s=1.0, kollar="asagi", giysi=None):
    """önden ayakta kişi; (x,y) ayak ortası"""
    giysi = giysi or YARDIM
    h = lambda v: y - v * s
    k = {"asagi": [(x - 19 * s, h(110)), (x - 27 * s, h(72))], "yukari": [(x - 19 * s, h(112)), (x - 34 * s, h(160))],
         "yan": [(x - 19 * s, h(112)), (x - 48 * s, h(110))]}[kollar]
    ayna = [(2 * x - a, b) for a, b in k]
    g = uzuv([[(x - 9 * s, h(62)), (x - 11 * s, h(5))], [(x + 9 * s, h(62)), (x + 11 * s, h(5))]], 14 * s, PANTOLON)
    g += uzuv([k, ayna], 10 * s, TEN)
    g += uzuv([[k[0], ((k[0][0] + k[1][0]) / 2, (k[0][1] + k[1][1]) / 2)], [ayna[0], ((ayna[0][0] + ayna[1][0]) / 2, (ayna[0][1] + ayna[1][1]) / 2)]], 13 * s, giysi)
    g += uzuv([[(x - 8 * s, h(106)), (x - 8 * s, h(70)), (x + 8 * s, h(70)), (x + 8 * s, h(106))], [(x, h(106)), (x, h(72))]], 22 * s, giysi)
    return g + kafa(x, h(140), 18 * s)


def cok_kisi(x, y, s=1.0, kol="kapan", tut=None):
    """Çök-kapan-tut duruşu, yandan (yüz sağa). (x,y): dizlerin yere değdiği nokta.
    kol: "kapan" → kollar başın ve ensenin üstünde; "yere" → eller yerde.
    tut: (hx, hy) verilirse bir el o noktaya uzanıp tutar, öbür kol başı korur."""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    g = uzuv([[P(-62, 6), P(-6, 8), P(-36, 42)]], 17 * s, PANTOLON)
    if tut is not None:
        g += uzuv([[P(22, 48), P(40, 28), tut]], 11 * s, TEN)
    g += uzuv([[P(-36, 48), P(-16, 62), P(18, 54)]], 36 * s, YARDIM)
    g += kafa(*P(48, 28), 18 * s, yon=1, aci=35)
    if kol == "yere" and tut is None:
        g += uzuv([[P(22, 50), P(20, 28), P(26, 6)]], 12 * s, TEN) + uzuv([[P(22, 50), P(20, 32)]], 16 * s, YARDIM)
    else:
        g += uzuv([[P(20, 58), P(54, 62), P(72, 40), P(52, 34)]], 12 * s, TEN) + uzuv([[P(20, 58), P(50, 62)]], 16 * s, YARDIM)
    return g

def yatan(x, y, s=1.0, giysi=None):
    """yerde sırtüstü yatan kişi, yandan; baş solda, (x,y) zemin"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    g = uzuv([[P(92, 11), P(160, 8)]], 13 * s, PANTOLON) + uzuv([[P(162, 8), P(164, 18)]], 8 * s, INK)
    g += uzuv([[P(26, 13), P(88, 12)]], 20 * s, giysi or YARALI)
    g += uzuv([[P(30, 12), P(76, 8)]], 7 * s, TEN)
    return g + kafa(x, y - 16 * s, 14 * s, yon="yatay")

def agac(x, y, s=1.0, kuru=False):
    if kuru:
        d = [[(x, y), (x, y - 120 * s)], [(x, y - 70 * s), (x - 34 * s, y - 110 * s)], [(x, y - 90 * s), (x + 30 * s, y - 130 * s)]]
        return uzuv(d, 10 * s, "#9a7b5b")
    return (kutu(x - 8 * s, y - 66 * s, 16 * s, 66 * s, 2, renk=ODUN)
            + yol(f"M{x - 30 * s} {y - 58 * s}c{-34 * s} 0 {-32 * s} {-44 * s} {-6 * s} {-46 * s}c{-6 * s} {-44 * s} {58 * s} {-56 * s} {66 * s} {-16 * s}c{38 * s} {-2 * s} {40 * s} {62 * s} 0 {62 * s}z", "l f", YAPRAK))


def bina(x, y, w, h, hasar=False):
    g = kutu(x, y - h, w, h, 2, renk="#f3e3c7")
    for r in range(int(h // 50)):
        for c in range(int(w // 40)):
            g += kutu(x + 12 + c * 40, y - h + 14 + r * 50, 18, 24, 1, "ls f", "#8cc9e8")
    if hasar:
        g += yol(f"M{x + w * 0.6} {y - h} l-14 30 l18 22 l-16 34 l14 26", "catlak")
    return g


def direk(x, y, h=150):
    return (yol(f"M{x + 24} {y - h + 16} q60 30 120 10", "ls") + uzuv([[(x, y), (x, y - h)], [(x - 26, y - h + 16), (x + 26, y - h + 16)]], 8, ODUN))


def sise(x, y, s=1.0, dolu=True):
    """su şişesi; taban (x,y)"""
    d = (f"M{x - 22 * s} {y} V{y - 90 * s} Q{x - 22 * s} {y - 110 * s} {x - 8 * s} {y - 118 * s} V{y - 128 * s} "
         f"H{x + 8 * s} V{y - 118 * s} Q{x + 22 * s} {y - 110 * s} {x + 22 * s} {y - 90 * s} V{y} Z")
    g = yol(d, "l f", "#e8f6fd")
    if dolu:
        g += f'<rect class="suf" x="{x - 19 * s}" y="{y - 84 * s}" width="{38 * s}" height="{81 * s}"/>'
    return g + yol(d) + kutu(x - 11 * s, y - 142 * s, 22 * s, 15 * s, 3, renk=OK_RENK)


def bardak(x, y, s=1.0, bulanik=False):
    d = f"M{x - 28 * s} {y - 80 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 28 * s} {y - 80 * s}Z"
    g = yol(d, "l f", "#f4fbff")
    g += f'<path class="suf" d="M{x - 25 * s} {y - 56 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 25 * s} {y - 56 * s} Z"{_dolgu("#b7975f") if bulanik else ""}/>'
    if bulanik:
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y - dy * s}" r="4" fill="#6b4f25"/>'
                     for dx, dy in ((-10, 10), (6, 18), (-4, 30), (12, 8), (-14, 40), (8, 44), (0, 20)))
    return g + yol(d)


def tencere(x, y, s=1.0, kapak=False):
    g = kutu(x - 80 * s, y - 64 * s, 22 * s, 14 * s, 4, renk="#546e7a") + kutu(x + 58 * s, y - 64 * s, 22 * s, 14 * s, 4, renk="#546e7a")
    g += kutu(x - 60 * s, y - 70 * s, 120 * s, 70 * s, 10, renk=METAL2)
    g += f'<rect class="suf" x="{x - 56 * s}" y="{y - 52 * s}" width="{112 * s}" height="{48 * s}" rx="{7 * s}"/>'
    if kapak:
        g += yol(f"M{x - 64 * s} {y - 72 * s} Q{x} {y - 104 * s} {x + 64 * s} {y - 72 * s} Z", "l f", METAL) + daire(x, y - 94 * s, 7 * s, "l f", INK)
    return g


def telefon(x, y, s=1.0, yazi="112"):
    """arama ekranı açık telefon; (x,y) alt orta"""
    k = lambda v: v * s
    g = kutu(x - k(36), y - k(122), k(72), k(122), k(12), renk=INK) + kutu(x - k(30), y - k(114), k(60), k(98), k(5), "", "#0e7a3a")
    if yazi:
        b = min(29, 86 / max(len(yazi), 1) * 1.0)
        g += f'<text x="{x}" y="{y - k(76)}" text-anchor="middle" style="font:900 {k(b):.0f}px system-ui,-apple-system,sans-serif;fill:#fff;stroke:none">{yazi}</text>'
        g += daire(x, y - k(44), k(17), "", "#fff")
        g += (f'<path transform="translate({x - k(12)} {y - k(56)}) scale({s})" d="M4 3c0 -5 6 -5 7 -2l1 5c0 2 -3 3 -2 5c2 4 4 5 7 7c2 1 3 -3 5 -2l4 2c3 2 2 7 -3 7c-10 0 -19 -11 -19 -22z" fill="#0e7a3a"/>')
    return g


def duduk(x, y, s=1.0):
    return (yol(f"M{x - 50 * s} {y - 30 * s} H{x + 10 * s} A26 26 0 1 1 {x + 10 * s} {y + 22 * s} C{x - 10 * s} {y + 22 * s} {x - 16 * s} {y + 6 * s} {x - 18 * s} {y - 2 * s} H{x - 50 * s} Z".replace("A26 26", f"A{26 * s} {26 * s}"), "l f", TURUNCU)
            + daire(x + 12 * s, y - 4 * s, 9 * s, "l f", INK) + kutu(x - 34 * s, y - 30 * s, 16 * s, 9 * s, 0, "", INK))


def fener(x, y, s=1.0):
    return (kutu(x - 70 * s, y - 16 * s, 92 * s, 32 * s, 8, renk=SARI_R) + yol(f"M{x + 20 * s} {y - 16 * s} L{x + 46 * s} {y - 28 * s} V{y + 28 * s} L{x + 20 * s} {y + 16 * s}Z", "l f", INK)
            + kutu(x + 44 * s, y - 28 * s, 8 * s, 56 * s, 3, renk="#fff6c9") + kutu(x - 34 * s, y - 24 * s, 20 * s, 9 * s, 3, renk=KAN))


def canta(x, y, s=1.0):
    return (yol(f"M{x - 24 * s} {y - 110 * s} Q{x} {y - 148 * s} {x + 24 * s} {y - 110 * s}") + kutu(x - 64 * s, y - 62 * s, 22 * s, 46 * s, 8, renk=KOYU_KIRMIZI) + kutu(x + 42 * s, y - 62 * s, 22 * s, 46 * s, 8, renk=KOYU_KIRMIZI)
            + kutu(x - 50 * s, y - 114 * s, 100 * s, 114 * s, 22 * s, renk=KAN)
            + kutu(x - 34 * s, y - 56 * s, 68 * s, 42 * s, 9 * s, renk=KOYU_KIRMIZI) + kutu(x - 10 * s, y - 62 * s, 20 * s, 14 * s, 3, renk=SARI_R)
            + f'<path d="M{x} {y - 100 * s}v{26 * s}M{x - 13 * s} {y - 87 * s}h{26 * s}" stroke="#fff" stroke-width="{9 * s}" stroke-linecap="round"/>')


def buzdolabi(x, y, w=110, h=200, dondurucu=True):
    g = kutu(x, y - h, w, h, 12, renk="#eef4f7")
    if dondurucu:
        g += cizgi(x, y - h * 0.68, x + w, y - h * 0.68)
        g += cizgi(x + w - 18, y - h + 20, x + w - 18, y - h * 0.68 - 16)
    g += cizgi(x + w - 18, y - h * 0.68 + 18, x + w - 18, y - h * 0.68 + 70)
    return g


def kaya(x, y, w=140, h=110):
    return (yol(f"M{x} {y} Q{x + 6} {y - h * 0.9} {x + w * 0.45} {y - h} Q{x + w * 0.95} {y - h * 0.95} {x + w} {y}Z", "l f", TAS)
            + yol(f"M{x + w * .25} {y - h * .5}q{w * .1} {-h * .2} {w * .24} {-h * .22}M{x + w * .6} {y - h * .3}l{w * .12} {-h * .14}", "ls"))


def bez(x1, y1, x2, y2):
    """süzme bezi (sarkık)"""
    m = (x1 + x2) / 2
    return yol(f"M{x1 - 8} {y1 - 6} Q{m} {y2 + 44} {x2 + 8} {y2 - 6} L{x2 + 4} {y2 + 10} Q{m} {y2 + 66} {x1 - 4} {y1 + 10}Z", "l f")


def odun_yigini(x, y):
    return "".join(daire(cx, cy, 16, "l f", ODUN) + daire(cx, cy, 7, "ls f", "#e8c48e") for cx, cy in
                   ((x, y - 16), (x + 33, y - 16), (x + 66, y - 16), (x + 16, y - 45), (x + 49, y - 45)))


def cadir_dal(x, ty, y, w):
    return uzuv([[(x + k * w, y), (x - k * 14, ty)] for k in (-1, 1, -.5, .5, 0)], 7, ODUN, ayri=True)


def yumak(x, y, s=1.0):
    return yol(f"M{x - 38 * s} {y + 4 * s} c0 -22 20 -26 28 -12 c6 -18 24 -18 28 -4 c10 -12 24 -6 20 16z", "l f", "#d9b45f") + \
        yol(f"M{x - 24 * s} {y - 2 * s} l10 -8 M{x - 4 * s} {y - 2 * s} l6 -10 M{x + 16 * s} {y - 1 * s} l10 -7", "ls")


def kor(x, y, n=5):
    return "".join(f'<ellipse class="l f" cx="{x + i * 30}" cy="{y + (4 if i % 2 else 0)}" rx="18" ry="9" style="fill:#5b5450"/>' for i in range(n))


def iki_panel(sol, sag, sol_ok=False):
    """ortadan bölünmüş iki panel; sol/sag içerik, sol_ok=True ise sol ✓ sağ ✕"""
    g = f'<rect x="{W / 2}" y="{-UST}" width="{W / 2}" height="{HT}" fill="#fff" fill-opacity=".45"/>' + cizgi(W / 2, -UST, W / 2, HT, "ayrac") + sol + sag
    g += (tik(46, 12, 1.25) + carpi(554, 12, 25)) if sol_ok else (carpi(46, 12, 25) + tik(554, 12, 1.25))
    return g


# ================================================================== KARTLAR
# ------------------------------------------------------------------ boyalı eşyalar; hepsi (x,y) merkezli, yaklaşık 120x100
def raf(ogeler, numarali=False):
    """malzemeleri beyaz karolarda gösterir: [(çizim(0,0 merkezli), "yazı|ikinci satır"), …]"""
    n = len(ogeler)
    sut = n if n <= 3 else (2 if n == 4 else 3)
    sat = -(-n // sut)
    gen, boy = (600 - 14 * (sut - 1)) / sut, (400 - 14 * (sat - 1)) / sat if sat > 1 else 250
    g = ""
    for i, (cizim, yazi) in enumerate(ogeler):
        x, y = (i % sut) * (gen + 14), (i // sut) * (boy + 14)
        satirlar = yazi.split("|")
        olcek = min((gen - 26) / 130, (boy - 40 - 26 * len(satirlar)) / 104)
        oy = y + (boy - 26 * len(satirlar) - 6) / 2
        g += kutu(round(x, 1), round(y, 1), round(gen, 1), round(boy, 1), 20) + f'<g transform="translate({x + gen / 2:.1f} {oy:.1f}) scale({olcek:.2f})">{cizim}</g>'
        g += "".join(t(round(x + gen / 2, 1), round(y + boy - 16 - 26 * (len(satirlar) - 1 - k), 1), s, "middle", "ts") for k, s in enumerate(satirlar))
        if numarali:
            g += no(round(x + 28, 1), round(y + 28, 1), i + 1)
    return g


def e_ilk_yardim():
    return (yol("M-24 -30v-14q0 -8 8 -8h32q8 0 8 8v14") + kutu(-62, -32, 124, 82, 14, renk=KAN) + '<path d="M0 -14V32M-23 9H23" stroke="#fff" stroke-width="16" stroke-linecap="round"/>')


def e_ilac():
    return (kutu(-50, -34, 52, 82, 9, renk=TURUNCU) + kutu(-54, -50, 60, 20, 5) + kutu(-50, -8, 52, 32, 0, "ls f")
            + '<g transform="rotate(-28 36 26)">' + kutu(12, 14, 50, 24, 12) + f'<path d="M37 16H50a10 10 0 0 1 0 20H37Z" fill="{KAN}"/>' + kutu(12, 14, 50, 24, 12, "l") + "</g>")


def e_kagit(arti=False, kalem=False):
    g = kutu(-38, -50, 76, 100, 6) + "".join(cizgi(-24, y, 24, y, "ls") for y in ((8, 24, 38) if arti else (-28, -10, 8, 26)))
    if arti:
        g += f'<path d="M0 -38V-8M-15 -23H15" stroke="{KAN}" stroke-width="10"/>'
    return g + (e_kalem() if kalem else "")


def e_kalem():
    return ('<g transform="rotate(-38)">' + yol("M46 -10L68 0L46 10Z", "l f", "#ffe2b8") + kutu(-52, -10, 98, 20, 3, renk=SARI_R) + kutu(-64, -10, 16, 20, 4, renk="#ff9fb8") + "</g>")


def e_kimlik():
    return kutu(-34, -52, 88, 74, 5, renk="#f3e3c7") + kutu(-60, -28, 112, 74, 9, renk="#d8f0fa") + kafa(-30, 6, 17) + "".join(cizgi(0, y, 38, y, "ls") for y in (-8, 8, 24))


def e_nakit():
    return kutu(-54, -40, 112, 62, 6, renk="#7fbf8c") + kutu(-62, -26, 112, 62, 6, renk="#a5d6ae") + daire(-6, 5, 19, "ls f") + t(-6, 14, "₺", "middle")


def e_radyo():
    return (cizgi(36, -28, 58, -58) + kutu(-60, -30, 120, 76, 12, renk="#c8553d") + daire(-26, 8, 24, "ls f", METAL) + "".join(cizgi(-38, y, -14, y, "ls") for y in (0, 8, 16))
            + kutu(10, -14, 38, 18, 3, "ls f", "#fff6c9") + daire(20, 24, 7, "ls f") + daire(40, 24, 7, "ls f"))


def e_pil():
    return "".join(kutu(x + 7, -50, 16, 12, 2, renk=METAL2) + kutu(x, -40, 30, 88, 5, renk=SARI_R) + kutu(x, 6, 30, 42, 5, renk=KOYU) + t(x + 15, -10, "+", "middle") for x in (-38, 8))


def e_powerbank():
    return (uzuv_yol("M50 8q34 0 22 -28t-8 -28", 6, KOYU) + kutu(-58, -28, 108, 64, 12, renk="#5a9bd5") + "".join(daire(-36 + i * 20, 4, 6, "", YESIL if i < 3 else "#fff") for i in range(4)))


def e_caki():
    return yol("M-10 -4L-2 -30Q36 -46 60 -22L4 6Z", "l f", METAL) + kutu(-62, -6, 76, 28, 13, renk=KAN) + '<path d="M-34 0V16M-42 8H-26" stroke="#fff" stroke-width="5"/>'


def e_makas():
    return (uzuv([[(-20, 18), (34, -48)]], 9, METAL) + uzuv([[(20, 18), (-34, -48)]], 9, METAL)
            + "".join(f'<circle cx="{x}" cy="34" r="15" fill="none" stroke="{INK}" stroke-width="17"/><circle cx="{x}" cy="34" r="15" fill="none" stroke="{KAN}" stroke-width="8"/>' for x in (-26, 26)) + daire(0, -6, 5, "", INK))


def e_corap():
    return "".join(f'<g transform="translate({a} {b})">' + yol("M-14 -50H14V8Q14 18 26 24L40 30Q50 48 32 50H-2Q-14 48 -14 34Z", "l f", r) + kutu(-16, -52, 32, 14, 4, renk="#fff") + "</g>" for a, b, r in ((-24, -4, "#8e78b8"), (10, 4, "#a68fd0")))


def e_yagmurluk():
    return (f'<g transform="translate(-30 0)">' + yol("M-16 -34Q0 -62 16 -34L34 -20L30 50H-30L-34 -20Z", "l f", SARI_R) + cizgi(0, -30, 0, 50, "ls") + "</g>" + ortu(12, 4, 54, 46))


def e_sabun():
    return sabun(0, 48, 1.0)


def e_dezenfektan(yazi=""):
    return (yol("M0 -34V-46H-22") + kutu(-13, -36, 26, 16, 3, renk=OK_RENK) + kutu(-32, -22, 64, 72, 12, renk="#bfe6f7") + kutu(-32, 0, 64, 32, 0, "ls f") + (t(0, 25, yazi, "middle") if yazi else ""))


def e_dis_fircasi():
    return '<g transform="rotate(-32)">' + kutu(28, -20, 34, 18, 3, "ls f") + "".join(cizgi(x, -18, x, -6, "ls") for x in (38, 50)) + kutu(-64, -5, 128, 13, 6, renk=OK_RENK) + "</g>"


def e_mendil_maske():
    return kutu(-62, -44, 74, 46, 9, renk="#7ad0c0") + kutu(-44, -32, 38, 16, 6, "ls f") + f'<g transform="translate(18 28)">{maske(0, 0, .72)}</g>'


def buyuk_bas(x, y, r, bagiran=False):
    """yandan büyük baş, sağa bakar; bagiran: ağzı açık. Boyun ve yaka aşağı iner"""
    g = uzuv([[(x - r * .25, y + r * .8), (x - r * .35, y + r * 1.4)]], r * .8, TEN2) + yol(f"M{x - r * 1.3} {y + r * 1.9}Q{x - r * 1.2} {y + r * 1.25} {x - r * .3} {y + r * 1.2}Q{x + r * .6} {y + r * 1.25} {x + r * .7} {y + r * 1.9}Z", "l f", YARALI)
    g += kafa(x, y, r, yon=1)
    return g + (f'<ellipse cx="{x + r * .62}" cy="{y + r * .52}" rx="{r * .2}" ry="{r * .24}" fill="{KOYU_KIRMIZI}" stroke="{INK}" stroke-width="6"/>' if bagiran else "")


def helikopter(x, y):
    """helikopter, burnu sola; (x,y) gövde ortası"""
    return (cizgi(x, y - 30, x, y - 48) + cizgi(x - 74, y - 48, x + 74, y - 48) + uzuv([[(x + 30, y - 6), (x + 108, y - 18)]], 11, KAN) + cizgi(x + 108, y - 40, x + 108, y + 4)
            + f'<ellipse class="l f" cx="{x}" cy="{y}" rx="50" ry="30" style="fill:{KAN}"/>' + yol(f"M{x - 48} {y - 2}Q{x - 40} {y - 26} {x - 8} {y - 28}V{y - 2}Z", "ls f", "#d8f0fa") + cizgi(x - 36, y + 42, x + 40, y + 42) + cizgi(x - 16, y + 28, x - 20, y + 42, "ls") + cizgi(x + 18, y + 28, x + 22, y + 42, "ls"))


def isin(*noktalar):
    """sarı ışık demeti"""
    return uzuv([list(noktalar)], 9, "#ffd23f")


def e_bot():
    """kalın tabanlı bot"""
    return yol("M-44 -50H4V-18Q8 0 36 4Q60 8 60 32H-44Z", "l f", "#a06a3c") + kutu(-50, 28, 114, 20, 6, renk=KOYU) + cizgi(-14, -30, 4, -30, "ls") + cizgi(-12, -12, 6, -12, "ls")


def e_eldiven():
    return el(0, 52, .85, giysi=KOYU, renk=SARI_R)


def ic_lastik(x, y, r):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{a}" stroke-width="{b}"/>' for a, b in ((INK, 34), (KOYU, 22)))


def ates_yakma():
    c = {}
    c["uyari"] = svg("UYARI · KAPALI ALAN",
                     zemin(290) + cadir_kesit(300, 290, 360, 250) + alev(300, 288, 1.2) + co_bulut(300, 150, .8) + yasak(300, 180, 140),
                     "Çadırın içinde yanan ateşin üstü çizilmiş; karbonmonoksit bulutu")
    c["adim-1"] = svg("ADIM 1 · YER SEÇ",
                      zemin(270) + ruzgar(30, [150, 195, 240]) + kaya(175, 270, 137, 112) + t(243, 225, "kaya / set", "middle", "ts")
                      + kor(340, 262, 4) + t(385, 226, "ateş yeri", "middle") + odun_yigini(500, 270),
                      "Rüzgârı kesen kayanın arkasında ateş yeri, yanında odun yığını")
    otlar = "".join(yol(f"M{x} {y} l6 -16 l6 16 l6 -12 l6 12", "ls") for x, y in
                    ((60, 80), (90, 270), (470, 62), (505, 250), (150, 60), (440, 300), (40, 175), (535, 150), (200, 300), (380, 30)))
    c["adim-2"] = svg("ADIM 2 · ÜSTTEN",
                      "".join(f'<path d="M{x} {y} l6 -16 l6 16 l6 -12 l6 12" fill="none" stroke="#2f7d4a" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' for x, y in
                              ((60, 80), (90, 270), (470, 62), (505, 250), (150, 60), (440, 300), (40, 175), (535, 150), (150, 310), (100, 130), (480, 180)))
                      + daire(300, 170, 125, "l f", "#d8b27a") + ok(182, 186, 418, 186, iki=True)
                      + t(300, 160, "en az 1 m", "middle", "tb") + t(24, 30, "üstten görünüş"),
                      "Üstten görünüş: çapı en az 1 metre olan, otları temizlenmiş daire")
    c["adim-3"] = svg("ADIM 3 · TOPLA",
                      raf([(yumak(0, 30, 1.5), "TUTUŞTURUCU"),
                           ("".join(uzuv([[(-44 + d, 44), (22 + d, -44)]], 7, ODUN) for d in (-14, 3, 20, 37)), "İNCE DAL|kuru"),
                           ("".join(kutu(-58 + d, y, 108, 32, 15, renk=ODUN) + f'<ellipse class="ls f" cx="{-44 + d}" cy="{y + 16}" rx="10" ry="15" style="fill:#e8c48e"/>' for d, y in ((0, 14), (10, -24))), "KALIN ODUN")], numarali=True),
                      "Üç yığın: tutuşturucu, ince kuru dal, kalın odun")
    c["adim-4"] = svg("ADIM 4 · YANDAN",
                      zemin(285) + cadir_dal(190, 110, 283, 90) + yumak(190, 278, 1.1),
                      "Yandan görünüş: ortada tutuşturucu, üstüne çadır gibi yaslanmış ince dallar")
    c["adim-5"] = svg("ADIM 5 · YAK",
                      zemin(285) + ruzgar(24, [150, 195], "RÜZGÂR BURADAN") + cadir_dal(400, 110, 283, 96) + yumak(400, 278, 1.2)
                      + alev(372, 280, .6) + uzuv([[(190, 236), (312, 268)]], 9, "#e8c48e") + daire(314, 268, 8, "l f", KAN) + alev(318, 262, .55) + uzuv([[(120, 236), (180, 232)]], 26, TEN),
                      "Rüzgâr soldan esiyor; kibrit sol taraftan tutuşturucuya uzatılmış")
    c["adim-6"] = svg("ADIM 6 · EKLE",
                      zemin(290) + cadir_dal(300, 150, 288, 80) + alev(300, 288, 1.25) + alev(270, 288, .7) + alev(332, 288, .75)
                      + no(40, 40, 1) + uzuv([[(70, 108), (180, 84)], [(74, 88), (170, 108)]], 8, ODUN, ayri=True) + egri_ok("M150 126 Q200 150 235 200")
                      + t(120, 48, "ÖNCE", "middle")
                      + no(560, 40, 2) + kutu(430, 76, 130, 38, 18, renk=ODUN) + '<ellipse class="ls f" cx="446" cy="95" rx="11" ry="17" style="fill:#e8c48e"/>' + egri_ok("M460 126 Q410 150 368 200")
                      + t(480, 48, "SONRA", "middle"),
                      "Yanan ateşe önce ince dal, sonra kalın odun ekleniyor")
    c["adim-7"] = svg("ADIM 7 · SÖNDÜR",
                      iki_panel(f'<g transform="translate(-75 -140) scale(1.5)">{kor(90, 262) + alev(150, 258, .7) + duman(100, 210, 3, 46, 70)}</g>',
                                f'<g transform="translate(-225 -140) scale(1.5)">{kor(390, 262)}</g>'),
                      "Solda hâlâ dumanı ve koru olan ateş, yanlış; sağda tamamen sönmüş ateş yeri, doğru")
    return c


def su_aritma():
    c = {}
    c["uyari"] = svg("UYARI · SU",
                     iki_panel(bardak(150, 270, 2.1, bulanik=True) + t(150, 310, "emin olmadığın su", "middle"),
                               sise(410, 270, 1.6) + sise(490, 270, 1.6) + t(450, 310, "ambalajlı su", "middle")),
                     "Bulanık bardak su yanlış; ambalajlı su şişeleri doğru")
    c["adim-1"] = svg("ADIM 1 · KULLAN",
                      raf([(bardak(0, 46, 1.15), "içmek"), (tencere(0, 40, .78), "yemek"), (e_dis_fircasi(), "diş")]) + f'<g transform="translate(300 -110)">{sise(-60, 90, 1.2) + sise(0, 90, 1.2) + sise(60, 90, 1.2)}</g>',
                      "Ambalajlı su: içmek, yemek ve diş fırçalamak için")
    c["adim-2"] = OZEL["su/adim-2"]
    c["adim-3"] = svg("ADIM 3 · DİNLENDİR",
                      kutu(180, 90, 200, 210, 8) + '<rect class="suf" x="182" y="120" width="196" height="178"/>'
                      + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#c9a86a"/>' for x, y in
                                ((200, 286), (230, 290), (260, 284), (300, 290), (340, 286), (360, 290), (215, 278), (285, 280), (325, 279)))
                      + cizgi(182, 270, 378, 270, "k") + etiket(370, 284, 440, 290, "tortu") + etiket(372, 140, 440, 120, "duru su")
                      + bardak(300, 165, .55) + egri_ok("M330 120 Q380 60 450 70"),
                      "Kapta bulanıklık dibe çökmüş; üstteki duru su bardakla alınıyor")
    c["adim-4"] = OZEL["su/adim-4"]
    c["adim-5"] = svg("ADIM 5 · SAKLA",
                      kutu(220, 120, 160, 180, 14, renk="#f4fbff") + '<rect class="suf" x="223" y="150" width="154" height="147" rx="10"/>'
                      + kutu(220, 120, 160, 180, 14, "l") + kutu(208, 92, 184, 34, 8, renk=OK_RENK) + tik(460, 120, 1.6),
                      "Soğuyan su temiz, ağzı sıkı kapalı bir kapta")
    c["adim-6"] = svg("ADIM 6 · KLORLA",
                      tencere(130, 230, .95) + yasak(130, 196, 92) + ok(250, 190, 330, 190)
                      + kutu(424, 82, 40, 32, 6, renk=OK_RENK) + kutu(384, 110, 120, 170, 18) + kutu(384, 160, 120, 70, 0, "ls f", "#bfe0ff") + t(444, 190, "ÇAMAŞIR", "middle", "ts") + t(444, 216, "SUYU", "middle", "ts"),
                      "Kaynatamıyorsan çamaşır suyuyla klorla")
    k = "kaynatamiyorsan-camasir-suyuyla"
    sise_cs = lambda x, y, s=1.0: kutu(x - 20 * s, y - 188 * s, 40 * s, 32 * s, 6, renk=OK_RENK) + kutu(x - 56 * s, y - 160 * s, 112 * s, 160 * s, 18) + kutu(x - 56 * s, y - 112 * s, 112 * s, 66 * s, 0, "ls f", "#bfe0ff")
    c[f"{k}-1"] = svg("KLOR 1 · SEÇ",
                      sise_cs(160, 290, 1.2) + t(160, 196, "ÇAMAŞIR", "middle") + t(160, 226, "SUYU", "middle")
                      + "".join(tik(290, y, .9) + t(326, y + 9, m) for y, m in ((130, "kokusuz"), (190, "katkısız"), (250, "koyu kıvamlı değil"))),
                      "Kokusuz, katkısız, koyu kıvamlı olmayan çamaşır suyu")
    c[f"{k}-2"] = svg("KLOR 2 · OKU",
                      sise_cs(150, 300, 1.3) + cizgi(210, 200, 280, 170, "k")
                      + buyutec(370, 150, 100) + daire(370, 150, 94, "", "#fff") + t(370, 120, "sodyum", "middle") + t(370, 150, "hipoklorit", "middle") + t(370, 204, "% ?", "middle", "tb"),
                      "Şişe etiketindeki sodyum hipoklorit oranını büyüteçle oku")
    satirlar = (("%5", "4"), ("%6", "5"), ("%9", "8"), ("%10", "9"))
    tablo = kutu(330, 60, 230, 200, 10) + kutu(330, 60, 230, 40, 10, "l f", SARI_R)
    tablo += t(370, 88, "ORAN", "middle", "ts") + t(490, 88, "SU (bardak)", "middle", "ts") + cizgi(330, 100, 560, 100, "ls") + cizgi(410, 60, 410, 260, "ls")
    for i, (o, b) in enumerate(satirlar):
        tablo += t(370, 136 + i * 38, o, "middle") + t(490, 136 + i * 38, b, "middle")
    c[f"{k}-3"] = svg("KLOR 3 · HAZIRLA",
                      bardak(100, 200, .8) + t(100, 225, "1 bardak", "middle", "ts") + t(100, 245, "çamaşır suyu", "middle", "ts")
                      + t(170, 175, "+", "middle", "tb") + bardak(240, 200, .8) + t(240, 225, "su", "middle", "ts")
                      + tablo + t(200, 300, "= %1'lik çözelti", "middle"),
                      "1 bardak çamaşır suyuna orana göre 4, 5, 8 ya da 9 bardak su; sonuç yüzde 1'lik çözelti")
    c[f"{k}-4"] = svg("KLOR 4 · EKLE",
                      kutu(270, 82, 60, 30, 5, renk=OK_RENK) + kutu(200, 110, 200, 190, 18, renk="#f4fbff") + '<rect class="suf" x="203" y="146" width="194" height="151" rx="14"/>' + kutu(200, 110, 200, 190, 18, "l")
                      + t(300, 230, "19 L", "middle", "tb")
                      + "".join(uzuv([[(x + 12, 54), (x + 42, 34)]], 6, METAL) + f'<ellipse class="l f" cx="{x}" cy="60" rx="16" ry="11" style="fill:{METAL}"/>' for x in (440, 494, 548))
                      + t(500, 110, "3 çay kaşığı", "middle") + egri_ok("M470 120 Q420 130 380 150"),
                      "19 litre suya yüzde 1'lik çözeltiden 3 çay kaşığı")
    c[f"{k}-5"] = svg("KLOR 5 · BEKLE",
                      saat(300, 160, 90, (0, -0.55), (0, 0.8)) + t(300, 290, "30 dakika", "middle", "tb"),
                      "Saat: 30 dakika bekle")
    return c


def deprem_aninda():
    c = {}
    c["uyari"] = svg("UYARI · SARSINTI",
                     zemin(270) + iki_panel(kapi(196, 270, 78, 156, acik=False) + kisi(90, 270, 1.1, "yan") + ok(128, 180, 180, 180),
                               cok_kisi(440, 268, 1.25)).replace('fill-opacity=".45"', 'fill-opacity=".25"'),
                     "Kapıya koşan kişi yanlış; çökmüş, başını koruyan kişi doğru")
    c["adim-1"] = svg("ADIM 1 · ÇÖK",
                      zemin(270) + cok_kisi(300, 268, 1.5, kol="yere"),
                      "Diz üstü çökmüş kişi")
    c["adim-2"] = svg("ADIM 2 · KAPAN",
                      zemin(270) + cok_kisi(280, 268, 1.5),
                      "Çökmüş kişi kollarıyla başını ve ensesini koruyor")
    c["adim-3"] = svg("ADIM 3 · TUTUN",
                      zemin(270) + uzuv([[(356, 160), (356, 264)], [(520, 160), (520, 264)]], 13, ODUN) + kutu(326, 140, 226, 22, 5, renk="#c98a55")
                      + cok_kisi(250, 268, 1.25, tut=(350, 228)),
                      "Çökmüş kişi sabit bir masanın ayağına tutunuyor")
    c["adim-4"] = svg("ADIM 4 · KAL",
                      zemin(270) + cok_kisi(200, 268, 1.4) + "".join(f'<path class="titre" d="M{x} 110l12 18l-12 18l12 18l-12 18l12 18"/>' for x in (30, 56, 330, 356))
                      + saat(480, 130, 70),
                      "Sarsıntı bitene kadar yerinde kalan kişi")
    olcu = lambda x1, x2, yazi: (cizgi(x1, 280, x1, 318, "k") + cizgi(x2, 280, x2, 318, "k")
                                 + ok(x1 + 4, 304, x2 - 4, 304, "ls", True) + t((x1 + x2) / 2, 332, yazi, "middle", "ts"))
    c["adim-5"] = svg("ADIM 5 · UZAK DUR",
                      zemin(280) + kutu(20, 60, 120, 140, 4) + kutu(32, 72, 96, 116, 2, "ls f", "#bfe6f7") + yol("M44 84 l22 34 l-10 18 l20 38 M112 82 l-14 34 l16 22 l-12 26", "ls")
                      + cam_parca(140, 262, .8) + cam_parca(160, 244, .6) + cam_parca(172, 276, .6)
                      + cok_kisi(318, 278, 1.05)
                      + kutu(470, 50, 116, 230, 5, renk="#c98a55") + cizgi(470, 126, 586, 126) + cizgi(470, 200, 586, 200)
                      + kutu(482, 86, 24, 38, 2, "ls f", YARDIM) + kutu(506, 80, 22, 44, 2, "ls f", KAN) + kutu(490, 162, 40, 36, 2, "ls f", SARI_R)
                      + '<g transform="rotate(-24 448 150)">' + kutu(430, 128, 34, 44, 3, renk=OK_RENK) + "</g>" + ok(424, 186, 414, 226, "ls")
                      + olcu(150, 246, "uzak") + olcu(384, 470, "uzak"),
                      "Çökmüş kişi pencereden ve dolaptaki düşebilecek eşyalardan uzakta; aralar ölçü çizgisiyle gösterilmiş")
    vana = lambda x, y: daire(x, y, 22) + cizgi(x - 50, y, x - 22, y) + cizgi(x + 22, y, x + 50, y) + cizgi(x - 16, y - 34, x + 16, y - 34) + cizgi(x, y - 34, x, y - 22)
    c["adim-6"] = svg("ADIM 6 · KAPAT",
                      raf([(pano(0, 46, .46) + ok(-52, -46, -52, 14, "ls"), "ELEKTRİK"), (boru_vana(0, 26, .62, uzun=94), "GAZ"),
                           (musluk_vana(0, 34, .55), "SU"), (soba(-6, 52, .42) + yasak(0, 0, 52), "SOBA")]),
                      "Sarsıntı bitince elektrik şalteri, gaz ve su vanaları kapatılır; soba söndürülür")
    c["adim-7"] = svg("ADIM 7 · ÇIK",
                      zemin(270) + bina(30, 270, 140, 200) + canta(236, 210, .5) + kisi(250, 270, 1.05) + ok(310, 200, 390, 200)
                      + uzuv([[(490, 266), (490, 130)]], 9, METAL2) + kutu(410, 40, 160, 96, 12, renk=YESIL) + kisi(456, 124, .42, giysi="#ffffff") + kisi(490, 128, .46, giysi="#ffffff") + kisi(524, 124, .42, giysi="#ffffff")
                      + t(490, 24, "TOPLANMA ALANI", "middle"),
                      "Afet çantasıyla binadan çıkıp toplanma alanına giden kişi")
    c["disaridaysan"] = svg("DIŞARIDAYSAN",
                            zemin(280) + bina(30, 280, 110, 190) + direk(200, 280, 160) + agac(500, 280, 1, False)
                            + kisi(330, 280, .9) + ok(290, 200, 160, 200, "ls", True) + ok(370, 200, 450, 200, "ls", True),
                            "Dışarıda: bina, direk ve ağaçtan uzakta, açık alanda duran kişi")
    return c


def enkaz_altinda():
    c = {}
    leke = "".join(f'<circle class="dm" cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
                   ((150, 200, 3), (190, 180, 2), (230, 210, 3), (280, 190, 2), (330, 205, 3), (380, 185, 2), (420, 200, 3)))
    c["uyari"] = svg("UYARI · ENKAZ",
                     cizgi(W / 2, 10, W / 2, H - 30, "k") + uzuv([[(70, 250), (176, 160)]], 11, "#e8c48e") + daire(180, 156, 11, "l f", KAN) + alev(184, 150, 1.0) + yasak(140, 170, 116)
                      + buyuk_bas(400, 160, 62, bagiran=True) + dalga(474, 196, 3, 22) + t(450, 60, "SON ÇARE", "middle"),
                     "Kibrit ve çakmak yakma; bağırmayı son çareye sakla")
    tavan = (f'<g class="tasar"><path d="M-500 -300H1100V150L580 150L380 120L240 170L20 140L-500 150Z" fill="{TAS}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/></g>' + yol("M120 60l30 40l-14 30M400 40l-20 44M500 70l26 40", "ls"))
    c["adim-1"] = svg("ADIM 1 · KIPIRDAMA",
                      tavan + zemin(280) + yatan(110, 280, 2.1) + leke,
                      "Enkaz altında hareketsiz yatan kişi, havada toz")
    c["adim-2"] = svg("ADIM 2 · ÖRT",
                      buyuk_bas(280, 140, 100) + '<g transform="rotate(4 350 200)">' + kutu(306, 158, 84, 84, 14) + cizgi(322, 184, 376, 184, "ls") + cizgi(322, 206, 376, 206, "ls") + "</g>"
                      + uzuv([[(470, 340), (396, 222)]], 32, TEN) + uzuv([[(520, 420), (478, 352)]], 46, YARALI) + uzuv([[(396, 222), (364, 176)], [(390, 226), (352, 204)]], 15, TEN),
                      "Mendil ya da giysiyle kapatılmış ağız ve burun")
    c["adim-3"] = svg("ADIM 3 · VUR",
                      boru_yatay(20, 580, 160, 24) + uzuv([[(170, 330), (252, 246)]], 30, TEN) + uzuv([[(110, 392), (166, 334)]], 44, YARALI)
                      + yol("M250 238 l16 -32 l34 -8 l26 20 l-6 32 l-34 12 l-28 -6 z", "l f", TAS) + uzuv([[(252, 246), (290, 242)]], 20, TEN) + kivilcim(300, 184, .8)
                      + dalga(130, 110, 3, 20, -1) + dalga(470, 110, 3, 20, 1)
                      + t(300, 60, "TIK  TIK  TIK", "middle", "tb"),
                      "Elde tutulan taşla boruya vuruluyor, ses borudan yayılıyor")
    c["adim-4"] = svg("ADIM 4 · SES ÇIKAR",
                      duduk(240, 170, 1.6) + dalga(330, 170, 4, 30, 1),
                      "Düdük öttürülüyor, ses dalgaları yayılıyor")
    c["adim-5"] = svg("ADIM 5 · ARA",
                      telefon(300, 270, 1.5) + "".join(kutu(396 + i * 34, 150 - i * 26, 22, 34 + i * 26, 5, renk=YESIL) for i in range(4)),
                      "Telefon ekranında 112, çekim çubukları")
    c["adim-6"] = svg("ADIM 6 · BAĞIR",
                      buyuk_bas(190, 140, 96, bagiran=True) + dalga(320, 190, 4, 28, 1)
                      + t(440, 50, "SON ÇARE", "middle", "tb"),
                      "Bağırmak yalnızca son çare; çok toz yutturur")
    return c


def gecici_barinak():
    c = {}
    c["uyari"] = svg("UYARI · BARINAK",
                     zemin(280) + bina(40, 280, 140, 200, hasar=True) + yasak(110, 180, 96)
                     + cadir(480, 280, 170, 130) + ok(220, 240, 384, 240, "l", True),
                     "Hasarlı binaya girme; barınak binadan uzakta")
    c["adim-1"] = svg("ADIM 1 · YER SEÇ",
                      zemin(260) + f'<path d="M372 262Q440 262 450 300T540 380H900V262Z" fill="{SU}" class="tasar"/>' + yol("M372 262Q440 262 450 300T540 380", "l tasar") + yol("M480 292q15 -8 30 0t30 0M520 322q15 -8 30 0t30 0", "beyaz")
                      + yatan(70, 258, 1.5) + ok(66, 290, 322, 290, "ls", True) + tik(190, 130, 1.4) + carpi(500, 180, 26),
                      "Düz, uzanacak kadar geniş yer doğru; dere kenarı yanlış")
    c["adim-2"] = svg("ADIM 2 · UZAK DUR",
                      zemin(280) + agac(90, 280, 1.3, kuru=True) + yol("M430 280 L480 70 L600 50 V280Z", "l f", TAS) + daire(456, 120, 20, "l f", TAS) + daire(440, 176, 14, "l f", TAS) + ok(420, 170, 410, 226, "ls")
                      + cadir(290, 280, 120, 96) + ok(222, 250, 142, 250, "ls", True) + ok(358, 250, 420, 250, "ls", True),
                      "Barınak kuru ağaçtan ve kaya düşebilecek yamaçtan uzakta")
    c["adim-3"] = svg("ADIM 3 · GER",
                      zemin(280) + uzuv([[(160, 276), (160, 120)]], 13, ODUN) + uzuv([[(150, 136), (412, 274)]], 17, BRANDA) + yatan(180, 278, .8)
                      + "".join(egri_ok(f"M590 {y} q-30 -14 -60 0 t-56 0") for y in (170, 215)) + t(530, 130, "RÜZGÂR", "middle"),
                      "Yandan görünüş: iki direk arasına gerilmiş branda, sırtı rüzgâra dönük")
    c["adim-4"] = svg("ADIM 4 · BAĞLA",
                      zemin(280) + uzuv([[(100, 276), (100, 60)], [(500, 276), (500, 60)]], 20, ODUN) + yol("M112 200H488L520 276H80Z", "l f", BRANDA) + ip("M100 200H500", SARI_R, 6)
                      + kisi(300, 296, 1.15) + cizgi(210, 200, 210, 296, "k") + t(200, 180, "bel hizası", "middle")
                      + "".join(yol(f"M{x} 296 l-9 -30 h18 z", "l f", KOYU) for x in (90, 430, 510)),
                      "İp bel yüksekliğinde bağlı; alt kenar kazıklarla yerde")
    c["adim-5"] = svg("ADIM 5 · KAPAT",
                      zemin(280) + cadir(320, 280, 230, 150)
                      + "".join(daire(x, y, r, "l f", YAPRAK) for x, y, r in ((190, 256, 26), (216, 234, 24), (232, 262, 22)))
                      + canta(456, 280, .6) + ruzgar(20, [190, 230], "RÜZGÂR"),
                      "Barınağın yanları çalı ve çantayla rüzgâra karşı kapatılmış")
    yaprak = "".join(f'<ellipse class="ls" cx="{x}" cy="{258 + (i % 2) * 6}" rx="16" ry="6"/>' for i, x in enumerate(range(130, 480, 26)))
    c["adim-6"] = svg("ADIM 6 · YALIT",
                      zemin(280) + "".join(f'<ellipse class="ls f" cx="{x}" cy="{262 + (i % 2) * 9}" rx="22" ry="9" style="fill:{"#d9a03c" if i % 3 else "#c0772f"}"/>' for i, x in enumerate(range(90, 520, 22)))
                      + yatan(120, 254, 2.1),
                      "Yere serilmiş kuru yaprakların üstünde yatan kişi")
    c["adim-7"] = svg("ADIM 7 · KÜÇÜK TUT",
                      zemin(280) + iki_panel(cadir_kesit(150, 280, 270, 210) + yatan(94, 278, .7), cadir_kesit(450, 280, 210, 110) + yatan(394, 278, .7), sol_ok=False).replace('fill-opacity=".45"', 'fill-opacity=".25"'),
                      "Büyük barınak yanlış; ancak sığacak kadar küçük barınak doğru")
    return c


def soguk_isinma():
    c = {}
    gomlek = lambda x, y, s=1.0, renk="#5a9bd5": yol(f"M{x - 30 * s} {y - 120 * s} L{x - 70 * s} {y - 95 * s} L{x - 55 * s} {y - 70 * s} L{x - 40 * s} {y - 78 * s} "
                                     f"V{y} H{x + 40 * s} V{y - 78 * s} L{x + 55 * s} {y - 70 * s} L{x + 70 * s} {y - 95 * s} L{x + 30 * s} {y - 120 * s} "
                                     f"Q{x} {y - 100 * s} {x - 30 * s} {y - 120 * s} Z", "l f", renk)
    damlalar = lambda x, y: "".join(yol(f"M{x + dx} {y + dy} q6 10 0 14 q-6 -4 0 -14", "su") for dx, dy in ((-20, 0), (10, 20), (-6, 50), (18, 64)))
    c["uyari"] = svg("UYARI · SOĞUK",
                     gomlek(140, 270, 1.3) + damlalar(140, 150) + "".join(ok(140 + a, 180 + b, 140 + a * 1.8, 180 + b * 1.8, "ls") for a, b in ((-72, -44), (72, -44), (-72, 44), (72, 44)))
                     + cizgi(320, 30, 320, H - 40, "k") + cadir_kesit(470, 280, 220, 180) + alev(470, 278, .9) + yasak(470, 200, 100),
                     "Islak giysi ısıyı hızla çeker; çadırda ateş yakma")
    c["adim-1"] = svg("ADIM 1 · ÖRT",
                      yol("M176 336Q180 270 262 256H338Q420 270 424 336Z", "l f", YARALI) + kafa(300, 150, 72) + bere(300, 150, 72)
                      + uzuv([[(246, 232), (300, 246), (354, 232)]], 34, KAN) + uzuv([[(346, 244), (352, 316)]], 28, KAN) + yol("M342 326v14M352 328v14M362 326v14", "ls")
                      + etiket(370, 86, 440, 70, "baş", c="tb") + etiket(362, 238, 440, 238, "boyun", c="tb"),
                      "Bere ve atkıyla örtülmüş baş ve boyun")
    c["adim-2"] = svg("ADIM 2 · KATLA",
                      gomlek(300, 312, 1.7, "#f2c14e") + gomlek(300, 296, 1.42, "#3aa39a") + gomlek(300, 282, 1.15),
                      "Üst üste giyilmiş birkaç ince, bol kat giysi")
    c["adim-3"] = svg("ADIM 3 · KURU KAL",
                      gomlek(140, 260) + damlalar(140, 170) + t(140, 300, "ıslak", "middle") + ok(250, 190, 350, 190)
                      + gomlek(460, 260) + tik(460, 70) + t(460, 300, "kuru", "middle"),
                      "Islak giysi kuru olanla değiştiriliyor")
    c["adim-4"] = svg("ADIM 4 · TERLEME",
                      gomlek(190, 290, 1.35, "#f2c14e") + yol("M190 150L164 290H216Z", "l f") + sicak(168, 110, 3)
                      + ok(310, 190, 390, 190) + gomlek(500, 290, 1.1),
                      "Isınınca fermuarı aç ya da bir kat çıkar")
    dallar = "".join(cizgi(x, 262, x + 60, 256, "ls") for x in range(120, 470, 24))
    c["adim-5"] = svg("ADIM 5 · YALIT",
                      zemin(280) + "".join(uzuv([[(x, 276), (x + 60, 264)]], 9, ODUN) for x in range(80, 490, 30)) + ortu(74, 236, 460, 24) + yatan(110, 236, 2.3),
                      "Yere değil, dal ve battaniye üstüne uzanan kişi")
    c["adim-6"] = svg("ADIM 6 · DARALT",
                      zemin(280) + cadir_kesit(380, 280, 260, 180) + kisi(380, 278, .8) + kutu(222, 190, 34, 90, 5, renk=ODUN) + ruzgar(30, [200, 240]),
                      "Küçük barınak; girişi rüzgâra karşı kapatılmış")
    c["adim-7"] = svg("ADIM 7 · KOLLA",
                      zemin(280) + kisi(180, 280, 1.15, giysi=YARALI) + kisi(420, 280, 1.15)
                      + "".join(f'<path class="titre" d="M{x} 130l10 14l-10 14l10 14l-10 14l10 14"/>' for x in (120, 232)) + bulut(290, 60, renk="#ffffff") + t(300, 58, "?", "middle", "tb"),
                      "Yanındakinin titremesine ve konuşmasına dikkat et")
    return c


def yon_bulma():
    c = {}
    pusula = daire(300, 170, 116, "l f", SARI_R) + daire(300, 170, 98, "l f") + yol("M300 80 L318 170 L300 260 L282 170 Z", "l") + '<path d="M300 80 L318 170 L282 170 Z" fill="#d31f35"/>' + t(300, 40, "K", "middle", "tb")
    c["uyari"] = svg("UYARI · YAKLAŞIK", pusula,
                     "Pusula: harita ve pusulan varsa onları kullan")
    cubuk = lambda: zemin(270) + uzuv([[(200, 264), (200, 140)]], 11, ODUN)
    tas = lambda x, n: f'<ellipse class="l f" cx="{x}" cy="264" rx="22" ry="12" style="fill:{TAS}"/>' + t(x, 308, n, "middle")
    c["adim-1"] = svg("ADIM 1 · DİK",
                      cubuk() + gunes(470, 80) + ok(170, 270, 170, 140, "ls", True) + t(160, 210, "1 m", "end"),
                      "Düz yere dikilmiş 1 metrelik çubuk, güneş")
    c["adim-2"] = svg("ADIM 2 · İŞARETLE",
                      cubuk() + gunes(80, 80) + cizgi(200, 268, 360, 268, "k") + tas(360, "1 · BATI"),
                      "Gölgenin ucuna konan ilk taş: batı")
    c["adim-3"] = svg("ADIM 3 · BEKLE",
                      cubuk() + cizgi(200, 268, 360, 268, "k") + tas(360, "1") + saat(470, 110, 50, (0.3, -0.5), (0.5, 0.5))
                      + t(470, 190, "10–15 dk", "middle"),
                      "Saat: 10 ile 15 dakika bekle")
    c["adim-4"] = svg("ADIM 4 · İŞARETLE",
                      zemin(200) + cizgi(160, 220, 420, 244, "k") + cizgi(160, 220, 340, 316, "k") + uzuv([[(160, 220), (160, 70)]], 13, ODUN)
                      + "".join(f'<ellipse class="l f" cx="{x}" cy="{y}" rx="26" ry="15" style="fill:{TAS}"/>' + t(x + 44, y + 10, n, "start", "tb") for x, y, n in ((420, 244, "1"), (340, 316, "2"))),
                      "Gölgenin yeni ucuna konan ikinci taş")
    c["adim-5"] = svg("ADIM 5 · ÜSTTEN",
                      f'<ellipse class="l f" cx="160" cy="170" rx="22" ry="13" style="fill:#a7afb3"/><ellipse class="l f" cx="440" cy="170" rx="22" ry="13" style="fill:#a7afb3"/>'
                      + cizgi(178, 170, 422, 170) + t(160, 220, "1", "middle", "tb") + t(440, 220, "2", "middle", "tb")
                      + t(160, 120, "BATI", "middle") + t(440, 120, "DOĞU", "middle") + t(24, 30, "üstten görünüş", c="ts"),
                      "Üstten: iki taşı birleştiren çizgi batı-doğu yönü")
    c["adim-6"] = svg("ADIM 6 · DUR",
                      f'<ellipse class="l f" cx="140" cy="220" rx="22" ry="13" style="fill:#a7afb3"/><ellipse class="l f" cx="460" cy="220" rx="22" ry="13" style="fill:#a7afb3"/>'
                      + cizgi(158, 220, 442, 220, "k") + t(140, 260, "1 · solunda", "middle", "ts") + t(460, 260, "2 · sağında", "middle", "ts")
                      + f'<ellipse class="l f" cx="300" cy="224" rx="50" ry="20" style="fill:{YARALI}"/>' + daire(300, 220, 24, "l f", SAC) + ok(300, 190, 300, 80)
                      + t(300, 62, "KUZEY", "middle", "tb") + t(24, 30, "üstten görünüş", c="ts"),
                      "Üstten: ilk taş solda, ikinci sağda; yüzün kuzeye")
    yildiz = lambda x, y, r=5: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffe9a8"/>'
    merak, dubhe = (120, 185), (150, 180)                     # kepçenin ucundaki iki yıldız
    kutup = (dubhe[0] + 5 * (dubhe[0] - merak[0]), dubhe[1] + 5 * (dubhe[1] - merak[1]))
    kepce = [merak, dubhe, (156, 226), (118, 230), (98, 262), (90, 296), (60, 320)]
    kralice = [(410, 120), (440, 160), (470, 125), (500, 162), (530, 120)]
    c["gece-kutup-yildizi"] = svg("GECE · KUTUP YILDIZI",
                                  yol(f"M{merak[0]} {merak[1]} L{dubhe[0]} {dubhe[1]} L156 226 L118 230 Z M118 230 L98 262 L90 296 L60 320", "beyaz") + yol("M410 120 L440 160 L470 125 L500 162 L530 120", "beyaz")
                                  + f'<path d="M{dubhe[0]} {dubhe[1]}L{kutup[0]} {kutup[1]}M470 125L{kutup[0]} {kutup[1]}" stroke="#ffd23f" stroke-width="5" stroke-dasharray="11 10" stroke-linecap="round"/>'
                                  + "".join(yildiz(x, y, 8) for x, y in kepce + kralice)
                                  + f'<path transform="translate({kutup[0]} {kutup[1]})" d="M0 -30L7 -9L30 0L7 9L0 30L-7 9L-30 0L-7 -9Z" fill="#ffd23f"/>'
                                  + t(kutup[0], 78, "KUTUP YILDIZI", "middle", "gece") + t(kutup[0], 110, "KUZEY", "middle", "gece")
                                  + t(268, 226, "aranın 5 katı", "middle", "gece") + t(90, 150, "Büyük Ayı", "middle", "gece") + t(470, 204, "Kraliçe (W)", "middle", "gece"),
                                  "Büyük Ayı'nın uçtaki iki yıldızının arası 5 kat uzatılınca Kutup Yıldızı; karşı tarafta Kraliçe", zemin_renk="gece")
    # saat: akrep güneşe (sol üst), 1 ile akrep arasının ortası güney
    import math
    akrep_aci = math.radians(-150)       # sol üst
    bir_aci = math.radians(-60)          # saatteki 1
    orta = (akrep_aci + bir_aci) / 2
    cx, cy, r = 230, 205, 100
    c["akrep-yelkovanli-saatle"] = svg("SAATLE · GÜNEY",
                                       daire(cx, cy, r, "l f") + "".join(t(cx + 80 * math.cos(math.radians(-90 + 30 * i)), cy + 80 * math.sin(math.radians(-90 + 30 * i)) + 8, str(i or 12), "middle", "ts") for i in range(12))
                                       + gunes(cx + 150 * math.cos(akrep_aci), cy + 125 * math.sin(akrep_aci), 26)
                                       + f'<path d="M{cx} {cy}L{cx + 62 * math.cos(akrep_aci):.1f} {cy + 62 * math.sin(akrep_aci):.1f}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
                                       + cizgi(cx, cy, cx + 96 * math.cos(bir_aci), cy + 96 * math.sin(bir_aci), "k")
                                       + ok(cx, cy, cx + 145 * math.cos(orta), cy + 145 * math.sin(orta)) + daire(cx, cy, 8, "", INK)
                                       + t(cx + 60 + 145 * math.cos(orta), cy + 4 + 145 * math.sin(orta), "GÜNEY", "start", "tb")
                                       + t(470, 230, "akrep güneşe", "middle") + t(470, 262, "akrep ile 1'in ortası", "middle"),
                                       "Akrep güneşe çevrilmiş; akrep ile 1 arasının ortası güneyi gösterir")
    return c


def yardim_sinyali():
    c = {}
    c["uyari"] = svg("UYARI · SİNYAL",
                     telefon(130, 300, 1.9) + cizgi(W / 2, 30, W / 2, H - 40, "k") + zemin(300)
                     + "".join(f'<path d="M{x} 298l10 -30l10 30l10 -24l10 24" fill="none" stroke="#2f7d4a" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>' for x in range(330, 580, 42))
                     + alev(452, 292, 1.3) + yasak(452, 210, 116),
                     "Telefon çekiyorsa önce 112; otlukta sinyal ateşi yakma")
    c["adim-1"] = svg("ADIM 1 · SEÇ",
                      f'<g class="tasar"><path d="M-500 330Q200 320 300 150Q400 320 1100 330V900H-500Z" fill="{TOPRAK[_KAT]}"/><path class="l" d="M-500 330Q200 320 300 150Q400 320 1100 330"/></g>'
                      + kisi(300, 160, .95, "yukari") + agac(130, 300, .8) + agac(480, 300, .8),
                      "Tepenin açık, yüksek yerinde kollarını sallayan kişi")
    c["adim-2"] = svg("ADIM 2 · ÖTTÜR",
                      duduk(200, 170, 1.6) + dalga(290, 170, 5, 30, 1) + t(300, 290, "1,6 km", "middle"),
                      "Düdük öttürülüyor; ses 1,6 kilometreye kadar duyulabilir")
    c["adim-3"] = svg("ADIM 3 · YANSIT",
                      gunes(80, 60, 34) + isin((130, 96), (262, 236)) + isin((292, 236), (440, 116)) + helikopter(490, 90)
                      + uzuv([[(268, 330), (274, 290)]], 26, TEN) + uzuv([[(262, 390), (266, 340)]], 38, YARALI) + '<g transform="rotate(-6 276 252)">' + kutu(236, 224, 80, 58, 6, renk="#bfe6f7") + yol("M252 262l18 -24M270 266l22 -28", "beyaz") + "</g>"
                      + t(350, 280, "ayna", "start"),
                      "Güneş ışığı aynayla helikoptere yansıtılıyor")
    c["adim-4"] = svg("ADIM 4 · SER",
                      t(24, 30, "üstten görünüş", c="ts")
                      + "".join(f'<rect x="{x}" y="{y}" width="46" height="28" rx="3" transform="rotate({a} {x + 23} {y + 14})" fill="#ff7a1a" stroke="#14212b" stroke-width="2"/>'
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
                      zemin(290) + "".join(bulut(x, y, renk="#ffffff") for x, y in ((320, 40), (270, 88), (310, 140))) + alev(300, 288, 1.4)
                      + "".join(f'<ellipse class="ls f" cx="{x}" cy="{y}" rx="26" ry="12" transform="rotate({a} {x} {y})" style="fill:{YAPRAK}"/>' for x, y, a in ((262, 214, -20), (300, 200, 8), (340, 216, 24))) + t(390, 220, "yeşil yaprak", "start"),
                      "Ateşin üstüne atılan yeşil yapraklar beyaz duman çıkarıyor")
    nokta = lambda x: daire(x, 234, 13, "l f", SARI_R)
    uzun = lambda x: kutu(x - 26, 221, 52, 26, 13, renk=SARI_R)
    c["adim-7"] = svg("ADIM 7 · SOS",
                      yol("M222 70L560 0V200L222 130Z", "", "#fff3a8") + fener(150, 100, 1.5)
                      + "".join(nokta(x) for x in (80, 116, 152)) + "".join(uzun(x) for x in (226, 290, 354)) + "".join(nokta(x) for x in (428, 464, 500))
                      + t(116, 290, "3 kısa", "middle") + t(290, 290, "3 uzun", "middle") + t(464, 290, "3 kısa", "middle")
                      + t(420, 118, "S O S", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:56px"'),
                      "Fenerle SOS: üç kısa, üç uzun, üç kısa")
    return c


# ------------------------------------------------------------------ yiyecek parçaları
def sogutucu(x, y, w=200, h=110, ic=None, acik=False, yazi=None):
    """buzlu soğutucu kap; (x,y) sol alt köşe. ic: 'dolu' | 'yari' | 'eriyen' buz küplerini gösterir."""
    g = kutu(x, y - h, w, h, 12, renk="#3b82c4" if not ic else "#d8eefa")
    if ic:
        sinir = {"dolu": y - h + 12, "yari": y - h / 2, "eriyen": y - h / 2 + 10}[ic]
        k = 22
        for cy in range(int(y - 12 - k), int(sinir) - 1, -(k + 6)):
            for cx in range(int(x + 12), int(x + w - 12 - k) + 1, k + 8):
                g += f'<rect x="{cx}" y="{cy}" width="{k}" height="{k}" rx="5" fill="#fff" stroke="{SU2}" stroke-width="3"/>'
        if ic == "eriyen":
            g += f'<rect class="suf" x="{x + 4}" y="{y - 26}" width="{w - 8}" height="22" rx="6"/>'
        g += kutu(x, y - h, w, h, 12, "l")
    kapak = kutu(x + w / 2 - 24, y - h - 34, 48, 14, 5, renk=INK) + kutu(x - 8, y - h - 24, w + 16, 28, 8, renk="#fff")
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
                f"Q{x + r + 12 * s} {y - b / 2} {x + r} {y - b} Q{x} {y - b - 30 * s} {x - r} {y - b} Z", "l f", METAL)
        g += yol(f"M{x - r - 5 * s} {y - b * .7}Q{x} {y - b * .58} {x + r + 5 * s} {y - b * .7}V{y - b * .25}Q{x} {y - b * .13} {x - r - 5 * s} {y - b * .25}Z", "ls f", KAN)
        return g + yol(f"M{x - r} {y - b} Q{x} {y - b + 8 * s} {x + r} {y - b}", "ls") + (t(x, y - b / 2 + 6, yazi, "middle", "ts") if yazi else "")
    if hal == "ezik":
        sol = f"L{x - r} {y - b * 0.7} L{x - r + 14 * s} {y - b * 0.55} L{x - r + 4 * s} {y - b * 0.38} L{x - r} {y - ry}"
    else:
        sol = f"L{x - r} {y - ry}"
    g = f'<path class="l f" d="M{x - r} {y - b} {sol} A{r} {ry} 0 0 0 {x + r} {y - ry} V{y - b} Z"{_dolgu(METAL)}/>'
    ic_sol = x - r + (14 * s if hal == "ezik" else 0)
    g += yol(f"M{ic_sol} {y - b * .72}Q{x} {y - b * .6} {x + r} {y - b * .72}V{y - b * .28}Q{x} {y - b * .16} {ic_sol if hal != 'ezik' else x - r + 6 * s} {y - b * .28}Z", "ls f", KAN if not yazi else "#fff")
    if acik:
        g += f'<ellipse class="l f" cx="{x - r * 0.6}" cy="{y - b - 30 * s}" rx="{r}" ry="{ry}" transform="rotate(-35 {x - r} {y - b})"{_dolgu(METAL)}/>'
    g += f'<ellipse class="l f" cx="{x}" cy="{y - b}" rx="{r}" ry="{ry}"{_dolgu("#d98f3f" if acik else "#e9eff2")}/>'
    if hal == "sizinti":
        g += f'<ellipse class="suf" cx="{x + 30 * s}" cy="{y + 4}" rx="{34 * s}" ry="{7 * s}"{_dolgu("#b7975f")}/>'
        g += "".join(damla(x + dx * s, y - dy * s, 1.0 * s) for dx, dy in ((r / s + 6, 40), (r / s + 10, 16)))
    if hal == "pas":
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y - dy * s}" r="{rr * s * 1.2}" fill="#a5501c"/>'
                     for dx, dy, rr in ((-14, 20, 6), (-4, 30, 4), (12, 54, 7), (18, 22, 4), (-18, 60, 5), (4, 66, 3), (-8, 44, 3)))
    if yazi:
        g += t(x, y - b / 2 + 4, yazi, "middle", "ts")
    return g


def damla(x, y, s=1.0):
    return f'<path fill="{SU}" stroke="{INK}" stroke-width="3" stroke-linejoin="round" d="M{x} {y - 16 * s} Q{x + 11 * s} {y - 1 * s} {x} {y + 4 * s} Q{x - 11 * s} {y - 1 * s} {x} {y - 16 * s}Z"/>'


def et(x, y, s=1.0):
    """et parçası (kemikli); (x,y) merkez"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y + dy * s:.1f}"
    return (yol(f"M{P(-60, 0)} Q{P(-40, -50)} {P(20, -40)} Q{P(70, -30)} {P(60, 10)} Q{P(40, 50)} {P(-20, 40)} Q{P(-70, 35)} {P(-60, 0)} Z", "l f", "#e0596a")
            + daire(x, y, 13 * s, "ls f", "#fff") + yol(f"M{P(-44, 4)} Q{P(-30, -30)} {P(18, -24)}", "beyaz"))


def sut(x, y, s=1.0):
    """süt kutusu; (x,y) taban ortası"""
    w, h = 50 * s, 90 * s
    return (yol(f"M{x - w / 2} {y - h} L{x - w / 2 + 8 * s} {y - h - 24 * s} H{x + w / 2 - 8 * s} L{x + w / 2} {y - h}Z", "l f", "#3b82c4") + kutu(x - w / 2, y - h, w, h, 2)
            + kutu(x - w / 2, y - 26 * s, w, 26 * s, 0, "l f", "#3b82c4") + t(x, y - h / 2, "SÜT", "middle", "ts"))


def cuval(x, y, s=1.0, acik=False, yazi=None):
    """çuval / paket; (x,y) taban ortası"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = ""
    if acik:
        g += yol(f"M{P(-36, 108)} L{P(-50, 130)} L{P(50, 130)} L{P(36, 108)}Z", "l f", "#c89f63")
    g += yol(f"M{P(-50, 0)} Q{P(-62, 60)} {P(-36, 110)} L{P(36, 110)} Q{P(62, 60)} {P(50, 0)} Z", "l f", "#e3c08a")
    if acik:
        g += f'<ellipse class="l f" cx="{x}" cy="{y - 112 * s}" rx="{36 * s}" ry="{9 * s}"/>'
    else:
        g += yol(f"M{P(-14, 108)} L{P(-20, 134)} L{P(20, 134)} L{P(14, 108)}Z", "l f", "#c89f63")
    return g + (t(x, y - 46 * s, yazi, "middle", "ts") if yazi else "")


def kavanoz(x, y, s=1.0):
    """kapağı sıkı kavanoz; (x,y) taban ortası"""
    w, h = 80 * s, 100 * s
    d = (f"M{x - w / 2 + 6 * s} {y - h} Q{x - w / 2} {y - h + 14 * s} {x - w / 2} {y - h + 26 * s} V{y - 8 * s} Q{x - w / 2} {y} {x - w / 2 + 10 * s} {y} "
         f"H{x + w / 2 - 10 * s} Q{x + w / 2} {y} {x + w / 2} {y - 8 * s} V{y - h + 26 * s} Q{x + w / 2} {y - h + 14 * s} {x + w / 2 - 6 * s} {y - h} Z")
    return (yol(d, "l f", "#e8f6fd") + f'<rect x="{x - w / 2 + 3 * s}" y="{y - h * 0.62}" width="{w - 6 * s}" height="{h * 0.62 - 3 * s}" rx="{7 * s}" fill="#d9a441"/>' + yol(d)
            + kutu(x - w / 2 + 2 * s, y - h - 20 * s, w - 4 * s, 22 * s, 5, renk=YARDIM))


def bocek(x, y, s=1.0):
    g = "".join(cizgi(x + dx * s, y, x + (dx + ex) * s, y + ey * s, "ls") for dx in (-4, 2, 8) for ex, ey in ((-6, 12), (-6, -12)))
    return g + "".join(f'<ellipse cx="{x + dx * s}" cy="{y}" rx="{rx * s}" ry="{ry * s}" fill="{INK}"/>' for dx, rx, ry in ((-14, 7, 6), (0, 7, 6), (14, 10, 8)))


def gunes(x, y, r=28):
    import math
    isin = "".join(f'<path d="M{x + (r + 10) * math.cos(a):.1f} {y + (r + 10) * math.sin(a):.1f}L{x + (r + 24) * math.cos(a):.1f} {y + (r + 24) * math.sin(a):.1f}" stroke="{TURUNCU}" stroke-width="9" stroke-linecap="round"/>'
                   for a in (i * math.pi / 4 for i in range(8)))
    return isin + daire(x, y, r, "l f", "#ffd23f")


def sicak(x, y, n=3):
    """sıcaklık dalgaları, yukarı"""
    return "".join(f'<path class="sicak" style="animation-delay:{i * .2:.1f}s" d="M{x + i * 22} {y} q-9 -12 0 -24 t0 -24"/>' for i in range(n))


def cadir(x, y, w=220, h=150):
    """çadır; (x,y) taban ortası"""
    return (yol(f"M{x - w / 2} {y} L{x} {y - h} L{x + w / 2} {y} Z", "l f", TURUNCU)
            + yol(f"M{x - 38} {y} L{x} {y - h * 0.66} L{x + 38} {y}Z", "l f", KOYU))


def kasa(x, y, w=140, h=60):
    """tahta kasa; (x,y) sol alt"""
    return kutu(x, y - h, w, h, 3, renk="#d9a86a") + "".join(cizgi(x, y - h + k * h / 3, x + w, y - h + k * h / 3, "ls") for k in (1, 2)) + \
        kutu(x, y - h, 14, h, 2, "ls f", ODUN) + kutu(x + w - 14, y - h, 14, h, 2, "ls f", ODUN)


def buyutec(x, y, r=50):
    return (f'<path d="M{x + r * 0.74} {y + r * 0.74}L{x + r * 1.5} {y + r * 1.5}" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M{x + r * 0.95} {y + r * 0.95}L{x + r * 1.5} {y + r * 1.5}" stroke="{TURUNCU}" stroke-width="11" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e8f6fd" fill-opacity=".35" stroke="{INK}" stroke-width="9"/>')


def yiyecek_saklama():
    c = {}
    c["uyari"] = svg("UYARI · YİYECEK",
                     buyuk_bas(130, 130, 78) + uzuv([[(218, 172), (330, 150)]], 9, METAL) + f'<ellipse class="l f" cx="212" cy="172" rx="22" ry="14" style="fill:#9c8b3a"/>' + yasak(190, 160, 140)
                     + cop_kutusu(470, 290, 1.5),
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
                      + zemin(280) + kutu(32, 130, 16, 150, 3, renk=ODUN) + f'<ellipse class="l f" cx="100" cy="112" rx="88" ry="44" style="fill:{YAPRAK}"/>'
                      + sogutucu(66, 278, 116, 70) + tik(100, 30, 1.0) + t(100, 326, "gölgede", "middle")
                      + sogutucu(242, 278, 116, 70)
                      + yol("M226 206 Q300 176 374 206 L380 262 Q372 272 364 262 L356 226 Q300 210 244 226 L236 262 Q228 272 220 262 Z", "l f")
                      + tik(300, 30, 1.0)
                      + gunes(540, 84, 24) + sogutucu(442, 278, 116, 70) + sicak(470, 176) + carpi(440, 40, 20)
                      + t(500, 326, "güneşte", "middle"),
                      "Soğutucu kap ağaç gölgesinde ya da üstü örtülü; güneşte bırakılmaz")
    c["adim-3"] = svg("ADIM 3 · AZ AÇ",
                      zemin(290) + sogutucu(60, 288, 190, 110, acik=True, yazi="İÇECEK")
                      + sise(110, 196, .55) + sise(150, 192, .6) + sise(190, 196, .55)
                      + egri_ok("M120 70 q40 -30 80 0", "ls")
                      + sogutucu(350, 288, 190, 110, yazi="YİYECEK") + tik(445, 120, 1),
                      "İçecekler ayrı kapta; yiyecek kabının kapağı kapalı")
    c["adim-4"] = svg("ADIM 4 · DOLDUR",
                      iki_panel(sogutucu(55, 270, 190, 140, ic="dolu") + t(150, 315, "dolu", "middle", "ts"),
                                sogutucu(355, 270, 190, 140, ic="yari") + t(450, 315, "yarı boş", "middle", "ts"), sol_ok=True),
                      "Dolu soğutucu kap soğuğu daha uzun tutar")
    c["adim-5"] = svg("ADIM 5 · BUZU YENİLE",
                      sogutucu(50, 290, 230, 140, ic="eriyen", acik="sol")
                      + damla(90, 170) + damla(240, 175) + etiket(150, 278, 120, 318, "eriyen buz", c="ts")
                      + kutu(410, 130, 140, 120, 8) + t(480, 120, "BUZ", "middle")
                      + "".join(f'<rect x="{x}" y="{y}" width="26" height="26" rx="3" class="ls f" style="fill:#cdeefb"/>'
                                for x, y in ((425, 150), (460, 152), (497, 148), (430, 190), (468, 194), (505, 190)))
                      + egri_ok("M400 190 Q350 120 300 175"),
                      "Buz erimeye başlayınca hemen yeni buz koy")
    c["adim-6"] = svg("ADIM 6 · SAATİ SAY",
                      cizgi(300, 20, 300, H - 20, "k")
                      + saat(140, 110, 82, (0.43, -0.25), (0, -0.8)) + t(140, 236, "2 saat", "middle", "tb")
                      + t(140, 276, "soğuktan çıkan", "middle") + t(140, 306, "et, süt, yemek", "middle")
                      + saat(460, 110, 82, (0.25, -0.43), (0, -0.8)) + t(460, 236, "1 saat", "middle", "tb") + gunes(346, 280, 14) + t(386, 290, "32 °C üstü"),
                      "Soğuktan çıkan bozulabilir yiyecek 2 saat içinde; 32 derecenin üstünde 1 saat içinde yenir")
    c["adim-7"] = svg("ADIM 7 · AÇIK KONSERVE",
                      konserve(150, 270, 1.6, acik=True)
                      + saat(440, 170, 60) + yasak(440, 170, 90),
                      "Soğutma yoksa açılan konserve bekletilmeden yenir")
    k = "KURU YİYECEK"
    c["kuru-yiyecegi-sakla-1"] = svg(f"{k} 1 · SERİN TUT",
                                     iki_panel(zemin(280) + cadir(150, 280, 230, 160) + konserve(140, 278, .45) + konserve(162, 278, .45)
                                               + t(150, 318, "serin, kuru, karanlık", "middle", "ts"),
                                               gunes(540, 135, 24) + konserve(410, 278, .9) + konserve(470, 278, .9) + sicak(410, 170)
                                               + t(450, 318, "güneş alan yer", "middle", "ts"), sol_ok=True),
                                     "Kuru ve konserve yiyecek çadırın içinde serin ve karanlıkta; güneşte değil")
    c["kuru-yiyecegi-sakla-2"] = svg(f"{k} 2 · YERDEN KALDIR",
                                     iki_panel(kasa(80, 280, 140, 70) + konserve(115, 210, .75) + konserve(165, 210, .75) + cuval(205, 210, .45),
                                               yol("M320 230 Q450 310 580 230", "l") + '<path class="suf" d="M352 248 Q450 300 548 248 Z"/>'
                                               + yol("M370 256 q20 -8 40 0 t40 0 t40 0 t40 0", "su") + konserve(430, 280, .8) + konserve(480, 276, .8), sol_ok=True),
                                     "Yiyecek kasanın üstünde, yerden yüksekte; su basan çukurda değil")
    c["kuru-yiyecegi-sakla-3"] = svg(f"{k} 3 · SIKI KAPAT",
                                     cuval(130, 280, 1.1, acik=True, yazi="UN")
                                     + ok(225, 190, 330, 190)
                                     + kavanoz(420, 280, 1.5)
                                     + egri_ok("M352 92 q-14 -22 6 -34", "ls") + egri_ok("M488 92 q14 -22 -6 -34", "ls")
                                     + bocek(545, 250, 1.5) + yasak(545, 250, 42) + bocek(545, 130, 1.5) + yasak(545, 130, 42),
                                     "Açılmış un, şeker, kuru meyve kapağı sıkı kavanoza aktarılır; böcek giremez")
    c["kuru-yiyecegi-sakla-4"] = svg(f"{k} 4 · TARİH YAZ",
                                     kutu(50, 262, 500, 14, 2) + cizgi(64, 276, 64, 296) + cizgi(536, 276, 536, 296)
                                     + "".join(konserve(x, 262, 1.05) + kutu(x - 26, 262 - 54, 52, 24, 3, "ls f") + t(x, 262 - 36, d, "middle", "ts")
                                               for x, d in ((120, "03.26"), (240, "07.26"), (360, "10.26"), (480, "12.26")))
                                     + t(120, 120, "ÖNDE", "middle") + egri_ok("M120 130 q0 20 0 30", "ls")
                                     + t(130, 322, "önce eskisi", "middle", "ts") + t(480, 322, "yenisi arkada", "middle", "ts"),
                                     "Yiyeceklerin üstüne tarih yazılır; eskisi önde durur, önce o yenir")
    c["kuru-yiyecegi-sakla-5"] = svg(f"{k} 5 · ARA ARA BAK",
                                     kavanoz(230, 290, 1.7) + damla(200, 210, .9) + damla(260, 190, .9) + bocek(235, 250, .9)
                                     + buyutec(245, 215, 85)
                                     + etiket(260, 190, 420, 130, "nem") + etiket(250, 252, 420, 240, "haşere izi"),
                                     "Kavanozda nem ya da haşere izi var mı, ara ara kontrol edilir")
    c["evde-elektrik-kesildiyse"] = svg("EVDE ELEKTRİK KESİLDİYSE",
                                        buzdolabi(20, 270, 120, 220) + tik(80, 24, 1.1) + saat(225, 110, 54, (0.5, 0), (0, -0.8)) + t(225, 208, "4 saat", "middle", "tb")
                      + t(225, 242, "buzdolabı", "middle") + cizgi(312, 20, 312, 320, "k")
                      + "".join(kutu(x, 60, 110, 150, 10, renk="#eef4f7") + f'<rect x="{x + 7}" y="{y}" width="96" height="{202 - y}" rx="6" fill="#8fd0f0"/>' + t(x + 55, 246, a, "middle") + t(x + 55, 284, b, "middle") for x, y, a, b in ((340, 68, "dolu", "~48 sa"), (480, 138, "yarı", "24 sa")))
                      + t(465, 36, "dondurucu", "middle"),
                                        "Elektrik kesilince kapak açılmaz; buzdolabı 4 saat, dolu dondurucu 48, yarı dolu 24 saat")
    cel = lambda x, y: carpi(x + 74, y - 88, 14)
    c["bunlari-at"] = svg("BUNLARI AT",
                          cizgi(200, 20, 200, 320, "k") + cizgi(400, 20, 400, 320, "k") + cizgi(20, 170, 580, 170, "k")
                          + konserve(100, 125, 1.15, hal="sisik") + cel(100, 125)
                          + konserve(285, 125, 1.15, hal="sizinti") + cel(300, 125)
                          + konserve(500, 125, 1.15, hal="pas") + cel(500, 125)
                          + konserve(100, 285, 1.15, hal="ezik") + cel(100, 285)
                          + et(300, 226, .8) + damla(275, 272, .8) + damla(325, 276, .8) + cel(300, 285)
                          + '<path class="suf" d="M430 272 Q500 258 570 272 V292 H430 Z"/>' + konserve(500, 285, 1.05)
                          + yol("M430 272 q17 -8 35 0 t35 0 t35 0 t35 0", "su") + cel(500, 285),
                          "At: şişmiş, sızdıran, çok paslı, ezik konserve; buzu erimiş et; sel suyu değmiş yiyecek")
    return c


# ------------------------------------------------------------------ karbonmonoksit parçaları
def cadir_kesit(x, y, w=300, h=200, kapi_acik=False):
    """çadır, içi görünür (yalnız dış çizgi); (x,y) taban ortası"""
    g = f'<path d="M{x - w / 2} {y} L{x} {y - h} L{x + w / 2} {y} Z" fill="{TURUNCU}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<path d="M{x - w / 2 + 30} {y - 3} L{x} {y - h + 28} L{x + w / 2 - 30} {y - 3} Z" fill="#fff1d6"/>'
    if kapi_acik:
        g += yol(f"M{x + w * 0.18} {y} L{x + w * 0.42} {y - h * 0.12} L{x + w * 0.5} {y}Z", "l f", "#ffb27a")
    return g


def mangal(x, y, s=1.0, yanik=True):
    """mangal; (x,y) ayakların değdiği zemin ortası"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(-30, 30)} L{P(-42, 0)} M{P(30, 30)} L{P(42, 0)}", "l")
    if yanik:
        g += alev(x - 18 * s, y - 48 * s, .5 * s) + alev(x + 18 * s, y - 48 * s, .45 * s) + alev(x, y - 48 * s, .62 * s)
    g += yol(f"M{P(-54, 52)} Q{P(-44, 14)} {P(0, 14)} Q{P(44, 14)} {P(54, 52)} Z", "l f", KOYU)
    if yanik:
        g += "".join(f'<ellipse cx="{x + dx * s}" cy="{y - 50 * s}" rx="{10 * s}" ry="{6 * s}" fill="{TURUNCU}" stroke="{INK}" stroke-width="2.5"/>' for dx in (-34, -12, 12, 34))
    return g


def co_bulut(x, y, s=1.0):
    return (yol(f"M{x - 60 * s} {y} c{-26 * s} 0 {-28 * s} {-36 * s} {-2 * s} {-40 * s} c{2 * s} {-34 * s} {52 * s} {-40 * s} {64 * s} {-12 * s} c{18 * s} {-22 * s} {58 * s} {-10 * s} {52 * s} {18 * s} "
                f"c{28 * s} {4 * s} {24 * s} {34 * s} {-4 * s} {34 * s} z", "l f", "#b9a7cf")
            + t(x, y - 10 * s, "CO", "middle", "tb"))


def jenerator(x, y, s=1.0):
    """jeneratör; (x,y) taban ortası"""
    w, h = 110 * s, 70 * s
    return (yol(f"M{x - w / 2} {y - h} l-6 -12 H{x + w / 2 + 6} l-6 12", "l") + kutu(x - w / 2, y - h, w, h, 8, renk=KAN)
            + daire(x - 20 * s, y - h / 2, 18 * s, "l f", METAL) + daire(x - 20 * s, y - h / 2, 6 * s, "", INK) + kutu(x + 10 * s, y - h / 2 - 12 * s, 32 * s, 24 * s, 3, renk="#fff")
            + kutu(x + w / 2, y - 26 * s, 18 * s, 12 * s, 2, renk=METAL2))


def soba(x, y, s=1.0):
    """odun/kömür sobası, borulu; (x,y) taban ortası"""
    w, h = 90 * s, 120 * s
    return (kutu(x + 0 * s, y - h - 120 * s, 106 * s, 26 * s, 3, renk=METAL2) + kutu(x - 14 * s, y - h - 120 * s, 28 * s, 122 * s, 3, renk=METAL2)
            + kutu(x - w / 2, y - h, w, h, 10, renk="#5c6b76") + kutu(x - w / 2 + 13 * s, y - h + 44 * s, w - 26 * s, 48 * s, 6, renk="#2a1a12")
            + alev(x, y - h + 90 * s, .52 * s))


def dedektor(x, y, r=40):
    return (dalga(x + r * 0.6, y, 3, r * 0.9) + dalga(x - r * 0.6, y, 3, r * 0.9, -1) + daire(x, y, r, "l f") + t(x, y + 9, "CO", "middle")
            + daire(x, y - r * .62, 6, "", KAN))


def ay(x, y, r=26):
    return yol(f"M{x} {y - r} A{r} {r} 0 1 0 {x + r * .7} {y + r * .7} A{r * 0.8} {r * .8} 0 0 1 {x} {y - r} Z", "l f", "#ffe58a")


def karbonmonoksit():
    c = {}
    c["uyari"] = svg("UYARI · KARBONMONOKSİT",
                     zemin(300) + cadir_kesit(260, 300, 420, 240) + yatan(110, 298, .95) + mangal(330, 298, .9)
                     + co_bulut(290, 140, .9) + yasak(260, 200, 115) + t(500, 150, "kokusuz", "middle"),
                     "Çadırda yanan mangalla uyuyan kişi: karbonmonoksit görünmez ve kokusuz")
    c["adim-1"] = svg("ADIM 1 · FARK ET",
                      yol("M70 340Q76 262 170 256H230Q324 262 330 340Z", "l f", YARALI) + uzuv([[(200, 230), (200, 262)]], 44, TEN2) + kafa(200, 150, 82, keyifsiz=True)
                      + uzuv([[(66, 330), (40, 236), (112, 146)], [(334, 330), (360, 236), (288, 146)]], 34, TEN)
                      + yol("M120 34q26 -26 52 0t52 0t52 0", "ses") + etiket(284, 96, 390, 60, "baş ağrısı") + etiket(284, 126, 390, 126, "baş dönmesi") + etiket(262, 300, 390, 200, "bulantı")
                      + kisi(500, 340, .7, giysi=YARALI),
                      "Baş ağrısı, baş dönmesi, bulantı, halsizlik: karbonmonoksit olabilir")
    c["adim-2"] = svg("ADIM 2 · AÇ",
                      zemin(300) + cadir_kesit(240, 300, 360, 220, kapi_acik=True) + co_bulut(230, 190, .7)
                      + ok(330, 250, 450, 250) + ok(330, 210, 450, 190, "ls") + ok(340, 280, 460, 290, "ls"),
                      "Çadırın girişi açılıyor, kirli hava dışarı çıkıyor")
    c["adim-3"] = svg("ADIM 3 · ÇIK",
                      zemin(300) + cadir_kesit(140, 300, 240, 180, kapi_acik=True) + co_bulut(130, 210, .55)
                      + kisi(310, 300, 1.1) + ok(350, 200, 430, 200) + agac(530, 300, 1.1) + gunes(560, 40, 20),
                      "Herkes çadırdan açık havaya çıkıyor")
    c["adim-4"] = svg("ADIM 4 · ARA",
                      telefon(220, 280, 1.8) + dalga(300, 170, 3, 26),
                      "112'yi ara, belirti olmasa bile")
    c["adim-5"] = svg("ADIM 5 · YATIR",
                      zemin(280) + yatan(160, 278, 1.6) + agac(500, 280, 1.2) + gunes(80, 70, 20),
                      "Açık havada düz yere yatırılmış kişi; hareket ettirilmiyor")
    c["korun-1"] = svg("KORUN 1 · DIŞARIDA TUT",
                       zemin(290) + cadir_kesit(150, 290, 240, 170) + yatan(80, 288, .7)
                       + mangal(430, 288, .9) + jenerator(525, 288, .55)
                       + ok(290, 250, 400, 250, "ls", True) + tik(460, 70),
                       "Ocak, mangal ve jeneratör uyunan çadırın dışında ve uzağında")
    c["korun-2"] = svg("KORUN 2 · MANGALLA ISITMA",
                       zemin(300) + cadir_kesit(300, 300, 440, 250) + mangal(300, 298, 1.3) + yasak(300, 210, 100),
                       "Çadırın içinde mangal yok")
    c["korun-3"] = svg("KORUN 3 · JENERATÖR UZAKTA",
                       zemin(290) + cadir_kesit(130, 290, 200, 150) + jenerator(480, 288, 1)
                       + ok(240, 250, 410, 250, "l", True) + t(325, 235, "en az 6 m", "middle", "tb")
                       + duman(520, 200, 2, 20, 60),
                       "Jeneratör çadırdan ve pencerelerden en az 6 metre uzakta")
    c["korun-4"] = svg("KORUN 4 · SOBA",
                       zemin(300) + soba(150, 300, 1.1) + ay(330, 90) + carpi(150, 210, 22),
                       "Soba: uyumadan önce yakıt koyma, sık havalandır, uyurken söndür")
    c["korun-5"] = svg("KORUN 5 · HAVA YOLU",
                       zemin(300) + cadir_kesit(300, 300, 420, 240) + yatan(220, 298, .9)
                       + kutu(282, 70, 36, 20, 4, "ls") + egri_ok("M300 120 Q300 60 360 30", "su")
                       + egri_ok("M560 280 Q480 280 440 270", "su") + t(400, 30, "kirli hava", "start", "ts") + t(480, 328, "temiz hava", "middle", "ts"),
                       "Çadırda temiz hava girişi ve üstte kirli hava çıkışı")
    c["korun-6"] = svg("KORUN 6 · DEDEKTÖR",
                       zemin(300) + yatan(150, 298, 1.2) + dedektor(450, 150, 50),
                       "Uyunan yerde pilli karbonmonoksit dedektörü")
    return c


# ------------------------------------------------------------------ sel, yangın, hijyen, kene parçaları
def sel_suyu(y, x1=20, x2=W - 20, derin=40):
    """akan sel suyu; üst yüzey y"""
    if x1 == 20:
        x1 = -40
    if x2 == W - 20:
        x2 = W + 40
    n = int((x2 - x1) / 60)
    dal = " ".join("q15 -12 30 0 t30 0" for _ in range(n))
    tasar = ' class="tasar"' if x1 < 0 else ""            # kenara dayanan su aşağı kadar dolar
    if tasar:
        derin = 600
    return (f'<g{tasar}><path d="M{x1} {y} {dal} V{y + derin} H{x1} Z" fill="{SEL}"/>' + yol(f"M{x1} {y} {dal}", "l") + "</g>"
            + yol(f"M{x1 + 30} {y + 24} q15 -8 30 0 t30 0 m50 6 q15 -8 30 0 t30 0", "beyaz"))


def akinti(x, y, n=3):
    return "".join(yol(f"M{x} {y + i * 20} q20 -9 40 0 t40 0", "beyaz") for i in range(n))


def araba(x, y, s=1.0):
    """yandan araba; (x,y) teker altı sol"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    teker = lambda cx: daire(x + cx * s, y - 18 * s, 19 * s, "l f", KOYU) + daire(x + cx * s, y - 18 * s, 8 * s, "", METAL)
    return (yol(f"M{P(2, 18)} Q{P(-4, 50)} {P(14, 54)} L{P(42, 58)} L{P(72, 90)} Q{P(110, 96)} {P(150, 90)} L{P(184, 58)} L{P(214, 52)} Q{P(224, 40)} {P(220, 18)} Z", "l f", ARABA)
            + yol(f"M{P(80, 82)} L{P(108, 84)} L{P(108, 60)} L{P(58, 60)} Z M{P(118, 84)} L{P(144, 82)} L{P(168, 60)} L{P(118, 60)} Z", "ls f", "#d8f0fa")
            + daire(x + 214 * s, y - 38 * s, 5 * s, "", "#ffe58a") + teker(45) + teker(175))


def tepe(x1, x2, y, h):
    return yol(f"M{x1} {y} Q{(x1 + x2) / 2} {y - h * 2} {x2} {y}Z", "l f", YAPRAK)


def cop_kutusu(x, y, s=1.0):
    """kapaklı çöp kutusu; (x,y) taban ortası"""
    w, h = 80 * s, 100 * s
    return (yol(f"M{x - w / 2} {y - h}H{x + w / 2}L{x + w / 2 - 8 * s} {y}H{x - w / 2 + 8 * s}Z", "l f", METAL2) + kutu(x - 14 * s, y - h - 26 * s, 28 * s, 12 * s, 4, renk=KOYU)
            + kutu(x - w / 2 - 8 * s, y - h - 16 * s, w + 16 * s, 18 * s, 5, renk=KOYU)
            + "".join(cizgi(x + dx * s, y - h + 18 * s, x + dx * .85 * s, y - 14 * s, "ls") for dx in (-18, 0, 18)))


def kurek(x, y, s=1.0):
    """kürek; (x,y) ağız ucu"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    f = lambda a: f"{a[0]:.1f} {a[1]:.1f}"
    return (uzuv([[P(0, 50), P(30, 160)], [P(16, 164), P(46, 156)]], 9 * s, ODUN)
            + yol(f"M{f(P(-6, 0))} Q{f(P(-28, 20))} {f(P(-18, 50))} L{f(P(18, 60))} Q{f(P(34, 30))} {f(P(-6, 0))} Z", "l f", METAL2))


def cukur(x, y, w=140, d=60, dolu=False):
    """zeminde çukur kesiti; (x,y) ağız ortası"""
    dd = f"M{x - w / 2} {y} L{x - w / 2 + 10} {y + d} H{x + w / 2 - 10} L{x + w / 2} {y} Z"
    return f'<path d="{dd}" fill="{"#8a6a44" if dolu else "#4a3a2c"}"/>' + yol(f"M{x - w / 2} {y} L{x - w / 2 + 10} {y + d} H{x + w / 2 - 10} L{x + w / 2} {y}")


def sabun(x, y, s=1.0):
    g = kutu(x - 40 * s, y - 28 * s, 80 * s, 28 * s, 11, renk="#ff9fb8")
    g += "".join(daire(x + dx * s, y - dy * s, r * s, "ls f", "#eaf7fe") for dx, dy, r in ((-24, 46, 9), (2, 60, 13), (28, 44, 8), (-6, 88, 7)))
    return g


def el(x, y, s=1.0, ayna=False, manset=True, giysi=None, renk=None):
    """açık el (avuç ve parmaklar); (x,y) bilek"""
    k = -1 if ayna else 1
    P = lambda dx, dy: (x + k * dx * s, y - dy * s)
    parca = [([P(-8, -14), P(-6, 26)], 24 * s), ([P(-10, 22), P(-10, 44), P(14, 44), P(14, 22)], 26 * s),
             ([P(-18, 46), P(-22, 82)], 11 * s), ([P(-4, 50), P(-3, 94)], 11 * s), ([P(10, 50), P(14, 90)], 11 * s),
             ([P(22, 46), P(32, 76)], 10 * s), ([P(16, 20), P(44, 32)], 13 * s)]
    g = birlesik(parca, renk or TEN, max(3.5, 4.5 * min(s, 1.2)))
    if manset:
        a = P(-22, -4)
        g += kutu(min(a[0], P(8, 0)[0]), y - 4 * s, 30 * s, 26 * s, 5 * s, renk=giysi or YARDIM)
    return g


def bidon(x, y, s=1.0):
    """musluklu su bidonu; (x,y) taban ortası"""
    w, h = 90 * s, 120 * s
    return (kutu(x - 16 * s, y - h - 16 * s, 32 * s, 18 * s, 4, renk=OK_RENK) + kutu(x - w / 2, y - h, w, h, 12, renk="#e8f6fd")
            + f'<rect class="suf" x="{x - w / 2 + 4}" y="{y - h * 0.68}" width="{w - 8}" height="{h * 0.68 - 4}" rx="8"/>' + kutu(x - w / 2, y - h, w, h, 12, "l")
            + kutu(x + w / 2, y - 36 * s, 24 * s, 12 * s, 3, renk=KAN) + cizgi(x + w / 2 + 17 * s, y - 20 * s, x + w / 2 + 17 * s, y - 8 * s, "su"))


def kene(x, y, s=1.0):
    """kene, üstten; (x,y) gövde merkezi"""
    g = "".join(yol(f"M{x + a * 10 * s} {y + b * 6 * s} q{a * 18 * s} {(-14 + b * 8) * s} {a * 32 * s} {(-4 + b * 16) * s}", "l")
                for a in (-1, 1) for b in (-1.5, -0.5, 0.5, 1.5))
    g += f'<ellipse class="l f" cx="{x}" cy="{y - 24 * s}" rx="{9 * s}" ry="{9 * s}" style="fill:{INK}"/>'
    g += f'<ellipse class="l f" cx="{x}" cy="{y + 6 * s}" rx="{21 * s}" ry="{27 * s}" style="fill:#8a4a2b"/><ellipse cx="{x}" cy="{y - 6 * s}" rx="{12 * s}" ry="{9 * s}" fill="#5a2c17"/>'
    return g


def cimbiz(x, y, s=1.0):
    """cımbız; (x,y) uç"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    return uzuv([[P(-3, 2), P(-15, 118), P(0, 130), P(15, 118), P(3, 2)]], 6 * s, METAL)


def yilan(x, y, s=1.0):
    """yerde kıvrılan yılan; (x,y) kuyruk ucu"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    d = f"M{P(0, 0)} C{P(40, 30)} {P(80, -20)} {P(120, 10)} S{P(190, 40)} {P(236, 32)}"
    g = yol(f"M{P(270, 34)} l{16 * s} {-6 * s} m{-16 * s} {6 * s} l{16 * s} {6 * s}", "dil")
    g += uzuv_yol(d, 17 * s, "#7a9a3a") + f'<path d="{d}" fill="none" stroke="#4d6620" stroke-width="{7 * s}" stroke-dasharray="{3 * s} {17 * s}" stroke-linecap="round"/>'
    g += f'<ellipse class="l f" cx="{x + 250 * s}" cy="{y - 34 * s}" rx="{25 * s}" ry="{16 * s}" style="fill:#7a9a3a"/>' + daire(x + 260 * s, y - 39 * s, 4 * s, "", INK)
    return g


def akrep(x, y, s=1.0):
    """akrep, üstten; (x,y) gövde merkezi"""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    f = lambda a: f"{a[0]:.1f} {a[1]:.1f}"
    R = "#b5651d"
    g = "".join(yol(f"M{f(P(a * 12, b))} l{a * 26 * s} {(b / 3 - 6) * s} l{a * 8 * s} {14 * s}", "l") for a in (-1, 1) for b in (-10, 2, 14, 26))
    g += uzuv_yol(f"M{f(P(0, 34))} q0 {30 * s} {20 * s} {50 * s} q{24 * s} {20 * s} {40 * s} {-6 * s} q{12 * s} {-24 * s} {-6 * s} {-30 * s}", 11 * s, R)
    g += yol(f"M{f(P(54, 48))} l{-14 * s} {-10 * s}", "y")
    for a in (-1, 1):
        g += uzuv([[P(a * 8, -24), P(a * 30, -50), P(a * 24, -70)]], 9 * s, R)
        g += f'<ellipse class="l f" cx="{x + a * 24 * s}" cy="{y - 84 * s}" rx="{12 * s}" ry="{17 * s}" style="fill:{R}"/>' + yol(f"M{f(P(a * 24, -100))}l{-a * 4 * s} {16 * s}", "ls")
    g += f'<ellipse class="l f" cx="{x}" cy="{y + 4 * s}" rx="{18 * s}" ry="{32 * s}" style="fill:{R}"/>' + "".join(cizgi(x - 14 * s, y + k * s, x + 14 * s, y + k * s, "ls") for k in (-4, 8, 20))
    return g


def kol(x, y, s=1.0, bandaj=False, uzat=True):
    """yatay uzanmış kol (omuz solda, el sağda); (x,y) kolun alt çizgisi sol"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    d = (f"M{P(0, 54)} C{P(100, 58)} {P(200, 54)} {P(288, 47)} C{P(306, 46)} {P(312, 50)} {P(320, 57)} C{P(332, 70)} {P(358, 70)} {P(363, 60)} "
         f"C{P(367, 51)} {P(356, 45)} {P(346, 42)} C{P(372, 43)} {P(400, 38)} {P(398, 25)} C{P(396, 14)} {P(384, 12)} {P(380, 11)} "
         f"C{P(368, 1)} {P(318, 1)} {P(288, 5)} C{P(200, -3)} {P(100, -5)} {P(0, 0)} Z")
    kim = f"kl{int(x)}_{int(y)}_{int(s * 100)}"
    g = (f'<clipPath id="{kim}"><path d="{d}"/></clipPath>' + yol(d, "l f", TEN)
         + f'<path clip-path="url(#{kim})" d="M{P(0, 14)}C{P(100, 12)} {P(200, 14)} {P(290, 20)}C{P(330, 16)} {P(370, 16)} {P(410, 20)}V{y + 20}H{x}Z" fill="{TEN2}"/>' + yol(d)
         + yol(f"M{P(396, 25)}C{P(384, 23)} {P(370, 23)} {P(360, 24)}M{P(346, 42)}C{P(338, 40)} {P(330, 40)} {P(324, 41)}", "ls"))
    sol = -500 if uzat else x - 14 * s                    # yen kadrajın dışına kadar uzar
    g += yol(f"M{sol} {y - 62 * s:.1f}H{x + 44 * s:.1f}Q{x + 54 * s:.1f} {y - 27 * s:.1f} {x + 44 * s:.1f} {y + 8 * s:.1f}H{sol}Z", "l f tasar" if uzat else "l f", YARALI)
    if bandaj:
        a, b = 120, 270
        g += yol(f"M{P(a, 62)}L{P(b, 57)}L{P(b, -6)}L{P(a, -10)}Z", "l f")
        g += "".join(yol(f"M{P(k + 14, 60)}L{P(k, -8)}", "ls") for k in range(a + 14, b, 24))
    return g


def isaret_nokta(x, y, r=8):
    return f'<circle cx="{x}" cy="{y}" r="{r + 3}" fill="{KAN}" stroke="#fff" stroke-width="4"/>'


# ------------------------------------------------------------------ yeni kartlar
def sel_aninda():
    c = {}
    c["uyari"] = svg("UYARI · SEL",
                     kisi(200, 320, 1.7) + sel_suyu(282, 20, 580, 90) + akinti(300, 306, 2) + yasak(200, 200, 116)
                     + ok(400, 282, 400, 330, "ls", iki=True) + t(420, 262, "15–20 cm"),
                     "Hızla akan 15–20 santimlik sel suyu insanı devirebilir; sel suyuna girme")
    c["adim-1"] = svg("ADIM 1 · YÜKSEĞE ÇIK",
                      zemin(300) + tepe(270, 640, 300, 150) + sel_suyu(262, 20, 330, 60) + kisi(455, 158, .9) + egri_ok("M190 230 Q290 130 400 130") + tik(550, 60, 1.3),
                      "Su yükselirken talimat beklemeden tepeye, yüksek yere çık")
    c["adim-2"] = svg("ADIM 2 · UZAK DUR",
                      f'<g class="tasar"><path d="M-500 140H180L250 300H350L420 140H1100V800H-500Z" fill="{TOPRAK[_KAT]}"/><path class="l" d="M-500 140H180L250 300H350L420 140H1100"/></g><path class="suf" d="M224 240L250 298H350L376 240Z"/>' + akinti(262, 268, 1) + carpi(300, 180, 28) + kisi(480, 140, .8) + ok(516, 80, 590, 80),
                      "Dere yatağı, hendek ve vadiden uzaklaş")
    c["adim-3"] = svg("ADIM 3 · ÇANTANI AL",
                      raf([(canta(0, 52, .78), "afet çantası"), (pano(0, 44, .5), "sigorta"), (boru_vana(0, 28, .62, uzun=94), "gaz vanası")]),
                      "Afet çantasını al; zaman varsa elektrik sigortasını ve gaz vanasını kapat")
    c["adim-4"] = svg("ADIM 4 · ARACI BIRAK",
                      zemin(300) + tepe(370, 660, 300, 130) + araba(60, 300, 1.2) + sel_suyu(262, 20, 400, 60) + carpi(190, 130, 26)
                      + kisi(515, 176, .8) + ok(320, 170, 440, 130),
                      "Su kaplı yola araçla girme; araç arızalanırsa terk edip yükseğe çık")
    c["adim-5"] = svg("ADIM 5 · AÇIK ALAN",
                      zemin(310) + tepe(30, 590, 310, 130) + kisi(210, 214, .9) + agac(330, 182, 1.0) + bulut(130, 50) + bulut(490, 50) + simsek(330, -30, .5),
                      "Açık alanda tepeye çık ama en yüksek nokta sen olma")
    c["adim-6"] = svg("ADIM 6 · FENER",
                      iki_panel(yol("M206 142L300 96V268L206 222Z", "", "#fff3a8") + fener(150, 182, 1.5), mum(450, 280, 1.9), sol_ok=True),
                      "Işık için pilli fener doğru, mum yanlış")
    c["sel-gectikten-sonra"] = svg("SEL GEÇTİKTEN SONRA",
                                   raf([(bina(-46, 52, 92, 100, hasar=True), "hasar"), (uzuv_yol("M-52 40Q-20 -50 4 0T44 -34", 8, KOYU) + kivilcim(44, -34, .8) + yasak(0, 0, 50), "kablo"), (sise(0, 52, .74), "şişe suyu")]),
                                   "Sel sonrası: hasar kontrolü, kopuk kabloya dokunma, şişe suyu")
    return c


def orman_yangini():
    c = {}
    orman = lambda x0, n, s=.8: "".join(agac(x0 + i * 60, 300, s) for i in range(n))
    alevler = lambda x0, n: "".join(alev(x0 + i * 50, 300 - (i % 2) * 6, .9 + (i % 2) * .3) for i in range(n))
    c["uyari"] = svg("UYARI · ORMAN YANGINI",
                     zemin(300) + orman(40, 4) + alevler(60, 4) + duman(80, 150, 4, 50, 110)
                     + kisi(470, 300, 1) + ok(500, 220, 580, 220),
                     "Orman yanarken tahliye denince beklemeden çık")
    c["adim-1"] = svg("ADIM 1 · HABER VER",
                      zemin(300) + orman(40, 3, .7) + alev(100, 300, .8) + duman(80, 200, 2, 40, 80)
                      + telefon(400, 270, 1.6) + dalga(470, 175, 3, 24),
                      "Yangını görünce 112'yi ara, yeri ve ne yandığını söyle")
    c["adim-2"] = svg("ADIM 2 · TAHLİYEYE UY",
                      zemin(300) + alevler(40, 3) + duman(50, 180, 3, 50, 90) + kisi(330, 300, 1, "yan") + kisi(400, 300, .8, "yan")
                      + ok(440, 220, 570, 220),
                      "Tahliye talimatında tereddüt etmeden çık")
    c["adim-3"] = svg("ADIM 3 · DUMANDAN KORUN",
                      zemin(300) + '<rect class="dm tasar" x="-500" y="-400" width="1600" height="560"/>' + duman(150, 120, 4, 90, 110)
                      + cok_kisi(300, 298, 1.5, kol="yere") + kutu(388, 256, 46, 32, 9, "l f", "#8fd0f0") + ok(460, 270, 560, 270, "ls"),
                      "Duman üstte; ağzı burnu ıslak bezle kapatıp eğilerek ilerle")
    c["adim-4"] = svg("ADIM 4 · YOLDA DİKKAT",
                      zemin(290) + araba(90, 290, 1.4) + '<rect class="dm tasar" x="330" y="-400" width="900" height="690"/>' + duman(400, 200, 3, 60, 120),
                      "Duman görüşü kapatır; araçla çok yavaş git")
    c["adim-5"] = svg("ADIM 5 · DUR, YAT, YUVARLAN",
                      zemin(300) + no(70, 50, "1") + kisi(80, 300, 1.3) + no(265, 50, "2") + yatan(160, 298, 1.15)
                      + no(490, 50, "3") + yatan(385, 298, 1.15) + egri_ok("M420 220 q70 -60 140 0"),
                      "Giysin tutuşursa: dur, yere yat, yuvarlan")
    c["adim-6"] = svg("ADIM 6 · YANIĞI SOĞUT",
                      kol(40, 260) + yanik_iz(334, 234, 1.0, False) + musluk(250, 100),
                      "Yanan yeri hemen soğuk suya tut")
    c["dumanli-bolgedeysen"] = svg("DUMANLI BÖLGEDEYSEN",
                                   zemin(300) + bina(170, 300, 260, 250) + kutu(276, 232, 48, 68, 3, renk="#9a6a43") + '<rect class="dm tasar" x="-500" y="-400" width="650" height="700"/><rect class="dm tasar" x="450" y="-400" width="650" height="700"/>' + duman(60, 220, 2, 50, 130) + duman(490, 220, 2, 50, 130),
                                   "Dumanlı bölgede içeride kal, kapı ve pencereler kapalı")
    return c


def tuvalet_hijyen():
    c = {}
    c["uyari"] = svg("UYARI · HİJYEN",
                     sabun(110, 300, 1.4) + el(330, 330, 1.3) + el(440, 330, 1.3, ayna=True) + musluk(266, 40, 1.4),
                     "Elini sık sık sabunla yıka")
    c["adim-1"] = svg("ADIM 1 · YER SEÇ",
                      zemin(290) + birikinti(100, 288, 190, 30) + t(100, 250, "dere, kuyu", "middle") + ok(214, 230, 400, 230, "l", True)
                      + cukur(480, 290, 120, 50) + kurek(556, 288, .8),
                      "Tuvalet çukuru dereden ve kuyudan uzakta")
    c["adim-2"] = svg("ADIM 2 · KAZ",
                      zemin(180) + cukur(300, 180, 120, 130) + ok(240, 160, 360, 160, "ls", True) + t(300, 145, "30 cm", "middle")
                      + ok(390, 180, 390, 310, "ls", True) + t(400, 255, "1–1,5 m", "start") + kurek(150, 178, 1),
                      "Hendek: 30 santim en, 1–1,5 metre derinlik")
    c["adim-3"] = svg("ADIM 3 · ÖRT",
                      zemin(240) + cukur(250, 240, 160, 80) + f'<path d="M190 300 Q250 284 310 300 L310 316 H190 Z" fill="#8a6a44"/>'
                      + kurek(400, 236, .9) + egri_ok("M370 120 Q290 90 262 180", "ls") + kutu(140, 216, 220, 22, 5, renk=ODUN),
                      "Her kullanımdan sonra toprakla ört, çukurun ağzı kapalı")
    c["adim-4"] = svg("ADIM 4 · YIKA",
                      sabun(60, 300, 1.0) + el(180, 310, 1.1) + el(276, 310, 1.1, ayna=True) + musluk(120, 60, 1.2)
                      + "".join(tik(376, y - 9, .7) + t(404, y, m) for y, m in ((110, "tuvaletten sonra"), (160, "bez değiştirince"), (210, "yemekten önce"), (260, "yemek hazırlarken"))),
                      "Tuvaletten sonra, bez değiştirince, yemekten ve hazırlamadan önce el yıkanır")
    c["adim-5"] = svg("ADIM 5 · SABUN YOKSA",
                      f'<g transform="translate(190 170) scale(2.1)">{e_dezenfektan("%60")}</g>' + el(420, 280, 1.6) + damla(330, 130, 1.6),
                      "Sabun yoksa en az yüzde 60 alkollü el dezenfektanı")
    c["adim-6"] = svg("ADIM 6 · UZAKTA YIKAN",
                      zemin(290) + birikinti(95, 288, 180, 30) + t(95, 250, "içme suyu", "middle") + ok(200, 230, 410, 230, "l", True) + t(305, 212, "en az 50 m", "middle", "tb")
                      + kuvet(436, 290, 150, 64),
                      "Yıkanma ve çamaşır içme suyundan en az 50 metre uzakta")
    c["adim-7"] = svg("ADIM 7 · KAPAT",
                      zemin(270) + cop_kutusu(140, 270, 1.5) + cukur(430, 270, 190, 76, dolu=True) + f'<path d="M330 272Q430 214 530 272Z" fill="#8a6a44" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>',
                      "Çöp kapalı; tuvalet çukuru dolmaya yakınken toprakla kapatılır")
    return c


def kene_yilan_akrep():
    c = {}
    c["uyari"] = svg("UYARI · KENE, YILAN",
                     el(84, 300, .9) + kene(178, 124, 1.25) + yasak(130, 180, 126)
                     + cizgi(290, 20, 290, 320, "k") + kol(330, 260, .68, uzat=False) + turnike_bant(420, 222, 262) + yanik_iz(496, 242, .5, False) + yasak(450, 200, 126),
                     "Keneye çıplak elle dokunma; yılan ısırığını kesme, emme, turnike yapma")
    c["adim-1"] = svg("KENE 1 · ÖRTÜN",
                      kisi(150, 300, 1.75, giysi="#ffffff") + kutu(118, 262, 28, 30, 5, renk=KAN) + kutu(154, 262, 28, 30, 5, renk=KAN)
                      + yol("M300 300L350 236H590L560 300Z", "l f") + yol("M322 288L364 246H572L550 288Z", "ls") + canta(450, 256, .4),
                      "Açık renkli, vücudu örten giysi; paçalar çorap içinde; açık renkli örtü")
    c["adim-2"] = svg("KENE 2 · KONTROL ET",
                      kisi(300, 310, 1.9, "yan")
                      + isaret_nokta(330, 46) + isaret_nokta(300, 72) + isaret_nokta(268, 104) + isaret_nokta(332, 104)
                      + isaret_nokta(300, 180) + isaret_nokta(284, 256) + isaret_nokta(316, 256)
                      + t(236, 30, "kulak arkası,", "end") + t(236, 58, "ense", "end") + t(404, 146, "koltuk altı") + t(346, 190, "kasık") + t(346, 266, "diz arkası"),
                      "Kene kontrolü: kulak arkası, ense, saç dibi, koltuk altı, kasık, diz arkası")
    c["adim-3"] = svg("KENE 3 · ÇIKAR",
                      zemin(260) + kene(300, 226, 1.3) + cimbiz(300, 214, 1.2) + ok(380, 200, 380, 80),
                      "Keneyi cımbız ya da bariyerle, cilde en yakın yerden tutup yukarı çekerek çıkar")
    c["adim-4"] = svg("KENE 4 · 10 GÜN İZLE",
                      kutu(150, 50, 300, 230, 14) + kutu(150, 50, 300, 50, 14, renk=KAN) + "".join(kutu(172 + (i % 5) * 54, 118 + (i // 5) * 78, 40, 60, 7, "ls f", SARI_R if i < 9 else YESIL) + t(192 + (i % 5) * 54, 156 + (i // 5) * 78, str(i + 1), "middle") for i in range(10))
                      + t(300, 326, "10 gün", "middle", "tb"),
                      "Kene sonrası 10 gün içinde ateş, halsizlik olursa sağlık kuruluşuna git")
    c["yilan-isirirsa-1"] = svg("YILAN 1 · ZEHİRLİ SAY",
                                zemin(290) + yilan(130, 270, 1.2),
                                "Her yılan ısırığını zehirli kabul et")
    c["yilan-isirirsa-2"] = svg("YILAN 2 · YATIR",
                                zemin(280) + yatan(160, 278, 1.6),
                                "Isırılan kişiyi yatır, hareket ettirme")
    c["yilan-isirirsa-3"] = svg("YILAN 3 · ÇIKAR",
                                kol(40, 240, 1) + kutu(238, 180, 38, 66, 6, renk=KOYU) + saat(257, 212, 24) + ok(257, 160, 257, 80) + ok(400, 180, 440, 100) + yuzuk(400, 212, .8),
                                "Yüzüğü ve saati çıkar")
    c["yilan-isirirsa-4"] = svg("YILAN 4 · SAR",
                                kol(40, 260, 1.05, bandaj=True) + turnike_bant(480, 80, 140) + yasak(480, 100, 80),
                                "Kol üstünde dolaşımı engellemeyen bandaj; turnike yok")
    c["yilan-isirirsa-5"] = svg("YILAN 5 · ARA",
                                telefon(200, 280, 1.8) + dalga(280, 170, 3, 26) + yatan(350, 290, .9) + kisi(550, 300, .8),
                                "112'yi ara, ekip gelene kadar yanında kal")
    c["akrep-sokarsa-1"] = svg("AKREP 1 · SAKİNLEŞTİR",
                               kol(40, 300, 1.0) + yanik_iz(250, 270, .6, False) + akrep(440, 110, 1.1),
                               "Akrep sokmasında sakinleştir, sokulan yeri hareket ettirme")
    c["akrep-sokarsa-2"] = svg("AKREP 2 · YIKA",
                               kol(20, 280, 1.0) + yanik_iz(314, 254, .6, False) + musluk(230, 110) + sabun(500, 200, 1.2),
                               "Sokulan yeri su ve sabunla yıka")
    c["akrep-sokarsa-3"] = svg("AKREP 3 · SOĞUT",
                               kol(40, 280, .95) + soguk_paket(280, 232, 1.9) + saat(470, 90, 54, (0.5, 0), (0, 0.8)) + t(470, 186, "15 dakika", "middle", "tb"),
                               "Akrep sokmasında 15 dakika soğuk uygula")
    c["akrep-sokarsa-4"] = svg("AKREP 4 · SAR VE ARA",
                               kol(20, 250, .85, bandaj=True) + telefon(480, 290, 1.4),
                               "Dolaşımı engellemeyen bandaj sar, 112'yi ara")
    return c


def afet_cantasi():
    c = {}
    c["uyari"] = svg("UYARI · ÇANTA",
                     zemin(280) + kapi(380, 280, 130, 230, acik=False) + canta(260, 280, 1.2) + t(100, 130, "72 saat", "middle", "tb"),
                     "Kapının yanında duran afet çantası; ilk 72 saat")
    c["adim-1"] = svg("ADIM 1 · KOY",
                      raf([(sise(-26, 50, .72) + sise(26, 50, .72), "su"), (konserve(-34, 46, .95) + konserve(34, 46, .95), "konserve"), (cuval(0, 50, .76), "kuru gıda")]),
                      "İçme suyu, konserve ve bozulmayan gıda")
    c["adim-2"] = svg("ADIM 2 · EKLE",
                      raf([(e_ilk_yardim(), "ilk yardım|çantası"), (e_ilac(), "ilaçlar"), (e_kagit(arti=True), "sağlık|kaydı")]),
                      "İlk yardım çantası, ilaçlar, sağlık kayıtları")
    c["adim-3"] = svg("ADIM 3 · KOPYALA",
                      raf([(e_kimlik(), "kimlik, tapu, poliçe"), (e_nakit(), "nakit")]),
                      "Belgelerin fotokopileri ve biraz nakit")
    c["adim-4"] = svg("ADIM 4 · IŞIK",
                      raf([(fener(8, 0, .95), "el feneri"), (e_radyo(), "pilli radyo"), (e_pil(), "pil"), (e_powerbank(), "powerbank")]),
                      "El feneri, pilli radyo, yedek pil, powerbank")
    c["adim-5"] = svg("ADIM 5 · ARAÇ",
                      raf([(duduk(6, 6, 1.1), "düdük"), (e_caki(), "çakı"), (e_makas(), "makas"), (e_kagit(), "kâğıt"), (e_kalem(), "kalem"), (bant_rulo(-18, 0, 42), "koli bandı")]),
                      "Düdük, çakı, makas, kâğıt, kalem, koli bandı")
    c["adim-6"] = svg("ADIM 6 · GİYSİ",
                      raf([(tisort(0, -50, .72), "giysi"), (e_corap(), "çorap"), (e_yagmurluk(), "yağmurluk,|battaniye")]),
                      "Giysi, çorap, yağmurluk, battaniye")
    c["adim-7"] = svg("ADIM 7 · HİJYEN",
                      raf([(e_sabun(), "sabun"), (e_dezenfektan(), "dezenfektan"), (e_dis_fircasi(), "diş fırçası"), (e_mendil_maske(), "ıslak mendil, maske")]),
                      "Sabun, dezenfektan, diş fırçası, ıslak mendil, maske")
    return c


# ================================================================== TAMİR · gaz parçaları
SARI = 'style="stroke:#ffb703;stroke-width:{w};fill:none;stroke-linecap:round"'


def kol_ciz(x1, y1, x2, y2, w=9):
    """kırmızı vana kolu"""
    return uzuv([[(x1, y1), (x2, y2)]], w * 1.15, KAN)


def koku(x, y, n=3, ara=22, boy=60):
    """gaz kokusu: yukarı kıvrılan dalgalar"""
    return "".join(f'<path class="koku" style="animation-delay:{i * .25:.2f}s" d="M{x + i * ara * 1.25:.0f} {y} q-14 -{boy / 4} 0 -{boy / 2} t0 -{boy / 2}"/>' for i in range(n))


def boru_vana(x, y, s=1.0, kapali=True, uzun=110):
    """yatay boru üstünde küresel vana; kapalı: kol boruya dik, açık: kol boruyla aynı yönde"""
    r = 12 * s
    g = kutu(x - uzun * s, y - r, 2 * uzun * s, 2 * r, 3, renk=METAL) + f'<rect x="{x - uzun * s + 3}" y="{y + r * .3}" width="{2 * uzun * s - 6}" height="{r * .55}" fill="{METAL2}"/>'
    g += kutu(x - 40 * s, y - 17 * s, 12 * s, 34 * s, 3, renk=METAL2) + kutu(x + 28 * s, y - 17 * s, 12 * s, 34 * s, 3, renk=METAL2)
    g += daire(x, y, 24 * s, "l f", "#b0bec5")
    if kapali:
        g += kol_ciz(x, y, x, y - 72 * s, 15 * s)
    else:
        g += kol_ciz(x, y, x + 76 * s, y, 15 * s)
    return g + daire(x, y, 8 * s, "l f", "#eceff1")


def sayac(x, y, s=1.0):
    """gaz sayacı; (x,y) alt orta, alttan iki boru çıkar"""
    g = kutu(x - 38 * s, y - 6, 16 * s, 36 * s, 2, renk=METAL2) + kutu(x + 22 * s, y - 6, 16 * s, 36 * s, 2, renk=METAL2)
    g += kutu(x - 55 * s, y - 130 * s, 110 * s, 130 * s, 12, renk="#eef2f4")
    g += kutu(x - 38 * s, y - 112 * s, 76 * s, 30 * s, 4, renk=KOYU)
    g += "".join(kutu(x - 31 * s + i * 17 * s, y - 106 * s, 11 * s, 18 * s, 2, "", "#fff") for i in range(4))
    return g + daire(x, y - 44 * s, 20 * s, "ls f", SARI_R) + cizgi(x, y - 44 * s, x + 11 * s, y - 55 * s, "ls")


def dugme(x, y, s=1.0):
    """duvardaki ışık düğmesi; (x,y) orta"""
    return (kutu(x - 36 * s, y - 52 * s, 72 * s, 104 * s, 12) + kutu(x - 17 * s, y - 32 * s, 34 * s, 64 * s, 7, renk=METAL)
            + kutu(x - 17 * s, y - 32 * s, 34 * s, 32 * s, 7, renk="#fff"))


def fis(x, y, s=1.0):
    """fiş; (x,y) gövde alt orta, kablo aşağı"""
    return (f'<path d="M{x} {y - 4} q0 34 34 44" fill="none" stroke="{INK}" stroke-width="{10 * s}" stroke-linecap="round"/>'
            + kutu(x - 17 * s, y - 80 * s, 10 * s, 34 * s, 3, renk=METAL2) + kutu(x + 7 * s, y - 80 * s, 10 * s, 34 * s, 3, renk=METAL2)
            + kutu(x - 28 * s, y - 52 * s, 56 * s, 54 * s, 13, renk=KOYU))


def cakmak(x, y, s=1.0):
    """çakmak, alevli; (x,y) alt orta"""
    return (alev(x, y - 98 * s, .62 * s) + kutu(x - 20 * s, y - 80 * s, 40 * s, 80 * s, 8, renk=OK_RENK) + kutu(x - 17 * s, y - 100 * s, 34 * s, 22 * s, 3, renk=METAL)
            + f'<rect x="{x - 12 * s}" y="{y - 66 * s}" width="{8 * s}" height="{50 * s}" rx="{4 * s}" fill="#fff" opacity=".4"/>')


def mum(x, y, s=1.0):
    return alev(x, y - 78 * s, .5 * s) + cizgi(x, y - 70 * s, x, y - 82 * s) + kutu(x - 13 * s, y - 70 * s, 26 * s, 70 * s, 4, renk="#fff6dc")


def pencere(x, y, w=150, h=170, acik=True):
    """pencere; (x,y) sol üst. acik=True: sağ kanat dışarı açılmış"""
    g = kutu(x, y, w, h, 4) + kutu(x + 12, y + 12, w / 2 - 18, h - 24, 2, "ls f", "#bfe6f7")
    if acik:
        g += kutu(x + w / 2 + 4, y + 12, w / 2 - 16, h - 24, 2, "ls f", "#eaf8ff")
        g += yol(f"M{x + w} {y} L{x + w * 1.38} {y + h * 0.1} V{y + h * 0.96} L{x + w} {y + h}Z", "l f") + yol(f"M{x + w + 12} {y + 20} L{x + w * 1.38 - 12} {y + h * 0.1 + 14} V{y + h * 0.96 - 18} L{x + w + 12} {y + h - 20}Z", "ls f", "#bfe6f7")
    else:
        g += kutu(x + w / 2 + 6, y + 12, w / 2 - 18, h - 24, 2, "ls f", "#bfe6f7") + daire(x + w / 2, y + h / 2, 5, "", INK)
    return g


def kapi(x, y, w=110, h=200, acik=True):
    """kapı; (x,y) sol alt. açıkken kanat sağa açılır"""
    if acik:
        return (kutu(x, y - h, w, h, 2, renk="#eaf8ff") + yol(f"M{x + w} {y} L{x + w * 1.45} {y + 10} V{y - h - 14} L{x + w} {y - h} Z", "l f", "#c98a55")
                + daire(x + w * 1.36, y - h * .46, 5, "", INK))
    return kutu(x, y - h, w, h, 2, renk="#c98a55") + kutu(x + 16, y - h + 18, w - 32, h * .34, 3, "ls f", "#dba577") + kutu(x + 16, y - h * .5, w - 32, h * .38, 3, "ls f", "#dba577") + daire(x + w - 10, y - h * .54, 6, "l f", SARI_R)


def asansor(x, y, s=1.0):
    """asansör kapısı; (x,y) alt orta"""
    return (kutu(x - 60 * s, y - 162 * s, 120 * s, 162 * s, 3, renk=METAL2) + kutu(x - 46 * s, y - 148 * s, 92 * s, 148 * s, 0, renk="#e6ecef") + cizgi(x, y - 148 * s, x, y)
            + f'<path d="M{x - 24 * s} {y - 172 * s} l12 -18 l12 18 Z M{x + 4 * s} {y - 190 * s} h24 l-12 18z" fill="{INK}"/>')


def tup(x, y, s=1.0, regulator=True):
    """LPG tüpü; (x,y) taban ortası. regulator=True: üstte regülatör ve hortum"""
    g = yol(f"M{x - 38 * s} {y - 140 * s} V{y - 196 * s} M{x + 38 * s} {y - 140 * s} V{y - 196 * s}", "l")
    if regulator:
        g += uzuv_yol(f"M{x + 22 * s} {y - 184 * s} q66 0 70 70 t40 90", 9 * s, TURUNCU)
    g += kutu(x - 10 * s, y - 172 * s, 20 * s, 28 * s, 2, renk="#d8a53a")                         # tüp vanası
    g += kutu(x - 48 * s, y - 150 * s, 96 * s, 150 * s, 32 * s, renk="#4f8fb0")
    g += f'<rect x="{x - 36 * s}" y="{y - 122 * s}" width="{12 * s}" height="{84 * s}" rx="{6 * s}" fill="#fff" opacity=".35"/>' + cizgi(x - 48 * s, y - 34 * s, x + 48 * s, y - 34 * s, "ls")
    if regulator:
        g += kutu(x - 26 * s, y - 196 * s, 52 * s, 26 * s, 8, renk=METAL)
        g += kol_ciz(x - 20 * s, y - 204 * s, x + 20 * s, y - 214 * s, 9 * s)
    return g


def regulator(x, y, s=1.0):
    """tüpten ayrılmış regülatör ve hortum ucu"""
    return (uzuv_yol(f"M{x + 22 * s} {y} q54 0 58 54", 9 * s, TURUNCU) + kutu(x - 26 * s, y - 13 * s, 52 * s, 26 * s, 8, renk=METAL)
            + kol_ciz(x - 20 * s, y - 20 * s, x + 20 * s, y - 30 * s, 9 * s))


def supurge(x, y, s=1.0):
    """süpürge, sapı sola yatık; (x,y) fırçanın yere değdiği orta"""
    g = uzuv([[(x - 90 * s, y - 200 * s), (x, y - 44 * s)]], 8 * s, ODUN)
    g += yol(f"M{x - 20 * s} {y - 50 * s} L{x + 16 * s} {y - 38 * s} L{x + 46 * s} {y} L{x - 44 * s} {y} Z", "l f", "#e2b04a")
    return g + "".join(cizgi(x + d * .6 * s, y - 24 * s, x + d * s, y - 3 * s, "ls") for d in (-26, -8, 10, 28))


def gaz_tabakasi(x1, x2, y, h=34):
    """yere çökmüş ağır gaz"""
    n = int((x2 - x1) / 40)
    return f'<path d="M{x1} {y} V{y - h} ' + " ".join("q10 -12 20 0 t20 0" for _ in range(n)) + f' V{y} Z" fill="#e08a00" fill-opacity=".5" stroke="#b07a00" stroke-width="5" stroke-linejoin="round"/>'


def kirik_boru(x, y, s=1.0):
    """yerden çıkan, kırılmış gaz borusu; (x,y) zemin"""
    g = yol(f"M{x - 140 * s} {y - 6 * s} H{x - 14 * s} L{x - 4 * s} {y - 22 * s} L{x - 16 * s} {y - 36 * s} H{x - 140 * s}Z", "l f", SARI_R)
    return g + yol(f"M{x + 140 * s} {y - 6 * s} H{x + 18 * s} L{x + 8 * s} {y - 18 * s} L{x + 20 * s} {y - 36 * s} H{x + 140 * s}Z", "l f", SARI_R)


def gaz_kokusu():
    c = {}
    c["uyari"] = svg("UYARI · GAZ KOKUSU",
                     zemin(300) + sayac(130, 230, 1.1) + koku(60, 180, 3) + koku(180, 150, 2)
                     + cakmak(330, 290, 1.1) + yasak(330, 205, 85),
                     "Gaz kokusu varken küçük bir kıvılcım bile patlamaya yol açabilir")
    c["adim-1"] = OZEL["gaz/adim-1"]
    c["adim-2"] = svg("ADIM 2 · DÜĞMEYE DOKUNMA",
                      dugme(110, 160, 1.3) + carpi(110, 270, 18)
                      + fis(300, 200, 1.3) + carpi(300, 290, 18)
                      + buzdolabi(440, 260, 100, 190) + carpi(490, 290, 18),
                      "Işık düğmesine, fişe ve buzdolabı kapağına dokunulmaz")
    c["adim-3"] = OZEL["gaz/adim-3"]
    c["adim-4"] = svg("ADIM 4 · AÇ",
                      zemin(300) + pencere(60, 70, 160, 170) + kapi(330, 300, 110, 210)
                      + koku(110, 200, 2) + koku(370, 230, 2)
                      + ok(200, 120, 280, 70) + ok(480, 160, 570, 120),
                      "Kapılar ve pencereler açılıyor, gaz dışarı çıkıyor")
    c["adim-5"] = svg("ADIM 5 · ÇIK",
                      zemin(300) + bina(40, 300, 170, 220) + koku(90, 180, 3)
                      + kisi(300, 300, 1.1, "yan") + ok(340, 200, 410, 200)
                      + asansor(510, 300, .9) + yasak(510, 230, 62),
                      "Herkes binadan çıkıyor, asansör kullanılmıyor")
    c["adim-6"] = svg("ADIM 6 · ARA",
                      zemin(300) + bina(30, 300, 130, 200) + koku(60, 190, 3)
                      + ok(180, 250, 330, 250, "ls", True)
                      + telefon(420, 290, 1.7, "187") + dalga(480, 180, 3, 22),
                      "Gaz kokmayan güvenli bir yerden 187 aranıyor")
    c["tup-gaz-kokuyorsa-1"] = svg("TÜP 1 · KAPAT",
                                   zemin(300) + tup(220, 300, 1.2) + koku(330, 200, 2)
                                   + etiket(234, 56, 360, 60, "regülatör kolu") + etiket(231, 98, 360, 110, "tüp vanası"),
                                   "Tüpün vanası ya da regülatörün kolu kapatılıyor")
    c["tup-gaz-kokuyorsa-2"] = svg("TÜP 2 · ÇIKAR",
                                   zemin(300) + kapi(30, 300, 100, 220) + regulator(270, 100, 1)
                                   + tup(450, 298, .95, regulator=False) + ok(220, 240, 370, 240)
                                   + gunes(560, 60, 20),
                                   "Regülatör tüpten ayrılıyor, tüp açık havaya çıkarılıyor")
    c["tup-gaz-kokuyorsa-3"] = svg("TÜP 3 · SÜPÜR",
                                   gaz_tabakasi(20, 470, 300, 40) + zemin(300) + kapi(470, 300, 90, 210)
                                   + supurge(320, 300, 1.1) + ok(370, 270, 460, 270)
                                   + ok(150, 190, 150, 245, "ls"),
                                   "Yere çöken tüp gazı süpürgeyle açık kapıdan dışarı süpürülüyor")
    c["tup-gaz-kokuyorsa-4"] = svg("TÜP 4 · HABER VER",
                                   zemin(300) + telefon(170, 290, 1.6, "BAYİ") + dalga(225, 190, 3, 22)
                                   + cizgi(W / 2, 40, W / 2, 280, "k")
                                   + kisi(450, 300, 1, "asagi") + agac(560, 300, .7),
                                   "Tüp bayisine haber veriliyor, fenalaşan kişi dışarı çıkarılıyor")
    c["sokakta-kokuyorsa-ya-da-boru-hasarliysa"] = svg("SOKAKTA · BORU HASARI",
                                   zemin(300) + kirik_boru(270, 300, .8) + koku(248, 262, 3, 20, 90)
                                   + kisi(470, 300, 1.1, "yan") + araba(20, 300, .5) + carpi(75, 235, 16) + t(470, 90, "187", "middle", "tb"),
                                   "Hasarlı gaz borusuna dokunulmuyor, insanlar ve araçlar uzak tutuluyor, 187 aranıyor")
    return c


# ================================================================== TAMİR · elektrik parçaları
def pano(x, y, s=1.0, kapali=True):
    """sigorta kutusu; (x,y) alt orta. Solda büyük ana şalter, sağda dört sigorta. kapali: kollar aşağıda"""
    w, h = 250 * s, 150 * s
    g = kutu(x - w / 2, y - h, w, h, 10, renk="#eef2f4") + kutu(x - w / 2, y - h, w, 28 * s, 10, renk=METAL2)

    def anahtar(cx, gen, renk):
        top, boy = y - h + 44 * s, 86 * s
        ky = top + boy * (0.54 if kapali else 0.08)
        return kutu(cx - gen / 2, top, gen, boy, 5, "l f", KOYU) + kutu(cx - gen * 0.34, ky, gen * 0.68, boy * 0.38, 4, "ls f", renk)
    g += anahtar(x - w / 2 + 44 * s, 52 * s, KAN)
    return g + "".join(anahtar(x - 30 * s + i * 42 * s, 32 * s, SARI_R) for i in range(4))


def priz(x, y, s=1.0):
    """duvar prizi; (x,y) orta"""
    return (kutu(x - 42 * s, y - 42 * s, 84 * s, 84 * s, 14) + daire(x, y, 28 * s, "ls f", "#e3eaee")
            + daire(x - 11 * s, y, 5 * s, "", INK) + daire(x + 11 * s, y, 5 * s, "", INK))


def kivilcim(x, y, s=1.0):
    """sarı kıvılcım yıldızı"""
    import math
    pts = " ".join(f"{x + (28 if i % 2 == 0 else 12) * s * math.cos(i * math.pi / 7 - math.pi / 2):.1f},"
                   f"{y + (28 if i % 2 == 0 else 12) * s * math.sin(i * math.pi / 7 - math.pi / 2):.1f}" for i in range(14))
    return f'<polygon class="kivil" points="{pts}" fill="#ffd23f" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'


def simsek(x, y, s=1.0):
    """şimşek / elektrik işareti; (x,y) üst"""
    return (f'<path d="M{x + 10 * s} {y} L{x - 30 * s} {y + 80 * s} H{x} L{x - 14 * s} {y + 150 * s} L{x + 36 * s} {y + 56 * s} '
            f'H{x + 6 * s} L{x + 24 * s} {y} Z" fill="#ffd23f" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>')


def birikinti(x, y, w=160, h=22):
    return f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2 + 3}" fill="{SU}" stroke="{INK}" stroke-width="5"/>' + yol(f"M{x - w * .22} {y - 1}q{w * .1} -5 {w * .2} 0", "beyaz")


def kopuk_kablo(x, y, h=200, ux=None, uy=None):
    """direk ve ondan sarkıp yere düşen kablo; (x,y) direk dibi, (ux,uy) kablonun ucu"""
    ux = x + 140 if ux is None else ux
    uy = y - 4 if uy is None else uy
    return (yol(f"M{x + 24} {y - h + 16} Q{x + 70} {y - h + 40} {(x + ux) / 2 + 20} {y - h / 2} T{ux} {uy}", "l")
            + uzuv([[(x, y), (x, y - h)], [(x - 26, y - h + 16), (x + 26, y - h + 16)]], 9, ODUN) + kivilcim(ux, uy - 6, 1.0))


def ampul(x, y, s=1.0):
    """ampul; (x,y) duy alt orta"""
    return (yol(f"M{x - 14 * s} {y - 30 * s} C{x - 14 * s} {y - 50 * s} {x - 40 * s} {y - 60 * s} {x - 40 * s} {y - 90 * s} "
                f"A{40 * s} {40 * s} 0 1 1 {x + 40 * s} {y - 90 * s} C{x + 40 * s} {y - 60 * s} {x + 14 * s} {y - 50 * s} {x + 14 * s} {y - 30 * s} Z", "l f", "#ffe98a")
            + kutu(x - 15 * s, y - 32 * s, 30 * s, 32 * s, 4, renk=METAL2) + cizgi(x - 15 * s, y - 16 * s, x + 15 * s, y - 16 * s, "ls"))


def damlalar(x, y, n=3, ara=26):
    return "".join(damla(x + i * ara, y + 14 + (i % 2) * 14, 1.1) for i in range(n))


def elektrik_salter():
    c = {}
    c["uyari"] = svg("UYARI · ELEKTRİK",
                     zemin(300) + birikinti(270, 300, 200) + kopuk_kablo(110, 300, 210, 270, 296),
                     "Direkten kopup su birikintisine düşen kablo: elektrik görünmez, öldürebilir")
    c["adim-1"] = svg("ADIM 1 · KURU MU BAK",
                      zemin(300) + birikinti(150, 300, 180) + kisi(150, 298, 1.2, "asagi") + damlalar(90, 120) + damlalar(190, 130)
                      + pano(440, 220, .8) + yasak(440, 160, 115),
                      "Islaksan ya da suyun içindeysen şaltere ve elektrikli hiçbir şeye dokunma")
    c["adim-2"] = svg("ADIM 2 · FİŞLERİ ÇEK",
                      priz(170, 170, 1.4) + ok(260, 170, 360, 170) + fis(450, 210, 1.4),
                      "Elektrikli aletler fişten çekiliyor")
    c["adim-3"] = svg("ADIM 3 · ŞALTERİ KAPAT",
                      pano(330, 270, 1.2) + ok(90, 130, 90, 220)
                      + etiket(233, 150, 250, 50, "ana şalter") + etiket(445, 150, 470, 50, "sigortalar"),
                      "Sigorta kutusunda ana şalterin ve sigortaların kolu aşağı indirilmiş")
    c["adim-4"] = svg("ADIM 4 · FENERLE BAK",
                      ampul(130, 260, 1.1) + carpi(130, 150, 30)
                      + fener(320, 190, 1.4) + '<path d="M384 150 L580 90 L580 290 L384 230 Z" fill="#ffb703" fill-opacity=".18"/>',
                      "Elektrikli lamba yerine pilli fener kullanılıyor")
    c["adim-5"] = svg("ADIM 5 · UZAK DUR",
                      zemin(300) + birikinti(230, 300, 170) + kopuk_kablo(80, 300, 200, 230, 296)
                      + ok(340, 240, 440, 240, "l", True)
                      + kisi(510, 300, 1.1, "yan"),
                      "Kopmuş kablodan ve ona değen su birikintisinden uzak durulur")
    c["adim-6"] = svg("ADIM 6 · BİLDİR",
                      zemin(300) + kopuk_kablo(80, 300, 200, 220, 296) + telefon(420, 290, 1.7, "186") + dalga(480, 180, 3, 22),
                      "Kopmuş kablo için 186 aranıyor")
    c["elektrik-carptiysa-1"] = svg("ÇARPTIYSA 1 · DOKUNMA",
                                    zemin(300) + priz(70, 200, .9) + yol("M70 240 Q90 300 150 292 L170 290", "l") + kivilcim(170, 284, .8)
                                    + yatan(190, 298, 1.3) + el(450, 150, 1.2, ayna=True) + yasak(420, 100, 70),
                                    "Akıma bağlı kişiye çıplak elle dokunulmaz")
    c["elektrik-carptiysa-2"] = svg("ÇARPTIYSA 2 · KES",
                                    pano(170, 260, .95) + ok(110, 80, 110, 140)
                                    + cizgi(330, 60, 330, 280, "k") + t(330, 40, "ya da", "middle", "ts")
                                    + priz(430, 170, 1) + ok(480, 170, 550, 170),
                                    "Şalter indiriliyor ya da fiş çekiliyor")
    c["elektrik-carptiysa-3"] = svg("ÇARPTIYSA 3 · KESEMİYORSAN",
                                    zemin(300) + yatan(40, 298, 1) + yol("M30 250 Q100 250 120 292", "l") + kivilcim(122, 286, .7)
                                    + kisi(250, 300, 1.1, "yan") + cizgi(210, 180, 130, 270, "l")
                                    + cizgi(W / 2 + 40, 40, W / 2 + 40, 300, "k")
                                    + kopuk_kablo(400, 300, 200, 540, 296) + yasak(480, 170, 80),
                                    "Ev elektriğinde kablo kuru tahtayla uzaklaştırılır; direk kablosunda asla")
    c["elektrik-carptiysa-4"] = svg("ÇARPTIYSA 4 · ARA",
                                    telefon(220, 280, 1.8, "112") + dalga(290, 170, 3, 26),
                                    "112 aranıyor; kişi nefes almıyorsa hemen söylenir")
    c["sel-ya-da-depremden-sonra-eve-donunce"] = svg("SEL SONRASI · EVE DÖNÜNCE",
                                    sel_suyu(270, 20, 400, 30) + zemin(300) + priz(110, 240, .8) + carpi(110, 240, 30)
                                    + kapi(200, 300, 90, 210) + kisi(470, 300, 1.1, "yan") + fener(470, 190, .55)
                                    + yasak(250, 190, 60),
                                    "Su basmış eve girilmez, suyun altındaki prize dokunulmaz")
    return c


# ================================================================== TAMİR · su borusu parçaları
def patlak_boru(x, y, s=1.0, fiskir=True, uzun=150):
    """yatay boru, ortası çatlak; fiskir=True: çatlaktan su fışkırır"""
    r = 13 * s
    g = ""
    if fiskir:
        g += "".join(f'<path d="M{x} {y} q{dx * s} {-64 * s} {dx * 2.2 * s} {-26 * s}" fill="none" stroke="{SU}" stroke-width="{9 * s}" stroke-linecap="round"/>' for dx in (-40, -16, 16, 40))
        g += "".join(f'<path d="M{x} {y} q{dx * s} {30 * s} {dx * 1.4 * s} {66 * s}" fill="none" stroke="{SU}" stroke-width="{9 * s}" stroke-linecap="round"/>' for dx in (-20, 20))
        g += "".join(damla(x + a * s, y + b * s, s) for a, b in ((-100, -26), (102, -30), (-34, 92), (38, 96)))
    u = uzun * s
    k = 9 * s
    g += yol(f"M{x - u} {y - r}H{x - k}l{6 * s} {r * .7}l{-6 * s} {r * .6}l{7 * s} {r * .7}H{x - u}Z", "l f", METAL) + yol(f"M{x + u} {y - r}H{x + k}l{-6 * s} {r * .7}l{6 * s} {r * .6}l{-5 * s} {r * .7}H{x + u}Z", "l f", METAL)
    return g


def musluk(x, y, s=1.0, akiyor=True):
    """duvardan çıkan musluk; (x,y) duvar bağlantısı, ağız sağda aşağı"""
    g = ""
    if akiyor:
        g += f'<path d="M{x + 85 * s} {y + 24 * s}V{y + 112 * s}" stroke="{SU}" stroke-width="{18 * s}" stroke-linecap="round"/><path class="aksu" d="M{x + 85 * s} {y + 30 * s}V{y + 108 * s}" stroke="#fff" stroke-width="{5 * s}" stroke-linecap="round" stroke-dasharray="{16 * s} {18 * s}"/>'
    g += cizgi(x + 36 * s, y - 34 * s, x + 36 * s, y - 8 * s) + uzuv([[(x + 16 * s, y - 38 * s), (x + 56 * s, y - 38 * s)]], 9 * s, KAN)
    g += yol(f"M{x} {y - 13 * s}H{x + 66 * s}q{34 * s} 0 {34 * s} {34 * s}v{8 * s}h{-30 * s}v{-8 * s}q0 {-8 * s} {-8 * s} {-8 * s}H{x}Z", "l f", METAL) + kutu(x - 8 * s, y - 22 * s, 14 * s, 44 * s, 3, renk=METAL2)
    return g


def kova(x, y, s=1.0, dolu=True):
    """kova; (x,y) taban ortası"""
    g = yol(f"M{x - 50 * s} {y - 80 * s} Q{x} {y - 144 * s} {x + 50 * s} {y - 80 * s}", "l")
    g += yol(f"M{x - 50 * s} {y - 80 * s} L{x - 36 * s} {y} H{x + 36 * s} L{x + 50 * s} {y - 80 * s}Z", "l f", TURUNCU)
    return g + f'<ellipse class="l f" cx="{x}" cy="{y - 80 * s}" rx="{50 * s}" ry="{12 * s}"{_dolgu(SU if dolu else "#8a4a14")}/>'


def kombi(x, y, s=1.0):
    """duvar kombisi; (x,y) alt orta"""
    g = "".join(kutu(x + d * s - 5 * s, y - 4, 10 * s, 34 * s, 2, renk=METAL2) for d in (-36, -12, 12, 36))
    g += kutu(x - 60 * s, y - 160 * s, 120 * s, 160 * s, 14) + kutu(x - 40 * s, y - 50 * s, 80 * s, 28 * s, 5, "ls f", KOYU)
    return g + alev(x, y - 66 * s, .7 * s)


def havlu(x, y, w=150, h=24):
    """yerde katlanmış havlu; (x,y) sol alt"""
    return kutu(x, y - h, w, h, 8, renk="#ffb4a2") + cizgi(x + 12, y - h / 2, x + w - 12, y - h / 2, "ls") + kutu(x + w - 34, y - h, 12, h, 0, "", "#fff")


def musluk_vana(x, y, s=1.0):
    """musluk tipi (çark) vana, yatay boruda; üstte saat yönünde ok"""
    g = kutu(x - 110 * s, y - 13 * s, 220 * s, 26 * s, 3, renk=METAL) + kutu(x - 24 * s, y - 20 * s, 48 * s, 40 * s, 7, renk="#b0bec5")
    g += kutu(x - 6 * s, y - 46 * s, 12 * s, 28 * s, 2, renk=METAL2) + f'<ellipse class="l f" cx="{x}" cy="{y - 52 * s}" rx="{44 * s}" ry="{13 * s}" style="fill:{KAN}"/>'
    return g + egri_ok(f"M{x - 58 * s} {y - 76 * s} A{64 * s} {34 * s} 0 0 1 {x + 58 * s} {y - 80 * s}", "l")


def sicak_torba(x, y, s=1.0):
    """sıcak su torbası, boruya sarılmış; (x,y) orta"""
    return (kutu(x - 14 * s, y - 54 * s, 28 * s, 24 * s, 4, renk=KOYU) + kutu(x - 54 * s, y - 36 * s, 108 * s, 72 * s, 20, renk=KAN)
            + sicak(x - 26 * s, y - 70 * s, 3))


def buz_boru(x, y, s=1.0):
    """boru üstündeki buz parçaları"""
    return "".join(f'<path d="M{x + dx * s} {y} l{9 * s} {-20 * s} l{9 * s} {20 * s}z" fill="#e8f6fd" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>' for dx in (-64, -38, -12, 14, 40))


def su_borusu():
    c = {}
    c["uyari"] = svg("UYARI · SU BORUSU",
                     zemin(300) + patlak_boru(170, 100, 1.2, uzun=130) + sel_suyu(276, 20, 580, 24) + priz(450, 210, 1.2) + yasak(450, 210, 90),
                     "Patlayan borudan yere su yayılıyor: önce elektrik, sonra ana vana")
    c["adim-1"] = svg("ADIM 1 · ELEKTRİĞE BAK",
                      zemin(300) + sel_suyu(262, 20, 290, 25) + priz(140, 180, 1.2) + yasak(140, 180, 84)
                      + cizgi(W / 2, 40, W / 2, 290, "k")
                      + pano(460, 240, .75) + ok(338, 140, 338, 200),
                      "Suya değen prize dokunulmaz; kuru yerden şalter indirilir")
    c["adim-2"] = svg("ADIM 2 · ANA VANAYI KAPAT",
                      sayac(110, 200, .8) + cizgi(86, 224, 86, 260) + boru_vana(150, 280, .75, kapali=True, uzun=70)
                      + cizgi(W / 2 + 10, 40, W / 2 + 10, 300, "k")
                      + musluk_vana(450, 250, 1),
                      "Ana su vanası kapatılıyor: kollu vanada kol boruya dik, çark vanada saat yönünde")
    c["adim-3"] = svg("ADIM 3 · KOMBİYİ KAPAT",
                      kombi(220, 240, 1.2) + carpi(220, 120, 26)
                      + t(360, 170, "kapalı", "start", "tb"),
                      "Kombi ve ısıtma kapatılıyor")
    c["adim-4"] = svg("ADIM 4 · MUSLUKLARI AÇ",
                      zemin(300) + musluk(100, 120, 1.3) + kova(215, 298, 1.1),
                      "Musluk açık, akan su kovada biriktiriliyor")
    c["adim-5"] = svg("ADIM 5 · SİL",
                      zemin(300) + sel_suyu(285, 20, 320, 14) + havlu(330, 304, 220, 44) + uzuv([[(470, 246), (440, 280)]], 30, TEN) + uzuv([[(560, 130), (478, 236)]], 46, YARDIM) + ok(420, 220, 330, 220, "ls"),
                      "Yerdeki su havlu ve bezle toplanıyor")
    c["adim-6"] = svg("ADIM 6 · HABER VER",
                      telefon(180, 290, 1.7, "185") + dalga(240, 180, 3, 22),
                      "Vana çalışmıyorsa ya da sokaktaki boru patladıysa 185 aranıyor")
    c["boru-donduysa-1"] = svg("DONDUYSA 1 · KAPAT",
                               boru_vana(300, 220, 1.4, kapali=True, uzun=150) + buz_boru(410, 208, 1) + _kar_tanesi(520, 90, 34),
                               "Boru donduysa önce ana vana kapatılıyor")
    c["boru-donduysa-2"] = svg("DONDUYSA 2 · AÇ",
                               zemin(300) + musluk(120, 130, 1.3),
                               "Yakındaki soğuk su musluğu açılıyor")
    c["boru-donduysa-3"] = svg("DONDUYSA 3 · YAVAŞ ISIT",
                               boru_yatay(40, 560, 220) + buz_boru(120, 205, 1.2) + sicak_torba(330, 220, 1.3)
                               + alev(520, 110, .5) + yasak(520, 90, 34),
                               "Donmuş boru sıcak su torbasıyla yavaş ısıtılıyor; alev yok")
    c["boru-donduysa-4"] = svg("DONDUYSA 4 · YOKLA",
                               boru_yatay(40, 560, 190) + yol("M236 168Q300 156 366 168L380 246Q300 262 222 246Z", "l f", "#ffb4a2") + uzuv([[(330, 330), (304, 214)]], 32, TEN) + uzuv([[(360, 400), (334, 340)]], 46, YARDIM)
                               + tik(480, 100, 1.5),
                               "Çözülen boru kuru bezle yoklanıyor")
    c["depremden-ya-da-selden-sonra"] = svg("DEPREM, SEL SONRASI",
                                    raf([(boru_vana(0, 30, .62, kapali=True, uzun=94), "su vanası"), (bardak(0, 48, 1.1, bulanik=True) + yasak(0, 0, 56), "arıtmadan|içme"), (kova(0, 46, .6), "yalnız|temizlik")]),
                                    "Depremden sonra su vanası da kapatılır; şebeke suyu arıtılmadan içilmez")
    return c


# ================================================================== TAMİR · ip ve düğüm parçaları
IP1, IP2 = "#ffffff", "#ffb703"


def ip(d, renk=IP1, kalin=9):
    """ip: koyu kenarlı; sonra çizilen ip üstten geçiyor görünür"""
    k = kalin * 1.35
    return (f'<path d="{d}" style="stroke:{INK};stroke-width:{k + 10:.0f};fill:none;stroke-linecap:round;stroke-linejoin:round"/>'
            f'<path d="{d}" style="stroke:{renk};stroke-width:{k:.0f};fill:none;stroke-linecap:round;stroke-linejoin:round"/>')


def govde(x, y1=30, y2=300, w=60):
    """ağaç gövdesi / direk, dikey"""
    return (kutu(x - w / 2, y1, w, y2 - y1, 6, renk=ODUN) + yol(f"M{x - 10} {y1 + 40} v30 M{x + 12} {y1 + 120} v40 M{x - 6} {y1 + 200} v30", "ls"))


def camadan_bitmis(cx, cy, s=1.0):
    """iki ilmeği birbirine geçmiş camadan bağı; beyaz ip solda açılır, sarı ip sağda"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    a = f"M{P(-250, -30)} H{P(30, -30)[:0]}{cx + 30 * s:.1f} A{26 * s} {26 * s} 0 0 1 {P(30, 22)} H{P(-160, 22)}"
    b = f"M{P(250, -4)} H{cx - 30 * s:.1f} A{26 * s} {26 * s} 0 0 0 {P(-30, 48)} H{P(160, 48)}"
    ust = f"M{P(-60, 22)} H{P(-10, 22)}"          # beyaz alt kol, sarının dönüşünün üstünden geçer
    return ip(a) + ip(b, IP2) + ip(ust)


def emniyet(x, y, r=9):
    """ip ucundaki tek düğüm (emniyet)"""
    return f'<circle cx="{x}" cy="{y}" r="{r + 3}" fill="{IP2}" stroke="{INK}" stroke-width="5"/>'


def ip_dugum():
    c = {}
    c["uyari"] = svg("UYARI · DÜĞÜM",
                     govde(120) + ip("M150 150 C260 150 300 170 560 170") + ip("M90 150 H150", IP1)
                     + saat(430, 90, 34),
                     "Düğüm zamanla gevşer, sık sık kontrol edilir; insan taşımak için kullanılmaz")
    c["adim-1"] = svg("ADIM 1 · SEÇ",
                      ip("M40 80 H120") + ip("M200 80 H120", IP2) + t(230, 88, "camadan", "start")
                      + kutu(60, 126, 40, 96, 6, renk=ODUN) + ip("M140 175 C100 150 60 150 60 175 C60 200 100 200 140 175 H200")
                      + t(230, 183, "izbarço", "start")
                      + kutu(60, 240, 40, 80, 6, renk=ODUN) + ip("M100 270 H200") + t(230, 278, "volta", "start"),
                      "İşe göre düğüm seç: birleştirmek, halka, gergin bağlamak")
    c["adim-2"] = svg("ADIM 2 · SIK VE UÇ BIRAK",
                      camadan_bitmis(300, 160, 1) + emniyet(140, 182) + emniyet(460, 208) + ok(180, 80, 60, 80) + ok(420, 80, 540, 80)
                      + ok(366, 250, 460, 250, "ls", True) + t(413, 296, "en az 10 cm", "middle"),
                      "Düğüm iki ucundan çekilerek sıkılıyor, en az 10 cm uç bırakılıyor")
    c["adim-3"] = svg("ADIM 3 · KONTROL ET",
                      zemin(300) + cadir(170, 298, 240, 150) + ip("M290 298 L170 148") + govde(470, 100, 300, 50)
                      + ip("M170 148 L446 150") + el(380, 250, .9) + saat(80, 80, 30),
                      "Branda ya da çadır ipi gün içinde yoklanıyor")
    c["adim-4"] = svg("ADIM 4 · KORU",
                      kaya(240, 300, 260, 150) + ip("M60 80 L240 150 L380 300") + f'<g transform="rotate(34 236 150)">{kutu(196, 128, 90, 44, 8, renk="#ffb4a2")}</g>' + t(110, 210, "bez, karton", "middle"),
                      "Gergin ip keskin kenara değiyorsa araya bez konuyor")
    c["camadan-bagi-1"] = svg("CAMADAN 1 · DOLA",
                              ip("M40 210 H230 C290 210 300 160 330 120", IP2) + ip("M560 210 H370 C310 210 300 160 270 120")
                              + egri_ok("M250 100 Q300 60 350 100"),
                              "İki uç birbirinin üstünden geçirilip bir kez dolanıyor")
    c["camadan-bagi-2"] = svg("CAMADAN 2 · TERS DOLA",
                              ip("M40 250 H230 C290 250 300 210 300 190 C300 160 240 140 240 110", IP2)
                              + ip("M560 250 H370 C310 250 300 210 300 190 C300 160 360 140 360 110")
                              + egri_ok("M360 80 Q300 40 240 80"),
                              "Uçlar ters yönde ikinci kez dolanıyor")
    c["camadan-bagi-3"] = svg("CAMADAN 3 · SIK VE YOKLA",
                              camadan_bitmis(300, 150, 1) + emniyet(140, 172) + emniyet(460, 198)
                              + tik(520, 70),
                              "Bitmiş camadan bağı: iki ilmek birbirine geçmiş, uçlarda tek düğüm")
    c["izbarco-bagi-1"] = svg("İZBARÇO 1 · DOLAŞTIR",
                              govde(120) + ip("M560 170 H150 M90 170 H60") + ip("M60 170 C40 170 40 220 60 220 H260")
                              + egri_ok("M300 260 Q200 290 120 250"),
                              "İpin ucu ağacın çevresinden dolaştırılıyor")
    c["izbarco-bagi-2"] = svg("İZBARÇO 2 · HALKA YAP",
                              govde(80) + ip("M560 120 H380 C330 120 320 170 350 190 C380 210 410 170 380 150 C360 140 340 145 330 150 L110 150")
                              + ip("M50 150 C30 150 30 230 60 230 H250")
                              + daire(365, 165, 48, "k") + t(470, 230, "küçük halka", "middle"),
                              "Ana ipin üstünde küçük bir halka yapılıyor")
    c["izbarco-bagi-3"] = svg("İZBARÇO 3 · GEÇİR",
                              govde(60) + ip("M580 110 H400 C360 110 350 160 375 180 C405 200 430 160 400 140 C385 132 370 136 360 142 L90 142")
                              + ip("M30 142 C10 142 10 230 40 230 H330 C370 230 390 200 385 170 C380 120 440 80 470 110 C490 130 440 150 410 150", IP2),
                              "Uç halkadan çıkıyor, ana ipin arkasından dolanıp halkaya geri giriyor")
    c["izbarco-bagi-4"] = svg("İZBARÇO 4 · SIK VE YOKLA",
                              govde(90) + ip("M580 150 H380") + ip("M60 150 C30 150 30 250 70 250 H340 C380 250 400 200 380 160 C365 130 350 140 340 150 H120")
                              + f'<circle cx="375" cy="165" r="22" fill="#ffffff" stroke="#14212b" stroke-width="4"/>'
                              + ip("M365 182 L330 215") + emniyet(330, 215) + tik(520, 80),
                              "Bitmiş izbarço: ağacın çevresinde daralmayan halka, uç içeride")
    c["volta-ve-iki-yarim-kroze-1"] = svg("KROZE 1 · SAR",
                                          govde(150) + ip("M560 160 H180") + ip("M120 160 H100") + ip("M100 160 C80 160 80 200 100 200 H200")
                                          + ip("M200 200 C220 200 220 240 200 240 H120"),
                                          "İp ağaca bir buçuk tur sarılıyor")
    c["volta-ve-iki-yarim-kroze-2"] = svg("KROZE 2 · İLK KROZE",
                                          govde(110) + ip("M560 150 H140") + ip("M80 150 C60 150 60 210 80 210 H260 C300 210 310 170 290 150 C270 130 250 160 260 200 L280 240"),
                                          "Uç ana ipin çevresinden dolanıp ilk yarım kroze yapılıyor")
    c["volta-ve-iki-yarim-kroze-3"] = svg("KROZE 3 · İKİNCİ KROZE",
                                          govde(110) + ip("M560 150 H140") + ip("M80 150 C60 150 60 210 80 210 H200 C240 210 250 170 230 150 C210 130 190 160 200 190")
                                          + ip("M215 205 H300 C340 205 350 170 330 150 C310 130 290 160 300 200 L330 250") + emniyet(330, 250)
                                          + ok(400, 110, 250, 110, "ls")
                                          + ok(340, 290, 400, 290, "ls", True) + t(420, 300, "10 cm uç", "start") + tik(520, 90),
                                          "İkinci yarım kroze yapılıp ağaca doğru itilerek sıkılıyor")
    return c


# ================================================================== TAMİR · araçtan şarj parçaları
def garaj(x, y, w=260, h=170, kapi=True):
    """garaj; (x,y) sol alt"""
    g = yol(f"M{x} {y} V{y - h} L{x + w / 2} {y - h - 50} L{x + w} {y - h} V{y}Z", "l f", "#f3e3c7") + kutu(x + 18, y - h + 14, w - 36, h - 14, 2, "ls f", "#8fa1ac")
    if kapi:
        g += "".join(cizgi(x + 20, y - h + 30 + i * 18, x + w - 20, y - h + 30 + i * 18, "ls") for i in range(2))
    return g


def egzoz(x, y, s=1.0):
    """arka egzozdan çıkan gaz; (x,y) egzoz ucu, gaz sola gider"""
    return "".join(daire(x - a * s, y - b * s, r * s, "ls f", "#b9a7cf") for a, b, r in ((14, 2, 8), (32, 8, 12), (56, 14, 16)))


def kucuk_tel(x, y, s=1.0, pil=0.2):
    """küçük cep telefonu, pil göstergeli; (x,y) alt orta"""
    w, h = 70 * s, 124 * s
    g = kutu(x - w / 2, y - h, w, h, 12, renk=INK) + kutu(x - w / 2 + 7 * s, y - h + 9 * s, w - 14 * s, h - 26 * s, 5, "", "#dff1fa")
    bx, by, bw, bh = x - 21 * s, y - h + 40 * s, 38 * s, 22 * s
    g += kutu(bx + bw, by + 6 * s, 5 * s, 10 * s, 1, "", INK) + kutu(bx, by, bw, bh, 4, "ls f")
    renk = KAN if pil < 0.3 else YESIL
    return g + f'<rect x="{bx + 4 * s}" y="{by + 4 * s}" width="{(bw - 8 * s) * pil}" height="{bh - 8 * s}" rx="2" fill="{renk}"/>'


def adaptor(x, y, s=1.0):
    """çakmaklık şarj aleti, yatay; (x,y) uç (prize giren taraf) solda"""
    return (kutu(x - 10 * s, y - 6 * s, 14 * s, 12 * s, 2, renk=METAL2) + kutu(x, y - 14 * s, 60 * s, 28 * s, 7, renk=KOYU) + kutu(x + 58 * s, y - 21 * s, 36 * s, 42 * s, 8, renk=KOYU)
            + kutu(x + 68 * s, y - 7 * s, 18 * s, 14 * s, 2, "", "#fff"))


def aku(x, y, s=1.0):
    """araç aküsü; (x,y) alt orta"""
    w, h = 130 * s, 80 * s
    return (kutu(x - 48 * s, y - h - 14 * s, 22 * s, 18 * s, 3, renk=METAL2) + kutu(x + 26 * s, y - h - 14 * s, 22 * s, 18 * s, 3, renk=KAN) + kutu(x - w / 2, y - h, w, h, 6, renk="#eef2f4")
            + kutu(x - w / 2, y - h, w, 20 * s, 6, renk=KOYU) + t(x - 37 * s, y - h + 52 * s, "−", "middle", "tb") + t(x + 37 * s, y - h + 52 * s, "+", "middle", "tb"))


def telefon_arac_sarj():
    c = {}
    c["uyari"] = svg("UYARI · ARAÇTAN ŞARJ",
                     zemin(300) + garaj(40, 300, 300, 180, kapi=False) + araba(80, 300, 1) + co_bulut(140, 150, .6) + yasak(190, 210, 125),
                     "Garajda motoru çalışan araba: karbonmonoksit")
    c["adim-1"] = svg("ADIM 1 · İDARELİ KULLAN",
                      kucuk_tel(140, 260, 1.6, pil=.25),
                      "Telefonun pili idareli kullanılıyor")
    c["adim-2"] = svg("ADIM 2 · AÇIĞA ÇIKAR",
                      zemin(300) + garaj(20, 300, 200, 150) + ok(230, 240, 300, 240)
                      + araba(320, 300, .95) + egzoz(320, 282) + gunes(560, 50, 20),
                      "Araba garajdan açık ve havadar bir yere çıkarılıyor")
    c["adim-3"] = svg("ADIM 3 · TAK",
                      kutu(40, 140, 140, 120, 14, renk=METAL2) + daire(110, 200, 34, "l f", KOYU) + adaptor(110, 200, 1.2)
                      + yol("M223 200 Q300 200 330 250 T420 270", "l") + kucuk_tel(470, 300, 1.2, pil=.4)
                      + t(110, 300, "12 V", "middle"),
                      "Telefon araç şarj aletiyle çakmaklığa takılıyor")
    c["adim-4"] = svg("ADIM 4 · MOTORU ÇALIŞTIR",
                      zemin(300) + araba(80, 300, 1.1) + egzoz(80, 280) + ok(330, 230, 400, 230, "ls")
                      + aku(470, 290, 1) + tik(470, 150),
                      "Uzun şarj motor çalışırken yapılıyor, akü boşalmıyor")
    c["adim-5"] = svg("ADIM 5 · ÇIKAR",
                      kutu(40, 140, 140, 120, 14, renk=METAL2) + daire(110, 200, 34, "l f", KOYU) + adaptor(240, 200, 1.2)
                      + ok(220, 140, 300, 140) + kucuk_tel(470, 280, 1.2, pil=1),
                      "Şarj bitince şarj aleti prizden çekiliyor")
    c["adim-6"] = svg("ADIM 6 · HABER DİNLE",
                      kutu(130, 130, 220, 110, 14, renk=KOYU) + kutu(150, 150, 110, 40, 5, "ls f", "#bfe6f7") + "".join(kutu(150 + i * 29, 204, 22, 18, 4, "ls f") for i in range(4)) + daire(306, 185, 28, "ls f", METAL) + cizgi(306, 185, 306, 166)
                      + dalga(360, 185, 3, 26),
                      "Araba radyosundan haberler dinleniyor")
    return c


# ================================================================== TAMİR · lastik parçaları
def teker_on(x, y, r=110, sira=False, bijon=True):
    """tekerlek önden; (x,y) merkez. sira=True: bijonlarda çapraz sıkma sırası"""
    import math
    g = daire(x, y, r, "l f", KOYU) + daire(x, y, r * .66, "l f", METAL) + daire(x, y, r * .15, "ls f", METAL2)
    if bijon:
        sira_no = {0: 1, 2: 2, 4: 3, 1: 4, 3: 5}
        for k in range(5):
            a = -math.pi / 2 + k * 2 * math.pi / 5
            if sira:
                bx, by = x + r * .4 * math.cos(a), y + r * .4 * math.sin(a)
                g += daire(bx, by, 17, "ls f", INK) + t(bx, by + 7, str(sira_no[k]), "middle", "nt")
            else:
                g += daire(x + r * .38 * math.cos(a), y + r * .38 * math.sin(a), r * .09, "ls f", "#8a97a0")
    return g


def bijon_anahtari(x, y, s=1.0, aci=-30):
    """L biçimli bijon anahtarı; (x,y) lokma ucu"""
    return (f'<g transform="rotate({aci} {x} {y})">' + uzuv([[(x, y), (x + 170 * s, y), (x + 170 * s, y + 40 * s)]], 10 * s, "#b0bec5") + daire(x, y, 15 * s, "l f", METAL2) + "</g>")


def kriko(x, y, s=1.0, h=70):
    """makaslı kriko; (x,y) taban ortası, h yüksekliği"""
    h *= s
    o = y - h / 2 - 4 * s
    return (cizgi(x - 50 * s, o, x + 64 * s, o) + uzuv([[(x, y - 8 * s), (x - 34 * s, o), (x, y - h), (x + 34 * s, o), (x, y - 8 * s)]], 8 * s, KAN)
            + kutu(x - 40 * s, y - 10 * s, 80 * s, 10 * s, 3, renk=METAL2) + kutu(x - 26 * s, y - h - 10 * s, 52 * s, 11 * s, 3, renk=METAL2))


def reflektor(x, y, s=1.0):
    """reflektör üçgeni; (x,y) taban ortası"""
    return (cizgi(x - 34 * s, y, x + 34 * s, y) + yol(f"M{x - 44 * s} {y - 6 * s} L{x} {y - 82 * s} L{x + 44 * s} {y - 6 * s} Z", "l f", KAN)
            + yol(f"M{x - 20 * s} {y - 20 * s} L{x} {y - 54 * s} L{x + 20 * s} {y - 20 * s} Z", "ls f"))


def takoz(x, y, s=1.0, yon=1):
    """tekerleğe dayanan takoz; (x,y) zeminde tekerleğe değen köşe, yon=1 takoz sağda"""
    return yol(f"M{x} {y} L{x + yon * 46 * s} {y} L{x} {y - 34 * s} Z", "l f", TURUNCU)


def dortlu(x, y):
    """dörtlü flaşör işareti"""
    return (f'<g class="ses">' + yol(f"M{x} {y - 34} L{x + 38} {y + 30} L{x - 38} {y + 30} Z", "l f", KAN) + yol(f"M{x} {y - 8} L{x + 17} {y + 19} L{x - 17} {y + 19} Z", "ls f") + "</g>")


def lastik_degistirme():
    c = {}
    c["uyari"] = svg("UYARI · KRİKO",
                     zemin(300) + araba(60, 262, 1.3) + kriko(118, 300, 1, 44) + el(260, 300, .9) + yasak(250, 255, 60),
                     "Krikoyla kaldırılmış arabanın altına el sokulmuyor")
    c["adim-1"] = svg("ADIM 1 · GÜVENLİ YER",
                      cizgi(20, 230, 580, 230, "k") + zemin(300) + araba(200, 300, 1) + dortlu(480, 120),
                      "Araba trafikten uzak, düz ve sert zeminde; dörtlüler yanıyor")
    c["adim-2"] = svg("ADIM 2 · SABİTLE",
                      raf([(kutu(-46, -46, 92, 92, 14, renk=OK_RENK) + '<text x="0" y="28" text-anchor="middle" style="font:800 78px system-ui,-apple-system,sans-serif;fill:#fff">P</text>', "vites"),
                           (uzuv([[(-30, 30), (34, -34)]], 22, KOYU) + daire(40, -40, 9, "l f", KAN) + kutu(-58, 24, 76, 26, 8, renk=METAL2), "el freni"),
                           (kisi(-26, 52, .5) + kisi(18, 52, .5), "yoldan uzakta")]),
                      "Vites P'de, el freni çekili, yolcular yoldan uzakta")
    c["adim-3"] = svg("ADIM 3 · UYAR VE TAKOZLA",
                      zemin(300) + reflektor(70, 300, .9) + ok(130, 240, 250, 240, "ls", True) + t(190, 225, "~30 m", "middle")
                      + araba(280, 300, 1.1) + takoz(491, 300, .8) + takoz(453, 300, .8, -1),
                      "Reflektör yaklaşık 30 m arkada, çapraz tekerleğe takoz")
    c["adim-4"] = svg("ADIM 4 · GEVŞET",
                      zemin(300) + teker_on(190, 190, 110) + bijon_anahtari(190, 152, 1, -20)
                      + egri_ok("M120 60 A90 90 0 0 0 80 140", "l") + t(470, 90, "yarım tur", "middle", "tb"),
                      "Araba yerdeyken bijonlar yarım tur gevşetiliyor")
    c["adim-5"] = svg("ADIM 5 · KALDIR",
                      zemin(300) + araba(80, 266, 1.3) + kutu(152, 288, 76, 12, 2, "ls") + kriko(190, 288, 1, 38)
                      + ok(430, 210, 430, 110),
                      "Kriko kılavuzdaki noktada, altında tahta; tekerlek yerden kalkıyor")
    c["adim-6"] = svg("ADIM 6 · DEĞİŞTİR",
                      zemin(300) + teker_on(190, 180, 118, sira=True) + f'<ellipse class="l f" cx="460" cy="292" rx="120" ry="24" style="fill:{KOYU}"/><ellipse class="ls f" cx="460" cy="286" rx="60" ry="11" style="fill:{METAL}"/>' + ok(330, 190, 420, 250),
                      "Yedek tekerlek takılıyor, bijonlar çapraz sırayla sıkılıyor")
    c["adim-7"] = svg("ADIM 7 · İNDİR VE SIK",
                      zemin(300) + teker_on(190, 190, 110, sira=True) + bijon_anahtari(190, 152, 1, -20)
                      + egri_ok("M80 140 A90 90 0 0 1 120 60", "l"),
                      "Tekerlek yere değince bijonlar çapraz sırayla anahtarla sıkılıyor")
    c["adim-8"] = svg("ADIM 8 · YAVAŞ GİT",
                      zemin(300) + araba(60, 300, 1.2) + daire(279, 281, 15, "l f", SARI_R) + ok(360, 250, 450, 250)
                      + t(440, 130, "80 km/sa", "middle", "tb"),
                      "Küçük yedek lastikle yavaş gidiliyor")
    c["yedek-yoksa-ya-da-yardim-cagiracaksan"] = svg("YEDEK YOKSA",
                      raf([(yol("M-20 -30v-14h40v14") + kutu(-60, -30, 120, 78, 12, renk=TURUNCU) + ic_lastik(0, 9, 18), "tamir kiti"),
                           (f'<g transform="translate(-22 48) scale(.5)">{telefon(0, 0, 1.0, "?")}</g>' + araba(-14, 48, .34), "yerin, araban,|plakan"), (kisi(0, 52, .72), "yoldan uzakta")]),
                      "Yedek yoksa tamir kiti; yardım çağırırken bilgiler hazır, yoldan uzakta bekleniyor")
    return c


# ================================================================== TAMİR · bant ve kelepçe parçaları
def bant_rulo(x, y, r=40):
    """bant rulosu, ucu sarkık; (x,y) merkez"""
    return (yol(f"M{x + r - 6} {y - 6} L{x + r + 54} {y + 20} L{x + r + 46} {y + 42} L{x + r - 16} {y + 20}Z", "l f", BANT) + daire(x, y, r, "l f", BANT) + daire(x, y, r * .5, "l f", "#e8d3b0"))


def boru_yatay(x1, x2, y, r=16):
    return kutu(x1, y - r, x2 - x1, 2 * r, 4, renk=METAL) + f'<rect x="{x1 + 3}" y="{y + r * .3}" width="{x2 - x1 - 6}" height="{r * .5}" fill="{METAL2}"/>'


def bant_sarim(x, y, w=120, r=16):
    """boruya sarılmış bant; (x,y) sarımın sol orta"""
    return kutu(x, y - r - 6, w, 2 * r + 12, 6, renk=BANT) + "".join(cizgi(x + i, y - r - 6, x + i + 12, y + r + 6, "ls") for i in range(12, int(w) - 14, 20))


def kelepce(x, y, r=16):
    """boru üstünde hortum kelepçesi; (x,y) boru ekseni"""
    return (kutu(x - 11, y - r - 30, 22, 24, 4, renk=METAL2) + cizgi(x - 6, y - r - 18, x + 6, y - r - 18, "ls") + kutu(x - 9, y - r - 9, 18, 2 * r + 18, 4, renk=SARI_R))


def lastik_yama(x, y, w=140, r=16):
    """boruya sarılmış iç lastik parçası"""
    return kutu(x, y - r - 9, w, 2 * r + 18, 10, renk=KOYU) + f'<path d="M{x + 14} {y - r}H{x + w - 14}" stroke="#fff" stroke-opacity=".3" stroke-width="6" stroke-linecap="round"/>'


def damla_sizinti(x, y):
    return "".join(f'<path d="M{x + dx} {y} q{dx / 3} 20 {dx / 2} 46" fill="none" stroke="{SU}" stroke-width="8" stroke-linecap="round"/>' for dx in (-16, 0, 16)) + damlalar(x - 20, y + 56, 2, 34)


def direk_kirik(x1, x2, y, kirik=True):
    """yatay çadır direği; ortası kırık"""
    m = (x1 + x2) / 2
    if not kirik:
        return kutu(x1, y - 10, x2 - x1, 20, 9, renk=ODUN)
    return (yol(f"M{x1} {y - 10}H{m - 12}l8 7l-6 5l10 8H{x1}Z", "l f", ODUN)
            + f'<g transform="rotate(8 {m + 6} {y})">' + yol(f"M{x2} {y - 10}H{m + 8}l8 7l-6 5l8 8H{x2}Z", "l f", ODUN) + "</g>")


def bant_kelepce():
    c = {}
    c["uyari"] = svg("UYARI · GEÇİCİ ONARIM",
                     boru_yatay(40, 280, 120) + bant_sarim(110, 120, 100) + kelepce(105, 120) + kelepce(215, 120) + saat(330, 120, 30)
                     + tup(110, 310, .55, regulator=False) + yasak(110, 250, 62) + pano(270, 300, .45) + yasak(270, 266, 62),
                     "Bant ve kelepçe yalnızca zaman kazandırır; gaz ve elektrik bantlanmaz")
    c["adim-1"] = svg("ADIM 1 · NEYE BAK",
                      raf([(tup(0, 50, .44, regulator=False) + yasak(0, 4, 50), "gaz"), (pano(0, 46, .46) + yasak(0, 4, 50), "elektrik"), (boru_vana(0, 30, .62, kapali=True, uzun=94), "su")]),
                      "Gaz ve elektrik onarılmaz; su borusunda önce vana kapatılır")
    c["adim-2"] = svg("ADIM 2 · KURULA",
                      boru_yatay(40, 560, 200) + havlu(230, 188, 140, 40) + ok(220, 120, 380, 120, "l", True) + damla(120, 170, 1.1) + damla(480, 172, 1.1),
                      "Bant sarılacak yer bezle silinip kurulanıyor")
    c["adim-3"] = svg("ADIM 3 · TAŞIR SAR",
                      boru_yatay(40, 560, 180) + bant_sarim(180, 180, 240) + daire(300, 180, 6, "ls")
                      + ok(180, 250, 290, 250, "ls", True) + ok(310, 250, 420, 250, "ls", True),
                      "Bant hasarın iki yanından taşacak şekilde sarılıyor")
    c["adim-4"] = svg("ADIM 4 · KALICISINI YAPTIR",
                      boru_yatay(20, 240, 220) + bant_sarim(70, 220, 120) + saat(130, 110, 56) + ok(270, 220, 340, 220) + boru_yatay(370, 590, 220) + tik(480, 120, 1.8),
                      "Geçici onarım bir iki gün tutsa da kalıcı onarım yaptırılıyor")
    c["sizdiran-boru-ya-da-hortum-1"] = svg("BORU 1 · KAPAT",
                      boru_vana(300, 200, 1.4, kapali=True, uzun=170),
                      "Sızdıran boruda önce vana kapatılıyor")
    c["sizdiran-boru-ya-da-hortum-2"] = svg("BORU 2 · KÜÇÜK DELİK",
                      boru_yatay(40, 560, 170) + bant_sarim(210, 170, 180) + kelepce(205, 170) + kelepce(395, 170)
                      + bant_rulo(90, 80, 32),
                      "Küçük deliğe birkaç kat bant sarılıp iki ucu kelepçeyle sıkılıyor")
    c["sizdiran-boru-ya-da-hortum-3"] = svg("BORU 3 · BÜYÜK DELİK",
                      boru_yatay(20, 300, 150) + daire(160, 150, 9, "", INK) + damla_sizinti(160, 166)
                      + ic_lastik(460, 180, 84) + f'<g transform="translate(400 90) rotate(140)">{e_makas()}</g>',
                      "Büyük delik için bisiklet iç lastiğinden parça kesiliyor")
    c["sizdiran-boru-ya-da-hortum-4"] = svg("BORU 4 · KELEPÇELE",
                      boru_yatay(40, 560, 170) + lastik_yama(190, 170, 220) + kelepce(205, 170) + kelepce(300, 170) + kelepce(395, 170),
                      "Lastik yama üç kelepçeyle sıkılıyor")
    c["sizdiran-boru-ya-da-hortum-5"] = svg("BORU 5 · AÇ VE BAK",
                      boru_yatay(40, 560, 180) + lastik_yama(220, 180, 160) + kelepce(235, 180) + kelepce(365, 180)
                      + buyutec(300, 260, 34) + tik(470, 90),
                      "Su yavaşça açılıp sızıntı kontrol ediliyor")
    c["kirik-cadir-diregi-ya-da-sap-1"] = svg("DİREK 1 · HİZALA",
                      direk_kirik(60, 540, 180) + ok(120, 120, 250, 120, "ls") + ok(480, 120, 350, 120, "ls"),
                      "Kırık direğin iki ucu hizalanıyor")
    c["kirik-cadir-diregi-ya-da-sap-2"] = svg("DİREK 2 · KILIF GEÇİR",
                      direk_kirik(60, 540, 150, kirik=False) + yol("M294 143 l4 6 l-4 4", "ls")
                      + kutu(230, 134, 140, 32, 8, "l f", METAL2) + ok(180, 110, 240, 110, "ls")
                      + cizgi(60, 240, 540, 240, "k") + direk_kirik(60, 540, 280, kirik=False) + kutu(200, 292, 200, 16, 7, renk="#e0b070"),
                      "Tamir kılıfı kırığın üstüne kaydırılıyor; yoksa yanına çubuk konuyor")
    c["kirik-cadir-diregi-ya-da-sap-3"] = svg("DİREK 3 · SAR",
                      direk_kirik(60, 540, 180, kirik=False) + kutu(230, 164, 140, 32, 8, "l f", METAL2) + bant_sarim(210, 180, 60, 14)
                      + bant_sarim(330, 180, 60, 14) + bant_rulo(480, 270, 30) + tik(120, 80),
                      "Kılıfın iki ucu bantla direğe sıkıca sarılıyor")
    return c


# ================================================================== TAMİR · kırık cam parçaları
def cerceve(x, y, w=200, h=220):
    """pencere çerçevesi; (x,y) sol üst"""
    return kutu(x - 14, y - 14, w + 28, h + 28, 4, renk="#fff") + kutu(x, y, w, h, 2, renk="#bfe6f7")


def kirik_cam(x, y, w=200, h=220, delik=True):
    """kırık cam: çatlak çizgileri ve ortada delik"""
    cx, cy = x + w * .55, y + h * .45
    g = "".join(cizgi(cx, cy, x + px * w, y + py * h, "ls") for px, py in ((0, .2), (.3, 0), (1, .1), (1, .7), (.7, 1), (.1, 1), (0, .6)))
    if delik:
        g += yol(f"M{cx - 38} {cy - 10} L{cx - 20} {cy - 22} L{cx - 6} {cy - 44} L{cx + 8} {cy - 24} L{cx + 34} {cy - 18} L{cx + 20} {cy + 4} L{cx + 28} {cy + 32} L{cx + 2} {cy + 22} L{cx - 20} {cy + 38} L{cx - 18} {cy + 10}Z", "l f", KOYU)
    return g


def cam_parca(x, y, s=1.0):
    return yol(f"M{x} {y} l{18 * s} {-32 * s} l{16 * s} {30 * s} Z", "l f", "#bfe6f7")


def gozluk(x, y, s=1.0):
    return (yol(f"M{x - 46 * s} {y - 4 * s}L{x - 68 * s} {y - 14 * s}M{x + 46 * s} {y - 4 * s}L{x + 68 * s} {y - 14 * s}M{x - 8 * s} {y - 4 * s}q{8 * s} {-8 * s} {16 * s} 0", "l")
            + kutu(x - 50 * s, y - 20 * s, 44 * s, 40 * s, 13 * s, renk="#d8f0fa") + kutu(x + 6 * s, y - 20 * s, 44 * s, 40 * s, 13 * s, renk="#d8f0fa"))


def naylon(x, y, w, h):
    """pencereyi örten yarı saydam naylon; kenarları taşar"""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" fill-opacity=".6" stroke="{INK}" stroke-width="5"/>'
            + yol(f"M{x + w * .2} {y + h * .5}l{w * .2} {-h * .2}M{x + w * .3} {y + h * .62}l{w * .3} {-h * .3}", "beyaz"))


def bant_seridi(x1, y1, x2, y2):
    return (f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{INK}" stroke-width="26" stroke-linecap="square"/><path d="M{x1} {y1}L{x2} {y2}" stroke="{BANT}" stroke-width="16" stroke-linecap="square"/>')


def merdiven(x, y, h=220):
    return uzuv([[(x + 30 * k / 6, y - h * k / 6), (x + 60 + 30 * k / 6, y - h * k / 6)] for k in range(1, 6)] + [[(x, y), (x + 30, y - h)], [(x + 60, y), (x + 90, y - h)]], 8, SARI_R)


def kirik_cam_kart():
    c = {}
    c["uyari"] = svg("UYARI · KIRIK CAM",
                     zemin(300) + cerceve(60, 50, 200, 220) + kirik_cam(60, 50, 200, 220) + cam_parca(120, 300) + cam_parca(200, 296, .8),
                     "Kırık pencere: çerçevede kalan parçalar düşüp kesebilir")
    c["adim-1"] = svg("ADIM 1 · ÖNCE BAK",
                      cerceve(60, 50, 200, 220) + kirik_cam(60, 50, 200, 220) + ok(160, 270, 160, 320, "ls") + cam_parca(150, 322, .6)
                      + yasak(450, 170, 90) + kisi(450, 280, .9),
                      "Cam hâlâ düşüyorsa ya da sallanıyorsa yaklaşılmaz")
    c["adim-2"] = svg("ADIM 2 · KORUN",
                      raf([(e_eldiven(), "eldiven"), (gozluk(0, 0, .9), "gözlük"), (e_bot(), "kalın taban")]),
                      "Kalın eldiven, gözlük ve kalın tabanlı ayakkabı")
    c["adim-3"] = svg("ADIM 3 · GEVŞEK CAMI AL",
                      zemin(300) + supurge(160, 300, 1) + cam_parca(220, 298, .7) + cam_parca(250, 298, .5)
                      + cam_parca(420, 196, 1.0) + cam_parca(462, 192, 1.2) + cam_parca(500, 198, .9) + kutu(380, 200, 160, 100, 4, renk="#d9a868") + kutu(446, 200, 28, 40, 0, "ls f", "#f1cf9c") + egri_ok("M280 230 Q340 130 420 150"),
                      "Kırık cam süpürülüp sağlam bir kutuya konuyor")
    c["adim-4"] = svg("ADIM 4 · KAPAT",
                      cerceve(150, 50, 200, 220) + naylon(120, 20, 260, 280) + yol("M120 300 q-20 0 -20 -20", "ls"),
                      "Pencere kalın naylonla tamamen kapatılıyor")
    c["adim-5"] = svg("ADIM 5 · SABİTLE",
                      cerceve(150, 50, 200, 220) + naylon(120, 20, 260, 280)
                      + bant_seridi(120, 30, 380, 30) + bant_seridi(120, 290, 380, 290) + bant_seridi(130, 20, 130, 300) + bant_seridi(370, 20, 370, 300) + ruzgar(440, [250, 280], ""),
                      "Naylonun kenarları rüzgâra dayanacak şekilde bantlanıyor")
    c["adim-6"] = svg("ADIM 6 · KONTRPLAK",
                      cerceve(150, 50, 200, 220) + kutu(130, 30, 240, 260, 4, renk="#d9a868") + "".join(cizgi(140, y, 360, y, "ls") for y in (90, 160, 230))
                      + "".join(daire(px, py, 7, "ls f", METAL) for px in (147, 353) for py in (45, 160, 275)),
                      "Pencere kontrplakla kapatılıp çerçeveye sabitleniyor")
    c["cam-yalnizca-catladiysa-1"] = svg("ÇATLAK 1 · BANTLA",
                      cerceve(150, 50, 200, 220) + kirik_cam(150, 50, 200, 220, delik=False)
                      + bant_seridi(170, 80, 330, 250) + bant_seridi(330, 80, 170, 250) + bant_seridi(160, 165, 340, 165),
                      "Çatlak camın iki yüzüne çapraz şeffaf bant yapıştırılıyor")
    c["cam-yalnizca-catladiysa-2"] = svg("ÇATLAK 2 · DEĞİŞTİR",
                      cerceve(80, 50, 180, 200) + kirik_cam(80, 50, 180, 200, delik=False) + ok(290, 150, 340, 150)
                      + cerceve(370, 50, 180, 200) + tik(460, 150),
                      "Bantlanan çatlak cam yine de değiştirilmeli")
    return c


def branda(x, y, w, h, halka=True):
    """branda: kenarında takviye şeridi, köşelerde halka"""
    g = kutu(x, y, w, h, 8, renk=BRANDA) + f'<rect x="{x + 12}" y="{y + 12}" width="{w - 24}" height="{h - 24}" rx="3" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="10 8"/>'
    if halka:
        g += "".join(daire(px, py, 9, "l f", SARI_R) for px in (x + 14, x + w - 14) for py in (y + 14, y + h - 14))
    return g


def yirtik(x, y, l=120):
    """yatay, tırtıklı yırtık; (x,y) sol uç"""
    n = 8
    ust = "".join(f" L{x + l * k / n:.1f} {y - 14 + (7 if k % 2 else -5) * (1 if k < n else 0)}" for k in range(1, n))
    alt = "".join(f" L{x + l * k / n:.1f} {y + 14 + (7 if k % 2 else -5)}" for k in range(n - 1, 0, -1))
    return yol(f"M{x} {y}{ust} L{x + l} {y}{alt}Z", "ls f", KOYU)


def yama_besgen(x, y, w, h):
    """üstü sivri (su akıtan) yama; içinde kesik çizgi dikiş"""
    d = lambda i: (f"M{x + i} {y + h * .32 + i * .4} L{x + w / 2} {y + i * 1.2} L{x + w - i} {y + h * .32 + i * .4} "
                   f"L{x + w - i} {y + h - i} L{x + i} {y + h - i} Z")
    return yol(d(0), "l f", SARI_R) + f'<path d="{d(13)}" style="fill:none;stroke:{INK};stroke-width:4;stroke-dasharray:9 7"/>'


def igne(x, y, s=1.0):
    """iğne ve ipliği; (x,y) iğne ucu"""
    return (f'<path d="M{x + 64 * s} {y - 64 * s} q30 -10 40 20 t30 30" fill="none" stroke="{KAN}" stroke-width="5" stroke-linecap="round"/>'
            + uzuv([[(x + 6, y - 6), (x + 70 * s, y - 70 * s)]], 5, METAL))


def tas_bagi(x, y, s=1.0):
    """taşa sarılmış branda köşesi ve arkasından bağlanan ip; (x,y) taş merkezi"""
    g = yol(f"M{x - 150 * s} {y - 80 * s} L{x - 30 * s} {y - 36 * s} Q{x + 44 * s} {y - 40 * s} {x + 40 * s} {y - 10 * s} L{x + 56 * s} {y - 12 * s} V{y + 12 * s} L{x + 40 * s} {y + 10 * s} "
            f"Q{x + 44 * s} {y + 40 * s} {x - 30 * s} {y + 36 * s} L{x - 150 * s} {y + 80 * s} Z", "l f", BRANDA)
    g += daire(x - 4 * s, y, 28 * s, "kesik", TAS)
    return g + ip(f"M{x + 44 * s} {y - 16 * s} V{y + 16 * s} M{x + 48 * s} {y} L{x + 170 * s} {y}", SARI_R, 7)


def civi_pul(x, y, s=1.0):
    """çivi ve altında şişe kapağı; (x,y) kapak üstü ortası"""
    return (uzuv([[(x, y - 10 * s), (x, y + 50 * s)]], 6 * s, METAL2) + yol(f"M{x - 24 * s} {y + 13 * s} L{x - 19 * s} {y} H{x + 19 * s} L{x + 24 * s} {y + 13 * s}Z", "l f", KAN)
            + kutu(x - 15 * s, y - 16 * s, 30 * s, 9 * s, 2, renk=METAL2))


def cadir_branda():
    c = {}
    c["uyari"] = svg("UYARI · ÇADIR VE BRANDA",
                     branda(40, 50, 250, 170) + yirtik(95, 135, 140) + ruzgar(60, [260, 292], "")
                     + alev(450, 150, .9) + yasak(450, 115, 62),
                     "Gevşek branda rüzgârda yırtılır; yapıştırıcı yanıcıdır, ateşten uzak tutulur")
    c["adim-1"] = svg("ADIM 1 · BÜYÜMESİNİ DURDUR",
                      zemin(300) + uzuv([[(80, 296), (80, 80)], [(520, 296), (520, 80)]], 14, ODUN)
                      + yol("M80 100 Q300 130 520 100 L520 200 Q300 230 80 200 Z", "l f", BRANDA) + yirtik(240, 160, 120)
                      + ok(250, 60, 120, 60, "ls") + ok(350, 60, 480, 60, "ls"),
                      "Branda iki yana gerilip gevşek kenar bağlanıyor")
    c["adim-2"] = svg("ADIM 2 · TEMİZLE, KURULA",
                      branda(50, 50, 300, 210, halka=False) + yirtik(130, 155, 140) + havlu(170, 235, 120, 26) + egri_ok("M170 200 q60 -16 120 0", "ls") + damla(110, 120, .9) + damla(300, 110, .8),
                      "Yırtığın çevresi temizlenip kurulanıyor")
    c["adim-3"] = svg("ADIM 3 · İKİ YÜZDEN BANTLA",
                      branda(40, 60, 250, 180, halka=False) + yirtik(95, 150, 140)
                      + f'<rect x="75" y="125" width="180" height="50" rx="14" fill="#8fd0f0" fill-opacity=".55"/>'
                      + t(165, 280, "dış yüz", "middle", "ts")
                      + branda(320, 60, 250, 180, halka=False) + yirtik(375, 150, 140)
                      + f'<rect x="355" y="125" width="180" height="50" rx="14" fill="#8fd0f0" fill-opacity=".55"/>'
                      + t(445, 280, "iç yüz", "middle", "ts"),
                      "Yırtığın iç ve dış yüzüne, yırtığı aşan köşeleri yuvarlak bant yapıştırılıyor")
    c["adim-4"] = svg("ADIM 4 · KÜÇÜK DELİK",
                      branda(60, 60, 280, 200, halka=False) + daire(200, 160, 4, "l") + daire(200, 160, 26, "k")
                      + yol("M262 128L212 154L238 104Z", "l f", METAL) + yol("M238 100L300 40L346 86L266 132Z", "l f", TURUNCU) + daire(204, 158, 9, "", "#8fd0f0"),
                      "İğne deliği kadar delik bir damla yapıştırıcıyla kapatılıyor")
    c["adim-5"] = svg("ADIM 5 · BANT GEÇİCİDİR",
                      gunes(110, 110, 30)
                      + branda(220, 60, 200, 160, halka=False)
                      + f'<rect x="250" y="120" width="140" height="40" rx="12" fill="#8fd0f0" fill-opacity=".3"/>'
                      + yol("M250 128 q10 -16 24 -4", "ls") + ok(436, 140, 496, 140) + yama_besgen(520, 90, 80, 100),
                      "Bant güneşte ve yağmurda bozulur, sonra yamayla değiştirilir")
    c["yama-dik-1"] = svg("YAMA 1 · KES",
                          cadir_kesit(200, 300, 380, 260) + yama_besgen(165, 160, 70, 80)
                          + egri_ok("M200 150 q30 0 40 20", "ls") + ok(244, 214, 290, 214, "ls", iki=True) + t(310, 170, "~7 cm"),
                          "Yama hasarı 7 cm aşacak, üstü çatı gibi sivri kesiliyor")
    c["yama-dik-2"] = svg("YAMA 2 · KENARI KIVIR",
                          yol("M120 120 L220 60 L320 120 L320 280 L120 280 Z", "l f", SARI_R)
                          + f'<path d="M145 130 L220 85 L295 130 L295 255 L145 255 Z" fill="none" stroke="#14212b" stroke-width="2" stroke-dasharray="8 6"/>'
                          + egri_ok("M320 200 q30 0 20 -30", "ls") + egri_ok("M120 200 q-30 0 -20 -30", "ls")
                          + t(370, 230, "~2 cm"),
                          "Yamanın kenarları 2 cm içe katlanıyor")
    c["yama-dik-3"] = svg("YAMA 3 · DİK",
                          branda(40, 40, 360, 270, halka=False) + yama_besgen(140, 90, 150, 170) + igne(250, 240, .8)
                          + t(420, 200, "2–3 cm"),
                          "Yama katlı kenarın içinden sık dikişle dikiliyor")
    c["yama-dik-4"] = svg("YAMA 4 · NAYLON BRANDA",
                          "".join(f'<rect x="{x}" y="60" width="260" height="190" rx="4" fill="{r}" fill-opacity=".9" stroke="{INK}" stroke-width="6"/>' for x, r in ((40, BRANDA), (240, "#7fb2d9")))
                          + yol("M254 66V244M286 66V244", "kesik") + ok(270, 316, 270, 264),
                          "Naylon branda parçaları üst üste bindirilip dikiliyor")
    c["kose-ya-da-halka-koptuysa-1"] = svg("KÖŞE 1 · TAŞ BAĞI",
                                           tas_bagi(260, 170, 1.1)
                                           + etiket(256, 170, 300, 290, "en az 3 cm"),
                                           "Branda köşesi yuvarlak bir taşa sarılıp ip arkasından bağlanıyor")
    c["kose-ya-da-halka-koptuysa-2"] = svg("KÖŞE 2 · DELİĞİ ŞERİTTEN AÇ",
                                           branda(40, 70, 220, 190, halka=False) + f'<rect x="40" y="70" width="26" height="190" fill="#8fd0f0" fill-opacity=".3"/>' + daire(53, 160, 7, "l") + ip("M53 160 Q30 220 24 300", IP1, 6) + tik(160, 160)
                                           + branda(330, 70, 220, 190, halka=False) + f'<rect x="330" y="70" width="26" height="190" fill="#8fd0f0" fill-opacity=".3"/>' + daire(400, 160, 7, "l") + yasak(400, 160, 34),
                                           "Delik kenardaki takviye şeridinin içinden açılıyor, dışından değil")
    c["kose-ya-da-halka-koptuysa-3"] = svg("KÖŞE 3 · YÜKÜ YAY",
                                           kutu(40, 110, 260, 40, 4, renk="#c98a55") + kutu(40, 94, 260, 18, 3, renk=BRANDA)
                                           + civi_pul(80, 82) + civi_pul(170, 82) + civi_pul(260, 82)
                                           + ok(84, 200, 166, 200, "ls", iki=True) + t(125, 230, "en fazla 30 cm", "middle", "ts"),
                                           "Çivinin altına kapak konuyor, bağlantılar en fazla 30 cm arayla")
    return c


def ev(x, y, w=140, h=110, aci=0, catlak=False, cati_cokuk=False):
    """küçük ev: gövde, çatı, kapı; (x,y) taban ortası; aci: derece eğim"""
    sol, ust = x - w / 2, y - h
    g = kutu(sol, ust, w, h, 2, renk="#f3e3c7")
    if cati_cokuk:
        g += yol(f"M{sol - 12} {ust} L{sol + 10} {ust - h * .42} L{x - 8} {ust + 26} L{x + w / 2 - 10} {ust - h * .4} L{x + w / 2 + 12} {ust}Z", "l f", "#c8553d")
    else:
        g += yol(f"M{sol - 14} {ust} L{x} {ust - h * .55} L{x + w / 2 + 14} {ust}Z", "l f", "#c8553d")
    g += kutu(x - 14, y - 50, 32, 50, 2, "ls f", "#9a6a43") + kutu(sol + 14, ust + 18, 28, 28, 2, "ls f", "#8cc9e8")
    if catlak:
        g += yol(f"M{x + 34} {ust + 6} l-10 22 l14 16 l-12 26", "catlak")
    return f'<g transform="rotate({aci} {x} {y})">{g}</g>' if aci else g


def kolon(x, y, w=44, h=200, catlak=True):
    """kolon ve üstünde kiriş; (x,y) taban sol"""
    g = kutu(x, y - h, w, h, 2, renk="#cdd5d9") + kutu(x - 50, y - h - 30, w + 100, 30, 2, renk="#b7c1c7")
    if catlak:
        g += yol(f"M{x} {y - h * .55} L{x + w * .4} {y - h * .48} L{x + w * .55} {y - h * .38} L{x + w} {y - h * .3}", "catlak")
    return g


def maske(x, y, s=1.0):
    return (yol(f"M{x - 38 * s} {y - 14 * s}C{x - 80 * s} {y - 34 * s} {x - 80 * s} {y + 26 * s} {x - 34 * s} {y + 16 * s}M{x + 38 * s} {y - 14 * s}C{x + 80 * s} {y - 34 * s} {x + 80 * s} {y + 26 * s} {x + 34 * s} {y + 16 * s}", "ls")
            + yol(f"M{x - 40 * s} {y - 16 * s} Q{x} {y - 36 * s} {x + 40 * s} {y - 16 * s} L{x + 34 * s} {y + 18 * s} Q{x} {y + 38 * s} {x - 34 * s} {y + 18 * s} Z", "l f", "#a8dcf0")
            + cizgi(x - 22 * s, y - 3 * s, x + 22 * s, y - 3 * s, "ls") + cizgi(x - 20 * s, y + 10 * s, x + 20 * s, y + 10 * s, "ls"))


def hucre(x, y, govde, yazi):
    """işaret ızgarası hücresi: 190x150; (x,y) sol üst"""
    return kutu(x, y, 190, 150, 14, "ls f") + govde + t(x + 95, y + 142, yazi, "middle", "ts")


def hasarli_bina():
    c = {}
    c["uyari"] = svg("UYARI · HASARLI BİNA",
                     zemin(300) + f'<g transform="rotate(5 150 300)">{bina(70, 300, 160, 240, hasar=True)}</g>'
                     + kisi(420, 300, 1.2) + yasak(420, 200, 96)
                     + t(420, 70, "girme", "middle", "tb"),
                     "Hasarlı binaya girilmez; artçı deprem binayı yıkabilir")
    c["adim-1"] = svg("ADIM 1 · BEKLE",
                      zemin(300) + bina(60, 300, 180, 250, hasar=True) + saat(400, 160, 84),
                      "Sarsıntılar tamamen bitene kadar beklenir")
    c["adim-2"] = svg("ADIM 2 · UZAKTAN BAK",
                      zemin(300) + bina(40, 300, 150, 240, hasar=True)
                      + f'<rect x="192" y="200" width="110" height="98" fill="#d31f35" fill-opacity=".12"/>' + carpi(247, 250, 18)
                      + "".join(f'<path class="ls" d="M{px} {py} l8 -6 l6 10 z"/>' for px, py in ((206, 150), (236, 110), (270, 170)))
                      + kisi(470, 300, .9) + tik(540, 200) + egri_ok("M430 160 Q330 100 210 130", "ls"),
                      "Bina duvar dibine girmeden, uzaktan dolaşılarak incelenir")
    c["adim-3"] = svg("ADIM 3 · İŞARETLERİ ARA",
                      zemin(300) + kolon(120, 300, 50, 230) + buyutec(160, 160, 60),
                      "Kolonda çatlak gibi tehlike işaretleri aranır; biri bile varsa girilmez")
    c["adim-4"] = svg("ADIM 4 · KOKLA, DİNLE",
                      zemin(300) + bina(40, 300, 150, 230) + koku(110, 250, 3) + t(220, 120, "tıss", "start", "ts")
                      + egri_ok("M300 260 H400") + kisi(440, 300, .8) + telefon(530, 300, 1, "187"),
                      "Gaz kokusu ya da tıslama varsa uzaklaşılıp 187 aranır")
    c["adim-5"] = svg("ADIM 5 · HASAR TESPİTİ",
                      kutu(70, 30, 190, 300, 24, renk=KOYU) + kutu(84, 52, 162, 256, 10, "ls f")
                      + t(165, 92, "e-Devlet", "middle")
                      + "".join(kutu(104, 112 + i * 36, 122, 26, 6, "ls f", r) for i, r in enumerate(("#c9e7cf", "#fff0b8", "#ffd2a6", "#ffb4a8", "#ff8f86"))),
                      "Binanın hasar durumu e-Devlet'ten sorgulanır")
    sinif = [("hasarsız, az", "kullanılabilir", "tik"), ("orta", "yalnız eşya", "canta"), ("ağır", "yetkiliye sor", "soru"), ("acil yıkılacak, yıkık", "girme", "yasak")]
    satir = kutu(20, 30, 560, 268, 20)
    for i, (ad, ne, isaret) in enumerate(sinif):
        yy = 42 + i * 66
        satir += t(60, yy + 30, ad, "start") + t(376, yy + 30, ne, "start") + (cizgi(40, yy + 52, 560, yy + 52, "k") if i < 3 else "")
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
                      zemin(300) + bina(250, 300, 200, 230) + kapi(300, 300, 70, 120, acik=True) + kisi(140, 300, .9) + kisi(335, 300, .7),
                      "İçeri giren kişi için dışarıda biri bekliyor")
    c["esya-almak-icin-girmen-gerekiyorsa-2"] = svg("EŞYA 2 · KORUN",
                      raf([(e_bot(), "kalın taban"), (e_eldiven(), "eldiven"), (maske(0, 0, 1.1), "toz maskesi"), (fener(4, 0, .95), "fener"),
                           (mum(0, 46, .85) + yasak(0, 0, 50), "mum, çakmak"), (dugme(0, 0, .6) + yasak(0, 0, 50), "düğme")]),
                      "Kalın tabanlı ayakkabı, eldiven, toz maskesi; fener dışarıda yakılır, mum ve çakmak kullanılmaz")
    c["esya-almak-icin-girmen-gerekiyorsa-3"] = svg("EŞYA 3 · KAPIYI ZORLAMA",
                      zemin(300) + kutu(60, 60, 240, 240, 0, renk="#e9dcc3") + kapi(130, 300, 100, 190, acik=False) + yol("M240 70 l-12 30 l16 20 l-14 30", "y")
                      + yasak(180, 200, 40),
                      "Sıkışmış kapı zorlanmaz; bina ona yaslanıyor olabilir")
    c["esya-almak-icin-girmen-gerekiyorsa-4"] = svg("EŞYA 4 · SARKANDAN UZAK",
                      zemin(300) + cizgi(40, 40, 40, 300) + cizgi(400, 40, 400, 300) + yol("M40 30H400V60Q220 170 40 60Z", "l f", "#cdbb9c") + yol("M200 40l16 30l-20 24M300 40l-10 30", "ls")
                      + damla(220, 130, .8) + f'<rect x="150" y="160" width="140" height="138" fill="#d31f35" fill-opacity=".12"/>' + carpi(220, 230, 18)
                      + kisi(500, 300, .9) + tik(560, 180),
                      "Sarkan tavanın altına girilmez")
    c["esya-almak-icin-girmen-gerekiyorsa-5"] = svg("EŞYA 5 · KISA TUT",
                      kutu(60, 60, 150, 240, 4, renk="#c98a55") + kutu(140, 72, 60, 216, 2, "ls f", "#7a5232") + yol("M135 60 L180 80 V280 L135 300Z", "l f", "#e0a970")
                      + kutu(188, 116, 40, 40, 4, renk=SARI_R) + ok(236, 160, 250, 232, "ls")
                      + canta(330, 280, .8) + ok(390, 200, 470, 200) + kapi(480, 300, 80, 170, acik=True),
                      "Dolap yavaş açılır, gerekenler alınıp hemen çıkılır")
    return c


# ------------------------------------------------------------------ ilk yardım


def kan_yara(x, y, s=1.0):
    """kanayan yara: kırmızı leke ve aşağı süzülen kan; (x,y) yara merkezi"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y + dy * s:.1f}"
    return (f'<path d="M{P(-30, -6)}C{P(-14, -16)} {P(16, -15)} {P(30, -4)}C{P(32, 8)} {P(25, 24)} {P(21, 18)}C{P(17, 8)} {P(13, 10)} {P(10, 20)}C{P(8, 46)} {P(0, 47)} {P(-2, 32)}'
            f'C{P(-4, 13)} {P(-10, 10)} {P(-14, 18)}C{P(-18, 27)} {P(-26, 18)} {P(-30, -6)}Z" fill="{KAN}"/>'
            f'<path d="M{P(-15, -4)}C{P(-5, -8)} {P(7, -8)} {P(15, -3)}" stroke="{KOYU_KIRMIZI}" stroke-width="{5 * s:.1f}" stroke-linecap="round" fill="none"/>')


def fiskirma(x, y, s=1.0):
    """fışkıran kan"""
    g = "".join(f'<path d="M{x} {y} q{a * s:.0f} {-b * s:.0f} {c * s:.0f} {-d * s:.0f}" style="stroke:{KAN};stroke-width:{w * s:.0f};fill:none;stroke-linecap:round"/>'
                for a, b, c, d, w in ((-6, 80, -62, 110, 13), (4, 80, 20, 132, 16), (16, 70, 80, 92, 13)))
    return g + "".join(f'<path d="M{x + a * s} {y - b * s} c{9 * s} {12 * s} {8 * s} {20 * s} 0 {20 * s}s{-9 * s} {-8 * s} 0 {-20 * s}z" fill="{KAN}"/>' for a, b in ((-88, 108), (44, 146), (106, 84)))


def ped(x, y, w=90, h=26, kanli=0.0):
    """katlanmış bez ya da gazlı bez; (x,y) sol üst; kanli: 0–1 arası ıslaklık"""
    g = kutu(x, y, w, h, 7)
    if kanli:
        k = w * (1 - kanli) / 2
        g += f'<path d="M{x + k} {y + h - 3}C{x + k + 2} {y + 3} {x + w * .3} {y + 7} {x + w * .45} {y + 5}C{x + w * .65} {y + 1} {x + w - k} {y + 6} {x + w - k} {y + h - 3}Z" fill="{KAN}"/>'
        return g
    return g + cizgi(x + 11, y + h / 2, x + w - 11, y + h / 2, "ls")


def bastiran_el(x, y, s=1.0, giysi=None):
    """yukarıdan bastıran el ve ön kol (kol sağ üstten gelir); (x,y) avuç altı"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    return (uzuv([[P(38, 22), P(76, 86)]], 25 * s, TEN) + uzuv([[P(80, 92), P(130, 176)]], 34 * s, giysi or YARDIM)
            + uzuv([[P(-40, 14), P(36, 17)]], 22 * s, TEN) + yol(f"M{x - 48 * s} {y - 15 * s}h{18 * s}", "ls"))


def turnike_bant(x, y1, y2, cubuk=True):
    """kola bağlı turnike bandı; (x) bant ortası, y1–y2 bant boyu"""
    g = yol(f"M{x - 17} {y1 - 6}H{x + 17}Q{x + 24} {(y1 + y2) / 2} {x + 17} {y2 + 7}H{x - 17}Q{x - 24} {(y1 + y2) / 2} {x - 17} {y1 - 6}Z", "l f", SARI_R)
    if cubuk:
        g += uzuv([[(x - 48, y1 - 20), (x + 48, y1 - 20)]], 11, ODUN) + daire(x, y1 - 14, 12, "l f", SARI_R)
    return g


def kagit_saat(x, y, yazi="14:05"):
    """saat yazılmış kâğıt; (x,y) sol üst"""
    return (kutu(x, y - 10, 170, 124, 8) + kutu(x + 55, y - 24, 60, 24, 6, renk=SARI_R) + t(x + 85, y + 38, "TURNİKE", "middle", "t")
            + f'<text x="{x + 85}" y="{y + 90}" text-anchor="middle" class="tb" style="fill:{KAN};font-size:48px">{yazi}</text>')


def uyari_ucgeni(x, y, s, icerik):
    """sarı tehlike üçgeni, içinde küçük resim; (x,y) taban ortası"""
    return yol(f"M{x - 62 * s} {y}L{x} {y - 108 * s}L{x + 62 * s} {y}Z", "l f", SARI_R) + icerik


def tehlikeler():
    """yaklaşmadan önce bakılacak tehlikeler: elektrik, trafik, yıkılma"""
    return (uyari_ucgeni(300, 150, 1.2, simsek(297, 58, .5)) + uyari_ucgeni(460, 150, 1.2, araba(424, 140, .33))
            + uyari_ucgeni(380, 300, 1.2, ev(380, 288, 34, 24, aci=-9)))


def iki_el(x, y, s=1.0):
    """üst üste iki el, iki yandan gelen kollarla bastırıyor; (x,y) avuç altı"""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    return (uzuv([[P(56, -24), P(100, -100)]], 34 * s, TEN) + uzuv([[P(102, -104), P(146, -180)]], 46 * s, YARDIM)
            + uzuv([[P(-58, -20), P(56, -24)]], 30 * s, TEN)
            + uzuv([[P(-58, -54), P(-102, -120)]], 34 * s, TEN) + uzuv([[P(-104, -124), P(-140, -180)]], 46 * s, YARDIM)
            + uzuv([[P(54, -52), P(0, -60), P(-58, -54)]], 30 * s, TEN))


def gogus_yan(cokme=0):
    """yandan göğüs; cokme: bastırınca inme payı (px). Tepe noktası (300, 190 + cokme)"""
    y = 190 + cokme
    return (zemin(300) + yol(f"M40 300C40 214 130 190 220 190C260 190 262 {y} 300 {y}C338 {y} 340 190 380 190C470 190 560 214 560 300Z", "l f", YARALI)
            + (yol("M222 190H378", "k") if cokme else ""))


def burun_sikan(x, y, s=1.0):
    """burnu sıkan baş ve işaret parmağı; (x,y) burun ucu"""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    return (uzuv([[P(6, -96), P(16, -130)]], 40 * s, YARDIM)
            + birlesik([([P(-20, -72), P(26, -72)], 36 * s), ([P(-26, -60), P(-22, -26), P(-10, 6)], 15 * s), ([P(32, -60), P(28, -26), P(13, 6)], 15 * s)], TEN))


def yuzuk(x, y, s=1.0):
    return (f'<circle cx="{x}" cy="{y}" r="{17 * s}" fill="none" stroke="{INK}" stroke-width="{17 * s}"/><circle cx="{x}" cy="{y}" r="{17 * s}" fill="none" stroke="{SARI_R}" stroke-width="{8 * s}"/>'
            + yol(f"M{x - 9 * s} {y - 22 * s}l{-5 * s} {-13 * s}l{14 * s} {-9 * s}l{14 * s} {9 * s}l{-5 * s} {13 * s}Z", "ls f", "#8fd0f0"))


def kol_saati(x, y, s=1.0):
    return kutu(x - 17 * s, y - 72 * s, 34 * s, 144 * s, 8, renk=KOYU) + saat(x, y, 34 * s)


def bere(x, y, r, aci=0):
    """başa geçen bere; (x,y,r) baş dairesi, aci=-90 sırtüstü (tepe solda)"""
    return (f'<g transform="translate({x} {y}) rotate({aci})">' + yol(f"M{-r * 1.08:.1f} {-r * .1:.1f}C{-r * 1.1:.1f} {-r * 1.5:.1f} {r * 1.1:.1f} {-r * 1.5:.1f} {r * 1.08:.1f} {-r * .1:.1f}Z", "l f", "#c8553d")
            + kutu(round(-r * 1.2, 1), round(-r * .34, 1), round(r * 2.4, 1), round(r * .42, 1), 5, renk="#e98a6f") + "</g>")


def cubuk(x1, y1, x2, y2):
    """turnikeyi sıkan tahta çubuk"""
    return uzuv([[(x1, y1), (x2, y2)]], 12, ODUN)


def kimyasal_sise(x, y, s=1.0):
    """üstünde tehlike üçgeni olan kimyasal bidonu; (x,y) taban ortası"""
    return (kutu(x - 22 * s, y - 176 * s, 44 * s, 26 * s, 5, renk=KOYU) + kutu(x - 58 * s, y - 154 * s, 116 * s, 154 * s, 16, renk="#8e78b8")
            + uyari_ucgeni(x, y - 30 * s, .78 * s, t(x, y - 42 * s, "!", "middle", "tb")))


def diz_coken(x, y, s=1.0):
    """diz çökmüş yardım eden, yüzü sağa; (x,y) dizle ayak arası zemin. döner: (svg, omuz)"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    return (uzuv([[P(0, 52), P(24, 9), P(-36, 8)]], 18 * s, PANTOLON) + uzuv([[P(0, 58), P(6, 112)]], 34 * s, YARDIM) + kafa(*P(14, 150), 20 * s, yon=1)), P(8, 112)


def suda_kisi(x, y, w, h=70):
    """küvette yatan kişi, yalnız başı dışarıda; (x,y) küvetin sol altı"""
    return (uzuv([[(x + 44, y - h + 14), (x + 70, y - 30), (x + w - 50, y - 26)]], 28, YARALI) + kafa(x + 40, y - h - 12, 21, yon=1, aci=-30) + kuvet(x, y, w, h))


def hastane(x, y):
    """küçük hastane binası; (x,y) taban ortası"""
    return (kutu(x - 90, y - 190, 180, 190, 8) + kutu(x - 26, y - 76, 52, 76, 3, renk="#8cc9e8") + f'<path d="M{x} {y - 168}v64M{x - 32} {y - 136}h64" stroke="{KAN}" stroke-width="19"/>'
            + "".join(kutu(x + d - 13, y - 66, 26, 30, 2, "ls f", "#8cc9e8") for d in (-58, 58)))


def ciddi_kanama():
    c = {}
    K = lambda: kol(60, 230, 1.2)                 # omuz x=60, el ~x=506; üst kenar ~y=170
    c["uyari"] = OZEL["kanama/uyari"]
    c["adim-1"] = OZEL["kanama/adim-1"]
    c["adim-2"] = OZEL["kanama/adim-2"]
    c["adim-3"] = OZEL["kanama/adim-3"]
    c["adim-4"] = OZEL["kanama/adim-4"]
    c["adim-5"] = OZEL["kanama/adim-5"]
    c["adim-6"] = OZEL["kanama/adim-6"]
    c["adim-7"] = OZEL["kanama/adim-7"]
    c["turnike-yoksa-1"] = svg("TURNİKE YOKSA 1 · MALZEME",
                      kutu(40, 120, 240, 76, 8, renk=SARI_R) + f'<rect x="54" y="132" width="212" height="52" rx="4" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="10 8"/>'
                      + ok(304, 120, 304, 196, "ls", iki=True) + t(322, 168, "8–10 cm")
                      + ip("M530 70 q40 26 0 52 q-40 26 0 52 q40 26 0 52", ODUN, 9) + yasak(530, 150, 76),
                      "Geniş, esnemeyen kumaş kullanılır; ip ya da tel kullanılmaz")
    T1 = lambda: K() + kan_yara(400, 194) + turnike_bant(300, 166, 234, cubuk=False) + daire(300, 160, 10, "l f")
    c["turnike-yoksa-2"] = svg("TURNİKE YOKSA 2 · SAR, DÜĞÜMLE",
                      T1(),
                      "Kumaş yaranın üstünden uzva sarılıp düğümleniyor")
    c["turnike-yoksa-3"] = svg("TURNİKE YOKSA 3 · ÇUBUK",
                      T1() + cubuk(236, 148, 364, 148) + daire(300, 146, 12, "l f", SARI_R),
                      "Düğümün üstüne çubuk konup ikinci düğüm atılıyor")
    c["turnike-yoksa-4"] = svg("TURNİKE YOKSA 4 · ÇEVİR",
                      T1() + cubuk(236, 140, 364, 156) + daire(300, 146, 12, "l f", SARI_R) + egri_ok("M236 110 A70 38 0 0 1 366 116", "l"),
                      "Çubuk kanama durana kadar çevriliyor")
    c["turnike-yoksa-5"] = svg("TURNİKE YOKSA 5 · SABİTLE",
                      T1() + cubuk(236, 148, 364, 148) + daire(300, 146, 12, "l f", SARI_R) + kutu(338, 136, 22, 104, 6) + tik(480, 110),
                      "Çubuk dönmeyecek şekilde sabitleniyor")
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      zemin(290) + yatan_govde(50, 290, .85) + el(480, 270, 1.5, renk="#8fd0f0"),
                      "Eldiven ya da poşetle korunup yaralı sırtüstü yatırılıyor")
    return c


SARI_D = "#ffb703"


def yatan_govde(x, y, s=1.0, giysi=None):
    """sırtüstü yatan kişi, yandan, gövdeli; baş solda. (x,y) zemin, baş merkezinin altı.
    göğüs noktası: (x + 90*s, y - 54*s)"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    g = uzuv([[P(236, 24), P(330, 19), P(412, 16)]], 28 * s, PANTOLON) + uzuv([[P(420, 14), P(424, 38)]], 16 * s, INK)
    g += uzuv([[P(62, 30), P(232, 26)]], 46 * s, giysi or YARALI)
    g += uzuv([[P(74, 26), P(150, 14), P(208, 12)]], 13 * s, TEN) + uzuv([[P(74, 26), P(126, 18)]], 19 * s, giysi or YARALI)
    return g + kafa(x, y - 29 * s, 27 * s, yon="yatay")


def basan(hx, hy, zy, s=1.0):
    """diz çökmüş, kolları düz bası yapan kişi, yandan (yüz sola). (hx,hy) eller, zy zemin"""
    om = (hx + 8 * s, hy - 92 * s)
    kalca = (hx + 74 * s, zy - 62 * s)
    g = uzuv([[kalca, (hx + 48 * s, zy - 12 * s), (hx + 128 * s, zy - 10 * s)]], 25 * s, PANTOLON)
    g += uzuv([[(om[0] + 8 * s, om[1] + 14 * s), kalca]], 42 * s, YARDIM)
    g += kafa(om[0] - 10 * s, om[1] - 28 * s, 22 * s, yon=-1)
    g += uzuv([[om, (hx, hy - 10 * s)]], 16 * s, TEN) + uzuv([[om, (hx + 4 * s, hy - 56 * s)]], 24 * s, YARDIM)
    return g + uzuv([[(hx - 14 * s, hy - 6 * s), (hx + 12 * s, hy - 6 * s)]], 15 * s, TEN)


def gogus_ust(cx, cy, s=1.0, el_izi=False):
    """üstten göğüs: omuzlar, gövde, göğüs kemiği; (cx,cy) göğüs ortası"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    Q = lambda dx, dy: (cx + dx * s, cy + dy * s)
    g = uzuv([[Q(-104, -76), Q(-124, 60)], [Q(104, -76), Q(124, 60)]], 34 * s, TEN)
    g += kutu(cx - 17 * s, cy - 130 * s, 34 * s, 36 * s, 6, renk=TEN2)
    g += yol(f"M{P(-116, -92)} Q{P(0, -122)} {P(116, -92)} L{P(88, 132)} L{P(-88, 132)} Z", "l f", TEN)
    g += kafa(cx, cy - 150 * s, 34 * s, goz="kapali")
    g += f'<path d="M{P(0, -88)} L{P(0, 40)}" stroke="{TEN2}" stroke-width="{16 * s:.0f}" stroke-linecap="round"/>'
    g += "".join(f'<path d="M{P(-16, k)} q{-40 * s:.0f} {4 * s:.0f} {-60 * s:.0f} {26 * s:.0f} M{P(16, k)} q{40 * s:.0f} {4 * s:.0f} {60 * s:.0f} {26 * s:.0f}" fill="none" stroke="{TEN2}" stroke-width="{8 * s:.0f}" stroke-linecap="round"/>' for k in (-66, -36, -6, 24))
    if el_izi:
        g += f'<ellipse cx="{cx}" cy="{cy + 6 * s}" rx="{30 * s}" ry="{23 * s}" fill="{SARI_R}" stroke="{INK}" stroke-width="6"/>'
    return g


def bas_profil(x, y, s=1.0, geri=True):
    """yan profilde yatan kişinin başı (yüz yukarı); (x,y) ensenin zemine değdiği yer"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    g = yol(f"M{P(52, 6)} L{P(180, -4)} L{P(180, 66)} Q{P(110, 66)} {P(74, 56)} Z", "l f", TEN) + yol(f"M{P(112, 74)} Q{P(150, 84)} {P(190, 78)} V{y + 8 * s} H{x + 118 * s} Q{P(100, 40)} {P(112, 74)}Z", "l f", YARALI)
    g += yol(f"M{P(0, 0)} Q{P(-74, 10)} {P(-62, 84)} Q{P(-44, 134)} {P(4, 132)} L{P(14, 152)} Q{P(26, 156)} {P(34, 138)} L{P(40, 128)} Q{P(56, 130)} {P(54, 118)} L{P(50, 112)} Q{P(64, 110)} {P(58, 98)} L{P(60, 92)} "
             f"Q{P(84, 88)} {P(80, 64)} Q{P(66, 40)} {P(54, 6)} Z", "l f", TEN)
    g += yol(f"M{P(0, 0)} Q{P(-74, 10)} {P(-62, 84)} Q{P(-52, 118)} {P(-26, 127)} Q{P(-30, 90)} {P(6, 66)} Q{P(14, 30)} {P(0, 0)} Z", "l f", SAC)
    g += yol(f"M{P(-8, 112)} q{10 * s} {8 * s} {18 * s} {2 * s}", "ls") + yol(f"M{P(12, 62)}q{14 * s} {-10 * s} {16 * s} {8 * s}q{-2 * s} {12 * s} {-12 * s} {10 * s}", "ls")
    if geri:
        g += egri_ok(f"M{P(-34, 158)} Q{P(-96, 130)} {P(-92, 64)}", "ls")
    return g


def oed(x, y, s=1.0):
    """şok cihazı; (x,y) sol alt"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (yol(f"M{P(45, 108)}V{y - 128 * s}H{x + 105 * s}V{y - 108 * s}", "l") + kutu(x, y - 110 * s, 150 * s, 110 * s, 18, renk=YESIL) + kutu(x + 14 * s, y - 96 * s, 82 * s, 40 * s, 6, "ls f")
            + t(x + 55 * s, y - 67 * s, "OED", "middle", "t") + daire(x + 122 * s, y - 76 * s, 14 * s, "ls f", TURUNCU)
            + f'<path d="M{P(70, 48)}L{P(50, 24)}H{x + 66 * s}L{P(58, 6)}L{P(88, 32)}H{x + 72 * s}L{P(80, 48)}Z" fill="#ffd23f" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')


def ped_yap(x, y, w=56, h=40, aci=0):
    return f'<g transform="rotate({aci} {x} {y})">' + kutu(x - w / 2, y - h / 2, w, h, 10, "l f") + f'<path d="M{x + 3} {y - 13}l-13 15h9l-5 12l15 -17h-9z" fill="{TURUNCU}"/></g>'


def cpr_yetiskin():
    c = {}
    Z = 300
    sahne = lambda: zemin(Z) + basan(160, Z - 54, Z) + yatan_govde(70, Z, 1.0) + kutu(144, Z - 64, 32, 12, 4, "l f")
    c["uyari"] = svg("UYARI · KALP DURMASI",
                     sahne(),
                     "Cevap vermeyen ve normal nefes almayan kişiye hemen 112 ve kalp masajı")
    c["adim-1"] = svg("ADIM 1 · GÜVENLİĞE BAK",
                      zemin(310) + kisi(110, 310, 1.4) + tehlikeler(),
                      "Yaklaşmadan önce tehlike olup olmadığına bakılır")
    c["adim-2"] = svg("ADIM 2 · SESLEN",
                      zemin(Z) + yatan_govde(70, Z, 1.0) + el(200, 236, .7)
                      + kutu(250, 70, 200, 60, 20) + yol("M290 130 L270 168 L320 130", "l f") + cizgi(290, 130, 320, 130, "ls")
                      + t(350, 108, "İyi misin?", "middle"),
                      "Omzuna dokunup yüksek sesle seslenilir")
    c["adim-3"] = svg("ADIM 3 · 112, ŞOK CİHAZI",
                      telefon(130, 290, 1.3, "112") + "".join(yol(f"M{200 + i * 20} {170 - i * 6} q{14 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ses") for i in range(3))
                      + oed(380, 280, 1.0),
                      "112 aranır, hoparlöre alınır, şok cihazı getirtilir")
    c["adim-4"] = svg("ADIM 4 · NEFESE BAK",
                      zemin(Z) + bas_profil(150, Z, 1.2) + "".join(yol(f"M{230 + i * 16} {130 - i * 4} q12 20 0 40", "ses") for i in range(3))
                      + saat(470, 130, 44, (0, -.6), (.5, -.2)) + t(470, 210, "10 saniye", "middle"),
                      "Baş geri çene yukarı, 10 saniye nefese bakılır")
    c["adim-5"] = svg("ADIM 5 · BAS",
                      sahne() + ok(74, Z - 170, 74, Z - 112, "ls") + t(70, Z - 186, "5–6 cm", "middle") + t(400, 132, "dakikada", "middle") + t(400, 176, "100–120", "middle", "tb"),
                      "Göğsün ortasına 5–6 cm derinlikte, dakikada 100–120 kez basılır")
    c["adim-6"] = svg("ADIM 6 · 30'A 2",
                      t(180, 190, "30", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:110px"')
                      + t(180, 250, "bası", "middle", "ts") + ok(280, 160, 340, 160)
                      + t(420, 190, "2", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:110px"')
                      + t(420, 250, "nefes", "middle", "ts"),
                      "30 basıdan sonra 2 nefes; nefes verilemiyorsa ara vermeden bası")
    c["adim-7"] = svg("ADIM 7 · DURMA",
                      sahne() + kisi(530, Z, 1.25) + egri_ok("M500 110 Q380 30 250 100", "l"),
                      "Ekip gelene kadar durmadan sürdürülür, yorulunca yer değiştirilir")
    c["nasil-basilir-1"] = svg("BASI 1 · YER",
                      gogus_ust(220, 190, 1.0, el_izi=True),
                      "El topuğu göğüs kemiğinin alt yarısına, göğsün ortasına konur")
    c["nasil-basilir-2"] = svg("BASI 2 · ELLER",
                      gogus_yan() + f'<ellipse cx="300" cy="192" rx="46" ry="13" fill="{SARI_R}" stroke="{INK}" stroke-width="5"/>' + iki_el(300, 188, .9),
                      "Eller üst üste, parmaklar kenetli; yalnızca el topuğu basar")
    c["nasil-basilir-3"] = svg("BASI 3 · DURUŞ",
                      sahne() + cizgi(166, 60, 166, Z - 66, "k") + tik(330, 130, 1.4),
                      "Omuzlar ellerin tam üstünde, kollar dirsekten bükülmeden")
    c["nasil-basilir-4"] = svg("BASI 4 · DERİNLİK, HIZ",
                      gogus_yan(38) + iki_el(300, 226, .72) + ok(500, 188, 500, 228, "ls", iki=True) + t(490, 160, "5–6 cm", "middle")
                      + t(80, 110, "saniyede", "middle") + t(80, 154, "~2 bası", "middle", "tb"),
                      "Göğüs 5–6 cm iner; saniyede yaklaşık 2 bası")
    c["nasil-basilir-5"] = svg("BASI 5 · BIRAK",
                      gogus_yan() + iki_el(300, 184, .72) + ok(110, 180, 110, 90) + ok(490, 180, 490, 90),
                      "Her basıdan sonra göğüs tamamen yukarı çıkar; üstüne yaslanılmaz")
    c["nasil-nefes-verilir-1"] = svg("NEFES 1 · HAVA YOLU",
                      zemin(Z) + bas_profil(250, Z, 1.4) + uzuv([[(262, 20), (240, 112)]], 28, TEN) + uzuv([[(272, -20), (264, 14)]], 40, YARDIM)
                      + uzuv([[(470, 188), (382, 200)], [(470, 208), (386, 218)]], 13, TEN) + uzuv([[(478, 196), (486, 204)]], 38, TEN) + uzuv([[(522, 200), (580, 194)]], 40, YARDIM) + ok(420, 150, 420, 80, "ls"),
                      "Bir el alında, iki parmak çenede; baş geriye")
    c["nasil-nefes-verilir-2"] = svg("NEFES 2 · AĞZA BAK",
                      zemin(Z) + bas_profil(250, Z, 1.4, geri=False) + buyutec(340, 120, 40),
                      "Ağza bakılır, görünen cisim çıkarılır")
    c["nasil-nefes-verilir-3"] = svg("NEFES 3 · BURNU KAPAT",
                      zemin(Z) + bas_profil(250, Z, 1.4, geri=False) + burun_sikan(276, 92),
                      "Burun baş ve işaret parmağıyla kapatılır")
    c["nasil-nefes-verilir-4"] = svg("NEFES 4 · ÜFLE",
                      zemin(Z) + bas_profil(200, Z, 1.2, geri=False) + egri_ok("M330 60 Q300 70 270 96", "l")
                      + ok(420, 270, 420, 220, "ls")
                      + t(470, 110, "1 saniye", "middle"),
                      "Göğsü kalkacak kadar 1 saniyede üflenir")
    c["nasil-nefes-verilir-5"] = svg("NEFES 5 · İKİNCİ NEFES",
                      t(100, 170, "2.", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:90px"') + t(100, 215, "nefes", "middle") + ok(170, 150, 240, 150)
                      + f'<g transform="translate(250 50) scale(.72)">{basan(160, Z - 54, Z) + yatan_govde(70, Z, 1.0) + kutu(144, Z - 64, 32, 12, 4)}</g>',
                      "İkinci nefesten sonra basmaya dönülür")
    c["sok-cihazi-oed-gelince-1"] = svg("OED 1 · AÇ",
                      oed(120, 250, 1.4) + "".join(yol(f"M{350 + i * 20} {130 - i * 6} q{14 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ses") for i in range(3)),
                      "Şok cihazı açılır, sesli komutlara uyulur")
    c["sok-cihazi-oed-gelince-2"] = svg("OED 2 · PEDLER",
                      gogus_ust(220, 190, 1.0) + ped_yap(170, 120, aci=-10) + ped_yap(280, 240, aci=-60),
                      "Pedler çıplak ve kuru göğse resimdeki yerlere yapıştırılır")
    c["sok-cihazi-oed-gelince-3"] = svg("OED 3 · DOKUNMA",
                      zemin(Z) + yatan_govde(70, Z, 1.0) + ped_yap(160, Z - 60, 34, 24) + yol(f"M176 {Z - 60} Q300 {Z - 130} 420 {Z - 50}", "ls") + oed(410, Z, .9)
                      + el(285, 170, 1.1) + yasak(290, 124, 72),
                      "Cihaz incelerken ve şok verirken kimse dokunmaz")
    c["sok-cihazi-oed-gelince-4"] = svg("OED 4 · DEVAM ET",
                      sahne() + ped_yap(150, Z - 64, 30, 20),
                      "Şoktan sonra hemen basmaya dönülür")
    c["kendine-gelirse"] = svg("KENDİNE GELİRSE",
                      yan_yatis_ust(20, 40) + tik(300, 80, 1.6),
                      "Kendine gelen kişi yan yatırılır, pedler çıkarılmaz")
    return c


def bebek(x, y, s=1.0):
    """sırtüstü yatan bebek, yandan; baş solda, (x,y) zemin. göğüs: (x + 58*s, y - 34*s)"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    g = uzuv([[P(104, 16), P(128, 30), P(148, 10)]], 13 * s, TEN)
    g += uzuv([[P(40, 20), P(100, 18)]], 31 * s, "#ffd98a")
    g += uzuv([[P(46, 18), P(64, 8), P(84, 10)]], 9 * s, TEN)
    return g + kafa(x, y - 23 * s, 23 * s, yon="yatay", sac="bebek")


def iki_parmak(x, y, s=1.0):
    """yukarıdan inen iki parmak (orta ve yüzük); (x,y) parmak uçları"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    return (uzuv([[P(20, 118), P(56, 190)]], 32 * s, TEN) + uzuv([[P(60, 196), P(90, 250)]], 44 * s, YARDIM)
            + birlesik([([P(-7, 8), P(-3, 84)], 13 * s), ([P(9, 8), P(13, 84)], 13 * s), ([P(0, 92), P(20, 96), P(14, 112)], 38 * s), ([P(-14, 88), P(-24, 70)], 12 * s)], TEN, 4.5) + yol(f"M{x + 2 * s} {y - 14 * s}l{4 * s} {-62 * s}", "ls"))


def tek_el_basan(hx, hy, zy, s=1.0):
    """tek elle bası yapan diz çökmüş kişi; öbür el çocuğun alnında (çizilmez)"""
    return basan(hx, hy, zy, s)


def cpr_cocuk_bebek():
    c = {}
    Z = 300
    cocuk_sahne = lambda: zemin(Z) + basan(150, Z - 36, Z, .85) + yatan_govde(90, Z, .66) + kutu(136, Z - 44, 28, 10, 4, "l f")
    bebek_sahne = lambda: zemin(Z) + bebek(120, Z, 1.6) + iki_parmak(214, Z - 56, .9)
    c["uyari"] = svg("UYARI · ÇOCUK, BEBEK",
                     cocuk_sahne() + t(410, 130, "önce 2 nefes", "middle") + t(410, 170, "sonra 30 bası", "middle"),
                     "Cevap vermeyen çocuğa önce 2 nefes, sonra 30 bası")
    c["adim-1"] = svg("ADIM 1 · GÜVENLİĞE BAK",
                      zemin(310) + kisi(110, 310, 1.4) + tehlikeler(),
                      "Yaklaşmadan önce tehlike olup olmadığına bakılır")
    c["adim-2"] = svg("ADIM 2 · UYANDIRMAYI DENE",
                      zemin(Z) + yatan_govde(40, Z, .66) + el(130, Z - 50, .6) + t(130, 170, "çocuk", "middle")
                      + bebek(370, Z, 1.2) + el(440, 215, .6) + el(480, 215, .6, ayna=True)
                      + "".join(yol(f"M{460 + dx} 146 l{dx / 3} -18", "ls") for dx in (-24, 0, 24))
                      + t(460, 104, "bebek", "middle"),
                      "Çocuğa dokunup seslenilir, bebekte alkışlanır")
    c["adim-3"] = svg("ADIM 3 · YARDIM ÇAĞIR",
                      kisi(120, 300, 1.0, "yukari") + t(120, 120, "yardım edin!", "middle", "ts")
                      + telefon(320, 290, 1.1, "112") + oed(420, 280, .9),
                      "Yüksek sesle yardım istenir, biri 112'yi arar ve şok cihazı getirir")
    c["adim-4"] = svg("ADIM 4 · NEFESE BAK",
                      zemin(Z) + bas_profil(150, Z, 1.0) + "".join(yol(f"M{215 + i * 16} {170 - i * 4} q12 20 0 40", "ses") for i in range(3))
                      + saat(460, 130, 44, (0, -.6), (.5, -.2)) + t(460, 210, "10 saniye", "middle"),
                      "Sert yere yatırılır, ağza bakılır, baş geri çene yukarı, 10 saniye nefese bakılır")
    c["adim-5"] = svg("ADIM 5 · 2 NEFES",
                      zemin(Z) + bas_profil(130, Z, 1.2, geri=False) + egri_ok("M270 50 Q230 60 200 96", "l")
                      + t(450, 160, "2", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:130px"') + t(450, 206, "nefes", "middle"),
                      "Göğsü kalkacak kadar 2 nefes verilir")
    c["adim-6"] = svg("ADIM 6 · 30 BASI",
                      cocuk_sahne() + ok(88, Z - 160, 88, Z - 92, "ls") + t(92, Z - 178, "göğsün 1/3'ü", "middle")
                      + t(400, 140, "dakikada", "middle") + t(400, 184, "100–120", "middle", "tb"),
                      "Göğüs kemiğinin alt yarısına, göğsün üçte biri kadar, dakikada 100–120 bası")
    c["adim-7"] = svg("ADIM 7 · 30'A 2 SÜRDÜR",
                      t(150, 170, "30 + 2", "middle", "tb") + egri_ok("M240 160 q60 -60 120 0", "l")
                      + t(450, 170, "× 5 tur", "middle", "tb"),
                      "30 bası ve 2 nefes sürdürülür; yalnızsan 5 turdan sonra 112 aranır")
    c["cocukta-1-8-yas-1"] = svg("ÇOCUK 1 · NEFES",
                      zemin(Z) + bas_profil(230, Z, 1.1, geri=False) + burun_sikan(251, 134, .9) + egri_ok("M430 70 Q370 80 318 136", "l"),
                      "Çocukta burun kapatılır, ağız ağızla kapatılıp üflenir")
    c["cocukta-1-8-yas-2"] = svg("ÇOCUK 2 · TEK EL",
                      cocuk_sahne(),
                      "Çocukta tek elin topuğuyla bası; iri çocukta iki el")
    c["cocukta-1-8-yas-3"] = svg("ÇOCUK 3 · DERİNLİK",
                      gogus_yan(34) + bastiran_el(300, 224, 1.1) + ok(500, 188, 500, 226, "ls", iki=True) + t(500, 150, "~5 cm", "middle", "tb"),
                      "Çocukta yaklaşık 5 cm derinlik")
    c["bebekte-1-yasindan-kucuk-1"] = svg("BEBEK 1 · BAŞ",
                      zemin(Z) + bebek(170, Z, 2.8) + egri_ok("M170 130 Q104 142 84 200", "ls"),
                      "Bebekte baş yalnızca hafifçe geri itilir")
    c["bebekte-1-yasindan-kucuk-2"] = svg("BEBEK 2 · AĞIZ VE BURUN",
                      zemin(Z) + bebek(170, Z, 2.8) + f'<ellipse cx="196" cy="184" rx="38" ry="26" fill="#8fd0f0" fill-opacity=".6" stroke="{INK}" stroke-width="4" stroke-dasharray="9 7"/>'
                      + egri_ok("M320 70 Q250 80 216 140", "l"),
                      "Bebekte ağız ve burun birlikte kapatılıp hafifçe üflenir")
    c["bebekte-1-yasindan-kucuk-3"] = svg("BEBEK 3 · YER",
                      gogus_ust(220, 190, .8) + cizgi(180, 160, 260, 160, "k") + daire(180, 160, 6, "l f", TEN2) + daire(260, 160, 6, "l f", TEN2)
                      + f'<ellipse cx="220" cy="172" rx="19" ry="14" fill="{SARI_R}" stroke="{INK}" stroke-width="5"/>',
                      "Bebekte bası yeri meme başlarını birleştiren çizginin ortası")
    c["bebekte-1-yasindan-kucuk-4"] = svg("BEBEK 4 · İKİ PARMAK",
                      bebek_sahne()
                      + t(470, 210, "~4 cm", "middle", "tb"),
                      "Bebekte orta ve yüzük parmağıyla yaklaşık 4 cm bası")
    c["sok-cihazi-oed-gelince-1"] = svg("OED 1 · AÇ",
                      oed(120, 250, 1.4) + "".join(yol(f"M{350 + i * 20} {130 - i * 6} q{14 + i * 4} {40 + i * 6} 0 {80 + i * 12}", "ses") for i in range(3)),
                      "Şok cihazı açılır, sesli komutlara uyulur")
    c["sok-cihazi-oed-gelince-2"] = svg("OED 2 · PED SEÇ",
                      ped_yap(150, 130, 130, 92) + t(150, 230, "8 yaş üstü:", "middle") + t(150, 262, "yetişkin pedi", "middle")
                      + ped_yap(420, 130, 84, 60) + t(420, 230, "8 yaş altı, bebek:", "middle") + t(420, 262, "çocuk pedi", "middle"),
                      "8 yaş üstünde yetişkin, altında çocuk pedi; çocuk pedi yoksa yetişkin pedi")
    c["sok-cihazi-oed-gelince-3"] = svg("OED 3 · ÖN VE ARKA",
                      zemin(Z) + yatan_govde(120, Z, .9) + ped_yap(200, Z - 54, 40, 16) + ped_yap(200, Z - 2, 40, 10)
                      + etiket(200, Z - 54, 300, 120, "göğsün önü") + etiket(200, Z - 2, 300, 200, "sırt"),
                      "Pedler değecekse biri göğsün önüne, öbürü sırta yapıştırılır")
    c["sok-cihazi-oed-gelince-4"] = svg("OED 4 · DOKUNMA",
                      zemin(Z) + yatan_govde(70, Z, .8) + oed(410, Z, .9) + el(255, 200, 1.1) + yasak(260, 154, 72),
                      "Cihaz incelerken ve şok verirken kimse dokunmaz, sonra bası sürer")
    c["kendine-gelirse"] = svg("KENDİNE GELİRSE",
                      yan_yatis_ust(20, 40) + tik(300, 80, 1.6),
                      "Kendine gelen çocuk yan yatırılır, nefesi izlenir")
    return c


def ayakta_kisi(x, y, s=1.0, egim=0, giysi=None, kapali=False):
    """ayakta kişi, yandan (yüz sağa); (x,y) ayakların ortası zeminde. egim: omuzların öne kayması (px).
    döner: (svg, omuz, kalca, bas)"""
    kalca = (x, y - 100 * s)
    omuz = (x + egim * s, y - 178 * s)
    dx, dy = omuz[0] - kalca[0], omuz[1] - kalca[1]
    u = (dx * dx + dy * dy) ** .5
    bas = (omuz[0] + dx / u * 36 * s, omuz[1] + dy / u * 36 * s)
    giysi = giysi or YARALI
    g = uzuv([[(kalca[0], kalca[1] + 6 * s), (x - 13 * s, y - 50 * s), (x - 16 * s, y - 8 * s), (x - 4 * s, y - 6 * s)], [(kalca[0], kalca[1] + 6 * s), (x + 13 * s, y - 50 * s), (x + 14 * s, y - 8 * s), (x + 26 * s, y - 6 * s)]], 17 * s, PANTOLON, ayri=True)
    g += uzuv([[(kalca[0], kalca[1] - 4 * s), (omuz[0] - dx / u * 4 * s, omuz[1] - dy / u * 4 * s)]], 36 * s, giysi)
    import math
    g += kafa(bas[0], bas[1], 21 * s, yon=1, aci=math.degrees(math.atan2(dx, -dy)) * .6)
    return g, omuz, kalca, bas


def bogaz_eller(omuz, bas, s=1.0):
    """iki el boğazda (boğulma işareti)"""
    bx, by = bas[0] + 2 * s, bas[1] + 24 * s
    return hy_kol((omuz[0], omuz[1] + 10 * s), (omuz[0] + 26 * s, omuz[1] + 42 * s), (bx + 4 * s, by), giysi=YARALI, s=s) + daire(bx + 4 * s, by, 9 * s, "l f", TEN)


def yumruk(x, y, r=9):
    return daire(x, y, r + 4, "l f", TEN) + yol(f"M{x - r * .5} {y - 4}h{r}M{x - r * .5} {y + 3}h{r}", "ls")


def hy_kol(*noktalar, giysi=None, s=1.0):
    """kol: omuzdan ele; üst kol giysili, ön kol çıplak"""
    n = list(noktalar)
    ust = n[:2] if len(n) > 2 else [n[0], ((n[0][0] + n[-1][0]) / 2, (n[0][1] + n[-1][1]) / 2)]
    return uzuv([n], 12 * s, TEN) + uzuv([ust], 18 * s, giysi or YARDIM)


def sirt_vurusu_sahne(Z=300):
    """öne eğik boğulan (sağda) ve yanında, eliyle sırtına vuran kurtarıcı (solda)"""
    v, vo, vk, vb = ayakta_kisi(340, Z, 1.0, egim=80)
    r, ro, rk, rb = ayakta_kisi(250, Z, 1.0, egim=8, giysi=YARDIM)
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
    r, ro, rk, rb = ayakta_kisi(282, Z, 1.0, egim=10, giysi=YARDIM)
    yx, yy = vk[0] + 24, vk[1] - 30                                           # yumruk: göbekle göğüs kemiği arası
    g = r + v + bogaz_eller(vo, vb)
    g += hy_kol(ro, (ro[0] + 12, ro[1] + 52), (yx - 6, yy + 2))
    g += yumruk(yx, yy)
    return g, (yx, yy)


def kol_bebek_yuzustu(Z=300):
    """kurtarıcının kolunda yüzüstü bebek, baş sağda ve aşağıda"""
    g = uzuv([[(110, 256), (404, 292)]], 28, TEN) + uzuv([[(20, 245), (112, 256)]], 40, YARDIM)
    g += uzuv([[(184, 222), (148, 206), (122, 228)]], 17, TEN)
    g += uzuv([[(196, 220), (312, 234)]], 44, "#ffd98a")
    g += kafa(372, 250, 31, yon="yatay", aci=188, sac="bebek")
    return g + uzuv([[(404, 292), (350, 284)]], 16, TEN)                     # çeneyi tutan parmaklar


def kol_bebek_sirtustu(Z=300):
    """kurtarıcının kolunda sırtüstü bebek, baş solda ve aşağıda"""
    g = uzuv([[(140, 312), (420, 284)]], 26, TEN) + uzuv([[(424, 283), (510, 274)]], 38, YARDIM)
    return g + f'<g transform="rotate(-6 300 270)">{bebek(170, 280, 1.5)}</g>'


def sandalye(x, y, s=1.0):
    """yandan sandalye; (x,y) arka ayak zeminde, sırt sola"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    return uzuv([[P(80, 70), P(80, 4)], [P(0, 4), P(0, 150)], [P(0, 70), P(84, 70)]], 11 * s, "#c98a55")


def hava_yolu_tikanmasi():
    c = {}
    Z = 300
    c["uyari"] = svg("UYARI · BOĞULMA",
                      cizgi(W / 2, 30, W / 2, H - 50, "k")
                      + ayakta_kisi(140, 280, .9)[0] + "".join(yol(f"M{180 + i * 14} {130 - i * 6} q10 16 0 32", "ses") for i in range(3))
                      + tik(150, 48) + t(150, 318, "öksürüyor", "middle", "ts")
                      + (lambda k: k[0] + bogaz_eller(k[1], k[3], .9))(ayakta_kisi(430, 280, .9))
                      + carpi(450, 48, 16) + t(450, 318, "nefes yok", "middle", "ts"),
                      "Öksürebilen kişiye dokunulmaz; nefes alamayana sırt vuruşu ve karın basısı yapılır")
    c["adim-1"] = svg("ADIM 1 · SOR",
                      zemin(Z) + (lambda k: k[0] + bogaz_eller(k[1], k[3]))(ayakta_kisi(330, Z, 1.0, egim=10))
                      + kisi(150, Z, 1.15, "yan")
                      + kutu(60, 34, 230, 46, 14) + t(175, 64, "Boğuluyor musun?", "middle", "ts"),
                      "Boğuluyor musun diye sorulur; öksürebiliyorsa öksürmeye devam eder")
    sv, sirt = sirt_vurusu_sahne(Z)
    c["adim-2"] = svg("ADIM 2 · 5 SIRT VURUŞU",
                      zemin(Z) + sv + t(522, 90, "5 ×", "middle", "tb"),
                      "Öne eğilen kişinin kürek kemikleri arasına elin topuğuyla 5 kez vurulur")
    kb, yu = karin_basisi_sahne(Z)
    c["adim-3"] = svg("ADIM 3 · 5 KARIN BASISI",
                      zemin(Z) + kb + egri_ok(f"M{yu[0] + 50} {yu[1] + 18} Q{yu[0] + 30} {yu[1] + 10} {yu[0] + 16} {yu[1] - 14}", "l")
                      + t(500, 90, "5 ×", "middle", "tb"),
                      "Arkadan sarılıp yumruk göbekle göğüs kemiği arasına konur, içeri ve yukarı 5 kez çekilir")
    c["adim-4"] = svg("ADIM 4 · 112",
                      telefon(200, 280, 1.4, "112"),
                      "Cisim çıkmadıysa 112 aranır ya da aratılır")
    c["adim-5"] = svg("ADIM 5 · SIRAYLA SÜRDÜR",
                      t(130, 170, "5 sırt", "middle", "tb") + t(490, 170, "5 karın", "middle", "tb")
                      + egri_ok("M230 130 Q300 80 370 126", "l") + egri_ok("M370 200 Q300 250 230 204", "l"),
                      "Cisim çıkana ya da kişi bayılana kadar 5 sırt vuruşu ve 5 karın basısı sırayla sürer")
    c["adim-6"] = svg("ADIM 6 · BAYILIRSA",
                      zemin(Z) + basan(210, Z - 50, Z, 1.0) + yatan_govde(120, Z, .9) + kutu(194, Z - 60, 32, 12, 4, "l f"),
                      "Bayılan kişi sert yere yatırılır, kalp masajına başlanır")
    c["adim-7"] = svg("ADIM 7 · DOKTORA GÖRÜNSÜN",
                      zemin(Z) + kisi(150, Z, 1.2, giysi=YARALI) + ok(220, 200, 310, 200) + hastane(430, Z),
                      "Cisim çıksa bile karın basısı yapılan kişi doktora görünür")
    c["bebekte-1-yasindan-kucuk-1"] = svg("BEBEK 1 · TERS YATIR",
                      kol_bebek_yuzustu(Z) + ok(470, 170, 470, 250, "ls"),
                      "Bebek ön kolun üstüne yüzüstü yatırılır, çenesi tutulur, başı gövdesinden aşağıda")
    c["bebekte-1-yasindan-kucuk-2"] = svg("BEBEK 2 · 5 SIRT VURUŞU",
                      kol_bebek_yuzustu(Z) + bastiran_el(256, 196, .85) + ok(170, 100, 170, 170)
                      + t(490, 130, "5 ×", "middle", "tb"),
                      "Avucun alt kısmıyla kürek kemiklerinin arasına 5 kez vurulur")
    c["bebekte-1-yasindan-kucuk-3"] = svg("BEBEK 3 · ÇEVİR, BAK",
                      kol_bebek_sirtustu(Z) + egri_ok("M250 140 Q330 50 420 140", "l"),
                      "Bebek öbür kola sırtüstü çevrilir, ağzına bakılır, görünen cisim çıkarılır")
    c["bebekte-1-yasindan-kucuk-4"] = svg("BEBEK 4 · 5 GÖĞÜS BASISI",
                      kol_bebek_sirtustu(Z) + iki_parmak(262, 226, .8)
                      + t(500, 110, "5 ×", "middle", "tb"),
                      "Başı aşağıda kalan bebeğin göğüs kemiğinin alt kısmına iki parmakla 5 kez basılır")
    c["bebekte-1-yasindan-kucuk-5"] = svg("BEBEK 5 · SÜRDÜR",
                      t(120, 170, "5 sırt", "middle", "tb") + t(500, 170, "5 göğüs", "middle", "tb")
                      + egri_ok("M220 130 Q300 80 370 126", "l") + egri_ok("M370 200 Q300 250 220 204", "l"),
                      "Cisim çıkana kadar 5 sırt vuruşu ve 5 göğüs basısı; 112 aratılır, bayılırsa kalp masajı")
    ci, co, ck, cb = ayakta_kisi(130, Z, .62, egim=6)
    dz, do = diz_coken(76, Z, .85)
    yi, yo, yk, yb = ayakta_kisi(440, Z, 1.0, egim=12)
    c["cocukta-ve-hamilede"] = svg("ÇOCUKTA VE HAMİLEDE",
                      cizgi(W / 2, 30, W / 2, H - 50, "k") + zemin(Z)
                      + dz + ci + hy_kol(do, (do[0] + 26, do[1] + 24), (co[0] + 12, co[1] + 34)) + yumruk(co[0] + 14, co[1] + 34, 6)
                      + t(110, 70, "çocuk", "middle")
                      + ayakta_kisi(392, Z, 1.0, egim=10, giysi=YARDIM)[0] + yi + f'<ellipse cx="{yk[0] + 18}" cy="{yk[1] - 26}" rx="25" ry="28" fill="{YARALI}" stroke="{INK}" stroke-width="5"/>'
                      + hy_kol((402, Z - 172), (430, Z - 140), (yo[0] + 22, yo[1] + 16)) + yumruk(yo[0] + 24, yo[1] + 16)
                      + t(430, 50, "hamile", "middle"),
                      "Çocukta arkasında diz çökülür; hamile ya da çok kilolu kişide göğüs basısı yapılır")
    return c


YANIK_R = "#ff8a5c"


def yanik_iz(x, y, s=1.0, kabarcik=True):
    """kızarık yanık alanı ve su toplamış kabarcıklar; (x,y) orta"""
    g = (f'<ellipse cx="{x}" cy="{y}" rx="{38 * s}" ry="{16 * s}" fill="#ef6a4a"/><ellipse cx="{x}" cy="{y}" rx="{27 * s}" ry="{10 * s}" fill="{KAN}"/>')
    if kabarcik:
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y + dy * s}" r="{6 * s}" fill="#ffe2c9" stroke="{INK}" stroke-width="2.5"/>' for dx, dy in ((-15, -3), (3, 4), (19, -3)))
    return g


def krem_tup(x, y, s=1.0):
    """krem ya da diş macunu tüpü, yatay; (x,y) sol orta"""
    return (kutu(x + 108 * s, y - 13 * s, 26 * s, 26 * s, 4, renk=KAN) + yol(f"M{x} {y - 26 * s} L{x + 110 * s} {y - 16 * s} L{x + 110 * s} {y + 16 * s} L{x} {y + 26 * s} Z", "l f")
            + yol(f"M{x + 20 * s} {y - 24 * s}L{x + 70 * s} {y - 20 * s}V{y + 20 * s}L{x + 20 * s} {y + 24 * s}Z", "", "#7ad0c0"))


def buz(x, y, s=1.0):
    """iki buz küpü"""
    return (f'<g transform="rotate(-12 {x} {y})">' + kutu(x, y, 42 * s, 42 * s, 8, renk="#cdeefb") + yol(f"M{x + 9 * s} {y + 22 * s}v{-12 * s}h{12 * s}", "beyaz") + "</g>"
            f'<g transform="rotate(10 {x + 36 * s} {y + 10 * s})">' + kutu(x + 38 * s, y + 8 * s, 42 * s, 42 * s, 8, renk="#cdeefb") + yol(f"M{x + 47 * s} {y + 30 * s}v{-12 * s}h{12 * s}", "beyaz") + "</g>")


def film(x, y, w, h):
    """yanığın üstüne serilmiş şeffaf streç film ya da bez"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" fill-opacity=".62" stroke="{INK}" stroke-width="5"/>' + yol(f"M{x + w * .12} {y + h * .6}l{w * .12} {-h * .3}M{x + w * .24} {y + h * .7}l{w * .16} {-h * .4}", "beyaz")


def ortu(x, y, w, h):
    """battaniye"""
    return (kutu(x, y, w, h, min(22, h / 2.2), renk=BATTANIYE) + "".join(f'<path d="M{x + i} {y + 5}V{y + h - 5}" stroke="#d99a2b" stroke-width="9"/>' for i in range(26, int(w) - 14, 40)))


def tisort(x, y, s=1.0):
    """tişört; (x,y) yaka ortası"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y + dy * s:.1f}"
    return yol(f"M{P(-20, 0)} L{P(-60, 14)} L{P(-86, 52)} L{P(-60, 66)} L{P(-48, 48)} L{P(-48, 140)} L{P(48, 140)} L{P(48, 48)} "
               f"L{P(60, 66)} L{P(86, 52)} L{P(60, 14)} L{P(20, 0)} Q{P(0, 18)} {P(-20, 0)} Z", "l f", "#5a9bd5")


def yuzuklu_el(x, y, s=1.0):
    """yüzüklü el; (x,y) bilek"""
    return el(x, y, s, giysi=YARALI) + kutu(round(x + 4 * s, 1), round(y - 66 * s, 1), round(17 * s, 1), round(9 * s, 1), 3, renk=SARI_R)


def su_kol(Z=260, mx=250, my=100, s=1.0):
    """musluk altında yanık kol"""
    return kol(40, Z, s) + yanik_iz(334, Z - 26, 1.0) + musluk(mx, my, 1.0)


def yanik():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · YANIK",
                      cizgi(W / 2 + 60, 30, W / 2 + 60, H - 50, "k")
                      + kol(-60, 280, .9) + yanik_iz(220, 258) + musluk(150, 120) + tik(50, 60, 1.2)
                      + t(60, 170, "20 dk", "middle", "tb")
                      + krem_tup(410, 120, .9) + buz(430, 190, .9) + yasak(470, 170, 100),
                      "Yanık en az 20 dakika serin akan suyla soğutulur; buz, krem, diş macunu sürülmez")
    c["adim-1"] = svg("ADIM 1 · ALEVİ SÖNDÜR",
                      zemin(Z) + yatan(110, Z, 1.9) + ortu(150, Z - 64, 240, 60) + alev(470, Z, .8)
                      + egri_ok("M200 110 Q270 60 340 110", "l") + egri_ok("M340 150 Q270 190 200 150", "ls"),
                      "Alev alan kişi koşturulmaz; battaniyeyle sarılıp yerde yuvarlanır")
    k, ko, kk, kb = ayakta_kisi(170, Z, 1.0)
    c["adim-2"] = svg("ADIM 2 · NEFESİNE BAK",
                      zemin(Z) + k + duman(kb[0] + 32, kb[1] + 8, 3, 18, 60) + telefon(400, 286, 1.2, "112"),
                      "Sesi kısık, öksürüyor ya da zor nefes alıyorsa solunum yolu yanmış olabilir: hemen 112")
    c["adim-3"] = svg("ADIM 3 · 20 DAKİKA SOĞUT",
                      su_kol() + saat(510, 110, 42, (0, -.6), (0, 1)) + t(510, 190, "20 dk", "middle", "tb"),
                      "Yanık bölge en az 20 dakika serin, yavaş akan suyun altında tutulur")
    c["adim-4"] = svg("ADIM 4 · TAKILARI ÇIKAR",
                      yuzuklu_el(140, 290, 1.6) + ok(220, 150, 300, 110) + yuzuk(370, 90, 1.3) + kol_saati(480, 140, 1.1),
                      "Yüzük, saat ve yapışmamış giysiler şişme başlamadan çıkarılır")
    c["adim-5"] = svg("ADIM 5 · GEVŞEK ÖRT",
                      kol(40, 250) + yanik_iz(334, 224, 1.0) + film(270, 186, 140, 76),
                      "Soğutulan yanık temiz bezle ya da streç filmle gevşekçe örtülür")
    c["adim-6"] = svg("ADIM 6 · ÜŞÜTME",
                      zemin(Z) + yatan(70, Z, 2.1) + ortu(118, Z - 60, 190, 56) + yanik_iz(368, Z - 20, .6) + musluk(282, 150, 1.0),
                      "Geniş yanıkta yalnızca yanık bölge soğutulur, kişinin üstü örtülür")
    c["adim-7"] = svg("ADIM 7 · 112",
                      su_kol(260, 200) + telefon(500, 260, 1.0, "112"),
                      "Büyük ya da derin yanıkta 112 aranır, bu sırada soğutma sürer")
    c["kimyasal-yanikta-1"] = svg("KİMYASAL 1 · ELİNİ KORU",
                      el(180, 290, 1.7, renk="#8fd0f0") + kimyasal_sise(430, 290, 1.2),
                      "Kimyasala çıplak elle dokunulmaz, eldiven ya da poşet geçirilir")
    c["kimyasal-yanikta-2"] = svg("KİMYASAL 2 · GİYSİYİ ÇIKAR",
                      tisort(170, 60, 1.4) + f'<ellipse cx="190" cy="190" rx="40" ry="26" fill="#8e78b8"/>' + ok(310, 160, 390, 160) + yuzuk(440, 160, 1.1) + kol_saati(530, 160, 1.0),
                      "Kimyasal bulaşmış giysiler ve takılar çıkarılır")
    c["kimyasal-yanikta-3"] = svg("KİMYASAL 3 · BOL SUYLA YIKA",
                      su_kol() + saat(510, 110, 42, (0, -.6), (.87, .5)) + t(510, 190, "15–20 dk", "middle", "tb"),
                      "Kimyasal değen bölge en az 15–20 dakika bol, yavaş akan suyla yıkanır")
    c["kimyasal-yanikta-4"] = svg("KİMYASAL 4 · ÖRT, 112",
                      kol(20, 250, .9) + yanik_iz(290, 226, .9) + film(230, 190, 130, 72) + telefon(500, 270, 1.0, "112"),
                      "Yanığın üstü örtülür ve 112 aranır")
    c["elektrik-yaniginda-1"] = svg("ELEKTRİK 1 · AKIMI KES",
                      pano(150, 270, .95) + ok(20, 120, 20, 230, "ls") + cizgi(W / 2, 30, W / 2, H - 50, "k")
                      + zemin(290, 320, 640) + kopuk_kablo(360, 290, 210, 470, 286) + uzuv([[(610, 130), (492, 268)]], 13, ODUN) + uzuv([[(612, 128), (650, 84)]], 30, YARDIM),
                      "Önce şalter indirilir; kesilemiyorsa kişi kuru tahta çubukla kablodan ayrılır")
    c["elektrik-yaniginda-2"] = svg("ELEKTRİK 2 · NEFESİNE BAK",
                      zemin(Z) + bas_profil(170, Z, 1.0) + "".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ses") for i in range(3)),
                      "Nefes alıp almadığına bakılır; almıyorsa kalp masajına başlanır")
    c["elektrik-yaniginda-3"] = svg("ELEKTRİK 3 · SU DÖKME",
                      kova(170, 270, 1.1) + yasak(170, 210, 100) + zemin(Z, 330, 580) + yatan(360, Z, 1.3) + yasak(470, 240, 60),
                      "Elektrik yanığında kişiye su dökülmez, kişi kıpırdatılmaz")
    c["elektrik-yaniginda-4"] = svg("ELEKTRİK 4 · ÖRT, 112",
                      kol(20, 250, .9) + yanik_iz(330, 230, .6, False) + film(290, 200, 90, 60) + telefon(500, 270, 1.0, "112"),
                      "Elektrik yanığı temiz bezle örtülür ve 112 aranır; içeride derin olabilir")
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      zemin(Z) + bebek(120, Z, 1.6) + ortu(150, Z - 80, 150, 76) + yanik_iz(330, Z - 30, .5, False)
                      + damlalar(306, 214),
                      "Bebekte yalnızca yanık bölge soğutulur, gövde sıcak tutulur, doktora götürülür")
    return c


TAHTA = "#c8a26a"


def tahta(x, y, w, h=12):
    return kutu(x, y - 2, w, h + 4, 4, renk=TAHTA)


def serit(x, y1, y2):
    """sargı şeridi, dikey"""
    return kutu(x - 10, y1 - 3, 20, y2 - y1 + 6, 5)


def kemik(x, y, s=1.0, aci=-35):
    """deriden çıkan kemik ucu"""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{24 * s}" ry="{12 * s}" fill="{KAN}"/><g transform="rotate({aci} {x} {y})">'
            + yol(f"M{x} {y - 9 * s}H{x + 40 * s}l{10 * s} {-4 * s}l{-3 * s} {9 * s}l{8 * s} {5 * s}l{-13 * s} {8 * s}H{x}Z", "l f", "#fffaf0") + "</g>")


def govde_on(cx=300, cy=80, s=1.0, sag_kol=True):
    """önden gövde ve baş; (cx,cy) boyun"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    Q = lambda dx, dy: (cx + dx * s, cy + dy * s)
    return (kutu(cx - 13 * s, cy - 8 * s, 26 * s, 36 * s, 4, renk=TEN2) + (uzuv([[Q(80, 52), Q(96, 150), Q(98, 238)]], 24 * s, TEN)
               + uzuv([[Q(80, 52), Q(94, 138)]], 32 * s, YARALI) if sag_kol else "")
            + yol(f"M{P(-74, 28)} Q{P(-30, 10)} {P(0, 26)} Q{P(30, 10)} {P(74, 28)} Q{P(88, 40)} {P(74, 120)} L{P(68, 260)} L{P(-68, 260)} L{P(-74, 120)} Q{P(-88, 40)} {P(-74, 28)} Z", "l f", YARALI)
            + kafa(cx, cy - 30 * s, 33 * s))                                      # sağlam kol izleyenin sağı


def bukuk_kol(cx=300, cy=80, s=1.0):
    """yaralı kol dirsekten bükülü, el göğsün alt kısmında (izleyenin solu)"""
    Q = lambda dx, dy: (cx + dx * s, cy + dy * s)
    return (uzuv([[Q(-90, 154), Q(44, 126)]], 24 * s, TEN) + daire(cx + 48 * s, cy + 125 * s, 17 * s, "l f", TEN)
            + uzuv([[Q(-78, 52), Q(-92, 152)]], 31 * s, YARALI))


def aski_ucgen(cx=300, cy=80, s=1.0, acik=False):
    """üçgen askı; acik=True ise alt uç henüz sarkıyor"""
    P = lambda dx, dy: f"{cx + dx * s:.1f} {cy + dy * s:.1f}"
    if acik:
        return yol(f"M{P(66, 20)} L{P(-108, 172)} L{P(0, 256)}Z", "l f", SARI_R)
    return (yol(f"M{P(62, 18)}L{P(26, 116)}L{P(46, 122)}L{P(78, 30)}ZM{P(-60, 18)}L{P(-46, 20)}L{P(40, 116)}L{P(20, 124)}Z", "l f", SARI_R)
            + yol(f"M{P(48, 108)} L{P(-108, 126)} Q{P(-122, 172)} {P(-92, 180)} L{P(34, 158)} Z", "l f", SARI_R))


def bacaklar_ust(x=60, y=190, w=420):
    """üstten iki bacak: kalça solda, ayaklar sağda; y: iki bacağın ortası"""
    P = lambda yy: uzuv([[(x + w + 2, yy), (x + w + 20, yy - 8)]], 26, TEN) + uzuv([[(x + 10, yy), (x + w, yy)]], 38, TEN) + uzuv([[(x - 60, yy), (x + w * .2, yy)]], 46, PANTOLON) + yol(f"M{x + w * .48 - 10} {yy - 9}q12 -8 22 0M{x + w * .48 - 10} {yy + 9}q12 8 22 0", "ls")
    return P(y - 32) + P(y + 32)


def dolgu(x, y, w, h):
    return kutu(x, y, w, h, 10, renk=BATTANIYE) + (cizgi(x + 12, y + h / 2, x + w - 12, y + h / 2, "ls") if w > 40 else "")


def sekiz(x, y, s=1.0):
    """sekiz şeklinde bağ"""
    d = f"M{x} {y} c {20 * s} {-34 * s} {26 * s} {34 * s} 0 0 c {-20 * s} {-34 * s} {-26 * s} {34 * s} 0 0"
    return ip(d, "#fff", 8)


def ayakkabi(x, y, s=1.0):
    """yandan ayakkabı; (x,y) topuk altı"""
    P = lambda dx, dy: f"{x + dx * s:.1f} {y - dy * s:.1f}"
    return (yol(f"M{P(0, 10)} L{P(178, 10)} Q{P(186, 30)} {P(150, 42)} L{P(84, 68)} L{P(46, 100)} L{P(0, 100)} Z", "l f", "#b0703c") + kutu(x - 4 * s, y - 14 * s, 188 * s, 15 * s, 5, renk=INK)
            + "".join(yol(f"M{P(54 + i * 18, 78 - i * 10)} l{26 * s} {12 * s}", "beyaz") for i in range(3)))


def kirik_cikik():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · KIRIK, ÇIKIK",
                      uzuv([[(60, 200), (230, 170), (370, 236)]], 32, TEN) + uzuv([[(20, 206), (110, 191)]], 44, YARALI) + daire(388, 246, 22, "l f", TEN)
                      + egri_ok("M330 110 Q420 110 420 196", "l") + yasak(380, 166, 96),
                      "Kırık ya da çıkık yer düzeltilmez, yerine oturtulmaz; bulunduğu gibi sabitlenir")
    c["adim-1"] = svg("ADIM 1 · ÖNCE HAYATİ OLAN",
                      zemin(Z) + yatan_govde(80, Z, .9) + "".join(yol(f"M{40 + i * 14} {Z - 80 - i * 6} q10 16 0 32", "ses") for i in range(3))
                      + kan_yara(380, Z - 14, 1.0),
                      "Önce nefes alıp almadığına ve ciddi kanama olup olmadığına bakılır")
    c["adim-2"] = svg("ADIM 2 · KIPIRDATMA",
                      zemin(Z) + yatan_govde(80, Z, .9) + ortu(160, Z - 66, 300, 62),
                      "Yaralı bulunduğu yerde bırakılır, üstü örtülüp sıcak tutulur")
    c["adim-3"] = svg("ADIM 3 · TAKILARI ÇIKAR",
                      yuzuklu_el(140, 290, 1.6) + ok(220, 150, 300, 110) + yuzuk(370, 90, 1.3) + kol_saati(480, 140, 1.1),
                      "Yüzük, saat ve bilezik şişme başlamadan çıkarılır")
    c["adim-4"] = svg("ADIM 4 · AÇIK YARAYI ÖRT",
                      kol(40, 250) + kemik(250, 206, 1.0) + kan_yara(240, 214, .6) + film(196, 140, 120, 96)
                      + egri_ok("M420 120 Q360 120 320 170", "ls") + yasak(380, 140, 40),
                      "Açık yara temiz bezle örtülür; dışarı çıkan kemik içeri itilmez, üstüne bastırılmaz")
    c["adim-5"] = svg("ADIM 5 · TESPİT ET",
                      dolgu(54, 226, 330, 12) + tahta(50, 238, 340, 14) + kol(40, 226) + "".join(serit(x, 176, 260) for x in (90, 200, 320)),
                      "Kırık, altındaki ve üstündeki eklemi içine alan sert bir malzemeyle, dolgu konarak, sıkmadan sabitlenir")
    c["adim-6"] = svg("ADIM 6 · DOLAŞIMA BAK",
                      el(180, 300, 1.8, giysi=YARALI) + ok(174, 50, 174, 106) + saat(430, 130, 56) + t(430, 230, "2 saniye", "middle"),
                      "Parmak ucuna bastırılır, bırakınca 2 saniyede pembeleşmeli; soğuk ya da morsa bağ gevşetilip 112 aranır")
    c["adim-7"] = svg("ADIM 7 · SOĞUK, 112",
                      kol(40, 250) + buz(230, 160, .8) + film(214, 150, 110, 70) + saat(420, 90, 40, (0, -.6), (0, 1))
                      + t(420, 164, "en fazla 20 dk", "middle") + telefon(540, 330, 1.0, "112"),
                      "Beze sarılı buz en fazla 20 dakika tutulur, 112 aranır")
    c["kol-askisi-1"] = svg("ASKI 1 · ÜÇGEN KATLA",
                      kutu(40, 80, 190, 190, 6) + yol("M40 80 L230 270", "k") + ok(256, 175, 326, 175) + yol("M360 80L560 270H360Z", "l f", SARI_R),
                      "Üçgen sargı yoksa eşarp, tişört ya da havlu üçgen katlanır")
    c["kol-askisi-2"] = svg("ASKI 2 · KOLUN ALTINA",
                      govde_on(300, 80, .85) + aski_ucgen(300, 80, .85, acik=True) + bukuk_kol(300, 80, .85) + ok(130, 290, 190, 230, "ls"),
                      "Kol dirsekten bükülür, üçgen kolun altına konur; sivri ucu dirsek tarafında")
    c["kol-askisi-3"] = svg("ASKI 3 · BOYUNDA DÜĞÜMLE",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85),
                      "Askının iki ucu boyunda düğümlenir, parmaklar açıkta kalır")
    c["kol-askisi-4"] = svg("ASKI 4 · GÖVDEYE BAĞLA",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85) + kutu(206, 192, 188, 30, 6),
                      "Askıdaki kol geniş bir bezle gövdeye bağlanır")
    c["bacakta-1"] = svg("BACAK 1 · ARAYA DOLGU",
                      bacaklar_ust() + dolgu(80, 178, 380, 24),
                      "İki bacağın arasına battaniye ya da katlanmış giysi konur")
    c["bacakta-2"] = svg("BACAK 2 · ŞERİTLERİ GEÇİR",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + "".join(serit(x, 120, 260) for x in (262, 450))
                      + ok(262, 80, 262, 112, "ls") + ok(450, 80, 450, 112, "ls"),
                      "Şeritler bacak kaldırılmadan diz ve bileğin altındaki boşluktan geçirilir")
    c["bacakta-3"] = svg("BACAK 3 · TAHTA",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + dolgu(30, 122, 460, 14) + tahta(20, 102, 480, 18),
                      "Dolgulu tahta bacağın dış yanına konur; yoksa sağlam bacak destek olur")
    c["bacakta-4"] = svg("BACAK 4 · BAĞLA",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + dolgu(30, 122, 460, 14) + tahta(20, 102, 480, 18)
                      + "".join(serit(x, 98, 260) + daire(x, 108, 7, "l f") for x in (110, 210, 330, 430))
                      + sekiz(510, 190, 1.2),
                      "Ayaklardan başlanarak bağlanır, düğümler tahtanın üstünde, bilekler sekiz şeklinde")
    c["bacakta-5"] = svg("BACAK 5 · AYAKKABI",
                      ayakkabi(120, 250, 1.6) + egri_ok("M300 90 q30 -20 60 0", "ls"),
                      "Ayak bileği yaralıysa ayakkabı çıkarılmaz, bağcıkları gevşetilir")
    c["cikikta"] = svg("ÇIKIKTA",
                      govde_on(220, 70, .9) + bukuk_kol(220, 70, .9) + aski_ucgen(220, 70, .9),
                      "Çıkık eklem bulunduğu gibi sabitlenir, omuz çıkığında kol askıya alınır, yerine oturtulmaz")
    k, ko, kk, kb = ayakta_kisi(110, Z, 1.0, egim=-24, giysi=YARDIM)
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      zemin(Z) + yatan_govde(200, Z, .8) + k + hy_kol(ko, (ko[0] + 50, ko[1] + 60), (196, Z - 40))
                      + ok(330, 140, 230, 140, "l"),
                      "Kalça ya da uyluk yaralısı ancak tehlike varsa, giysisinin omuzlarından tutularak sürüklenir")
    return c


def ust_kisi(uzak_kol, yakin_kol, uzak_bacak, yakin_bacak, bas=(90, 170), govde=(118, 132, 176, 76)):
    """üstten sırt üstü (ya da yan) yatan kişi: baş solda, sen alttasın (yakın taraf).
    kollar ve bacaklar: orta çizgi nokta listeleri"""
    g = "".join(uzuv([u], 26, PANTOLON) + daire(u[-1][0] + 12, u[-1][1], 15, "l f", INK) for u in (uzak_bacak, yakin_bacak))
    g += kutu(*govde, 34, renk=YARALI)
    for u in (uzak_kol, yakin_kol):
        g += uzuv([u], 17, TEN) + uzuv([u[:2]], 24, YARALI)
    return g + kafa(bas[0], bas[1], 31, yon="ust")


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
    g = (uzuv([[(280, 168), (380, 168), (470, 184)]], 26, PANTOLON) + daire(484, 188, 15, "l f", INK)     # alttaki bacak, hafif bükük
         + uzuv([[(276, 182), (360, 240), (440, 226)]], 27, PANTOLON) + daire(456, 224, 15, "l f", INK)   # üstteki bacak, öne destek
         + uzuv([[(140, 190), (76, 212), (14, 208)]], 17, TEN) + uzuv([[(140, 190), (86, 209)]], 23, YARALI)   # uzatılmış alt kol
         + kutu(118, 142, 178, 60, 30, renk=YARALI)
         + uzuv([[(164, 154), (214, 206), (138, 218)]], 17, TEN) + uzuv([[(164, 154), (208, 200)]], 24, YARALI)  # üst kol
         + kafa(92, 184, 31, yon="yan_yatis"))
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>' if (x or y or s != 1.0) else g


def yan_govde(x, y, s=1.0, ayak_yukari=False):
    """yandan sırt üstü yatan kişi; ayak_yukari: bacaklar bir kutu üstünde"""
    if not ayak_yukari:
        return yatan_govde(x, y, s)
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    g = uzuv([[P(232, 24), P(330, 70), P(410, 92)]], 27 * s, PANTOLON) + uzuv([[P(418, 94), P(414, 118)]], 16 * s, INK)
    g += uzuv([[P(62, 30), P(228, 26)]], 46 * s, YARALI)
    g += uzuv([[P(74, 26), P(150, 14), P(208, 12)]], 13 * s, TEN) + uzuv([[P(74, 26), P(126, 18)]], 19 * s, YARALI)
    return g + kafa(x, y - 29 * s, 27 * s, yon="yatay")


def seker_kup(x, y, s=1.0):
    return "".join(kutu(x + dx * s, y + dy * s, 32 * s, 32 * s, 5, "l f") for dx, dy in ((0, 0), (35, 0), (17, -34)))


def bilinc_kaybi():
    c = {}
    Z = 290
    ust = lambda uk=UZ_KOL, yk=YK_KOL, ub=UZ_BCK, yb=YK_BCK: ust_kisi(uk, yk, ub, yb)
    c["uyari"] = svg("UYARI · BİLİNÇ KAYBI",
                      cizgi(W / 2, 20, W / 2, H - 50, "k") + yatan_govde(36, 230, .58) + carpi(140, 80, 24)
                      + yan_yatis_ust(314, 110, .56) + tik(450, 80, 1.2),
                      "Cevap vermeyen ama nefes alan kişi yan yatırılır; sırt üstü kalırsa nefes yolu tıkanabilir")
    c["adim-1"] = svg("ADIM 1 · SESLEN",
                      zemin(Z) + yatan_govde(250, Z, .7) + el(320, Z - 34, .5)
                      + kutu(200, 60, 190, 46, 14) + t(295, 90, "İyi misin?", "middle")
                      + telefon(90, 270, 1.0, "112"),
                      "Omzuna dokunup seslenilir; cevap vermiyorsa 112 aranır")
    c["adim-2"] = svg("ADIM 2 · NEFESİNE BAK",
                      zemin(Z) + bas_profil(170, Z, 1.0) + "".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ses") for i in range(3)),
                      "Normal nefes alıp almadığına bakılır; yoksa ya da hırıltılıysa kalp masajı")
    c["adim-3"] = svg("ADIM 3 · KAZADAYSA KIPIRDATMA",
                      zemin(Z) + yatan_govde(80, Z, .9) + egri_ok("M200 150 Q260 100 320 150", "l") + yasak(260, 130, 50),
                      "Düşme ya da kaza sonrası nefes alan kişi kıpırdatılmaz")
    c["adim-4"] = svg("ADIM 4 · YAN YATIR",
                      yan_yatis_ust() + sen_isareti(),
                      "Nefes alan kişi yan yatırılır")
    c["adim-5"] = svg("ADIM 5 · GEVŞET",
                      ust() + kutu(272, 134, 18, 72, 4, renk=SARI_R) + gozluk(470, 60, 1.3) + egri_ok("M110 110 Q220 20 360 52", "l"),
                      "Sıkan yaka ve kemer gevşetilir, gözlük çıkarılır")
    c["adim-6"] = svg("ADIM 6 · SICAK TUT",
                      zemin(Z) + yatan_govde(60, Z, .9) + ortu(120, Z - 66, 300, 62) + kisi(520, Z, 1.0),
                      "Üstü örtülüp sıcak tutulur, yanından ayrılınmaz")
    c["adim-7"] = svg("ADIM 7 · NEFESİ İZLE",
                      saat(140, 150, 56, (.5, -.5), (0, -1)) + "".join(yol(f"M{260 + i * 20} {120 - i * 6} q14 30 0 60", "ses") for i in range(3)),
                      "Birkaç dakikada bir nefese bakılır; durursa sırt üstü çevrilip kalp masajına başlanır")
    c["yan-yatirma-1"] = svg("YAN 1 · DİZ ÇÖK",
                      ust() + f'<path d="M80 272 H520" style="stroke:{SARI_D};stroke-width:4;stroke-dasharray:10 8"/>' + sen_isareti(),
                      "Çevrileceği tarafa, yaralının yanına diz çökülür")
    c["yan-yatirma-2"] = svg("YAN 2 · UZAK EL OMUZA",
                      ust(uk=UZ_KOL_GOGUS) + egri_ok("M290 112 Q250 150 215 180", "ls") + sen_isareti(),
                      "Uzaktaki kol göğsün üstünden getirilip eli yakın omzun üstüne konur")
    c["yan-yatirma-3"] = svg("YAN 3 · UZAK DİZ",
                      ust(uk=UZ_KOL_GOGUS, ub=UZ_BCK_KIVRIK) + sen_isareti(),
                      "Uzaktaki bacak dizden dik açıyla kıvrılır")
    c["yan-yatirma-4"] = svg("YAN 4 · YAKIN KOL YUKARI",
                      ust(uk=UZ_KOL_GOGUS, ub=UZ_BCK_KIVRIK, yk=YK_KOL_YUKARI) + egri_ok("M230 260 Q120 270 60 236", "ls") + sen_isareti(),
                      "Yakın kol omuzdan yukarı, baş hizasına uzatılır")
    c["yan-yatirma-5"] = svg("YAN 5 · TEK HAMLEDE ÇEVİR",
                      ust(uk=UZ_KOL_GOGUS, ub=UZ_BCK_KIVRIK, yk=YK_KOL_YUKARI) + daire(150, 126, 9, "l f") + daire(300, 140, 9, "l f")
                      + egri_ok("M150 100 Q120 60 70 60", "ls") + egri_ok("M520 70 Q560 170 520 260", "l")
                      + t(470, 60, "omuz + kalça", "middle", "ts") + sen_isareti(),
                      "Uzaktaki omuz ve kalçadan tutulup tek hamlede kendine doğru çevrilir")
    c["yan-yatirma-6"] = svg("YAN 6 · BACAKLAR DESTEK",
                      yan_yatis_ust(),
                      "Üstteki bacak kalça ve dizden bükülüp öne destek olur, alttaki hafif bükülü kalır")
    c["yan-yatirma-7"] = svg("YAN 7 · BAŞ KOLUN ÜSTÜNDE",
                      yan_yatis_ust() + egri_ok("M60 240 q4 30 -10 50", "su"),
                      "Baş uzatılan kolun üstüne konur, yüzü hafif yere dönük, ağzı aşağıda")
    c["boyun-ya-da-sirt-yaralanmasi-olabilirse"] = svg("BOYUN, SIRT",
                      ust() + cizgi(130, 170, 540, 170, "k") + uzuv([[(0, 96), (76, 134)]], 24, TEN) + uzuv([[(0, 244), (76, 206)]], 24, TEN)
                      + uzuv([[(-60, 68), (0, 96)]], 36, YARDIM) + uzuv([[(-60, 272), (0, 244)]], 36, YARDIM),
                      "Boyun ya da sırt yaralanması şüphesinde kıpırdatılmaz; kusarsa baş, boyun ve gövde tek parça çevrilir")
    c["bayilmada"] = svg("BAYILMADA",
                      zemin(Z) + yan_govde(60, Z, .9, ayak_yukari=True) + kutu(410, Z - 70, 110, 70, 6)
                      + ok(560, Z, 560, Z - 70, "ls", iki=True) + t(575, Z - 80, "30 cm", "end", "ts"),
                      "Bayılan kişi sırt üstü yatırılıp ayakları 30 cm kaldırılır")
    c["seker-hastasiysa"] = svg("ŞEKER HASTASIYSA",
                      seker_kup(80, 160, 1.4) + bardak(250, 250, 1.1) + saat(440, 130, 40) + t(440, 200, "15 dk", "middle", "tb"),
                      "Uyanık ve yutabilen şeker hastasına şeker ya da şekerli içecek verilir; 15 dakikada düzelmezse tekrarlanır")
    c["nobet-sara-geciriyorsa"] = svg("NÖBET",
                      zemin(Z) + kutu(16, Z - 26, 96, 26, 12, renk="#ffffff") + yatan_govde(60, Z - 12, .9) + "".join(f'<path class="titre" d="M{150 + i * 90} {Z - 92}l12 -14l12 14l12 -14l12 14"/>' for i in range(3))
                      + el(470, 150, 1.0) + yasak(474, 106, 68),
                      "Nöbette başın altına yumuşak bir şey konur; kişi tutulmaz, ağzına bir şey sokulmaz")
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      f'<g transform="translate(0 20) scale(.8)">{yan_yatis_ust()}</g>' + saat(480, 110, 40) + t(480, 190, "30 dk", "middle", "tb"),
                      "Yan yatış 30 dakikadan uzun sürerse öbür yana çevrilir")
    return c


def beton_blok(x, y, w, h):
    """beton blok; (x,y) sol üst"""
    return (kutu(x, y, w, h, 4, renk="#a9b3b9") + f'<rect x="{x + 3}" y="{y + h * .72}" width="{w - 6}" height="{h * .28 - 3}" fill="#8a969e"/>'
            + yol(f"M{x + w * .2} {y}l{h * .16} {h * .3}l{-h * .1} {h * .2}M{x + w * .68} {y + h * .2}l{h * .2} {h * .14}l0 {h * .2}", "ls")
            + uzuv([[(x + w, y + h * .3), (x + w + 20, y + h * .24)], [(x + w, y + h * .6), (x + w + 16, y + h * .64)]], 4, "#8a5a34"))


def ezik_sahne(Z=290, kalkik=False):
    """yerde yatan, bacakları beton blok altında kalan kişi"""
    g = zemin(Z) + yatan_govde(60, Z, .9)
    g += beton_blok(310, Z - 110 if kalkik else Z - 54, 150, 52)
    return g


def kalp_sekil(x, y, s=1.0):
    return yol(f"M{x} {y + 30 * s} C{x - 52 * s} {y - 2 * s} {x - 32 * s} {y - 38 * s} {x} {y - 14 * s} "
               f"C{x + 32 * s} {y - 38 * s} {x + 52 * s} {y - 2 * s} {x} {y + 30 * s} Z", "l f", KAN)


def bobrek(x, y, s=1.0):
    return yol(f"M{x} {y - 26 * s} C{x + 30 * s} {y - 30 * s} {x + 30 * s} {y + 30 * s} {x} {y + 26 * s} "
               f"C{x - 16 * s} {y + 22 * s} {x - 6 * s} {y + 6 * s} {x - 10 * s} {y} C{x - 6 * s} {y - 6 * s} {x - 16 * s} {y - 22 * s} {x} {y - 26 * s} Z", "l f", "#a8455a")


def idrar_bardak(x, y, renk, s=1.0):
    d = f"M{x - 28 * s} {y - 80 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 28 * s} {y - 80 * s}Z"
    return yol(d, "l f", "#f4fbff") + f'<path d="M{x - 25 * s} {y - 56 * s} L{x - 20 * s} {y} H{x + 20 * s} L{x + 25 * s} {y - 56 * s} Z" fill="{renk}"/>' + yol(d)


def ezilme():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · EZİLME",
                      ezik_sahne(Z),
                      "Ezilen kişinin ağrısı olmayabilir; yine de hastaneye ulaştırılır, ezilmeye turnike bağlanmaz")
    c["adim-1"] = svg("ADIM 1 · ÖNCE GÜVENLİK",
                      zemin(Z) + bina(60, Z, 160, 220, hasar=True) + kivilcim(300, 250, 1.4) + koku(380, 270, 3, 24, 110),
                      "Yıkılma, gaz kokusu ya da kopuk kablo varsa yaklaşılmaz")
    c["adim-2"] = svg("ADIM 2 · 112",
                      telefon(200, 280, 1.4, "112"),
                      "112 aranır; yer ve sıkışan kişi sayısı söylenir")
    c["adim-3"] = svg("ADIM 3 · NEFESİNE BAK",
                      zemin(Z) + bas_profil(170, Z, 1.0) + "".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ses") for i in range(3)),
                      "Bilincine ve nefesine bakılır; nefes yoksa kalp masajı")
    c["adim-4"] = svg("ADIM 4 · YÜKÜ KALDIR",
                      ezik_sahne(Z, kalkik=True) + ok(385, 170, 385, 100, "l") + ok(440, 170, 440, 100, "l"),
                      "Güvenliyse yük olabildiğince çabuk kaldırılır")
    c["adim-5"] = svg("ADIM 5 · KANAMAYA BASTIR",
                      kol(40, 250) + kan_yara(330, 222) + ped(285, 190, 90, 26) + bastiran_el(330, 188, 1.0),
                      "Kanayan yere temiz bezle bastırılır; turnike yalnızca durmayan, hayatı tehdit eden kanamada")
    c["adim-6"] = svg("ADIM 6 · KIPIRDATMA, ÖRT",
                      zemin(Z) + yatan_govde(60, Z, .9) + ortu(110, Z - 66, 190, 62) + egri_ok("M360 200 Q400 160 440 200", "l") + yasak(400, 190, 44),
                      "Ezilen kol ya da bacak kıpırdatılmaz, yaralı örtülüp sıcak tutulur")
    c["adim-7"] = svg("ADIM 7 · HASTANEYE",
                      zemin(Z) + kisi(150, Z, 1.2, giysi=YARALI) + ok(220, 190, 310, 190) + hastane(430, Z),
                      "Ezilen kişi iyi görünse de mutlaka hastaneye ulaştırılır")
    c["bilmen-gereken"] = svg("BİLMEN GEREKEN",
                      zemin(Z) + uzuv([[(-60, Z - 24), (150, Z - 24), (290, Z - 20)]], 34, PANTOLON) + uzuv([[(300, Z - 18), (306, Z - 44)]], 18, INK) + beton_blok(90, Z - 104, 130, 62)
                      + egri_ok("M240 170 Q300 70 390 76", "l") + egri_ok("M260 200 Q340 180 410 196", "l")
                      + kalp_sekil(460, 80, 1.7) + bobrek(480, 200, 1.6),
                      "Sıkışan kasta biriken zararlı maddeler yük kalkınca kana karışıp kalbi ve böbreği bozabilir")
    tek = beton_blok(30, 210, 170, 70) + kisi(250, 290, .9, "yan") + zemin(290, 20, 280)
    cok = (zemin(290, 320, 580) + beton_blok(340, 104, 220, 40)
           + "".join(kisi(x, 290, .9, "yukari") for x in (370, 450, 530)))
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      iki_panel(tek, cok),
                      "Tek başına kaldırılamayacak yük zorlanmaz, yardım çağrılır")
    return c


SOGUK_M = "#7cc4ee"


def titreme(x, y, h=120):
    """bedenin iki yanında titreme çizgileri; (x,y) göğüs ortası"""
    return "".join(f'<path class="titre" d="M{x + d} {y - 34} l{8} 14 l-8 14 l8 14 l-8 14 l8 14"/>' for d in (-62, 54))


def cikolata(x, y, w=80, h=46):
    return kutu(x, y, w, h, 5, renk="#7b4a2b") + "".join(cizgi(x + i, y, x + i, y + h, "ls") for i in range(20, w, 20)) + cizgi(x, y + h / 2, x + w, y + h / 2, "ls")


def koltuk_alti_kisi(x, y, s=1.0):
    """önden ayakta kişi, elleri koltuk altlarında (kollar göğüste çaprazlanmış)"""
    h = lambda v: y - v * s
    g = uzuv([[(x - 9 * s, h(62)), (x - 11 * s, h(5))], [(x + 9 * s, h(62)), (x + 11 * s, h(5))]], 14 * s, PANTOLON)
    g += uzuv([[(x - 9 * s, h(106)), (x - 8 * s, h(70)), (x + 8 * s, h(70)), (x + 9 * s, h(106))], [(x, h(106)), (x, h(72))]], 22 * s, YARALI)
    g += uzuv([[(x - 20 * s, h(110)), (x - 24 * s, h(90)), (x + 14 * s, h(98))]], 11 * s, YARALI) + uzuv([[(x + 20 * s, h(110)), (x + 24 * s, h(88)), (x - 14 * s, h(94))]], 11 * s, YARALI)
    return g + kafa(x, h(140), 18 * s)


def donuk_el(x, y, s=1.0, kabarcik=False):
    """parmak uçları donmuş (açık mavi) el; (x,y) bilek"""
    uc = "".join(f'<ellipse cx="{x + dx * s:.1f}" cy="{y - dy * s:.1f}" rx="{5.5 * s:.1f}" ry="{12 * s:.1f}" fill="#7cc4ee" transform="rotate({a} {x + dx * s:.1f} {y - dy * s:.1f})"/>'
                 for dx, dy, a in ((-21.6, 78, -6), (-3, 90, 0), (13.6, 86, 6), (31, 73, 18)))
    g = el(x, y, s, giysi=YARALI) + uc
    if kabarcik:
        g += "".join(f'<circle cx="{x + dx * s}" cy="{y - dy * s}" r="{6 * s}" fill="#ffe2c9" stroke="{INK}" stroke-width="2.5"/>' for dx, dy in ((-3, 62), (12, 58)))
    return g


def hipotermi():
    c = {}
    Z = 290
    tk, to, tkk, tb = ayakta_kisi(150, Z, 1.0)
    c["uyari"] = svg("UYARI · HİPOTERMİ",
                      zemin(Z) + tk + titreme(150, 160) + _kar_tanesi(60, 70, 18) + _kar_tanesi(250, 50, 14)
                      + alev(450, 250, 1.0) + yasak(450, 210, 64),
                      "Durmayan titreme, peltek konuşma ve uyku hali hipotermi belirtisidir; kişi yavaşça ısıtılır")
    c["adim-1"] = svg("ADIM 1 · 112",
                      telefon(200, 280, 1.4, "112") + _kar_tanesi(420, 140, 30),
                      "112 aranır")
    c["adim-2"] = svg("ADIM 2 · SOĞUKTAN ÇIKAR",
                      zemin(Z) + ruzgar(30, (90, 130), "") + yatan_govde(40, Z, .55) + ok(285, 200, 372, 200)
                      + ev(470, Z, 150, 130),
                      "Kişi içeri ya da rüzgâr almayan yere götürülür; çok üşümüşse yürütülmez, nazikçe taşınır")
    c["adim-3"] = svg("ADIM 3 · YERDEN AYIR",
                      zemin(Z) + ortu(50, Z - 22, 440, 22) + yatan_govde(80, Z - 22, .9),
                      "Kişinin altına battaniye, mont ya da karton serilerek soğuk zeminden ayrılır")
    c["adim-4"] = svg("ADIM 4 · ISLAK GİYSİYİ ÇIKAR",
                      tisort(150, 80, 1.1) + damlalar(110, 250) + damlalar(160, 262) + ok(260, 170, 340, 170) + tisort(450, 80, 1.1) + tik(450, 60)
                      + t(150, 320, "ıslak", "middle", "ts") + t(450, 320, "kuru", "middle", "ts"),
                      "Islak giysi nazikçe çıkarılır, kuru ve bol giysi giydirilir")
    c["adim-5"] = svg("ADIM 5 · BAŞI DAHİL ÖRT",
                      zemin(Z) + yatan_govde(80, Z, .9) + ortu(110, Z - 66, 330, 62) + bere(80, Z - 26, 25, -90),
                      "Battaniye ya da uyku tulumuyla sarılır, baş ve boyun da örtülür")
    c["adim-6"] = svg("ADIM 6 · ILIK, ŞEKERLİ",
                      bardak(170, 270, 1.4) + duman(150, 140, 3, 18, 50) + cikolata(320, 200, 110, 60),
                      "Tamamen uyanık ve yutabiliyorsa ılık, alkolsüz, şekerli içecek ve şekerli yiyecek verilir")
    c["adim-7"] = svg("ADIM 7 · UYANIK TUT",
                      zemin(Z) + yatan_govde(220, Z, .7) + ortu(250, Z - 52, 230, 50) + kisi(110, Z, 1.2)
                      + yol("M150 118l-14 24l44 -20", "l f") + kutu(130, 50, 150, 70, 26) + "".join(daire(170 + i * 35, 85, 8, "", INK) for i in range(3)),
                      "Yanında kalınır, konuşarak uyanık tutulur")
    c["bilinci-kapanirsa"] = svg("BİLİNCİ KAPANIRSA",
                      zemin(Z) + bas_profil(170, Z, 1.0) + f'<g opacity=".45">{"".join(yol(f"M{235 + i * 16} {Z - 130 - i * 4} q12 20 0 40", "ses") for i in range(2))}</g>',
                      "Bilinci kapanan kişinin nefesine dikkatle bakılır; yoksa kalp masajı yapılır, ölü sanılmaz")
    c["donmada-1"] = svg("DONMA 1 · SICAK, KURU YER",
                      _kar_tanesi(110, 150, 40) + ok(170, 150, 268, 150) + ev(390, 250, 180, 150),
                      "Sıcak ve kuru bir yere alınır, önce hipotermiye bakılır")
    c["donmada-2"] = svg("DONMA 2 · TAKILARI ÇIKAR",
                      donuk_el(160, 300, 1.6) + kutu(round(160 - 13 * 1.6, 1), round(300 - 66 * 1.6, 1), 32, 14, 4, renk=SARI_R) + ok(260, 170, 350, 130) + yuzuk(430, 110, 1.4),
                      "Yüzük, eldiven, ıslak çorap ve ayakkabı çıkarılır")
    c["donmada-3"] = svg("DONMA 3 · OVMA, KOLTUK ALTI",
                      zemin(Z) + koltuk_alti_kisi(150, Z, 1.4) + tik(150, 50)
                      + donuk_el(440, 260, 1.0) + yol("M380 160 l30 -10 l-30 -10 M500 160 l-30 -10 l30 -10", "l") + yasak(440, 160, 70),
                      "Donan yer ovulmaz; eller koltuk altına konarak kendiliğinden ısınması sağlanır")
    c["donmada-4"] = svg("DONMA 4 · ZORLA AÇMA",
                      donuk_el(170, 300, 1.6) + ok(300, 230, 300, 120, "l"),
                      "El ve ayak doğal duruşunda bırakılır, zorla açılmaz, mümkünse yukarı kaldırılır")
    c["donmada-5"] = svg("DONMA 5 · PATLATMA, ÖRT",
                      donuk_el(200, 300, 1.6, kabarcik=True) + "".join(kutu(200 + dx * 1.6, 300 - 70 * 1.6, 6, 30, 2, "ls") for dx in (-12, 8, 26))
                      + film(150, 170, 140, 130),
                      "Su toplamış yerler patlatılmaz, temiz kuru bezle örtülür, parmak aralarına bez konur")
    c["donmada-6"] = svg("DONMA 6 · YENİDEN DONMASIN",
                      el(180, 300, 1.6, giysi=YARALI) + film(120, 130, 130, 150) + _kar_tanesi(430, 160, 58) + yasak(430, 160, 86),
                      "Isınan bölge kullanılmaz, yeniden donmasın diye sarılı ve sıcak tutulur")
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      zemin(Z) + bebek(100, Z, 1.6) + ortu(130, Z - 78, 160, 74),
                      "Bebekte hipotermi: soğuk, gevşek, sessiz, emmiyor; vücut ısısıyla sarılarak ısıtılır")
    return c


def oturan(x, y, s=1.0, giysi=None):
    """yere oturmuş kişi, yandan (yüz sağa); (x,y) kalçanın yere değdiği nokta"""
    P = lambda dx, dy: (x + dx * s, y - dy * s)
    giysi = giysi or YARALI
    return (uzuv([[P(4, 10), P(62, 42), P(104, 7), P(116, 7)]], 16 * s, PANTOLON) + uzuv([[P(2, 18), P(6, 68)]], 32 * s, giysi)
            + kafa(*P(14, 106), 20 * s, yon=1) + hy_kol(P(8, 70), P(34, 44), P(68, 46), giysi=giysi, s=s))


def ciddi_kanama_kendine():
    c = {}
    K = lambda: kol(60, 230, 1.2)
    T = lambda: K() + kan_yara(400, 194) + turnike_bant(300, 166, 234, cubuk=False) + daire(300, 160, 10, "l f")
    c["uyari"] = svg("UYARI · KENDİ KANAMAN",
                     kol(30, 240, 1.0) + kan_yara(260, 214) + fiskirma(260, 205)
                     + telefon(500, 300, 1.0, "112"),
                     "Kanın fışkırıyor ya da durmuyorsa dakikalar içinde ölebilirsin; 112'yi ara, bastır")
    c["adim-1"] = svg("ADIM 1 · 112, HOPARLÖR",
                      zemin(300) + telefon(160, 296, 1.0, "112") + dalga(200, 230, 3),
                      "112 aranır, telefon hoparlörde yere bırakılır, eller bastırmaya kalır")
    c["adim-2"] = svg("ADIM 2 · OTUR",
                      zemin(290) + oturan(140, 290, 1.4) + ok(110, 60, 110, 120, "ls"),
                      "Düşmemek için yere oturulur ya da uzanılır")
    c["adim-3"] = svg("ADIM 3 · BASTIR",
                      K() + kan_yara(330, 192) + ped(285, 160, 90, 26) + bastiran_el(330, 158, 1.0, YARALI)
                      + ok(230, 40, 230, 120),
                      "Yaranın üstüne katlanmış tişört konup vücut ağırlığıyla bastırılıyor")
    c["adim-4"] = svg("ADIM 4 · DOLDUR",
                      K() + kan_yara(330, 186) + uzuv_yol("M330 76 q-22 26 0 54 t0 52", 20, "#ffffff") + ok(440, 70, 440, 140),
                      "Derin yaraya bez kanayan yere doğru itilip doldurulur, sonra üstüne bastırılır")
    c["adim-5"] = OZEL["kanama/adim-3"].replace(YARDIM, YARALI)      # kendi eli: gri kol
    c["adim-6"] = svg("ADIM 6 · TURNİKE",
                      K() + kan_yara(390, 194) + turnike_bant(300, 166, 234),
                      "Bastırmak yetmezse kola ya da bacağa turnike bağlanır; tehlikeli yerde önce turnike, sonra güvenli yere geçilir")
    c["adim-7"] = svg("ADIM 7 · SAATİ YAZ",
                      kagit_saat(110, 110) + saat(430, 160, 56, (0.1, -0.6), (0.05, 0.8)),
                      "Turnikenin bağlandığı saat kâğıda ya da tene yazılır, ekibe söylenir")
    c["kendine-turnike-1"] = svg("TURNİKE 1 · YER",
                      K() + kan_yara(390, 194) + f'<rect x="284" y="162" width="32" height="76" rx="6" fill="{SARI_R}" fill-opacity=".55" stroke="{INK}" stroke-width="5" stroke-dasharray="9 7"/>'
                      + ok(312, 270, 384, 270, "ls", iki=True) + t(348, 310, "5–7 cm", "middle"),
                      "Turnike yaranın 5–7 cm üstüne, eklem dışına; giysinin üstünden de bağlanabilir")
    c["kendine-turnike-2"] = svg("TURNİKE 2 · HAZIR TURNİKE",
                      K() + kan_yara(400, 194) + turnike_bant(300, 166, 234, cubuk=False)
                      + uzuv_yol("M302 164 Q306 118 392 92", 13, SARI_R) + uzuv([[(420, 84), (486, 58)]], 26, TEN) + uzuv([[(492, 56), (550, 34)]], 36, YARALI) + uzuv([[(396, 78), (404, 102)]], 24, TEN)
                      + ok(330, 60, 392, 34, "ls"),
                      "Hazır turnikenin halkası uzva geçirilip kayış sağlam elle sıkıca çekiliyor")
    c["kendine-turnike-3"] = svg("TURNİKE 3 · BEZDEN",
                      T() + cubuk(236, 148, 364, 148) + daire(300, 146, 12, "l f", SARI_R)
                      + t(140, 110, "en az 8–10 cm", "middle")
                      + ip("M500 20 q34 22 0 44 q-34 22 0 44", ODUN, 8) + yasak(500, 72, 60),
                      "Hazır turnike yoksa geniş, esnemeyen bez sarılıp düğümlenir, üstüne çubuk konur")
    c["kendine-turnike-4"] = svg("TURNİKE 4 · ÇEVİR",
                      T() + cubuk(236, 140, 364, 156) + daire(300, 146, 12, "l f", SARI_R) + egri_ok("M236 110 A70 38 0 0 1 366 116", "l"),
                      "Çubuk kanama durana kadar çevrilir, sonra dönmeyecek şekilde tutturulur")
    c["kendine-turnike-5"] = svg("TURNİKE 5 · İKİNCİSİ",
                      K() + kan_yara(420, 194) + turnike_bant(340, 166, 234, cubuk=False) + turnike_bant(290, 166, 234, cubuk=False)
                      + t(340, 152, "1", "middle", "tb") + t(290, 152, "2", "middle", "tb"),
                      "Kanama durmazsa ilk turnikenin hemen üstüne ikinci turnike bağlanır")
    c["beklerken"] = svg("BEKLERKEN",
                      zemin(290) + yatan_govde(60, 290, .95) + ortu(128, 224, 146, 62)
                      + turnike_bant(340, 252, 288, cubuk=False) + telefon(530, 280, .9, "112"),
                      "Kanama yavaşlayınca sarılır, üstü örtülür, kişi uzanıp kalkmadan bekler")
    return c


def sandalyeye_egilen(x, Z, s=1.0):
    """sandalye sırtına karnıyla eğilen kişi (sağa eğik); sandalye kişinin önünde"""
    k, o, kl, b = ayakta_kisi(x, Z, s, egim=78)
    sx = x + 39 * s                                                   # sandalye sırtı karnın ortasına değer
    g = sandalye(sx, Z, .92 * s) + k
    g += hy_kol(o, (o[0] + 34 * s, o[1] + 40 * s), (sx + 70 * s, Z - 70 * .92 * s), giysi=YARALI)   # eller oturağa dayanır
    return g, (sx, Z - 150 * .92 * s)


def oksuruk(x, y, s=1.0):
    """ağızdan çıkan öksürük çizgileri"""
    return "".join(f'<path d="M{x + 12 * s} {y + d * s} l{30 * s} {d * .6 * s}" stroke="{OK_RENK}" stroke-width="{8 * s:.0f}" stroke-linecap="round"/>' for d in (-16, 0, 16))


def hava_yolu_tikanmasi_kendine():
    c = {}
    Z = 300
    def egik(x=230, s=1.1):
        return sandalyeye_egilen(x, Z, s)
    k, o, kl, b = ayakta_kisi(170, Z, 1.1, egim=8)
    c["uyari"] = svg("UYARI · KENDİN BOĞULUYORSAN",
                     zemin(Z) + k + bogaz_eller(o, b, 1.1),
                     "Öksürebiliyorsan öksür; ses çıkmıyor, nefes alamıyorsan sandalye sırtına yüklen ya da yumrukla karnına bastır")
    k1, o1, _, b1 = ayakta_kisi(220, Z, 1.1, egim=20)
    c["adim-1"] = svg("ADIM 1 · ÖKSÜR",
                      zemin(Z) + k1 + oksuruk(b1[0] + 10, b1[1] + 4, 1.2) + hy_kol(o1, (o1[0] + 30, o1[1] + 40), (o1[0] + 50, o1[1] + 20), giysi=YARALI),
                      "Boğulan kişi güçlü öksürüyor")
    k2, o2, _, b2 = ayakta_kisi(170, Z, 1.0, egim=8)
    c["adim-2"] = svg("ADIM 2 · GÖSTER",
                      zemin(Z) + k2 + bogaz_eller(o2, b2) + kisi(470, Z, 1.0) + ok(230, 150, 400, 150, "ls") + dalga(110, 250, 2, yon=-1),
                      "Yakındaki birine gidilir, el boğaza götürülür, ses çıkmıyorsa bir yere vurularak dikkat çekilir")
    c["adim-3"] = svg("ADIM 3 · 112",
                      zemin(Z) + telefon(170, Z - 4, 1.2, "112") + dalga(220, Z - 80, 3),
                      "112 aranır, hoparlöre alınır; konuşulamıyorsa hat açık bırakılıp bastırmaya geçilir")
    g, sir = egik()
    c["adim-4"] = svg("ADIM 4 · SANDALYEYE EĞİL",
                      zemin(Z) + g,
                      "Sırtı yüksek sandalyenin üstüne eğilinir; kenar kaburgaların altına, göbeğin üstüne gelir")
    g, sir = egik()
    c["adim-5"] = svg("ADIM 5 · YÜKLEN",
                      zemin(Z) + g + ok(sir[0] - 30, sir[1] - 120, sir[0] - 30, sir[1] - 40) + ok(sir[0] - 60, sir[1] - 110, sir[0] - 60, sir[1] - 30),
                      "Üst karın sandalye sırtına hızlı ve sert, bütün ağırlıkla yüklenir")
    k6, o6, kl6, b6 = ayakta_kisi(220, Z, 1.15, egim=14)
    yx, yy = kl6[0] + 24, kl6[1] - 34
    c["adim-6"] = svg("ADIM 6 · YUMRUKLA BASTIR",
                      zemin(Z) + k6 + hy_kol(o6, (o6[0] + 18, o6[1] + 50), (yx - 4, yy), giysi=YARALI) + yumruk(yx, yy, 11)
                      + egri_ok(f"M{yx + 70} {yy + 30} Q{yx + 30} {yy + 20} {yx + 18} {yy - 20}", "l"),
                      "Yumruk göbeğin üstüne, kaburgaların altına konur, öbür elle kavranıp içeri ve yukarı bastırılır")
    g, sir = egik(170, 1.0)
    c["adim-7"] = svg("ADIM 7 · SÜRDÜR",
                      zemin(Z) + g + egri_ok("M420 40 A34 34 0 1 1 392 76", "l"),
                      "Cisim çıkana kadar tekrarlanır; çıktıktan sonra doktora görünülür")
    return c


def yanik_kendine():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · KENDİ YANIĞIN",
                      cizgi(W / 2, 30, W / 2, H - 50, "k")
                      + zemin(Z, 0, 280) + yatan(20, Z, 1.5) + alev(150, Z - 20, .75) + egri_ok("M70 130 Q140 80 214 130", "l")
                      + musluk(350, 70, 1.1) + saat(520, 110, 46, (0, -.6), (0, 1)) + t(480, 260, "20 dk", "middle", "tb"),
                      "Üstün tutuştuysa dur, yere yat, yuvarlan; yanığı 20 dakika serin akan suyla soğut")
    c["adim-1"] = svg("ADIM 1 · DUR, YAT, YUVARLAN",
                      zemin(Z) + yatan(110, Z, 1.9) + alev(330, Z - 20, .7) + alev(380, Z - 14, .5)
                      + egri_ok("M200 120 Q270 70 340 120", "l") + egri_ok("M340 160 Q270 200 200 160", "ls"),
                      "Üstü tutuşan kişi koşmaz; yere yatıp yuvarlanır, yüzünü elleriyle kapatır")
    k, ko, kk, kb = ayakta_kisi(170, Z, 1.0)
    c["adim-2"] = svg("ADIM 2 · NEFES",
                      zemin(Z) + k + duman(kb[0] + 32, kb[1] + 8, 3, 18, 60) + telefon(400, 286, 1.2, "112"),
                      "Yüz ya da dudaklar yandıysa, ses kısıldıysa ya da nefes zorsa hemen 112")
    c["adim-3"] = svg("ADIM 3 · 20 DAKİKA SOĞUT",
                      su_kol() + saat(510, 110, 42, (0, -.6), (0, 1)) + t(510, 190, "20 dk", "middle", "tb"),
                      "Yanık en az 20 dakika serin, yavaş akan suyun altında tutulur; ilk 3 saat içinde hâlâ işe yarar")
    c["adim-4"] = svg("ADIM 4 · TAKILARI ÇIKAR",
                      yuzuklu_el(140, 290, 1.6) + ok(220, 150, 300, 110) + yuzuk(370, 90, 1.3) + kol_saati(480, 140, 1.1),
                      "Yüzük, saat ve yapışmamış giysiler şişme başlamadan çıkarılır")
    c["adim-5"] = svg("ADIM 5 · STREÇ FİLM SER",
                      kol(40, 250) + yanik_iz(334, 224, 1.0) + film(270, 186, 140, 76),
                      "Soğuyan yanığın üstüne streç film serilir, etrafına sarılmaz")
    c["adim-6"] = svg("ADIM 6 · ÜŞÜME",
                      zemin(Z) + yatan(70, Z, 2.1) + ortu(118, Z - 60, 190, 56) + yanik_iz(368, Z - 20, .6) + musluk(282, 150, 1.0),
                      "Geniş yanıkta yalnızca yanık yer soğutulur; üşüyen kişi battaniye alır")
    c["adim-7"] = svg("ADIM 7 · KENDİN SÜRME",
                      zemin(Z) + araba(60, Z, 1.1) + yasak(180, Z - 60, 90)
                      + telefon(470, Z - 10, 1.0, "112"),
                      "Büyük, derin ya da yüzdeki yanıkta kişi kendisi araç kullanmaz; 112 aranır ya da biri götürür")
    c["kimyasal-bulastiysa-1"] = svg("KİMYASAL 1 · TOZU SİLKELE",
                      kol(40, 250) + "".join(daire(x, y, 7, "ls f", "#8e78b8") for x, y in ((290, 206), (314, 198), (340, 202), (364, 196), (326, 214), (420, 150), (452, 128), (440, 170)))
                      + egri_ok("M300 150 q40 -60 100 -50", "l"),
                      "Kuru toz kimyasal önce silkelenir, göze kaçırılmaz")
    c["kimyasal-bulastiysa-2"] = svg("KİMYASAL 2 · GİYSİYİ ÇIKAR",
                      tisort(170, 60, 1.4) + f'<ellipse cx="190" cy="190" rx="40" ry="26" fill="#8e78b8"/>' + ok(310, 160, 390, 160) + yuzuk(440, 160, 1.1) + kol_saati(530, 160, 1.0),
                      "Kimyasal bulaşmış giysiler ve takılar çıkarılır")
    c["kimyasal-bulastiysa-3"] = svg("KİMYASAL 3 · BOL SUYLA YIKA",
                      su_kol() + saat(510, 110, 42, (0, -.6), (.87, .5)) + t(510, 190, "15–20 dk", "middle", "tb"),
                      "Kimyasal değen bölge en az 15–20 dakika bol, yavaş akan suyla yıkanır")
    c["kimyasal-bulastiysa-4"] = svg("KİMYASAL 4 · ÖRT, 112",
                      kol(20, 250, .9) + yanik_iz(290, 226, .9) + film(230, 190, 130, 72) + telefon(500, 270, 1.0, "112"),
                      "Yanığın üstü örtülür ve 112 aranır")
    c["elektrik-carptiysa"] = svg("ELEKTRİK ÇARPTIYSA",
                      pano(170, 270, 1.1) + ok(10, 110, 10, 230) + cizgi(350, 60, 350, 290, "k") + telefon(470, 276, 1.4, "112"),
                      "Elektrik çarptıysa önce şalter kapatılır; iyi hissedilse de 112 aranır, yanık içeride derin olabilir")
    return c


def kirik_cikik_kendine():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · KENDİ KIRIĞIN",
                      uzuv([[(60, 200), (230, 170), (370, 236)]], 32, TEN) + uzuv([[(20, 206), (110, 191)]], 44, YARALI) + daire(388, 246, 22, "l f", TEN)
                      + egri_ok("M330 110 Q420 110 420 196", "l") + yasak(380, 166, 96),
                      "Kırık ya da çıkık yer düzeltilmez, yerine oturtulmaz; boyun, sırt ya da kalça yaralandıysa kıpırdanmaz")
    c["adim-1"] = svg("ADIM 1 · KANAMA",
                      kol(60, 230, 1.2) + kan_yara(330, 192) + ped(285, 160, 90, 26) + bastiran_el(330, 158, 1.0, YARALI),
                      "Kanayan yara varsa temiz bezle bastırılır")
    c["adim-2"] = svg("ADIM 2 · KIPIRDAMA",
                      zemin(Z) + yatan_govde(60, Z, .75) + telefon(540, Z - 10, .9, "112"),
                      "Boyun, sırt, kalça ya da uyluk yaralandıysa olduğun yerde kalınır, 112 aranır")
    c["adim-3"] = svg("ADIM 3 · TAKILARI ÇIKAR",
                      yuzuklu_el(140, 290, 1.6) + ok(220, 150, 300, 110) + yuzuk(370, 90, 1.3) + kol_saati(480, 140, 1.1),
                      "Yüzük, saat ve bilezik şişme başlamadan çıkarılır")
    c["adim-4"] = svg("ADIM 4 · KOL: ASKI",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85),
                      "Kırık kol havlu, eşarp ya da tişörtten askıya alınır, kullanılmaz")
    c["adim-5"] = svg("ADIM 5 · BACAK: BASMA",
                      bacaklar_ust() + dolgu(80, 178, 380, 24) + dolgu(30, 116, 460, 22),
                      "Kırık bacağa basılmaz, yük verilmez; çevresi giysi ya da battaniyeyle desteklenir")
    c["adim-6"] = svg("ADIM 6 · SOĞUK",
                      kol(40, 250) + buz(230, 160, .8) + film(214, 150, 110, 70) + saat(440, 60, 40, (0, -.6), (0, 1))
                      + t(440, 134, "en fazla 20 dk", "middle") + t(440, 166, "2–3 saatte bir", "middle"),
                      "Beze sarılı buz en fazla 20 dakika tutulur, 2–3 saatte bir tekrarlanabilir")
    c["adim-7"] = svg("ADIM 7 · KENDİN SÜRME",
                      zemin(Z) + araba(40, Z, 1.0) + yasak(150, Z - 56, 84)
                      + telefon(430, Z - 10, .9, "112"),
                      "Kişi kendisi araç kullanmaz; 112 aranır ya da biri götürür; bu arada yiyip içmez")
    c["kendine-aski-1"] = svg("ASKI 1 · ÜÇGEN KATLA",
                      kutu(40, 80, 190, 190, 6) + yol("M40 80 L230 270", "k") + ok(256, 175, 326, 175) + yol("M360 80L560 270H360Z", "l f", SARI_R),
                      "Havlu, eşarp ya da tişört üçgen katlanır")
    c["kendine-aski-2"] = svg("ASKI 2 · KOLU YASLA",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85),
                      "Yaralı kol dirsekten bükülüp göğse yaslanır")
    c["kendine-aski-3"] = svg("ASKI 3 · BOYUNDA DÜĞÜMLE",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85),
                      "Üçgen kolun altından geçirilip uçları boyunda düğümlenir; tek elle olmuyorsa yardım istenir")
    c["kendine-aski-4"] = svg("ASKI 4 · YOKSA DESTEKLE",
                      govde_on(300, 80, .85, sag_kol=False) + bukuk_kol(300, 80, .85) + uzuv([[(368, 124), (386, 214), (262, 226)]], 21, TEN) + uzuv([[(368, 124), (382, 196)]], 27, YARALI),
                      "Askı yapılamıyorsa yaralı kol gövdeye yaslanıp sağlam elle desteklenir")
    c["omzun-ciktiysa"] = svg("OMZUN ÇIKTIYSA",
                      govde_on(300, 80, .85) + bukuk_kol(300, 80, .85) + aski_ucgen(300, 80, .85),
                      "Çıkan omuz yerine takılmaya çalışılmaz; kol askıya alınır, buz tutulur, hastaneye gidilir")
    return c


def bayilma_kendine():
    c = {}
    Z = 290
    def bacak_yukari():
        return (zemin(Z) + yan_govde(60, Z, .9, ayak_yukari=True) + kutu(410, Z - 70, 110, 70, 6)
                + ok(560, Z, 560, Z - 70, "ls", iki=True) + t(575, Z - 80, "30 cm", "end", "ts"))
    c["uyari"] = svg("UYARI · BAŞIN DÖNÜYORSA",
                     bacak_yukari(),
                     "Başı dönen kişi hemen uzanıp bacaklarını kaldırır; uzanamıyorsa oturup başını dizlerinin arasına eğer")
    c["adim-1"] = svg("ADIM 1 · UZAN",
                      zemin(Z) + yatan_govde(80, Z, .9) + ok(300, 70, 300, 150, "ls"),
                      "Baş dönünce düşmeden hemen yere sırt üstü uzanılır, yakındakine söylenir")
    c["adim-2"] = svg("ADIM 2 · BACAKLARI KALDIR",
                      bacak_yukari(),
                      "Ayaklar sandalye ya da çantaya dayanıp yaklaşık 30 cm kaldırılır")
    c["adim-3"] = svg("ADIM 3 · OTUR, BAŞINI EĞ",
                      zemin(Z) + uzuv([[(200, Z - 24), (208, Z - 96), (270, Z - 128)]], 46, YARALI) + kafa(318, Z - 104, 29, yon=1, aci=70)
                      + uzuv([[(204, Z - 16), (296, Z - 72), (344, Z - 10), (362, Z - 10)]], 23, PANTOLON) + uzuv([[(266, Z - 122), (300, Z - 66), (350, Z - 40)]], 16, TEN) + uzuv([[(266, Z - 122), (290, Z - 80)]], 24, YARALI)
                      + egri_ok(f"M250 {Z - 190} Q340 {Z - 210} 376 {Z - 140}", "l"),
                      "Uzanılamıyorsa oturup baş öne, dizlerin arasına eğilir")
    k, o, kl, b = ayakta_kisi(180, Z, 1.1)
    c["adim-4"] = svg("ADIM 4 · KASLARINI SIK",
                      zemin(Z) + uzuv([[(kl[0] - 10, kl[1]), (kl[0] + 22, Z - 10), (kl[0] + 36, Z - 8)]], 19, PANTOLON) + uzuv([[(kl[0] + 10, kl[1]), (kl[0] - 22, Z - 10), (kl[0] - 8, Z - 8)]], 19, PANTOLON)
                      + uzuv([[(kl[0], kl[1] - 4), (o[0], o[1] + 4)]], 42, YARALI) + kafa(b[0], b[1], 23)
                      + "".join(hy_kol((o[0] + a * 18, o[1] + 4), (o[0] + a * 34, o[1] + 40), (o[0] + a * 36, o[1] + 72), giysi=YARALI) + yumruk(o[0] + a * 36, o[1] + 76, 10) for a in (-1, 1))
                      + "".join(f'<path class="titre" d="M{o[0] + a * 74} {o[1] + 50}l8 12l-8 12l8 12l-8 12"/>' for a in (-1, 1)),
                      "Yere inilemiyorsa bacaklar çaprazlanıp sıkılır, yumruklar sıkılır ya da parmak uçlarında yaylanılır")
    c["adim-5"] = svg("ADIM 5 · GEVŞET",
                      tisort(200, 90, 1.3) + yol("M174 92 l26 30 l26 -30", "ls") + egri_ok("M300 110 q40 -20 80 0", "l")
                      + kutu(120, 250, 160, 22, 4) + kutu(186, 246, 26, 30, 3, "ls"),
                      "Sıkan yaka ve kemer gevşetilir")
    c["adim-6"] = svg("ADIM 6 · SU VE ŞEKER",
                      bardak(120, 260, 1.1) + seker_kup(220, 200, 1.4) + saat(470, 130, 40) + t(470, 200, "15 dk", "middle", "tb"),
                      "Su içilir; şeker hastasıysa ya da uzun süredir yemediyse şeker ya da meyve suyu alınır, 15 dakikada düzelmezse tekrarlanır")
    c["adim-7"] = svg("ADIM 7 · YAVAŞ KALK",
                      zemin(Z) + yatan(20, Z, 1.0) + ok(196, Z - 60, 232, Z - 60, "ls") + oturan(276, Z, .9)
                      + ok(400, Z - 60, 436, Z - 60, "ls") + ayakta_kisi(510, Z, .95)[0],
                      "İyi hissedene kadar uzanılır, önce oturulur, sonra yavaşça kalkılır")
    c["bayildiysan"] = svg("BAYILDIYSAN",
                      zemin(Z) + oturan(110, Z, 1.2) + araba(380, Z, .8) + yasak(470, Z - 46, 70),
                      "Bayılan kişi hemen kalkmaz, doktora görünür, sebebi anlaşılana kadar araç kullanmaz")
    c["hamileysen"] = svg("HAMİLEYSEN",
                      yan_yatis_ust(20, 40) + f'<ellipse cx="262" cy="242" rx="52" ry="28" fill="{YARALI}" stroke="{INK}" stroke-width="6"/>' + t(300, 120, "28. haftadan sonra", "middle") + tik(300, 40, 1.4),
                      "Hamile kişi, özellikle 28. haftadan sonra, sırt üstü değil yan yatar")
    return c


def hipotermi_kendine():
    c = {}
    Z = 290
    tk, to, tkk, tb = ayakta_kisi(150, Z, 1.0)
    c["uyari"] = svg("UYARI · ÇOK ÜŞÜDÜYSEN",
                      zemin(Z) + tk + titreme(150, 160) + _kar_tanesi(60, 70, 18) + _kar_tanesi(250, 50, 14)
                      + ev(470, Z, 150, 130),
                      "Durmayan titreme, sakarlaşan eller ya da peltek konuşma varsa beklemeden sığınağa geçilir, 112 aranır")
    c["adim-1"] = svg("ADIM 1 · ARA, SÖYLE",
                      telefon(160, 280, 1.3, "112") + kisi(420, Z, 1.0) + dalga(330, 170, 2),
                      "112 aranır ya da yanındakine söylenir; üşüme düşünmeyi bozar")
    c["adim-2"] = svg("ADIM 2 · SIĞIN",
                      zemin(Z) + ruzgar(30, (60, 100), "") + kisi(150, Z, 1.0, giysi=YARALI) + ok(220, 200, 340, 200)
                      + ev(470, Z, 150, 130),
                      "Hemen içeri ya da kuru, rüzgâr almayan bir yere geçilir")
    c["adim-3"] = svg("ADIM 3 · KURULAN",
                      tisort(150, 80, 1.1) + damlalar(110, 250) + damlalar(160, 262) + ok(260, 170, 340, 170) + tisort(450, 80, 1.1) + tik(450, 60)
                      + t(150, 320, "ıslak", "middle", "ts") + t(450, 320, "kuru", "middle", "ts"),
                      "Islak giysiler çıkarılır, kuru ve bol giysiler giyilir")
    c["adim-4"] = svg("ADIM 4 · SARIN",
                      zemin(Z) + oturan(150, Z, 1.3) + yol(f"M108 {Z} Q112 {Z - 108} 160 {Z - 114} Q206 {Z - 110} 236 {Z - 80} Q290 {Z - 60} 306 {Z}Z", "l f", BATTANIYE) + bere(168, Z - 138, 26, 5),
                      "Battaniye ya da uyku tulumuna sarınılır, baş ve boyun örtülür")
    c["adim-5"] = svg("ADIM 5 · YERDEN AYRIL",
                      zemin(Z) + ortu(60, Z - 20, 300, 20) + oturan(150, Z - 20, 1.2),
                      "Altına battaniye, karton, dal ya da yaprak serilir, çıplak yere oturulmaz")
    c["adim-6"] = svg("ADIM 6 · İÇ VE YE",
                      bardak(170, 270, 1.4) + duman(150, 140, 3, 18, 50) + cikolata(320, 200, 110, 60),
                      "Ilık, alkolsüz, şekerli bir içecek içilir, şekerli bir şey yenir")
    c["adim-7"] = svg("ADIM 7 · UYANIK KAL",
                      cizgi(W / 2, 30, W / 2, H - 50, "k") + zemin(Z)
                      + kisi(150, Z, 1.15, "yukari", giysi=YARALI) + egri_ok("M84 110 q-24 36 0 76", "ls") + egri_ok("M216 110 q24 36 0 76", "ls")
                      + oturan(380, Z, 1.3) + yol(f"M338 {Z} Q342 {Z - 108} 390 {Z - 114} Q436 {Z - 110} 466 {Z - 80} Q520 {Z - 60} 536 {Z}Z", "l f", BATTANIYE),
                      "Hafif üşümede kollar, bacaklar oynatılır; çok üşüdüyse sarılı dinlenilir, uyanık kalınır")
    c["donmada-1"] = svg("DONMA 1 · SICAK, KURU YER",
                      _kar_tanesi(110, 150, 40) + ok(170, 150, 268, 150) + ev(390, 250, 180, 150),
                      "Sıcak ve kuru bir yere geçilir, önce bütün vücut ısıtılır")
    c["donmada-2"] = svg("DONMA 2 · TAKILARI ÇIKAR",
                      donuk_el(160, 300, 1.6) + kutu(round(160 - 13 * 1.6, 1), round(300 - 66 * 1.6, 1), 32, 14, 4, renk=SARI_R) + ok(260, 170, 350, 130) + yuzuk(430, 110, 1.4),
                      "Yüzük, eldiven, ıslak çorap ve ayakkabı çıkarılır")
    c["donmada-3"] = svg("DONMA 3 · OVMA, KOLTUK ALTI",
                      zemin(Z) + koltuk_alti_kisi(150, Z, 1.4) + tik(150, 50)
                      + donuk_el(440, 260, 1.0) + yol("M380 160 l30 -10 l-30 -10 M500 160 l-30 -10 l30 -10", "l") + yasak(440, 160, 70),
                      "Donan yer ovulmaz; eller koltuk altına sokulur, kendiliğinden ısınır")
    c["donmada-4"] = svg("DONMA 4 · PATLATMA, ÖRT",
                      donuk_el(200, 300, 1.6, kabarcik=True) + film(150, 170, 140, 130),
                      "Su toplamış yerler patlatılmaz, temiz kuru bezle örtülür")
    c["donmada-5"] = svg("DONMA 5 · YENİDEN DONMASIN",
                      el(180, 300, 1.6, giysi=YARALI) + film(120, 130, 130, 150) + _kar_tanesi(430, 160, 58) + yasak(430, 160, 86),
                      "Isınan yer sarılı tutulur; yeniden donacaksa çözülmeye çalışılmaz")
    return c

def kuvet(x, y, w=260, h=70):
    """soğuk su dolu küvet ya da leğen; (x,y) sol alt"""
    return (f'<rect x="{x + 4}" y="{y - h + 16}" width="{w - 8}" height="{h - 18}" rx="10" fill="{SU}" fill-opacity=".75"/>'
            + yol(f"M{x} {y - h} V{y - 12} Q{x} {y} {x + 14} {y} H{x + w - 14} Q{x + w} {y} {x + w} {y - 12} V{y - h}", "l"))


def soguk_paket(x, y, s=1.0):
    """beze sarılı buz: bezin içinde buz"""
    return kutu(x - 25 * s, y - 18 * s, 50 * s, 36 * s, 10 * s, renk="#fff") + kutu(round(x - 13 * s, 1), round(y - 10 * s, 1), round(26 * s, 1), round(20 * s, 1), 4, "ls f", "#8fd6f5")


def yelpaze(x, y, s=1.0):
    """el yelpazesi; (x,y) sap ucu"""
    return (uzuv([[(x, y), (x, y - 40 * s)]], 7 * s, ODUN) + yol(f"M{x} {y - 34 * s} L{x - 46 * s} {y - 90 * s} Q{x} {y - 124 * s} {x + 46 * s} {y - 90 * s} Z", "l f", SARI_R)
            + "".join(cizgi(x, y - 40 * s, x + dx * s, y - 100 * s, "ls") for dx in (-22, 0, 22)))


def sapka(x, y, s=1.0):
    """geniş kenarlı şapka; (x,y) kenar ortası"""
    return (yol(f"M{x - 32 * s} {y} Q{x - 30 * s} {y - 48 * s} {x} {y - 48 * s} Q{x + 30 * s} {y - 48 * s} {x + 32 * s} {y}Z", "l f", "#f1d38a")
            + yol(f"M{x - 32 * s} {y - 2 * s}V{y - 14 * s}Q{x} {y - 4 * s} {x + 32 * s} {y - 14 * s}V{y - 2 * s}Z", "ls f", KAN) + yol(f"M{x - 64 * s} {y} Q{x} {y + 18 * s} {x + 64 * s} {y} Q{x} {y - 10 * s} {x - 64 * s} {y} Z", "l f", "#f1d38a"))


def golge_agac(x, y, s=1.0):
    """altında gölge olan uzun gövdeli ağaç; (x,y) gövde dibi"""
    return (kutu(x - 10 * s, y - 160 * s, 20 * s, 160 * s, 3, renk=ODUN)
            + yol(f"M{x - 60 * s} {y - 140 * s}c{-44 * s} 0 {-44 * s} {-56 * s} {-6 * s} {-60 * s}c0 {-60 * s} {90 * s} {-70 * s} {104 * s} {-22 * s}c{56 * s} {-6 * s} {58 * s} {82 * s} {4 * s} {82 * s}z", "l f", YAPRAK))


def sicak_carpmasi():
    c = {}
    Z = 290
    c["uyari"] = svg("UYARI · SICAKTA ŞAŞKINLIK",
                     gunes(80, 80, 30) + sicak(160, 180) + zemin(Z) + yatan_govde(150, Z, .9),
                     "Sıcakta şaşkınlaşan, nöbet geçiren ya da bayılan kişi için 112 aranır ve hemen soğutulur; önce soğutulur, sonra taşınır")
    c["adim-1"] = svg("ADIM 1 · 112",
                      telefon(160, 280, 1.3, "112") + dalga(250, 170, 3) + gunes(470, 100, 26),
                      "112 aranır ya da aratılır")
    c["adim-2"] = svg("ADIM 2 · SERİNE AL",
                      gunes(90, 80, 28) + sicak(60, 250) + zemin(Z) + ok(160, 200, 250, 200)
                      + golge_agac(340, Z, 1.0) + yatan(370, Z, 1.2),
                      "Kişi gölgeye, serin ve havadar bir yere alınır")
    c["adim-3"] = svg("ADIM 3 · FAZLA GİYSİYİ ÇIKAR",
                      tisort(170, 90, 1.3) + ok(270, 170, 350, 130, "ls"),
                      "Ceket, çorap gibi fazla giysiler çıkarılır")
    c["adim-4"] = svg("ADIM 4 · SOĞUT",
                      cizgi(W / 2, 30, W / 2, H - 50, "k") + suda_kisi(10, Z, 260, 84)
                      + zemin(Z, 320, 600) + yatan(330, Z, 1.6) + ortu(352, Z - 42, 200, 38) + damlalar(400, Z - 110) + yelpaze(560, Z - 80, .9),
                      "Mümkünse boyundan aşağısı soğuk suya sokulur; yoksa ıslak çarşafa sarılır, su serpilir, yelpazelenir")
    c["adim-5"] = svg("ADIM 5 · BEZE SARILI BUZ",
                      zemin(Z) + yatan_govde(60, Z, 1.0) + soguk_paket(98, Z - 54, 1.0) + soguk_paket(160, Z - 70, 1.0),
                      "Beze sarılı buz ya da soğuk paket koltuk altlarına ve boyna konur, buz deriye doğrudan değmez")
    c["adim-6"] = svg("ADIM 6 · SÜRDÜR",
                      saat(130, 110, 50) + t(130, 206, "en az 15 dk", "middle", "tb")
                      + zemin(Z) + yatan(280, Z, 1.8) + ortu(306, Z - 46, 220, 42) + damlalar(370, Z - 110),
                      "En az 15 dakika ya da kişi kendine gelene kadar soğutulur; taşırken de soğutma sürer")
    c["adim-7"] = svg("ADIM 7 · AYIKSA İÇİR",
                      bardak(150, 270, 1.4) + tik(150, 90),
                      "Bilinci açık ve bulantısı yoksa su, maden suyu ya da sporcu içeceği içirilir")
    c["yatirirken"] = svg("YATIRIRKEN",
                      zemin(Z) + yan_govde(60, Z, .9, ayak_yukari=True) + kutu(410, Z - 70, 110, 70, 6),
                      "Bilinci açıksa sırt üstü yatırılıp bacakları yükseltilir; bilinci kapanırsa yan yatırılır")
    c["yardim-ederken"] = svg("YARDIM EDERKEN",
                      zemin(Z) + kisi(80, Z, 1.2) + suda_kisi(150, Z, 380, 96) + hy_kol((98, Z - 128), (130, Z - 96), (182, Z - 88)),
                      "Suya sokulan kişinin başı sudan yukarıda tutulur, yanından ayrılınmaz")
    return c


def sicak_carpmasi_kendine():
    c = {}
    Z = 290
    k = ayakta_kisi(150, Z, 1.0)[0]
    c["uyari"] = svg("UYARI · SICAKTA FENALAŞIRSAN",
                     gunes(60, 60, 24) + zemin(Z) + k + damlalar(110, 120, 2, 70),
                     "Sıcakta baş dönmesi, bulantı ya da kramp olursa iş bırakılıp serinlenir; kafa karışırsa 112 aranır")
    c["adim-1"] = svg("ADIM 1 · BIRAK, GÖLGEYE GEÇ",
                      gunes(70, 70, 26) + zemin(Z) + kisi(140, Z, 1.0, giysi=YARALI) + ok(200, 200, 300, 200)
                      + golge_agac(450, Z, 1.0) + oturan(470, Z, 1.0),
                      "İş bırakılır, gölgeye, serin bir yere geçilir")
    c["adim-2"] = svg("ADIM 2 · FAZLA GİYSİYİ ÇIKAR",
                      tisort(170, 90, 1.3) + ok(270, 170, 350, 130, "ls"),
                      "Ceket, çorap gibi fazla giysiler çıkarılır")
    c["adim-3"] = svg("ADIM 3 · İÇ",
                      bardak(150, 270, 1.4),
                      "Bulantı yoksa su, maden suyu ya da sporcu içeceği içilir")
    c["adim-4"] = svg("ADIM 4 · SERİN SU, YELPAZE",
                      zemin(Z) + oturan(120, Z, 1.4) + damlalar(110, 80, 3, 22) + yelpaze(260, Z - 90, .8),
                      "Yüze, boyna, kollara serin su serpilir ya da ıslak bez konur, yelpazelenir; olanak varsa serin duş alınır")
    c["adim-5"] = svg("ADIM 5 · BEZE SARILI BUZ",
                      zemin(Z) + oturan(120, Z, 1.4) + soguk_paket(150, Z - 118, .9) + soguk_paket(160, Z - 80, .9),
                      "Beze sarılı buz ya da soğuk paket boyna ve koltuk altına konur")
    c["adim-6"] = svg("ADIM 6 · UZAN, AYAKLARI KALDIR",
                      zemin(Z) + yan_govde(60, Z, .9, ayak_yukari=True) + kutu(410, Z - 70, 110, 70, 6),
                      "Sırt üstü uzanılır, ayaklar bir şeyin üstüne kaldırılır")
    c["adim-7"] = svg("ADIM 7 · DÜZELMEZSE 112",
                      saat(130, 120, 44) + t(130, 200, "30 dk", "middle", "tb") + telefon(420, 270, 1.2, "112"),
                      "30 dakikada düzelmezse ya da kafa karışırsa 112 aranır ya da yanındakine arattırılır")
    c["korunmak-icin"] = svg("KORUNMAK İÇİN",
                      bardak(80, 250, 1.4) + sapka(260, 210, 1.4) + gunes(480, 160, 40) + yasak(480, 160, 88) + t(480, 296, "11:00–15:00", "middle"),
                      "Bol su içilir, şapka ve açık renkli bol giysi giyilir, öğle saatlerinde güneşte kalınmaz")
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
    "ilk_yardim/ciddi-kanama-kendine": ciddi_kanama_kendine,
    "ilk_yardim/cpr-yetiskin": cpr_yetiskin,
    "ilk_yardim/cpr-cocuk-bebek": cpr_cocuk_bebek,
    "ilk_yardim/hava-yolu-tikanmasi": hava_yolu_tikanmasi,
    "ilk_yardim/hava-yolu-tikanmasi-kendine": hava_yolu_tikanmasi_kendine,
    "ilk_yardim/yanik": yanik,
    "ilk_yardim/yanik-kendine": yanik_kendine,
    "ilk_yardim/kirik-cikik": kirik_cikik,
    "ilk_yardim/kirik-cikik-kendine": kirik_cikik_kendine,
    "ilk_yardim/bilinc-kaybi": bilinc_kaybi,
    "ilk_yardim/bayilma-kendine": bayilma_kendine,
    "ilk_yardim/ezilme": ezilme,
    "ilk_yardim/hipotermi": hipotermi,
    "ilk_yardim/hipotermi-kendine": hipotermi_kendine,
    "ilk_yardim/sicak-carpmasi": sicak_carpmasi,
    "ilk_yardim/sicak-carpmasi-kendine": sicak_carpmasi_kendine,
}


# ================================================================== LİSTE İKONLARI
# Liste ekranındaki karolar için kartın ana temasını gösteren tek çizim (ikon.svg). Yazı yok.
IW, IH = 600, 420


def ikon(govde: str, aciklama: str) -> str:
    acik, koyu = ZEMIN_RENK[_KAT]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {IW} {IH}" role="img" aria-label="{aciklama}">'
            f"<title>{aciklama}</title>{STIL}{TANIM}"
            f'<rect width="{IW}" height="{IH}" fill="{acik}"/><circle cx="300" cy="210" r="190" fill="{koyu}"/>{govde}</svg>')


def _kar_tanesi(x, y, r):
    import math
    d = ""
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6
        c, s_ = math.cos(a), math.sin(a)
        d += f"M{x:.1f} {y:.1f}L{x + r * c:.1f} {y + r * s_:.1f}"
        for b in (a + .8, a - .8):
            d += f"M{x + r * .58 * c:.1f} {y + r * .58 * s_:.1f}l{r * .32 * math.cos(b):.1f} {r * .32 * math.sin(b):.1f}"
    k = max(5, r * .13)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{k + 7:.0f}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#bfe6fb" stroke-width="{k:.0f}" stroke-linecap="round"/>')


IKONLAR = {
    "hayatta_kalma/ates-yakma": lambda: ikon(
        '<rect class="l f" style="fill:#a06a3c" x="150" y="318" width="300" height="34" rx="17" transform="rotate(10 300 335)"/>'
        '<rect class="l f" style="fill:#a06a3c" x="150" y="318" width="300" height="34" rx="17" transform="rotate(-10 300 335)"/>'
        + alev(300, 320, 3.6), "Ateş"),
    "hayatta_kalma/su-aritma": lambda: ikon(
        tencere(300, 330, 2.1, kapak=False) + duman(225, 150, 3, 75, 110) + alev(240, 385, .7) + alev(300, 388, .8) + alev(360, 385, .7),
        "Kaynayan su"),
    "hayatta_kalma/deprem-aninda": lambda: ikon(
        zemin(340) + cok_kisi(330, 336, 2.4) + yol("M120 120 q-20 40 0 80 M90 100 q-30 60 0 120", "ls") + yol("M510 120 q20 40 0 80 M540 100 q30 60 0 120", "ls"),
        "Çök, kapan, tutun"),
    "hayatta_kalma/enkaz-altinda": lambda: ikon(
        '<rect class="l f" style="fill:#a7afb3" x="60" y="120" width="300" height="48" transform="rotate(-8 210 144)"/>'
        '<rect class="l f" style="fill:#b9c0c4" x="250" y="90" width="300" height="48" transform="rotate(12 400 114)"/>'
        '<rect class="l f" style="fill:#a7afb3" x="70" y="300" width="460" height="52"/>'
        + duduk(270, 245, 1.8) + dalga(370, 245, 3, 36),
        "Enkaz altında düdük"),
    "hayatta_kalma/gecici-barinak": lambda: ikon(
        zemin(350) + uzuv([[(150, 346), (150, 110)], [(450, 346), (450, 196)]], 14, ODUN) + yol("M150 116L450 196L540 350H270Z", "l f", BRANDA) + yol("M150 116L270 350", "ls"),
        "Brandadan geçici barınak"),
    "hayatta_kalma/soguk-isinma": lambda: ikon(
        _kar_tanesi(230, 210, 130)
        + kutu(440, 70, 50, 240, 25) + daire(465, 330, 40, "l f") + '<rect x="456" y="230" width="18" height="100" fill="#4db5e8"/>'
        + '<circle cx="465" cy="330" r="30" fill="#4db5e8"/>' + "".join(cizgi(490, y, 505, y, "ls") for y in (110, 150, 190, 230)),
        "Soğuk: kar tanesi ve termometre"),
    "hayatta_kalma/yon-bulma": lambda: ikon(
        daire(300, 215, 180, "l f", SARI_R) + daire(300, 220, 150, "l f")
        + yol("M300 90 L328 220 L300 350 L272 220 Z", "l") + '<path d="M300 90 L328 220 L272 220 Z" fill="#d31f35"/>'
        + "".join(cizgi(300 + 150 * a, 220 + 150 * b, 300 + 162 * a, 220 + 162 * b) for a, b in ((1, 0), (-1, 0))),
        "Pusula"),
    "hayatta_kalma/yardim-sinyali": lambda: ikon(
        fener(190, 230, 2.2) + '<path d="M300 185 L560 90 L560 370 L300 275 Z" fill="#fff3a8"/>'
        + yol("M300 185 L560 90 M300 275 L560 370", "ls") + t(450, 248, "SOS", "middle", "tb").replace('class="tb"', 'class="tb" style="font-size:64px"'),
        "Fenerle SOS işareti"),
    "hayatta_kalma/yiyecek-saklama": lambda: ikon(
        zemin(360) + konserve(130, 356, 1.7) + konserve(225, 356, 1.3) + sogutucu(290, 356, 250, 170, ic="dolu"),
        "Konserve ve buzlu soğutucu kap"),
    "hayatta_kalma/sel-aninda": lambda: ikon(
        zemin(330) + tepe(300, 700, 330, 170) + bina(40, 330, 150, 210) + sel_suyu(290, -100, 370, 120) + akinti(60, 340, 3) + kisi(480, 165, 1.0), "Sel: su yükselirken tepeye çıkan kişi"),
    "hayatta_kalma/orman-yangini": lambda: ikon(
        zemin(370) + "".join(agac(80 + i * 110, 370, 1.1) for i in range(5))
        + "".join(alev(90 + i * 105, 372, 1.6 + (i % 2) * .6) for i in range(5)) + duman(120, 160, 4, 110, 140), "Orman yangını"),
    "hayatta_kalma/tuvalet-hijyen": lambda: ikon(
        sabun(170, 330, 2) + el(370, 380, 1.5) + el(490, 380, 1.5, ayna=True)
        + musluk(330, 78, 1.1), "Sabunla el yıkama"),
    "hayatta_kalma/kene-yilan-akrep": lambda: ikon(
        kene(110, 190, 1.8) + akrep(470, 210, 1.4) + yilan(60, 380, 1.4), "Kene, akrep ve yılan"),
    "hayatta_kalma/karbonmonoksit": lambda: ikon(
        zemin(370) + cadir_kesit(300, 370, 460, 300) + mangal(300, 368, 1.5) + co_bulut(300, 200, 1.3),
        "Çadırda mangal ve karbonmonoksit bulutu"),
    "hayatta_kalma/afet-cantasi": lambda: ikon(canta(230, 380, 2.3) + duduk(470, 180, 1.1) + fener(480, 330, 1.1), "Afet çantası: çanta, düdük, fener"),
    "tamir/gaz-kokusu": lambda: ikon(
        boru_vana(300, 300, 2.3, kapali=True, uzun=120) + koku(110, 250, 2, 36, 170) + koku(440, 250, 2, 36, 170),
        "Gaz vanası kapalı, gaz kokusu"),
    "tamir/elektrik-salter": lambda: ikon(
        pano(250, 360, 1.5) + simsek(500, 70, 1.4), "Sigorta kutusu ve elektrik işareti"),
    "tamir/su-borusu": lambda: ikon(
        patlak_boru(300, 200, 1.7, uzun=170), "Patlayan su borusu"),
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
    "tamir/hasarli-bina": lambda: ikon(zemin(380) + f'<g transform="rotate(6 220 380)">{bina(140, 380, 160, 280, hasar=True)}</g>' + yasak(236, 240, 150) + kisi(490, 380, 1.3), "Hasarlı bina: girme"),
    "ilk_yardim/ciddi-kanama": lambda: ikon(kol(40, 280, 1.35) + kan_yara(400, 246, 1.3) + turnike_bant(300, 208, 286), "Kolda kanama ve turnike"),
    "ilk_yardim/ciddi-kanama-kendine": lambda: ikon(kol(20, 320, 1.15) + kan_yara(330, 286, 1.2) + ped(280, 254, 100, 26) + bastiran_el(330, 252, 1.0, giysi=YARALI) + telefon(500, 170, 1.15, "112"), "Kendi kolundaki yaraya bastırıp 112'yi arayan el"),
    "ilk_yardim/cpr-yetiskin": lambda: ikon(zemin(360) + basan(160, 295, 360, 1.2) + yatan_govde(52, 360, 1.2) + kutu(141, 283, 38, 14, 4, "l f"), "Kalp masajı"),
    "ilk_yardim/cpr-cocuk-bebek": lambda: ikon(zemin(330) + bebek(150, 330, 2.6) + iki_parmak(301, 242, 1.4), "Bebeğe kalp masajı"),
    "ilk_yardim/hava-yolu-tikanmasi": lambda: ikon(zemin(330) + (lambda k: k[0] + bogaz_eller(k[1], k[3], 1.3))(ayakta_kisi(300, 330, 1.3, egim=14)), "Boğulma: eller boğazda"),
    "ilk_yardim/hava-yolu-tikanmasi-kendine": lambda: ikon(zemin(360) + sandalyeye_egilen(250, 360, 1.5)[0] + ok(250, 60, 250, 160), "Karnını sandalye sırtına yükleyen kişi"),
    "ilk_yardim/yanik": lambda: ikon(kol(-40, 300, 1.3) + yanik_iz(380, 268, 1.6) + musluk(300, 90, 1.4), "Yanık kol musluk altında"),
    "ilk_yardim/yanik-kendine": lambda: ikon(zemin(360) + yatan(60, 360, 2.2) + alev(330, 340, .8) + egri_ok("M150 200 Q250 130 350 200", "l") + egri_ok("M350 250 Q250 310 150 250", "ls"), "Yerde yuvarlanarak alevi söndüren kişi"),
    "ilk_yardim/kirik-cikik": lambda: ikon(govde_on(300, 80, 1.1) + bukuk_kol(300, 80, 1.1) + aski_ucgen(300, 80, 1.1), "Kol askısı"),
    "ilk_yardim/kirik-cikik-kendine": lambda: ikon(govde_on(300, 100, 1.0) + bukuk_kol(300, 100, 1.0) + aski_ucgen(300, 100, 1.0), "Kolunu askıya almış kişi"),
    "ilk_yardim/bilinc-kaybi": lambda: ikon(f'<g transform="translate(20 40) scale(1.0)">{yan_yatis_ust()}</g>', "Yan yatış pozisyonu"),
    "ilk_yardim/bayilma-kendine": lambda: ikon(zemin(340) + yan_govde(50, 340, 1.0, ayak_yukari=True) + kutu(410, 260, 120, 80, 6), "Uzanıp bacaklarını kaldıran kişi"),
    "ilk_yardim/ezilme": lambda: ikon(zemin(320) + yatan_govde(30, 320, 1.25) + beton_blok(366, 234, 200, 84), "Beton altında kalan bacak"),
    "ilk_yardim/hipotermi": lambda: ikon(zemin(330) + ayakta_kisi(300, 340, 1.25)[0] + titreme(300, 160, 150) + _kar_tanesi(120, 80, 30) + _kar_tanesi(480, 110, 24), "Soğukta titreyen kişi"),
    "ilk_yardim/hipotermi-kendine": lambda: ikon(zemin(330) + koltuk_alti_kisi(300, 330, 1.6) + titreme(300, 190, 150) + _kar_tanesi(120, 80, 30) + _kar_tanesi(480, 110, 24), "Ellerini koltuk altına sokup titreyen kişi"),
    "ilk_yardim/sicak-carpmasi": lambda: ikon(gunes(110, 90, 40) + sicak(100, 240) + zemin(330) + yatan_govde(130, 330, .95) + ortu(170, 262, 220, 50) + damlalar(260, 180, 3, 30), "Güneşte fenalaşan kişi ıslak örtüyle soğutuluyor"),
    "ilk_yardim/sicak-carpmasi-kendine": lambda: ikon(gunes(480, 80, 40) + zemin(330) + golge_agac(200, 330, 1.3) + oturan(230, 330, 1.4) + damlalar(285, 150, 2, 24), "Gölgede oturup serinleyen kişi"),
}

def main():
    toplam = 0
    global _KAT
    for kimlik, uret in KARTLAR.items():
        kat, ad = kimlik.split("/")
        _KAT = kat
        klasor = KOK / kat / "gorseller" / ad
        klasor.mkdir(parents=True, exist_ok=True)
        for eski in klasor.glob("*.svg"):
            eski.unlink()
        for anahtar, icerik in uret().items():
            olcek, dx, dy = KADRAJ.get(f"{kimlik}/{anahtar}", (1, 0, UST))
            icerik = icerik.replace(KADRAJ_YERI, f"translate({dx} {dy}) scale({olcek})")
            (klasor / f"{anahtar}.svg").write_text(icerik, encoding="utf-8")
            toplam += 1
        if kimlik in IKONLAR:
            (klasor / "ikon.svg").write_text(IKONLAR[kimlik](), encoding="utf-8")
            toplam += 1
    print(f"{toplam} çizim yazıldı")


if __name__ == "__main__":
    main()
