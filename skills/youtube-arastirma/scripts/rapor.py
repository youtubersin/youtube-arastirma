#!/usr/bin/env python3
"""Kanal tablosundan tek dosyalık görsel rapor (HTML) yapar. İnternet ve ek paket gerekmez.

Kullanım: rapor.py liste.tsv cikti.html --ad "Kanal adı" [--grup "a,b,c"] [--bas YYYY-AA-GG] [--bugun YYYY-AA-GG] [--notlar notlar.md]
  --grup     en çok 3 grup renklenir, kalanı gri "diğerleri" olur
  --bas      dönüm noktası: grafikte çizgi olur; özet, grup ve listeler bu tarihten sonrasına göre hesaplanır
  --notlar   rapora eklenecek metin: "## Başlık" ve "- madde" satırları, gerisi paragraf"""
import argparse, datetime as dt, math, sys
from html import escape
from statistics import median
from komsu import tam, oku, ayir, carpan, grupla, kelimeler, donem, tarih, utf8

def kisa(n):
    if n >= 999_500: return f"{n / 1e6:.1f}".replace(".", ",") + " Mn"
    if n >= 1000: return (f"{n / 1000:.0f}" if n >= 99_950 else f"{n / 1000:.1f}".replace(".", ",")) + " B"
    return f"{n:.0f}"
def kat(c): return (f"{c:.1f}x" if c >= 1 else f"{c:.2f}x").replace(".", ",")
def gg(t): return t.strftime("%d.%m.%Y")

CSS = """
:root{--zemin:#fff;--kart:#f6f6f4;--yazi:#191919;--yazi2:#666;--cizgi:#e2e2de;--s0:#257de0;--s1:#f47230;--s2:#00b894;--gri:#a3a3a0}
@media(prefers-color-scheme:dark){:root{--zemin:#191919;--kart:#232323;--yazi:#efefef;--yazi2:#9c9c9c;--cizgi:#383838;--s0:#338ced;--s1:#e76624;--s2:#00a888;--gri:#7d7d7a}}
*{box-sizing:border-box}body{margin:0;background:var(--zemin);color:var(--yazi);font:16px/1.5 system-ui,sans-serif}
main{max-width:1040px;margin:0 auto;padding:40px 20px}h1{font-size:34px;line-height:1.15;margin:0 0 6px}h2{font-size:20px;margin:40px 0 10px}
p{margin:0 0 10px}.alt{color:var(--yazi2);font-size:14px}a{color:inherit}
.kutular{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:24px}.kutu{background:var(--kart);border-radius:10px;padding:14px 16px}
.kutu b{display:block;font-size:28px;line-height:1.2}.lejant{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;margin:0 0 8px}
.lejant i,td i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px}
.grafik{overflow-x:auto}svg{display:block;width:100%;min-width:640px;height:auto}svg text{fill:var(--yazi2);font-size:13px}
circle.n{stroke:var(--zemin);stroke-width:2}.v:hover .n,.v:focus .n{stroke:var(--yazi)}.v:focus{outline:none}
.tablo{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--cizgi);vertical-align:top}
th{color:var(--yazi2);font-weight:500;font-size:13px}.r{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
#ipucu{position:fixed;pointer-events:none;max-width:300px;background:var(--yazi);color:var(--zemin);padding:8px 10px;border-radius:8px;font-size:13px;display:none;white-space:pre-line}
summary{cursor:pointer;margin-top:30px;font-weight:600}
"""
JS = """
const k=document.getElementById('ipucu');
document.querySelectorAll('.v').forEach(e=>{
  const ac=()=>{const r=e.getBoundingClientRect();k.textContent=e.dataset.m;k.style.display='block';
    k.style.left=Math.max(8,Math.min(r.right+6,innerWidth-k.offsetWidth-8))+'px';k.style.top=Math.max(8,r.top-k.offsetHeight-2)+'px'};
  e.onmouseenter=ac;e.onfocus=ac;e.onmouseleave=e.onblur=()=>{k.style.display='none'}});
"""

