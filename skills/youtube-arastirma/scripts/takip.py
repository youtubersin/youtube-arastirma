#!/usr/bin/env python3
"""Aynı kanalın iki kaydını kıyaslar: yeni video, izlenmesi artan eski video, değişen başlık, listeden çıkan.

Kullanım: takip.py eski.tsv yeni.tsv [--eski-gun YYYY-AA-GG] [--yeni-gun YYYY-AA-GG]
  Dosya biçimi komsu.py ile aynı; 4. sütuna video kimliği yazılırsa başlık değişse de video tanınır.
  Dosya adında YYYY-AA-GG varsa kayıt günü oradan alınır (ör. takip/kanal/2026-12-03.tsv)."""
import argparse, os, re, sys
from statistics import median
from komsu import oku, tam, tarih, utf8

def ond(x): return f"{x:.1f}".replace(".", ",")
def arti(x): return ("+" if x > 0 else "") + tam(x)

def gun(yol, verilen):
    if verilen: return verilen
    m = re.search(r"\d{4}-\d{2}-\d{2}", os.path.basename(yol))
    if not m: sys.exit(f"kayıt günü bilinmiyor: dosya adına YYYY-AA-GG yaz ya da --eski-gun/--yeni-gun ver ({yol})")
    try: return tarih(m.group())
    except argparse.ArgumentTypeError as e: sys.exit(str(e))

def main():
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("eski"); ap.add_argument("yeni")
    ap.add_argument("--eski-gun", type=tarih); ap.add_argument("--yeni-gun", type=tarih)
    a = ap.parse_args()
    g1, g2 = gun(a.eski, a.eski_gun), gun(a.yeni, a.yeni_gun)
    ara = (g2 - g1).days
    if ara < 1: sys.exit(f"yeni kayıt eskisinden sonra olmalı: {g1} -> {g2}")
    E, Y = oku(a.eski), oku(a.yeni)
    if not E or not Y: sys.exit("kayıtlardan biri boş")
    # önce kimlikle, yoksa tarih + başlıkla eşleştir; her eski satır bir kez kullanılır
    kalan, yeniler, ortak = list(E), [], []
    for y in Y:
        e = next((x for x in kalan if y[3] and x[3] == y[3]), None) or \
            next((x for x in kalan if not (x[3] and y[3]) and x[0] == y[0] and x[2] == y[2]), None)
        if e: kalan.remove(e); ortak.append((e, y))
        else: yeniler.append(y)
    if not ortak: sys.exit("iki kayıtta ortak video yok: aynı kanal mı, liste yeterince uzun mu?")
    print(f"{g1} -> {g2} ({ara} gün) · ortak {len(ortak)} video")

    ilk, son = min(x[0] for x in E), max(x[0] for x in E)
    olgun = [y[1] for _, y in ortak if (g2 - y[0]).days >= 7]
    o = median(olgun) if len(olgun) >= 6 else None
    gercek = [y for y in yeniler if y[0] >= son]
    once = [y for y in yeniler if y[0] < son]   # eski kaydın kapsamadığı ya da sonradan açılan
    print(f"\nYENİ VİDEO: {len(gercek)}" + (f" · olgun videoların ortancası {tam(o)}" if o is not None else ""))
    for t, v, b, _ in sorted(gercek, key=lambda x: -x[1]):
        not_ = " · 7 günden yeni, alt sınır" if (g2 - t).days < 7 else ""
        print(f"  {t}  {tam(v):>10}  {b}" + (f"  ({ond(v / max(1, o))}x ortanca{not_})" if o is not None else not_))
    if once:
        print(f"\nESKİ TARİHLİ AMA İLK KAYITTA OLMAYAN: {len(once)} (liste daha uzun çekilmiş ya da video sonradan açılmış olabilir)")
        for t, v, b, _ in once: print(f"  {t}  {tam(v):>10}  {b}")

    artan = sorted(((y[1] - e[1], e, y) for e, y in ortak), key=lambda x: -x[0])
    top = sum(x[0] for x in artan)
    print(f"\nESKİ VİDEOLARIN ARTIŞI: toplam {arti(top)} ({arti(top / ara)}/gün) · en çok 5")
    for d, e, y in artan[:5]:
        if d <= 0: break
        yas = "" if (g1 - y[0]).days >= 7 else " · ilk kayıtta 7 günden yeniydi, artış doğal"
        print(f"  {'+' + tam(d):>10}  {tam(e[1])} -> {tam(y[1])}  {y[2]}{yas}")
    eksi = [x for x in artan if x[0] < 0]
    if eksi: print(f"  İzlenmesi düşen {len(eksi)} video: YouTube sayımı düzeltmiş ya da veri hatalı olabilir")

    if any(e[3] and y[3] for e, y in ortak):
        bas = [(e, y) for e, y in ortak if e[2] != y[2]]
        print(f"\nBAŞLIĞI DEĞİŞEN: {len(bas)}")
        for e, y in bas: print(f"  {e[2]}\n    -> {y[2]}")
    else: print("\nBaşlık değişikliğine bakılamadı: video kimliği yok (4. sütun); başlığı değişen video yeni video gibi görünür")

    sinir = min(y[0] for y in Y)
    cikan = [x for x in kalan if x[0] > sinir]
    print(f"\nLİSTEDEN ÇIKAN: {len(cikan)}" + (" (silinmiş, gizlenmiş ya da veri eksik olabilir; kanaldan kontrol et)" if cikan else ""))
    for t, v, b, _ in cikan: print(f"  {t}  {tam(v):>10}  {b}")
    if len(kalan) > len(cikan): print(f"  Ayrıca {len(kalan) - len(cikan)} eski video yeni listenin kapsamı dışında kaldı, sayılmadı.")

    once_hiz = len(E) / max(1, (son - ilk).days) * 7
    print(f"\nYükleme hızı: önce haftada {ond(once_hiz)} · bu arada haftada {ond(len(gercek) / ara * 7)}" + (" (ara kısa, kesin sayma)" if ara < 14 else ""))

if __name__ == "__main__": main()
