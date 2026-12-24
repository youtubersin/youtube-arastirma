# YouTube araştırma skill'i

Claude'a vidIQ verisiyle YouTube kanalı, niş, başlık ve yorum araştırması yaptıran Türkçe skill. "Bu kanalı incele" dersin; hangi videoların tuttuğunu, hangilerinin tutmadığını ve bundan ne öğreneceğini kanıtıyla çıkarır.

Amaç kopyalamak değil. Tutanla tutmayanı yan yana koyup yapıyı anlamak.

## Ne yapar?

| Şöyle de | Sonuç |
|---|---|
| "@kanal kanalını sök" | Tutan ve tutmayan formatlar, dönüm noktası, giriş kalıbı, gelir yolları |
| "Bu niş tutar mı: …" | Gir, farkla gir ya da girme; kanıtıyla |
| "Kanalım riskte mi?" | YouTube'un güncel para kazanma politikasına göre tekrar eden içerik denetimi |
| "Gelirimi nasıl artırırım?" | Beş gelir katmanının puanı ve sıradaki adım |
| "Yorumlara bak, izleyici ne istiyor?" | Sorular, itirazlar, istekler |
| "Bu videonun senaryosunu çöz" | Zaman damgalı yapı ve boş iskelet |
| "Şu konuya başlık öner" | 10 başlık, en az 4 farklı desen |
| "Kapak fikri ver" | Gerçekten farklı 3 fikir |
| "Kanalıma video fikri bul" | Kanıtlı, sıralı yaklaşık 10 fikir |
| "Bu format Türkçede var mı?" | Dil köprüsü: başka dilde tutan format, hedef dilde dolu mu, açılıyor mu, boş mu |
| "Kanalı takip et, ne değişti?" | Önceki kayıtla fark: yeni video, yeniden yürüyen video, değişen başlık |
| "Bunu rapor yap" | Grafikli tek sayfa HTML |
| "Kim sponsor oluyor?" | Benzer kanallarla çalışan markalar |

## Kurulum

### Claude Code
```bash
git clone https://github.com/youtubersin/youtube-arastirma.git
mkdir -p ~/.claude/skills
cp -R youtube-arastirma/skills/youtube-arastirma ~/.claude/skills/
```
Yeni bir oturum aç ve "@kanaladı kanalını sök" yaz. Betik için Python 3.8 ya da üstü gerekir; ek paket yok.

### Claude uygulaması
`skills/youtube-arastirma` klasörünü zip yap ve Claude'un skill ayarlarından yükle. Menünün adı sürüme göre değişebilir.

### vidIQ bağlantısı (şart)
Skill bütün veriyi vidIQ'dan alır; bağlantı yoksa araştırmaya başlamaz.

**Claude Code:**
```bash
claude mcp add --scope user --transport http vidiq https://mcp.vidiq.com/mcp
```
Sonra `/mcp` yaz ve vidIQ hesabınla giriş yap.

**Claude uygulaması:** özel bağlayıcı ekle, adres `https://mcp.vidiq.com/mcp`, giriş yap. Dizindeki hazır vidIQ bağlayıcısında bazı araçlar eksik olabilir; özel bağlayıcı araçların tamamını verir.

| vidIQ planı | Aylık kredi |
|---|---|
| Ücretsiz | 150 |
| Pro | 1.000 |
| Boost | 2.000'den başlıyor |
| Max | 6.000'den başlıyor |

Kaynak: vidIQ'nun [kredi sayfası](https://support.vidiq.com/en/articles/13928456-features-credits-by-plan) ve [bağlantı sayfası](https://support.vidiq.com/en/articles/15082430-vidiq-mcp), 3 Aralık 2026'da bakıldı; değişebilir. Araştırma çağrılarının çoğu 5 kredi. Bir kanal sökümü yaklaşık 20-40, niş kararı 50-80 kredi tutar. Skill başta tahmini söyler, 50 krediyi aşacaksa sorar.

