# YouTube araştırma skill'i

Claude'a YouTube kanalı, niş, başlık ve yorum araştırması yaptıran Türkçe skill. "Bu kanalı incele" dersin; hangi videoların tuttuğunu, hangilerinin tutmadığını ve bundan ne öğreneceğini kanıtıyla çıkarır.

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

### vidIQ bağlantısı (önerilir, şart değil)
Claude'da özel bağlayıcı ekle, adres: `https://mcp.vidiq.com/mcp`. Sonra vidIQ hesabınla giriş yap. Claude Code'da:
```bash
claude mcp add --transport http vidiq https://mcp.vidiq.com/mcp
```
Ardından `/mcp` yazıp giriş yap.

- vidIQ'nun [yardım sayfasına](https://support.vidiq.com/en/articles/15082430-vidiq-mcp) göre bağlantı ücretsiz plan dahil bütün planlarda var (3 Aralık 2026'da bakıldı). Araştırma çağrılarının çoğu 5 kredi. Aylık kredi plana göre değişir.
- Bir kanal sökümü yaklaşık 20-40 kredi tutar. Skill başta tahmini söyler, 50 krediyi aşacaksa sorar.
- vidIQ'ya üye olacaksan: https://vidiq.com/ersin (referans linkimdir; bu linkle üye olursan bana da destek olmuş olursun. Skill bu link olmadan da çalışır.)

### vidIQ olmadan
Kanalın videolarını tabloya yazıp Claude'a ver. Kanal sökümü, risk, yorum, senaryo, başlık ve video fikri işleri için yol tarif edildi; benzer kanal taraması, puanlama ve sponsor araması yapılamaz.

## Hesap betiği

Claude olmadan da kullanılır. Her videoyu kendi dönemindeki komşularıyla kıyaslar:
```bash
python3 skills/youtube-arastirma/scripts/komsu.py ornekler/silicon-row.tsv --bugun 2026-12-03 --bas 2026-10-27 --grup "gadgets,dumbest,banned"
```
`--bas` dönüm noktası sonrasını ayırır, `--grup` formatları kıyaslar, `--hepsi` bütün çarpanları yazar.

Tablo satırı: `2026-11-03<TAB>508845<TAB>Video başlığı`

## Örnek
[Silicon Row kanal sökümü](ornekler/silicon-row.md): gerçek kanal, gerçek veri, 40 vidIQ kredisi.

## Sınırlar
- Veriler herkese açık sayılar ve vidIQ tahminleridir. İzlenme ya da gelir garantisi vermez.
- Risk denetimi YouTube'un kararı değildir; temiz sonuç güvence sayılmaz.
- Silinen ya da para kazanması kapanan kanalların verisine bakmaz.
- YouTube ya da vidIQ'nun resmî aracı değildir.
- **Denenenler (3 Aralık 2026, her biri bir ya da iki kez):** hesap betiği, kanal sökümü (gelir yolları hariç), niş kararı, risk denetimi, gelir katmanları, yorum, senaryo sökümü, başlık, sponsor araması, vidIQ'suz kanal sökümü ve başlık. Kapakta yalnız referans panosu ve fikir denendi; görsel üretimi ve kapak puanı denenmedi. Zip ile yükleme denenmedi. Hata görürsen Issues'a yaz.

## Lisans
MIT. Skill klasöründeki iki lisans dosyası birlikte geçerlidir; kopyalarken ikisini de bırak.

---
Ersin Seven · [YouTube](https://www.youtube.com/@youtubersinn) · [X](https://x.com/youtubersinn) · [Skool topluluğu](https://www.skool.com/youtubersin-5566/about)
