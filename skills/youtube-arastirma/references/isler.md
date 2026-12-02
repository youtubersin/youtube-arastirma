# İşler

## 1. Kanal sökümü
Veri: `channel_stats`, `channel_videos` (long, son; gerekirse popular), `similar_channels` ya da `outliers` (1 arama), 2-3 `video_transcript`. ~30-40 kredi.
1. Son uzun videoları listele, `komsu.py` çalıştır. Öne çıkan: komşu ortancasının ≥2 katı. Tutmayan: ≤0,5. Betik UYARI verirse `--bas` ile dönüm noktası sonrasını, `--grup` ile formatları ayrı oku.
2. Dönüm noktası adayı: sonrasındaki en az 5 videonun ortancası öncekinin 3 katı ya da fazlası. `--bas`a o videonun tarihini ver; bir de onu dışarıda bırakıp bak. Ortanca korunuyorsa dönüm gerçektir, korunmuyorsa tek patlamadır.
3. Formatlara ayır; her format için "kaçta kaç komşusunu geçti" (`--grup` yazar, elle sayma). Başlık kalıbı (boşluklar köşeli ayraçla), kapak parçaları, süre.
4. Taşınır mı: aynı format benzer en az 2 kanalda da tutuyor mu?
5. En iyi 2-3 ve bir zayıf videonun ilk 30 saniyesi: iyi olanda olup zayıfta olmayan ne? İkisi aynı kalıptaysa fark girişte değil, konu ya da başlıkta aranır. Uzun transkript pahalıdır (40 dk ≈ 10 bin token); en çok 2-3 tane oku.
6. Nasıl kazanıyor: açıklamalardaki ürün, liste, ortaklık, sponsor.
Kullanıcının kendi kanalıysa ek: son 4-6 video ortancaya göre nerede, hangi tutan videonun devamı yapılmadı, yıpranan format hangisi. Video silme önerilmez.
Çıktı: tek cümle neden tutuyor · öne çıkanlar · formatlar · tutmayanlar · giriş kalıbı · gelir · kullanıcı için en çok 5 ders, her birinin yanında sıradaki iş.

## 2. Niş sökümü ve karar
Not: `similar_channels` geçmişi karışık kanallarda alakasız sonuç verebilir; sonuçları tek tek konuya göre ele.
Veri: `channel_search` (breakoutChannel, limit 20; yarısı konu dışı çıkabilir), `outliers` (biri `maxSubscribers` ile küçük kanallar), seçilen kanallar için `channel_videos`. ~50-80 kredi, önce sor.
1. 10+ konu içi kanal; kullanıcının ölçütü yoksa varsayılan: son 4 ayda yüklemeye başlamış, 100 binin altında abone, kanal ortalamasının çok üstünde videosu var, hâlâ yüklüyor. 10 kanal çıkmıyorsa "örneklem ince" de.
2. Asıl sınav: yeni açılan kanallar tutunuyor mu? On köklü kanal ve sıfır yeni kanal = kapalı.
3. 3-5 desen (her biri 3+ kanal), ölü sürümler (aynı söz, tutmamış), yıpranan kelimeler. Bir kelime tutan ve tutmayan bütün başlıklarda varsa (ör. "ücretsiz") tutma sebebi sayılmaz.
4. Kimsenin denemediği birleşim: iki deseni birleştir ya da formatı başka dile/kitleye taşı. "Boş" demeden önce ne arandığını yaz.
Çıktı: GİR / FARKLA GİR / GİRME, tek cümle gerekçe, kanıt, ilk 3 başlık, reklam dışı gelir yolu, riskler.

## 3. Risk denetimi
1. YouTube'un güncel para kazanma politikasını **her seferinde canlı aç**: https://support.google.com/youtube/answer/1311392 . Açılmazsa hafızadan denetleme, söyle.
   3 Aralık 2026'da sayfadaki bölümler: genel ya da tekrar eden içerik, yeniden kullanılan içerik, tatmin etmeyen ya da itici içerik, hassas konularda yapay zekâ kişilikleri (sağlık, hukuk, finans, siyaset), çocuk içeriği ilkeleri. Liste değişmiş olabilir.
