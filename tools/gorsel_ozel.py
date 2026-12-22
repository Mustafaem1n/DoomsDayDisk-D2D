"""Elle dizilmiş büyük sahneler (gorsel_uret.py kullanır): turnike, bastırma, su süzme ve kaynatma, gaz vanası.

Aynı çizim dili: dolu renk, kalın kontur, tek odak; mavi ok = hareket, kırmızı = yasak, yeşil tik = doğru.
S sözlüğü: {"konu/anahtar": svg}. Kendi kadrajını kendisi kurar, kadraj.json'a girmez.
"""
INK="#14212b"; TEN="#eeb084"; TEN2="#d98f60"; KAN="#d31f35"; KAN2="#a51226"; BEYAZ="#ffffff"; GRI="#dfe6ea"
OK_="#1457d9"; YARDIM="#12806f"; YARDIM2="#0c6256"; YARALI="#8fa1b3"; YARALI2="#6f8296"; SARI="#ffb703"; SU="#4db5e8"; SU2="#2a93cc"; YESIL="#1b9e4b"
ZEM={"ilk":("#ffe0d6","#ffc9ba"),"hay":("#cdebdf","#a9dbc8"),"tam":("#ffe9a6","#ffd763"),"uy":("#ffc4b8","#ffab9b")}
W,H=600,420
CSS=f"""<style>
.c{{stroke:{INK};stroke-width:7;stroke-linejoin:round;stroke-linecap:round}}
.i{{stroke:{INK};stroke-width:4.5;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.y{{font:900 40px system-ui,-apple-system,"Segoe UI",sans-serif;fill:{INK}}}
.bas{{animation:bas 1.5s ease-in-out infinite}}@keyframes bas{{0%,100%{{transform:translateY(-9px)}}45%,65%{{transform:translateY(0)}}}}
.in{{animation:in 2.4s ease-in-out infinite}}@keyframes in{{0%,15%{{transform:translateY(-26px)}}55%,100%{{transform:translateY(0)}}}}
.kay{{animation:kay 1.5s ease-in infinite}}@keyframes kay{{0%{{transform:translateY(24px);opacity:0}}40%{{opacity:1}}100%{{transform:translateY(-34px);opacity:0}}}}
.tit{{animation:tit .5s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}}@keyframes tit{{to{{transform:scale(1.06,.93)}}}}
.vana{{animation:vana 3.2s ease-in-out infinite;transform-origin:300px 262px}}@keyframes vana{{0%,18%{{transform:rotate(90deg)}}50%,100%{{transform:rotate(0)}}}}
.don{{animation:don 2.6s ease-in-out infinite;transform-origin:212px 206px}}@keyframes don{{0%{{transform:rotate(-38deg)}}60%,100%{{transform:rotate(0)}}}}
.son{{animation:son 3.2s ease-in-out infinite}}@keyframes son{{0%,45%{{opacity:0}}56%,100%{{opacity:1}}}}
.nab{{animation:nab 1.4s ease-out infinite}}@keyframes nab{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""
def svg(z,g,ad,daire=(300,215,190)):
    a,b=ZEM[z]; x,y,r=daire
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{ad}"><title>{ad}</title>{CSS}'
            f'<rect width="{W}" height="{H}" fill="{a}"/><circle cx="{x}" cy="{y}" r="{r}" fill="{b}"/>{g}</svg>')
def p(d,f,c="c",x=""): return f'<path class="{c}" d="{d}" fill="{f}" {x}/>'
def cz(d): return f'<path class="i" d="{d}"/>'
def uz(d,w,f):
    s='fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return f'<path d="{d}" {s} stroke="{INK}" stroke-width="{w+13}"/><path d="{d}" {s} stroke="{f}" stroke-width="{w}"/>'
def r(x,y,w,h,rx,f,c="c",e=""): return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" {e}/>'
def o(x,y,q,f,c="c"): return f'<circle class="{c}" cx="{x}" cy="{y}" r="{q}" fill="{f}"/>'
def y(x,yy,s,b=40,f=INK,a="middle"): return f'<text class="y" x="{x}" y="{yy}" text-anchor="{a}" style="font-size:{b}px;fill:{f}">{s}</text>'
def g(s,c="",t=""): return f'<g{f" class={chr(34)}{c}{chr(34)}" if c else ""}{f" transform={chr(34)}{t}{chr(34)}" if t else ""}>{s}</g>'
def okk(x,yy,boy=90,aci=0,s=1.0):
    """kalın hareket oku; ucu (x,yy), aci=0 aşağı"""
    d=f"M0 0L-34 -38H-14V-{boy}H14V-38H34Z"
    return f'<g transform="translate({x} {yy}) rotate({aci}) scale({s})"><path d="{d}" fill="{OK_}" stroke="#fff" stroke-width="9" stroke-linejoin="round" paint-order="stroke"/></g>'
def yay_ok(d,uc,aci):
    return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="27" stroke-linecap="round"/><g transform="translate({uc[0]} {uc[1]}) rotate({aci})"><path d="M0 0L-32 -38H32Z" fill="{OK_}" stroke="#fff" stroke-width="16" stroke-linejoin="round" paint-order="stroke"/></g>'
            f'<path d="{d}" fill="none" stroke="{OK_}" stroke-width="17" stroke-linecap="round"/><g transform="translate({uc[0]} {uc[1]}) rotate({aci})"><path d="M0 0L-32 -38H32Z" fill="{OK_}"/></g>')
def tik(x,yy,q=36): return o(x,yy,q,YESIL)+f'<path d="M{x-q*.45} {yy+q*.03}l{q*.32} {q*.34}l{q*.6} -{q*.68}" fill="none" stroke="#fff" stroke-width="{q*.25}" stroke-linecap="round" stroke-linejoin="round"/>'
def yasak(x,yy,q):
    k=q*.707; l=f'<circle cx="{x}" cy="{yy}" r="{q}"/><path d="M{x-k} {yy-k}L{x+k} {yy+k}"/>'
    return f'<g fill="none" stroke="#fff" stroke-width="34">{l}</g><g fill="none" stroke="{KAN}" stroke-width="22">{l}</g>'

# ---- vücut
KOL="M70 252C190 246 320 258 400 268C425 268 432 262 440 256C456 236 494 232 504 246C510 258 494 266 486 270C520 270 566 276 562 298C560 314 548 318 540 320C524 336 440 338 400 332C310 346 190 352 70 348Z"
def kol(): 
    return (f'<clipPath id="k"><path d="{KOL}"/></clipPath>'+p(KOL,TEN)+f'<g clip-path="url(#k)"><path d="M60 322C190 326 320 320 400 308C460 312 520 312 570 304V370H60Z" fill="{TEN2}"/></g>'
            +f'<path d="{KOL}" fill="none" class="c"/>'+cz("M486 270C474 274 462 275 452 274M560 296C540 299 520 298 504 296M540 319C524 320 510 319 498 316")
            +p("M-20 236H96C108 266 108 334 96 364H-20Z",YARALI)+cz("M74 240C84 270 84 330 74 360"))
def yara(x,yy=258):
    return p(f"M{x-44} {yy}C{x-20} {yy-14} {x+24} {yy-12} {x+44} {yy+3}C{x+46} {yy+20} {x+36} {yy+42} {x+30} {yy+34}C{x+24} {yy+20} {x+18} {yy+22} {x+14} {yy+36}C{x+12} {yy+74} {x} {yy+76} {x-3} {yy+54}C{x-6} {yy+26} {x-14} {yy+22} {x-20} {yy+34}C{x-26} {yy+46} {x-38} {yy+34} {x-44} {yy}Z",KAN,"","")+f'<path d="M{x-24} {yy+4}C{x-8} {yy-2} {x+10} {yy-2} {x+24} {yy+6}" stroke="{KAN2}" stroke-width="7" stroke-linecap="round" fill="none"/>'
def ped(x,yy,w=150,h=38,kan=0):
    s=r(x,yy,w,h,10,BEYAZ)
    if kan: s+=f'<path d="M{x+16} {yy+h-5}C{x+18} {yy+4} {x+50} {yy+9} {x+66} {yy+7}C{x+96} {yy+2} {x+w-14} {yy+8} {x+w-16} {yy+h-5}Z" fill="{KAN}"/>'
    return s+(cz(f"M{x+16} {yy+h/2}H{x+w-16}") if not kan else "")
def kol_ust(d,sleeve,el): return uz(d,42,TEN)+uz(sleeve,54,YARDIM)+el
def iki_el(x,yy):
    """üst üste iki el, (x,yy) avuç altı ortası"""
    a=uz(f"M{x+62} {yy-24}L{x+118} {yy-120}",38,TEN)+uz(f"M{x+120} {yy-124}L{x+190} {yy-250}",52,YARDIM)+uz(f"M{x-62} {yy-22}C{x-20} {yy-20} {x+20} {yy-22} {x+60} {yy-26}",32,TEN)
    b=uz(f"M{x-64} {yy-58}L{x-118} {yy-134}",38,TEN)+uz(f"M{x-122} {yy-138}L{x-192} {yy-250}",52,YARDIM)+uz(f"M{x+58} {yy-54}C{x+20} {yy-62} {x-20} {yy-64} {x-62} {yy-58}",32,TEN)
    return a+cz(f"M{x-72} {yy-20}H{x-44}")+b+cz(f"M{x+66} {yy-53}L{x+36} {yy-57}M{x-14} {yy-62}C{x-22} {yy-50} {x-34} {yy-48} {x-44} {yy-50}")
def kafa(x,yy,q,sac,yuz=""): 
    return o(x,yy,q,TEN)+yuz

S={}
S["kanama/uyari"]=svg("uy",
    "".join(f'<path d="{d}" fill="none" stroke="{KAN}" stroke-width="{w}" stroke-linecap="round"/>' for d,w in(("M280 262C276 190 250 120 196 92",20),("M286 262C290 170 300 110 316 62",24),("M294 262C306 190 350 130 404 116",20)))
    +"".join(f'<path d="M{x} {yy}c{q} {q*1.3} {q*.9} {q*2.2} 0 {q*2.2}s-{q} -{q*.9} 0 -{q*2.2}z" fill="{KAN}"/>' for x,yy,q in((160,104,15),(120,150,12),(330,14,14),(444,128,16),(478,180,12),(236,40,11)))
    +kol()+yara(286),"Koldan kan fışkırıyor")
S["kanama/adim-1"]=svg("ilk",
    uz("M318 440L312 330",96,TEN)+uz("M330 470L326 412",116,YARDIM)
    +g(r(206,48,184,300,30,INK)+r(221,72,154,234,12,"#0e7a3a","")+y(298,170,"112",76,"#fff")+o(298,246,34,"#fff","")
       +f'<path d="M282 234c0 -9 11 -10 13 -4l2 8c0 4 -6 5 -4 9c3 7 7 10 12 13c4 1 5 -5 9 -4l8 3c5 3 3 13 -5 13c-19 0 -35 -19 -35 -38z" fill="#0e7a3a"/>',"","rotate(-6 298 200)")
    +"".join(uz(f"M{404+i*2} {168+i*40}L{366+i*3} {174+i*40}",26,TEN) for i in range(4))+uz("M196 330C186 300 190 270 206 244",32,TEN)
    +"".join(f'<path class="nab" style="animation-delay:{i*.2}s" d="M{452+i*32} {78-i*14}q{26+i*6} {40+i*14} 0 {80+i*28}" fill="none" stroke="{OK_}" stroke-width="13" stroke-linecap="round"/>' for i in range(3)),
    "Elde telefon, 112 aranıyor, hoparlör açık")
S["kanama/adim-2"]=svg("ilk",kol()+yara(290)+ped(212,226)+g(iki_el(287,222),"bas")+okk(75,200,96)+okk(520,200,96),"İki el, yaranın üstündeki beze bastırıyor")
S["kanama/adim-3"]=svg("ilk",kol()+yara(290)+ped(212,228,150,38,1)+g(ped(208,172,158,40)+uz("M352 158L430 70",38,TEN)+uz("M434 64L520 -30",52,YARDIM)+uz("M352 166C330 158 306 160 288 172",32,TEN)+cz("M286 176L312 166"),"in")+okk(120,206,96)+tik(530,196,34),"Kanlı bez yerinde duruyor, üstüne ikinci bez konuyor")
S["kanama/adim-4"]=svg("ilk",kol()
    +p("M196 238C240 234 330 240 372 248L370 350C320 354 240 358 196 356Z",BEYAZ)+cz("M232 238L214 354M272 240L252 356M312 243L292 354M350 247L332 352")
    +f'<path d="M366 262C400 240 420 200 424 150" fill="none" stroke="{INK}" stroke-width="47"/><path d="M362 266C400 240 420 200 424 146" fill="none" stroke="#fff" stroke-width="34"/>'
    +o(410,128,46,BEYAZ)+f'<path class="i" d="M410 128m-8 0a8 8 0 1 1 16 0a18 18 0 1 1 -34 0a27 27 0 1 1 52 6"/>'
    +uz("M462 118L520 40",38,TEN)+uz("M524 34L580 -40",52,YARDIM)+uz("M458 128C452 142 446 152 436 160",28,TEN)
    +yay_ok("M330 96C262 44 178 66 150 150",(142,206),6),"Bez sargı ile sıkıca sarılıyor")
S["kanama/adim-5"]=svg("ilk",kol()+yara(392,262)
    +p("M186 238C200 234 226 234 240 238C248 276 248 322 240 360C226 364 200 364 186 360C178 322 178 276 186 238Z",SARI)+cz("M202 244C196 280 196 320 202 354")
    +g(r(122,192,180,26,13,"#8a5a34")+o(212,206,19,SARI),"don")
    +yay_ok("M128 132C160 64 262 58 296 128",(306,176),-10)
    +f'<path d="M246 388H348M246 374V402M348 374V402" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
    +r(370,362,176,50,25,INK,"")+y(458,400,"5–7 cm",36,"#fff"),"Turnike, yaranın gövdeye yakın tarafında 5–7 cm uzağa bağlı; çubuk çevriliyor",(270,215,190))
S["kanama/adim-6"]=svg("ilk",
    g(r(120,52,270,306,16,BEYAZ)+r(202,34,106,40,12,SARI)+y(255,146,"TURNİKE",38)+y(255,250,"14:05",88,KAN)+cz("M160 296H350M160 326H290"),"","rotate(-4 255 210)")
    +uz("M470 330L546 420",44,TEN)+uz("M552 426L620 500",58,YARDIM)
    +g(r(0,-15,150,30,8,OK_)+p("M0 -15L-34 0L0 15Z","#ffe2b8"),"","translate(376 268) rotate(-28)")
    +uz("M470 318C446 300 430 282 436 258",30,TEN)+uz("M478 300C476 276 470 262 458 250",26,TEN),"Kâğıda turnikenin bağlandığı saat yazılıyor",(280,215,190))
S["kanama/adim-7"]=svg("ilk",
    f'<rect y="352" width="600" height="68" fill="#f3ab98"/><path d="M0 352H600" class="c"/>'
    # yaralı: başı solda, sırtüstü; kolu battaniyenin üstünde, turnike açıkta
    +uz("M520 326L556 326",34,INK)+uz("M548 330L552 292",26,INK)
    +uz("M150 306L300 310",62,YARALI)
    +o(86,298,38,TEN)+p("M52 316C40 284 56 256 92 258C78 270 70 286 70 304C66 312 60 316 52 316Z",INK)+cz("M92 280q8 -6 14 0M118 298l4 6M108 316q-8 4 -14 0")
    +p("M196 268C260 244 420 262 528 284C540 300 540 340 532 349H186C178 320 180 290 196 268Z","#f2c14e")+cz("M206 300C300 282 420 296 530 314M196 326C300 314 420 322 532 334")
    +uz("M166 292C200 272 250 262 300 262",30,TEN)+uz("M160 296L186 282",40,YARALI)
    +r(214,244,24,48,6,"#fff")+r(196,234,60,14,7,"#8a5a34")
    +f'<path d="M270 254q14 -6 26 0l-4 16q-10 4 -18 0z" fill="{KAN}"/>'
    # yardım eden: arkada diz çökmüş
    ,"Yaralının üstü örtülü, kanayan kol ve turnike açıkta; yanında bekleyen kişi",(300,190,170))
# yardım eden figürü yaralının arkasına çizilir
yardimci=(uz("M420 250L392 160",78,YARDIM)+uz("M384 88L384 100",30,TEN)+o(378,66,40,TEN)+p("M344 58C340 20 378 8 402 22C426 32 424 74 410 88C410 66 398 52 376 48C364 56 354 60 344 58Z","#5b3420")+cz("M352 70v8M346 92q8 5 16 1"))
yk=(uz("M396 150C364 196 330 216 262 208",32,TEN)+uz("M398 146C388 176 368 196 344 204",44,YARDIM))
b=S["kanama/adim-7"]; i=b.index('<path d="M520 326'); S["kanama/adim-7"]=b[:i]+yardimci+b[i:-6]+yk.replace("262 208","258 224") +"</svg>"

S["su/adim-2"]=svg("hay",
    g(p("M-70 0H70L54 128H-54Z","#4f8fb0")+f'<ellipse class="c" cx="0" cy="0" rx="70" ry="20" fill="#a98a55"/>',"","translate(214 84) rotate(62)")
    +f'<path d="M240 140C296 126 318 160 320 214" stroke="{INK}" stroke-width="43" fill="none" stroke-linecap="round"/><path d="M238 138C296 126 318 160 320 218" stroke="#a98a55" stroke-width="30" fill="none" stroke-linecap="round"/>'
    +"".join(f'<circle cx="{a}" cy="{c}" r="5" fill="#6b4f25"/>' for a,c in((262,138),(292,146),(310,168),(318,194)))
    +r(180,240,280,160,22,"#90a4ae")+f'<path d="M190 316H450V378q0 14 -14 14H204q-14 0 -14 -14z" fill="{SU}"/><path d="M190 316H450" stroke="#fff" stroke-width="6"/>'
    +"".join(f'<path class="kay" style="animation-direction:reverse;animation-delay:{i*.35}s" d="M{a} 284c9 13 8 20 0 20s-9 -7 0 -20z" fill="{SU2}"/>' for i,a in enumerate((286,320,354)))
    +p("M150 232C220 226 260 286 320 286C380 286 420 226 490 232L500 282L470 256C430 262 390 304 320 304C250 304 210 262 170 256L140 282Z",BEYAZ)
    +f'<ellipse cx="320" cy="262" rx="56" ry="15" fill="#a98a55"/>'+"".join(f'<circle cx="{a}" cy="{c}" r="5" fill="#6b4f25"/>' for a,c in((288,262),(306,268),(330,260),(350,266)))
    ,"Bulanık su temiz bezden süzülüyor, altta duru su birikiyor",(320,215,190))
def alev(x,yy,s,d=0): return g(f'<g class="tit" style="animation-delay:{d}s">'+p("M0 0C-40 -8 -44 -52 -14 -92C-10 -70 4 -66 4 -104C40 -72 46 -14 0 0Z","#ff7a1a")+'<path d="M0 -6C-18 -10 -18 -32 -2 -52C16 -34 18 -12 0 -6Z" fill="#ffd23f"/></g>',"",f"translate({x} {yy}) scale({s})")
def tencere(x,yy): return (r(x-160,yy-116,30,22,8,"#546e7a")+r(x+130,yy-116,30,22,8,"#546e7a")+p(f"M{x-132} {yy-140}H{x+132}V{yy-24}Q{x+132} {yy} {x+108} {yy}H{x-108}Q{x-132} {yy} {x-132} {yy-24}Z","#90a4ae")
    +f'<path d="M{x-126} {yy-112}q21 -14 42 0t42 0t42 0t42 0t42 0t42 0V{yy-26}q0 20 -20 20H{x-106}q-20 0 -20 -20z" fill="{SU}"/>'
    +"".join(f'<circle class="kay" style="animation-delay:{i*.24:.2f}s" cx="{x+a}" cy="{yy-46-b}" r="{q}" fill="#fff"/>' for i,(a,b,q) in enumerate(((-90,0,11),(-48,16,15),(-6,2,12),(36,18,16),(84,4,11)))))
S["su/adim-4"]=svg("hay","".join(alev(x,404,s,d) for x,s,d in((96,.78,0),(166,.95,.2),(240,.8,.1),(306,.9,.3)))+tencere(200,304)
    +"".join(f'<path class="nab" style="animation-delay:{i*.25}s" d="M{x} 140c-18 -22 18 -38 0 -60s18 -34 0 -54" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round"/>' for i,x in enumerate((130,200,270)))
    +o(478,124,82,BEYAZ)+f'<path d="M478 58a66 66 0 1 1 -.1 0z" fill="none" stroke="{GRI}" stroke-width="10"/>'+y(478,96,"en az",26)+y(478,146,"1",62)+y(478,174,"dakika",26)
    +p("M392 398L452 300L478 336L508 274L584 398Z","#5b8f7d")+p("M508 274L484 324L500 318L512 332L530 312Z",BEYAZ)+r(388,340,200,66,20,INK,"")+y(488,366,"2000 m üstünde",23,"#fff")+y(488,395,"3 dakika",28,"#fff"),
    "Su fokurdayarak kaynıyor: 1 dakika; yüksek dağda 3 dakika",(200,215,180))
def koku(x,yy,h=150,d=0): return f'<path class="nab" style="animation-delay:{d}s" d="M{x} {yy}c-26 -{h*.2} 26 -{h*.3} 0 -{h*.5}s26 -{h*.3} 0 -{h*.5}" fill="none" stroke="#b07a00" stroke-width="13" stroke-linecap="round"/>'
S["gaz/adim-1"]=svg("tam",koku(62,340,220)+koku(112,310,170,.4)+koku(500,320,190,.2)+koku(552,350,220,.6)
    +alev(262,186,1.05)+r(212,190,100,160,14,OK_)+r(224,166,76,40,6,"#cfd8dc")+o(290,184,13,"#78909c")+f'<rect x="226" y="222" width="18" height="110" rx="9" fill="#fff" opacity=".35"/>'
    +g(r(-7,0,14,170,4,"#e8c48e")+o(0,-4,16,KAN),"","translate(388 160) rotate(14)")+g(alev(0,0,.6),"","translate(394 158)")
    +yasak(304,214,168),"Gaz kokarken çakmak ve kibrit yakılmaz",(304,214,185))
S["gaz/adim-3"]=svg("tam",
    r(-20,226,640,72,6,"#cfd8dc")+f'<rect x="0" y="274" width="600" height="20" fill="#9fb0b8"/>'+r(150,210,40,104,8,"#90a4ae")+r(410,210,40,104,8,"#90a4ae")
    +f'<rect x="324" y="244" width="220" height="36" rx="18" fill="none" stroke="{INK}" stroke-width="5" stroke-dasharray="12 11" opacity=".55"/>'
    +o(300,262,66,"#b0bec5")
    +g(r(278,64,44,210,22,KAN)+f'<rect x="288" y="78" width="10" height="120" rx="5" fill="#fff" opacity=".4"/>',"vana")+o(300,262,22,"#eceff1")+cz("M291 262H309")
    +yay_ok("M508 214C500 140 454 98 398 88",(348,84),92)+g(tik(170,118,46),"son"),"Vana kolu boruya dik çevrilince gaz kapanır")