vidIQ'ya üye olacaksan: https://vidiq.com/ersin (referans linkimdir; bu linkle üye olursan bana da destek olmuş olursun. Skill hangi linkten üye olursan ol çalışır.)

## Betikler

Claude olmadan da kullanılır. Her videoyu kendi dönemindeki komşularıyla kıyaslar. Klonladığın klasörün içinden çalıştır:
```bash
cd youtube-arastirma
python3 skills/youtube-arastirma/scripts/komsu.py ornekler/silicon-row.tsv --bugun 2026-12-03 --bas 2026-10-27 --grup "gadgets,dumbest,banned"
```
`--bas` dönüm noktası sonrasını ayırır, `--grup` formatları kıyaslar, `--hepsi` bütün çarpanları yazar. `--bugun` örnek veriyi 3 Aralık 2026'ya sabitler; kendi listende yazma, bugünün tarihi alınır. Kurulumdan sonra betik `~/.claude/skills/youtube-arastirma/scripts/komsu.py` yolunda da durur.

Tablo satırı: `2026-11-03<TAB>508845<TAB>Video başlığı<TAB>c2vT3ezi2V8` (son sütun, video kimliği, isteğe bağlı). Başlığın içinde sekme olmasın.

**Görsel rapor:** internet ve ek paket gerekmez, tek HTML dosyası yapar.
```bash
python3 skills/youtube-arastirma/scripts/rapor.py ornekler/silicon-row.tsv rapor.html --ad "Silicon Row" --bugun 2026-12-03 --bas 2026-10-27 --grup "gadgets,dumbest,banned"
```
![Silicon Row raporu](ornekler/silicon-row-rapor.png)

**Kanal takibi:** aynı kanalın iki kaydını kıyaslar; kayıt günü dosya adından okunur.
```bash
python3 skills/youtube-arastirma/scripts/takip.py takip/kanal/2026-12-03.tsv takip/kanal/2026-12-17.tsv
```

## Örnekler
- [Silicon Row kanal sökümü](ornekler/silicon-row.md): gerçek kanal, gerçek veri, 40 vidIQ kredisi.
- [Dil köprüsü: eşya listeleri](ornekler/dil-koprusu.md): İngilizceden Türkçe, Almanca ve İtalyancaya, 30 vidIQ kredisi.

## Sınırlar
- Veriler herkese açık sayılar ve vidIQ tahminleridir. İzlenme ya da gelir garantisi vermez.
- Risk denetimi YouTube'un kararı değildir; temiz sonuç güvence sayılmaz.
- Silinen ya da para kazanması kapanan kanalların verisine bakmaz.
- YouTube ya da vidIQ'nun resmî aracı değildir.
- **Denenenler (3 Aralık 2026, her biri bir ya da iki kez):** hesap betiği, kanal sökümü (gelir yolları hariç), niş kararı, risk denetimi, gelir katmanları, yorum, senaryo sökümü, başlık, sponsor araması, video fikri, dil köprüsü (bir konu, üç hedef dil), görsel rapor, vidIQ bağlantı komutu (giriş adımına kadar). Kapakta yalnız referans panosu ve fikir denendi; görsel üretimi ve kapak puanı denenmedi. Kanal takibi betiği, örnek veriden türetilmiş uydurma ikinci kayıtla denendi; gerçek iki kayıtla henüz denenmedi. Zip ile yükleme denenmedi. Hata görürsen Issues'a yaz.

## Lisans
MIT. Skill klasöründe iki lisans dosyası var: biri bu reponun, diğeri yöntemin uyarlandığı MIT lisanslı kaynağın. İkisi birlikte geçerlidir; kopyalarken ikisini de bırak.

---
Ersin Seven · [YouTube](https://www.youtube.com/@youtubersinn) · [X](https://x.com/youtubersinn) · [Instagram](https://www.instagram.com/youtubersincom/) · [Skool topluluğu](https://www.skool.com/youtubersin-5566/about)