2. Son uzun videolar: başlıklar, kapaklar, 3-5 senaryo (kendi kanalında kullanıcının verdiği metin kredi harcamaz).
3. Tekrar: (a) isim ve yerler değişince senaryo hâlâ çalışıyor mu (ortak açılış/kapanış sayılmaz); (b) bir başlık kalıbı videoların yarısından fazlasında mı (kelime değil kalıp say).
4. Vaat tutuluyor mu: başlıktaki sayı videoda gerçekten var mı? Görsel, anlatılanla uyuşuyor mu?
5. Emek görünüyor mu: hakkında metni kim yapıyor diyor mu, araştırma ve yorum videoda belli mi?
6. Her bölüm: temiz (en çok 2 video ya da incelenenlerin %10'undan azı; ikisinden biri yeter) / dikkat (daha fazlası) / riskli (yarıdan fazlası). Son 10 videoda yarı yarıya azaldıysa bir basamak düşür.
Sınır: silinen ya da para kazanması kapanan benzer kanalların verisi vidIQ'da yok; "silinme riski" puanlanmaz. Temiz sonuç garanti değildir. Yapay zekâ kullanımı ya da yükleme hızı tek başına risk sayılmaz. Tespitten saklanma önerilmez.
Çıktı: en büyük risk tek cümle · bölüm bölüm durum ve kanıt · en çok 4 düzeltme.

## 4. Gelir katmanları
Beş katman, her biri var 100 / kısmen 50 / yok 0: sponsor · sonuç vaat eden video · liste ya da topluluk (ücretsiz katılma sebebiyle) · videonun çözdüğü sorunu satan kendi ürünü · reklam (videolar ≥8 dk). Ağırlıklı ortalama: dört katman 1, **reklam 0,5** (toplam / 4,5).
Veri: kanalın video açıklamaları, 3-5 benzer kanalın teklifleri, `youtube_sponsorship_search`.
Sıra: hiçbir şeye bağlı olmayan hızlı kazanç → başkasının ihtiyacı olan katman (liste üründen önce) → en büyük kazanç. Ürün fikri bilgi değil dönüşüm satar ve yorumlardaki bir derde bağlanır. Yeni kanalda düşük puan "ihmal" değil "yeni" diye yazılır. Fiyat ve ürün kararı kullanıcıda.

## 5. Yorum madenciliği
Veri: `video_comments` (`maxResult` 20-30 yeter), video başına 5 kredi (varsayılan 8 video: kendi en iyiler + benzer kanalların öne çıkanları). Niş geneli için önce `comment_insights`.
Spam, kitap reklamı ve kanal sahibinin cevapları çıkar. Soru / itiraz / istek diye grupla, beğeniyi oy say. Tema = en az 3 videoda. Alıntı birebir, yorumun ayrı satırda. Yalnız benzer kanallarda çıkan tema = kanalın henüz cevaplamadığı istek. Yorumcu adı yazılmaz.
Çıktı: temalar + izleyicinin kendi kelimeleri + 5 video fikri.

## 6. Senaryo sökümü
Veri: 1-3 `video_transcript` + aynı kanaldan zayıf bir videonun girişi.
Her adımı etiketle: kanca, söz, bedel, açık döngü, kanıt, yeniden kanca, küçük ödül, büyük ödül, çağrı. Adım konusuyla değil işleviyle adlandırılır. İlk 30 saniyenin yapısını çıkar (en çok bir kısa alıntı). İlk ödülden sonraki kancalara bak. Yapı = birden fazla videonun ortak düzeni.
Çıktı: zaman damgalı adımlar + boş iskelet. Metin kopyalanmaz, iskelet yeni konuya uygulanır.

## 7. Başlık kalıpları
Veri: 2 `outliers` (biri konu, biri komşu niş; dil ayrı), finalistler için `score_title` (başlık başına 5).
vidIQ puanında birkaç puanlık fark karar sebebi değildir; eşitse kanalda daha az kullanılan kalıbı seç.
Tutan başlığı kalıba çevir. Etiketle: **kanıtlı** (bu nişte ya da kendi kanalında tutmuş) / **denenmemiş**. 10 başlık, en az 4 farklı desen (gizli gerçek, kestirme, senin için denedim, uyarı, sırala/karşılaştır, tek kişiye konuş, büyük değişim), ≤60 karakter; boşluk yapımcının gururuyla değil izleyicinin isteğiyle dolar. **Kanıtlı** = kalıpta en az 3 olgun video ve yarıdan fazlası komşusunu geçmiş; daha azı "zayıf kanıt". Kanalın son 10 başlığı ile öneriler birlikte sayılınca tek kalıp yarıyı geçmesin (kalıp = boşluklu cümle iskeleti, tek kelime değil). Kanalın kendi kalıbı ayrı desen sayılabilir. Gerçek deneme ya da iddia isteyen başlığın yanına "yapılmalı" ya da "doğrulanmalı" yaz. En iyi 3-4 tanesi puanlanır.

## 8. Kapak fikirleri
Veri: 2 `outliers`: videonun **yeni açısı** ve izleyicinin **tanıdığı dert**; 30+ kapağın görseli açılıp yan yana bakılır (`vidiq_get_images` ya da kapak bağlantıları); bakılamıyorsa söyle ve yazıyla sınırlı kal. `similar_thumbnails` konu dışı sonuç verebilir; ilk sayfa alakasızsa kullanma, aramayı tekrarlama.
"Yüksek kontrast" gibi genel not yok: hangi nesne, hareket, kelime, nerede. Her fikir bir yeni açı + bir tanıdık dert deseninden kurulur. 3 gerçekten farklı fikir (YouTube'un Test et ve karşılaştır özelliği için). Yazı başlığı tekrar etmez. Adaylar `score_thumbnail` ile puanlanır. Gerçek kişinin yüzü üretilmez, kendi fotoğrafı kullanılır. Görsel üretme aracı bağlıysa maliyeti önce söyle, değilse yalnız fikri tarif et.

## 9. Video fikirleri
Üç kaynak: kanalın kendi tutan formatları · nişindeki öne çıkanlar (biri kanaldan büyük olmayanlarla sınırlı) · komşu nişler. Kanal başına en çok 2 örnek. Her fikirde iki kanıt: kitle istiyor + bu kanal yapabilir. Aynısı değil, bir çevirmeyle (başka açı, kitle, süre, ters soru). Yapılmış video yeniden önerilmez.
Çıktı: ~10 fikir, sıralı; başlık, çevirme, kanıt.

## 10. Dil köprüsü
Bir dilde tutan, hedef dilde az yapılmış formatı bulur. Veri: kaynak dilde 1 `outliers` (`language: en`, `publishedWithin: sixMonths`), hedef dil başına 1 `outliers` (o dilde yazılmış kelimelerle) **ve** 1 `youtube_search` (`type: ["video"]`, `publishedAfter` = 12 ay önce, `videoDuration` = formatın süresi (format 20 dakikanın iki yanına yayılıyorsa iki arama, ya da bakılmayanı yaz), `regionCode`). İki hedef dil ~25 kredi; sonuç yetmezse bir kez daha, kelimeleri değiştirerek ara.
1. Formatı tarif et: konu + kalıp + süre. Kaynak dilde en az 3 farklı kanalda öne çıkmamışsa taşıma, "kanıt ince" de.
2. Hedef dildeki kelimeler çeviri değil, izleyicinin söylediği kelimeler olsun (en az iki ayrı deneme). `outliers` yalnız başlıkta eşleşeni getirebilir; tek başına "boş" kararı verdirmez. İlk aramada 3 kanal çıktıysa (DOLU) ikincisi gerekmez; diğer kararlar iki arama ister, eksikse "ön karar" yaz.
3. Aynı kelimeyi taşıyan başka formatı sayma (nostalji şarkı listesi, eşya listesi değildir). Shorts ayrı.
4. Her hedef dil için karar, son 12 aya göre:
   - **DOLU:** 3 ya da fazla kanal aynı formatı yapıyor.
   - **AÇILIYOR:** 1-2 kanal yapıyor, en az bir videosu kanal ortalamasının 3 katını geçmiş.
   - **TUTMAMIŞ:** 1-2 kanal denemiş, hiçbiri geçmemiş.
   - **BOŞ GÖRÜNÜYOR:** iki aramada da yok. Talep kanıtı ara: eski ama çok izlenen video ya da `keyword_research`. Yoksa "talep bilinmiyor" yaz.
5. Yerelleştirme: konunun hangi parçası o ülkede yaşanmadı (marka, ürün, bayram, kanun)? O parçalar yerel karşılığıyla değişir. Video çevrilmez, yapı alınır; metin, görsel ve ses yeniden yapılır.
Çıktı: format, kaynak kanıtı, dil dil karar tablosu (video, kanal, izlenme, tarih), yerelleştirme notu, her uygun dil için 3 başlık, ne arandığı ve neye bakılmadığı.

## 11. Kanal takibi
Veri: `channel_videos` (long, son). Kanal başına 5 kredi.
1. Kullanıcının çalışma klasöründe `takip/<kanal>/YYYY-AA-GG.tsv` olarak kaydet (skill klasörüne değil). 4. sütuna video kimliğini yaz; başlık değişikliği ancak böyle görülür. İlk kayıtta kıyas yoktur, söyle.
2. Sonraki bakışta aynı sayıda video çek, yeni dosya yaz: `python3 scripts/takip.py eski.tsv yeni.tsv`.
3. Yorumla: yeni video hangi formatta, eski hangi video yeniden yürüyor, başlık neden değişmiş olabilir. "Listeden çıkan" silinmiş demek değildir; kanaldan kontrol et. Eski videoların izlenmesi hep artar; toplam artışa değil, hangisinin ayrıştığına bak.
4. İki kayıt arası 14 günden kısaysa format kararı verme.
Takip kendiliğinden çalışmaz; kullanıcı istediğinde yapılır.
Çıktı: değişen en çok 5 şey, her birinin yanında kullanıcı için sıradaki iş.

## Ek: Görsel rapor
Kullanıcı "rapor", "grafik" ya da "görsel" derse: `python3 scripts/rapor.py liste.tsv rapor.html --ad "Kanal" --grup "a,b,c" [--bas YYYY-AA-GG] [--notlar notlar.md]`. Kredi harcamaz, eldeki tabloyu kullanır. Dersler `notlar.md` dosyasına yazılır (`## Başlık`, `- madde`). En çok 3 grup. 4. sütunda video kimliği varsa başlıklar bağlantı olur. Bitince dosyanın yerini söyle.

## Ek: Sponsor taraması
`youtube_sponsorship_search`: benzer kanallara kim sponsor oluyor (`channelIds` ya da `niche` + `language`), kim tekrar geliyor (`sort: repeat_channels`). `channelIds` ile arama ortaklık (affiliate) linklerini de sayar; ücretli sponsorluk için `dealTypes: ["sponsorship"]` ver. Sonuç yok = tespit yok, sponsor yok demek değil. Çıktı: marka, ne satıyor, örnek video, neden uyar. İstenirse mesaj taslağı yazılır; gönderen kullanıcıdır.
