#!/usr/bin/env python3
"""Her videoyu önceki ve sonraki 4 komşusunun ortancasıyla kıyaslar.

Kullanım: komsu.py liste.tsv [--bas YYYY-AA-GG] [--grup "kelime1,kelime2"] [--bugun YYYY-AA-GG]
  liste.tsv  her satır: YYYY-AA-GG<TAB>izlenme<TAB>başlık   (yalnız uzun videolar)
  Listenin başındaki ve sonundaki videolarda daha az komşu kullanılır.
  --bas      yalnız bu tarihten sonrası (dönüm noktasından sonrasını ayrı okumak için)
  --grup     başlığında bu kelimeler geçen videoları grup grup özetler (format kıyası)
  --hepsi    bütün videoların çarpanını yazar"""
import argparse, datetime as dt, re, sys
from statistics import median

def tarih(s):
    try: return dt.date.fromisoformat(s)
    except ValueError: raise argparse.ArgumentTypeError(f"tarih YYYY-AA-GG olmalı: {s}")

try: sys.stdout.reconfigure(encoding="utf-8")   # Windows konsolu
except AttributeError: pass

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("liste"); ap.add_argument("--bas", type=tarih); ap.add_argument("--grup", default=""); ap.add_argument("--hepsi", action="store_true")
ap.add_argument("--bugun", type=tarih, default=dt.date.today())
a = ap.parse_args()

def duz(s): return s.replace("İ", "i").replace("ı", "i").replace("I", "i").casefold()   # Türkçe büyük/küçük harf

try: satirlar = open(a.liste, encoding="utf-8-sig").read().splitlines()
except (OSError, UnicodeDecodeError): sys.exit(f"dosya açılamadı ya da UTF-8 değil: {a.liste}")

V, yeni = [], []
for n, l in enumerate(satirlar, 1):
    if not l.strip(): continue
    p = l.rstrip("\r\n").split("\t", 2)
    if len(p) != 3: sys.exit(f"satır {n}: sekmeyle ayrılmış 3 sütun gerekli")
    try:
        h = p[1].strip()
        if not re.fullmatch(r"\d+|\d{1,3}([.,]\d{3})+", h): raise ValueError   # "1,4 Mn" ya da "1.4" kabul edilmez
        t, v = dt.date.fromisoformat(p[0].strip()), int(re.sub(r"[.,]", "", h))
    except ValueError: sys.exit(f"satır {n}: tarih (YYYY-AA-GG) ya da izlenme (tam sayı) okunamadı")
    if a.bas and t < a.bas: continue
    if (a.bugun - t).days < 7: yeni.append((t, v, p[2])); continue
    V.append((t, v, p[2]))
if len(V) > 1 and V[0][0] > V[-1][0]: V.reverse()   # liste yeniden eskiye verilmişse çevir
V.sort(key=lambda x: x[0])                             # aynı gün içinde verilen sıra korunur
if len(V) < 6: sys.exit(f"örneklem ince: {len(V)} video (en az 6)")

R = []
for i, (t, v, b) in enumerate(V):
    k = [x[1] for x in V[max(0, i - 4):i] + V[i + 1:i + 5]]
    R.append((v / max(1, median(k)), t, v, b))
print(f"{len(V)} video · ortanca {median(x[1] for x in V):,.0f} · son 7 günden çıkarılan {len(yeni)}")

def yaz(ad, s, ters):
    print(f"\n{ad}: {len(s)}")
    for c, t, v, b in sorted(s, reverse=ters): print(f"  {c:6.2f}x  {t}  {v:>10,}  {b}")
yaz("ÖNE ÇIKAN (>=2x)", [r for r in R if r[0] >= 2], True)
yaz("TUTMAYAN (<=0,5x)", [r for r in R if r[0] <= .5], False)

if a.hepsi: yaz("BÜTÜN VİDEOLAR", R, True)
if yeni:
    print("\nOLGUNLAŞMAMIŞ (son 7 gün, hesaba girmedi; izlenme alt sınırdır)")
    o = median(x[1] for x in V)
    for t, v, b in yeni: print(f"  {t}  {v:>10,}  {b}" + ("   <- ortancayı şimdiden geçti" if v > o else ""))

y = len(V) // 2
o1, o2 = median(x[1] for x in V[:y]), median(x[1] for x in V[y:])
print(f"\nDönem ortancası: ilk yarı {o1:,.0f} -> son yarı {o2:,.0f}")
if max(o1, o2) >= 4 * max(1, min(o1, o2)):
    print("UYARI: iki dönem arasında 4 kat ya da fazla fark var. Dönüm noktasını bul, --bas ile ayrıca bak.")
if any(r[0] >= 10 for r in R):
    print("UYARI: 10x üstü çarpan var. Komşular çok küçük; çarpana değil ham izlenmeye ve grup ortancasına bak.")

G = [g.strip() for g in a.grup.split(",") if g.strip()]
if G:
    print("\nGRUPLAR (bir video yalnız ilk uyan gruba girer)")
    kalan = list(R)
    for g in G + [None]:
        s = [x for x in kalan if g is None or duz(g) in duz(x[3])]
        kalan = [x for x in kalan if x not in s]
        if not s: print(f"  {g or 'diğerleri'}: 0 video"); continue
        iz = [x[2] for x in s]; gecen = sum(x[0] > 1 for x in s)
        print(f"  {g or 'diğerleri'}: {len(s)} video · ortanca {median(iz):,.0f} · en az {min(iz):,} · en çok {max(iz):,} · komşusunu geçen {gecen}/{len(s)}" + (" · 3'ten az, desen sayılmaz" if len(s) < 3 else ""))