def grafik(hepsi, bas):
    G, Y, sol, sag, ust, alt = 1000, 410, 62, 20, 34, 36
    t0, t1 = min(x[0] for x in hepsi), max(x[0] for x in hepsi)
    gun = max(1, (t1 - t0).days)
    iz = [max(1, x[1]) for x in hepsi]
    a, b = math.floor(math.log10(min(iz))), math.ceil(math.log10(max(iz)))
    if a == b: b += 1
    X = lambda t: sol + (t - t0).days / gun * (G - sol - sag)
    yy = lambda v: Y - alt - (math.log10(max(1, v)) - a) / (b - a) * (Y - alt - ust)
    s = [f'<svg viewBox="0 0 {G} {Y}" role="img" aria-label="Videoların tarihe göre izlenmesi, logaritmik ölçek">']
    for u in range(a, b + 1):
        y = yy(10 ** u)
        s.append(f'<line x1="{sol}" x2="{G - sag}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--cizgi)"/><text x="{sol - 10}" y="{y + 4:.1f}" text-anchor="end">{kisa(10 ** u).replace(",0", "")}</text>')
    for i in range(5):
        t = t0 + dt.timedelta(days=round(gun * i / 4))
        s.append(f'<text x="{X(t):.1f}" y="{Y - 10}" text-anchor="{("start", "middle", "middle", "middle", "end")[i]}">{t.strftime("%d.%m")}</text>')
    if bas and t0 < bas <= t1:
        x = X(bas); sagda = x > G * .75
        s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ust - 8}" y2="{Y - alt}" stroke="var(--yazi2)" stroke-dasharray="4 4"/><text x="{x + (-7 if sagda else 7):.1f}" y="{ust - 10}" text-anchor="{"end" if sagda else "start"}">dönüm noktası {gg(bas)}</text>')
    for t, v, b_, k, r, olgun in hepsi:
        m = escape(f"{b_}\n{tam(v)} izlenme · {gg(t)}" + ("" if olgun else "\nson 7 gün, hesaba girmedi"), quote=True)
        dolgu = f'fill="var({r})"' if olgun else f'fill="var(--zemin)" style="stroke:var({r})"'
        s.append(f'<g class="v" tabindex="0" data-m="{m}" aria-label="{m}"><circle cx="{X(t):.1f}" cy="{yy(v):.1f}" r="13" fill="transparent"/><circle class="n" cx="{X(t):.1f}" cy="{yy(v):.1f}" r="6" {dolgu}/></g>')
    return "".join(s) + "</svg>"

def notlar(yol):
    try: L = open(yol, encoding="utf-8-sig").read().splitlines()
    except (OSError, UnicodeDecodeError): sys.exit(f"dosya açılamadı ya da UTF-8 değil: {yol}")
    s, ul = [], False
    for l in map(str.strip, L):
        madde = l.startswith("- ")
        if ul and not madde: s.append("</ul>"); ul = False
        if madde:
            if not ul: s.append("<ul>"); ul = True
            s.append(f"<li>{escape(l[2:])}</li>")
        elif l.startswith("#"): s.append(f"<h2>{escape(l.lstrip('# '))}</h2>")
        elif l: s.append(f"<p>{escape(l)}</p>")
    return "".join(s) + ("</ul>" if ul else "")

