#!/usr/bin/env python3
"""Her videoyu önceki ve sonraki 4 komşusunun ortancasıyla kıyaslar.

Kullanım: komsu.py liste.tsv [--bas YYYY-AA-GG] [--grup "kelime1,kelime2"] [--bugun YYYY-AA-GG]
  liste.tsv  her satır: YYYY-AA-GG<TAB>izlenme<TAB>başlık[<TAB>video kimliği]   (yalnız uzun videolar)
  Listenin başındaki ve sonundaki videolarda daha az komşu kullanılır.
  --bas      yalnız bu tarihten sonrası (dönüm noktasından sonrasını ayrı okumak için)
  --grup     başlığında bu kelimeler geçen videoları grup grup özetler (format kıyası)
  --hepsi    bütün videoların çarpanını yazar"""
import argparse, datetime as dt, re, sys
from statistics import median

def tarih(s):
    try: return dt.date.fromisoformat(s)
    except ValueError: raise argparse.ArgumentTypeError(f"tarih YYYY-AA-GG olmalı: {s}")

def utf8():
    try: sys.stdout.reconfigure(encoding="utf-8")   # Windows konsolu
    except AttributeError: pass

def tam(n): return f"{n:,.0f}".replace(",", ".")          # 508.845
def kat(c): return f"{c:.2f}x".replace(".", ",")

def duz(s): return s.replace("İ", "i").replace("ı", "i").replace("I", "i").casefold()   # Türkçe büyük/küçük harf

def oku(yol):
    """Tabloyu okur: [(tarih, izlenme, başlık, kimlik ya da "")], verilen sırayla."""
    try: satirlar = open(yol, encoding="utf-8-sig").read().split("\n")
    except (OSError, UnicodeDecodeError): sys.exit(f"dosya açılamadı ya da UTF-8 değil: {yol}")
    L = []
    for n, l in enumerate(satirlar, 1):
        if not l.strip(): continue
        p = l.rstrip("\r").split("\t")
        if len(p) < 3: sys.exit(f"{yol} satır {n}: sekmeyle ayrılmış en az 3 sütun gerekli")
        kim = p.pop().strip() if len(p) > 3 and re.fullmatch(r"[\w-]{11}", p[-1].strip(), re.A) else ""
        try:
            h = p[1].strip()
            if not re.fullmatch(r"\d+|\d{1,3}([.,]\d{3})+", h): raise ValueError   # "1,4 Mn" ya da "1.4" kabul edilmez
            t, v = dt.date.fromisoformat(p[0].strip()), int(re.sub(r"[.,]", "", h))
        except ValueError: sys.exit(f"{yol} satır {n}: tarih (YYYY-AA-GG) ya da izlenme (tam sayı) okunamadı")
        L.append((t, v, " ".join(p[2:]).strip(), kim))
    return L

def ayir(L, bugun, bas=None):
    """Olgun videolar (eskiden yeniye) ve son 7 günün videoları."""
    L = [x for x in L if not bas or x[0] >= bas]
    yeni = [x for x in L if (bugun - x[0]).days < 7]
    V = [x for x in L if (bugun - x[0]).days >= 7]
    if len(V) > 1 and V[0][0] > V[-1][0]: V.reverse()   # liste yeniden eskiye verilmişse çevir
    V.sort(key=lambda x: x[0])                             # aynı gün içinde verilen sıra korunur
    return V, yeni

def carpan(V):
    """[(çarpan, tarih, izlenme, başlık, kimlik)]"""
    R = []
    for i, x in enumerate(V):
        k = [y[1] for y in V[max(0, i - 4):i] + V[i + 1:i + 5]]
        R.append((x[1] / max(1, median(k)),) + x)
    return R

def grupla(R, kelimeler):
    """[(ad, videolar)]; video yalnız ilk uyan gruba girer, sonuncusu diğerleri."""
    kalan, G = list(R), []
    for g in kelimeler + [None]:
        s = [x for x in kalan if g is None or duz(g) in duz(x[3])]
        kalan = [x for x in kalan if x not in s]
        G.append((g or "diğerleri", s))
    return G

def kelimeler(s): return [g.strip() for g in s.split(",") if g.strip()]

def donem(V):
    y = len(V) // 2
    return median(x[1] for x in V[:y]), median(x[1] for x in V[y:])

def main():
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("liste"); ap.add_argument("--bas", type=tarih); ap.add_argument("--grup", default=""); ap.add_argument("--hepsi", action="store_true")
    ap.add_argument("--bugun", type=tarih, default=dt.date.today())
    a = ap.parse_args()
    V, yeni = ayir(oku(a.liste), a.bugun, a.bas)
    if len(V) < 6: sys.exit(f"örneklem ince: {len(V)} video (en az 6)")
    R, o = carpan(V), median(x[1] for x in V)
    print(f"{len(V)} video · ortanca {tam(o)} · son 7 günden çıkarılan {len(yeni)}")

    def yaz(ad, s, ters):
        print(f"\n{ad}: {len(s)}")
        for c, t, v, b, _ in sorted(s, reverse=ters): print(f"  {kat(c):>7}  {t}  {tam(v):>10}  {b}")
    yaz("ÖNE ÇIKAN (>=2x)", [r for r in R if r[0] >= 2], True)
    yaz("TUTMAYAN (<=0,5x)", [r for r in R if r[0] <= .5], False)
    if a.hepsi: yaz("BÜTÜN VİDEOLAR", R, True)
    if yeni:
        print("\nOLGUNLAŞMAMIŞ (son 7 gün, hesaba girmedi; izlenme alt sınırdır)")
        for t, v, b, _ in yeni: print(f"  {t}  {tam(v):>10}  {b}" + ("   <- ortancayı şimdiden geçti" if v > o else ""))

    o1, o2 = donem(V)
    print(f"\nDönem ortancası: ilk yarı {tam(o1)} -> son yarı {tam(o2)}")
    if max(o1, o2) >= 4 * max(1, min(o1, o2)):
        print("UYARI: iki dönem arasında 4 kat ya da fazla fark var. Dönüm noktasını bul, --bas ile ayrıca bak.")
    if any(r[0] >= 10 for r in R):
        print("UYARI: 10x üstü çarpan var. Komşular çok küçük; çarpana değil ham izlenmeye ve grup ortancasına bak.")

    if kelimeler(a.grup):
        print("\nGRUPLAR (bir video yalnız ilk uyan gruba girer)")
        for ad, s in grupla(R, kelimeler(a.grup)):
            if not s: print(f"  {ad}: 0 video"); continue
            iz = [x[2] for x in s]; gecen = sum(x[0] > 1 for x in s)
            print(f"  {ad}: {len(s)} video · ortanca {tam(median(iz))} · en az {tam(min(iz))} · en çok {tam(max(iz))} · komşusunu geçen {gecen}/{len(s)}" + (" · 3'ten az, desen sayılmaz" if len(s) < 3 else ""))

if __name__ == "__main__": main()