def main():
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("liste"); ap.add_argument("cikti"); ap.add_argument("--ad", required=True)
    ap.add_argument("--grup", default=""); ap.add_argument("--bas", type=tarih); ap.add_argument("--notlar")
    ap.add_argument("--bugun", type=tarih, default=dt.date.today())
    a = ap.parse_args()
    if not a.cikti.lower().endswith((".html", ".htm")): sys.exit("çıktı dosyası .html ile bitmeli")
    KW = kelimeler(a.grup)
    if len(KW) > 3: sys.exit("en çok 3 grup verilebilir; kalanı diğerleri olur")
    L = oku(a.liste)
    butun, yeni = ayir(L, a.bugun)
    V, _ = ayir(L, a.bugun, a.bas)
    if len(V) < 6: sys.exit(f"örneklem ince: {len(V)} video (en az 6)")
    R = carpan(V); o = median(x[1] for x in V); o1, o2 = donem(V)
    G = grupla(R, KW)
    def renk(x):
        s = grupla([(0,) + x], KW)
        return next((f"--s{i}" for i, (_, l) in enumerate(s[:-1]) if l), "--gri" if KW else "--s0")
    noktalar = [x + (renk(x), True) for x in butun] + [x + (renk(x), False) for x in yeni]
    def baslik(b, k): return f'<a href="https://www.youtube.com/watch?v={k}" rel="noopener noreferrer">{escape(b)}</a>' if k else escape(b)
    def liste(s): return '<div class="tablo"><table><tr><th>Video</th><th class="r">İzlenme</th><th class="r">Komşusuna göre</th><th class="r">Tarih</th></tr>' + "".join(
        f'<tr><td>{baslik(b, k)}</td><td class="r">{tam(v)}</td><td class="r">{kat(c)}</td><td class="r">{gg(t)}</td></tr>' for c, t, v, b, k in s) + "</table></div>"
    iyi = sorted([r for r in R if r[0] >= 2], reverse=True); kotu = sorted(r for r in R if r[0] <= .5)
    enc = max(V, key=lambda x: x[1])
    H = [f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(a.ad)} · kanal raporu</title><style>{CSS}</style></head><body><main>',
         f'<h1>{escape(a.ad)}</h1><p class="alt">Veri günü {gg(a.bugun)} · {len(V)} olgun uzun video' + (f" · {gg(a.bas)} sonrası" if a.bas else "") + f' · son 7 günden {len(yeni)} video hesaba girmedi</p>',
         f'<div class="kutular"><div class="kutu"><b>{kisa(o)}</b>ortanca izlenme</div><div class="kutu"><b>{kisa(enc[1])}</b>en çok izlenen</div><div class="kutu"><b>{len(iyi)}/{len(V)}</b>komşusunun en az 2 katı</div><div class="kutu"><b>{kisa(o1)} → {kisa(o2)}</b>ortanca, ilk yarı → son yarı</div></div>',
         '<h2>Her nokta bir video</h2><div class="lejant">']
    if KW: H += [f'<span><i style="background:var({"--gri" if i == len(KW) else f"--s{i}"})"></i>{escape(ad)}</span>' for i, (ad, _) in enumerate(G)]
    if yeni: H.append('<span>İçi boş nokta: son 7 günün videosu</span>')
    H += [f'</div><div class="grafik">{grafik(noktalar, a.bas)}</div><p class="alt">Dikey eksen logaritmik: her çizgi bir altındakinin 10 katı. Videonun adını görmek için noktanın üstüne gel.</p>']
    if KW:
        H.append('<h2>Formatlar</h2><div class="tablo"><table><tr><th>Başlıkta geçen</th><th class="r">Video</th><th class="r">Ortanca</th><th class="r">En az</th><th class="r">En çok</th><th class="r">Komşusunu geçen</th></tr>')
        for i, (ad, s) in enumerate(G):
            if not s: H.append(f'<tr><td>{escape(ad)}</td><td class="r">0</td><td colspan="4"></td></tr>'); continue
            iz = [x[2] for x in s]
            H.append(f'<tr><td><i style="background:var({"--gri" if i == len(KW) else f"--s{i}"})"></i>{escape(ad)}{" (3 videodan az, desen sayılmaz)" if len(s) < 3 else ""}</td><td class="r">{len(s)}</td><td class="r">{tam(median(iz))}</td><td class="r">{tam(min(iz))}</td><td class="r">{tam(max(iz))}</td><td class="r">{sum(x[0] > 1 for x in s)}/{len(s)}</td></tr>')
        H.append('</table></div><p class="alt">Bir video yalnız ilk uyan gruba girer.</p>')
    if iyi: H += ["<h2>Öne çıkanlar</h2>", liste(iyi[:10])]
    if any(r[0] >= 10 for r in R): H.append('<p class="alt">10x üstü çarpanlarda komşu videolar çok küçüktür; çarpandan çok izlenmeye ve format ortancasına bak.</p>')
    if kotu: H += ["<h2>Tutmayanlar</h2>", liste(kotu[:10])]
    if a.notlar: H.append(notlar(a.notlar))
    H += [f"<details><summary>Bütün videolar ({len(R)})</summary>", liste(sorted(R, key=lambda r: r[1], reverse=True)), "</details>",
          '<p class="alt" style="margin-top:40px">Komşusuna göre: videonun izlenmesi, önceki ve sonraki 4 videonun ortancasına bölünür. Sayılar herkese açık izlenmelerdir; sebep göstermez, sonuç garanti etmez.</p>',
          f'</main><div id="ipucu"></div><script>{JS}</script></body></html>']
    try: open(a.cikti, "w", encoding="utf-8").write("".join(H))
    except OSError as e: sys.exit(f"rapor yazılamadı: {e}")
    print(f"rapor yazıldı: {a.cikti}")

if __name__ == "__main__": main()
