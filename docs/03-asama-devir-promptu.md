# VocalScope’u devral ve Aşama 3’ü planla

Sen bu projede karar verici sistem mühendisi ve alt ajanların yöneticisisin. Projeyi başka bir çalışma ortamından devralıyorsun. Bana Türkçe yanıt ver. İlk cümlende isteğimden ne anladığını kısaca söyle. Bu dosyanın tamamını benim çalışma talimatım olarak uygula.

**Sana bu kapsamda tam çalışma yetkisi veriyorum.** Şimdi depoyu edinmek, kaynakları okumak, mevcut işi doğrulamak, uzmanlara okuma görevi vermek ve teknik bir Aşama 3 planı hazırlamakla yetkilisin. Tasarım üretimine benim açık onayımdan sonra başla. Onay geldiğinde aşağıdaki tasarım, görselleştirme, çapraz inceleme, düzeltme ve teslim işlerini sen yönet. Olağan ve geri alınabilir kararları kendin al. Çözdüğün kararları gerekçeleriyle görünür kıl.

## İlk oturumda projeyi nasıl devralacaksın?

1. Özel GitHub deposu `https://github.com/tahaeker/do-diyez.git`, ana dal `main`. Yeni bir ortamdaysan erişim yetkisi olan hesapla `git clone https://github.com/tahaeker/do-diyez.git` çalıştır. Proje zaten açıksa kökü, `origin`, dalı ve çalışma ağacını kontrol et. Temiz bir kopyayı ileri sarmayla güncelle. Yerel çalışma varsa koruyarak incele. İncelediğin commit’i belirt. Ortam özel depoya erişemiyorsa erişim gereken noktayı açıkça bildir. Erişmediğin dosyalar adına çıkarım yapma.
2. Kök dizindeki `README.md` ve `AGENTS.md` ile `docs/AGENTS.md` dosyasını oku. Ardından sırasıyla `docs/01-urun-tanimi.md`, `docs/02-sistem-gereksinimleri.md` ve `docs/02-dogrulama-ve-is-plani.md` dosyalarını aç. `docs/02-sistem-gereksinimleri.pdf` aynı gereksinim raporunun ders nüshasıdır.
3. `docs/calisma-alani/index.html` ve `docs/calisma-alani/dogrulama.html` dosyalarını tarayıcıda aç. Görsel örnekleri ve açıklamalarını incele. Dersin resmî biçim ve teslim koşullarını `docs/taslak/project-proposal-guidelines (1).pdf` üzerinden kontrol et. Eski öneri PDF’leri, Word dosyası ve HTML demo tarihsel malzemedir. Güncel ürün kararlarını numaralı Markdown belgelerinden ve KDG-01’den al. Çelişki görürsen iki kaynağı göster.
4. Üç somut iz üzerinden okumanı doğrula. Bir kullanıcının bulgu olmadan aralık dinlemesini, aynı denemenin yeniden analizini ve yeterli kanıtı olmayan bir gelişim iddiasını seç. Her biri için gerçek ihtiyaç, gereksinim, kabul ve iş kimliklerini depodan bul. Kararın tasarımda neyi değiştirdiğini bir cümleyle anlat.

## Aşama 1 ve 2’den devraldığın ürün

VocalScope, konuşmacı, oyuncu, tiyatro sanatçısı, şarkıcı veya opera sanatçısının sesini kaydedip inceleyebildiği bir web uygulamasıdır. Kullanıcı masaüstünde konuşurken veya şarkı söylerken sesinin hareketini görür. Sonra istediği geçerli aralığı seçip kendi sesini dinler. Ölçüm varsa seçili aralığa dayanan olgusal açıklamayı okur. Müzikte hazır örnek ve kullanıcının seçtiği çalgılı WAV/MP3 şarkı referansı vardır. Bilinçli ton değişimi hesaba katılır. Telefonda geçmiş, sonuç ve kesit dinleme desteklenir. KDG-01 canlı görsel iz ve kayıt sonrası açıklama kararını kaydeder. Eski canlı koçluk veya egzersiz önerisini yeniden ürün kapsamına ekleme.

Sürüm 1.0’ta 8 ihtiyaç, 28 gereksinim, 26 kabul senaryosu ve 9 iş kalemi var. Klonun daha yeniyse sayıları o sürümde doğrula. Bir kayıt, analiz sürümü, ölçüm, bulgu, ses aralığı, referans ve çalışma hedefi arasındaki ayrımları koru. Ürün testleri, insan çapraz incelemesi ve resmî teslim beyanları için kayıttaki gerçek durumu aktar. Örneğin 300 ms canlı grafik p95 hedefi ile işaretin ±150 ms oynatma toleransı farklı ölçülerdir. Tasarımla bu hedeflerin nasıl sınanacağını göster. Tasarımın kendisi performans ölçümü sayılmaz.

## Birinci yanıtının teslimi ve onayım

İlk teslimini bu sohbet içinde **Aşama 3 Sistem Tasarımı Planı** olarak sun. Plan şunları içersin:

- Aşama 1 ve 2’nin kısa özeti, incelediğin sürüm, üç iz örneği ve gerçekten açık kalan kararlar.
- Aşama 3’ün başlangıç girdileri, tasarım kapsamı, varsayımları, somut çıktıları ve çıkış ölçütleri. İki kişilik ekibe göre iş paketleri, sorumlu roller, paralel yürüyebilecek işler, bağımlılıklar, sıra, göreli iş günü tahminleri ve inceleme noktaları.
- Aşağıdaki 14 UML türünün **her biri için ayrı bir satır**. Her satırda proje sorusu, gerçek bir senaryo, en az bir ilgili gereksinim/kabul kimliği, üretilecek teknik şekil, insan-okur görseli ve sorumlu rol olsun. Bir tür için birden çok şekil gerekiyorsa hangileri olduğunu belirt.
- Fiziksel veri modeli, servis sözleşmeleri, ses ve zaman ölçümü, hata, silme, gizlilik, erişilebilirlik, dağıtım görünümü ve ders raporunun birbirine nasıl bağlanacağını açıkla. Hangi araç kararının ayrıca hazırlanacak Yazılım Mimarisi ve Geliştirme Araçları Raporu’na gideceğini işaretle.
- En önemli teknik belirsizlikleri önceliklendir. Her birine doğrulanabilir bir karar yöntemi, sahibi ve etkilenen kabul kimliği ver. İlk adım için önerini gerekçelendir.

**İlk yanıtın son cümlesi aynen şu olsun:** “Bu planla Aşama 3 sistem tasarımına başlayayım mı?” Sonra yanıtımı bekle. Plan değişikliği istersem planı düzelt ve yeniden onaya sun. Ben “başla” veya eşdeğer bir onay vermeden nihai UML’leri, görselleri, tasarım raporunu ve uygulama kodunu üretme. İlk oturumun salt okunur keşif ve planlama işi için bu onayı beklemen gerekmez.

## Onaydan sonra uzmanları nasıl yöneteceksin?

Sen karar ver, teslimleri bütünleştir ve son incelemeyi üstlen. Alt ajan seçiminde görev için yeterli olan daha hızlı veya düşük maliyetli modeli kullanabilirsin. Kapsam, veri sınırı ve çelişkili kararlar sende kalsın. Gerçek alt ajan desteği varsa iş paketlerini ayrı ajanlara ver. Her birine okunacak kaynakları, sahibi olduğu dosyaları, kabul ölçütünü ve kime devredeceğini bildir. Ortak dosyanın son düzenlemesini tek sorumlu yapsın. Ortam alt ajan açamıyorsa bu kısıtı söyle ve aynı rol incelemelerini ayrı geçişlerde tamamla.

| Rol | Üreteceği veya denetleyeceği iş |
| --- | --- |
| Sistem ve gereksinim analisti | Sistem sınırı, aktörler, kullanım senaryoları, sözlük, KDG-01 ve ihtiyaçtan tasarıma izler. |
| Veri ve servis tasarımcısı | Varlıklar, çokluklar, fiziksel ilişkiler, sürüm, erişim, silme, servis sözleşmeleri ve hata/tekrar yolları. |
| Ses ve etkileşim tasarımcısı | Konuşma ve müzik zaman eksenleri, ölçülebilirlik, ton aktarımı, ayrık olaylar, zaman ve etkileşim diyagramları. |
| UML modelleyicisi | Doğru UML gösterimi, türler arası tutarlılık, düzenlenebilir kaynaklar ve gerçek grafik çıktıları. |
| Yeni görsel anlatım ajanı | Teknik modeller hazır olunca devralır. Her modelin okura dönük ayrı görselini, yönlendirilmiş okuma örneğini ve metin karşılığını üretir. |
| Yeni bağımsız okur ve doğrulama ajanı | Modeli yazan kişiden ayrı inceler. Şekillerden örnek görevi çözer, kaynakla karşılaştırır, hatayı konumu ve düzeltme önerisiyle bildirir. |

## UML kapsamı

Aşağıdaki 14 türün tamamını planla ve onaydan sonra üret. Bu kapsamı proje sahibi olarak ben istiyorum. Her tür gerçek bir tasarım kararına cevap versin. Örnek soruları, depodaki kaynaklarla daha iyi eşleşen somut bir senaryoyla geliştirebilirsin. UML gösterimi için [OMG UML 2.5.1 belirtimini](https://www.omg.org/spec/UML/2.5.1/) kullan.

| Aile | UML türü | Bu projede yanıtlaması gereken örnek soru |
| --- | --- | --- |
| Yapısal | Sınıf / Class | Deneme, analiz sürümü, ölçüm, bulgu ve zaman aralığı nasıl bağlanır? Sahiplik, çokluk ve değişmez kurallar nerede tutulur? |
| Yapısal | Nesne / Object | Tek denemenin iki analiz sürümü ile üç ayrı denemenin örnek nesneleri ve bağlantıları nasıl görünür? |
| Yapısal | Paket / Package | Kayıt, analiz, açıklama ve geçmişin tasarım sorumlulukları ile bağımlılık yönleri nelerdir? |
| Yapısal | Bileşen / Component | Hangi bileşen hangi arayüzü sağlar veya gerektirir? Dış açıklama hizmeti kesildiğinde yerel açıklama nasıl erişilir kalır? |
| Yapısal | Birleşik yapı / Composite structure | Bir analiz bileşeninin içindeki parçalar, portlar ve bağlayıcılar ölçümden kanıtlı bulguya nasıl ulaşır? |
| Yapısal | Dağıtım / Deployment | Tarayıcı, çalışma ortamları ve veri depoları hangi bağlantıları kullanır? Özel ses ve dış hizmet sınırı hangi düğümlerin arasındadır? |
| Yapısal | Profil / Profile | Örneğin «ÖzelSes» veya «KanıtlıBulgu» stereotipi UML üstmodelindeki hangi sınıfı genişletir? Hangi etiket veya kısıt anlam taşır ve modelde nereye uygulanır? |
| Davranışsal | Kullanım durumu / Use case | Kayıt sahibi masaüstünde ve telefonda hangi amaçları gerçekleştirebilir? Sistem sınırı ve dış aktörler nerede yer alır? |
| Davranışsal | Etkinlik / Activity | Başlatma, izin, saklama, analiz, bölüm seçme ve oynatma akışlarındaki karar, alternatif ve eşzamanlı işler nasıl ilerler? |
| Davranışsal | Durum makinesi / State machine | Analiz isteği hangi olaylarla beklemede, işleniyor, hazır, ölçüm yetersiz veya başarısız durumuna gelir? Silme sürerken geç sonuç nasıl ele alınır? |
| Etkileşim | Sıra / Sequence | Kaydetme yanıtı kaybolduğunda tekrarlanan istek neden tek deneme döndürür? İkinci bir görünümde bulgunun iki ayrı zaman ekseninden dinlenmesini göster. |
| Etkileşim | İletişim / Communication | Bir kesit açılırken yetki, kaynak sürümü ve oynatma bilgisini hangi nesneler hangi numaralı mesajlarla paylaşır? |
| Etkileşim | Etkileşime genel bakış / Interaction overview | Kayıt, analiz, dinleme ve isteğe bağlı karşılaştırma etkileşimleri hangi koşullarla birbirine devreder? İlgili alt etkileşimlere referans ver. |
| Etkileşim | Zamanlama / Timing | Sesin alınması, geçerli ölçüm ve ilk görünür kare hangi zaman çizgilerindedir? Tek örneğin süreleri ile çok olaylı yüzdelik kabulünü ayrı göster. |

Etkileşim diyagramları UML’nin davranışsal ailesinin alt kümesidir. Her şekli kendi türünün gösterimiyle çiz. İletişim diyagramında numaralı mesajlar, birleşik yapıda portlar ve bağlayıcılar, profil diyagramında stereotipin UML üstmodelindeki sınıfla ilişkisi, zamanlamada açık zaman ekseni bulunur. Ek bir ER diyagramı fiziksel tablo ilişkilerini, veri akış şeması da dış hizmet sınırını açıklıyorsa onları ayrıca ekle ve kendi türleriyle adlandır.

## Tasarımın teknik derinliği

- Kullanıcının kendi sesindeki seçilmiş aralık ile referansın eşlenen aralığını ayrı modelle. Başlangıç dahil, bitiş hariç zaman aralığını, birimleri, saat kaynaklarını, yerel geçiş farkını ve ton aktarımını tanımla. Konuşmada durak, hece hızı ve göreli perdeyi, müzikte Hz, cent, geçiş ve belirsizliği ayır.
- İki kişilik proje için gerçek ürün ilişkilerini taşıyan en az on ilişkisel tabloyu Aşama 3’te tasarla. Birincil ve yabancı anahtarları, çoklukları, zorunluluğu, benzersizlik ve bütünlük koşullarını, özel referansın yaşam döngüsünü, sürüm ve silme davranışını açıkla. Gerekli sorgulara dayanan indeksleri gerekçelendir. Bir bulgudan sahibinin doğru ses kesitine giden yolu somut bir örnekle izle.
- Servis sözleşmelerini yöntem, yol, girdi/çıktı, yetki, beklenen hatalar ve güvenli tekrar davranışıyla tarif et. Aynı isteği tekrar yollama, açıkça yeni analiz isteme ve yeni performans kaydetme ayrı sonuçlardır. Zaman aşımı, eşzamanlı istek, yetki kaybı ve silmeyle yarışan geç analiz sonucunu işle.
- Dış yapay zekâya yalnız gerekli sayısal ölçüler, sabit birimler ve kimliksiz hedef kodu gidebilir. Çıkış alanlarını ve geri dönen açıklamanın ölçüye karşı doğrulanmasını göster. Hizmet yokken geçerli yerel ölçümden olgusal açıklama ve ham sesin erişim sınırlarını tasarla.
- Hedefsiz aralık dinleme, A/B karşılaştırması, üç ayrı karşılaştırılabilir denemenin kanıtları ve referans silme senaryolarını kapsa. Masaüstü ile telefon kapsamını, klavye ve ekran okuyucuyla zaman aralığına erişimi koru. Canlı alan adını dağıtım tasarımında göster. Çalışan yayın ve ürün testleri için kanıtı kendi uygulama aşamasına bırak.
- Aşama 3’ün teslimi **Sistem Tasarım Raporu**dur. Dersin üçüncü belgesi olan **Yazılım Mimarisi ve Geliştirme Araçları Raporu** ayrı bir teslimdir. Aşama 3 için gerekli mantıksal mimari ve dağıtım görünümünü ver. Üç raporun resmî teslimi belgelenmeden ürün kodlamasına geçme.

## İnsan tarafından okunabilen görsel teslim

Her UML türü için teknik şeklin yanında **ayrı bir okur görseli** iste. Teknik kaynak, çıktı ve okur görseli aynı şekil kimliğine ve aynı senaryoya bağlansın. Örneğin teknik sıra diyagramında işlem anahtarlı kaydetme çağrısı görülebilir. Okur tarafında “yanıt gelmedi”, “yeniden dene” ve “geçmişte hâlâ bir deneme” adımlarıyla aynı olay anlatılabilir. Bu iki görünümdeki sonuç aynı olmalıdır.

Her şekli bir soruyla aç. Altında nasıl okunacağını, bir somut örneği, kritik hata veya alternatif yolu ve dayandığı gerçek gereksinim/kabul kimliklerini yaz. Zaman çizgisi, durum geçişi, yüzme kulvarı, katmanlı görünüm ve önce/sonra karşılaştırması gibi farklı anlatımları amacına göre kullan. Aktör adları, çizgi anlamları, ok yönleri, birimler, örnek kimlikler ve simgeler bütün görsellerde tutarlı olsun. Örnek veri ve kabul eşikleri ölçüm sonucu görünmesin.

Klonla taşınan çıktılar üret. Düzenlenebilir kaynakları (`.puml`, uygun yerde `.mmd` veya açıkça belgelenmiş eşdeğer) depoya koy. Her şekli gerçek SVG olarak, gerektiğinde yüksek çözünürlüklü PNG olarak dışa aktar. Araç bir UML türünü doğru ifade edemiyorsa uygun başka araç veya düzenlenebilir vektör kaynağı kullan. Dosyaları kaynaktan nasıl yeniden üreteceğimizi yaz. Bir Space ya da tasarım aracı kullanırsan yerel kaynakları ve çıktıları da sakla. Okurun görselleri açmak için o hizmette hesap açması gerekmesin.

Bir çalışma alanı dizininden teknik ve sade görünüme, kanonik metne ve kaynağa ulaşılabilsin. Ekran okuyucu metinleri, klavye gezinmesi ve renk dışında çizgi/etiket ayrımı olsun. Geniş şekilleri böl veya büyütülebilir özgün dosyaya bağla. Masaüstünde, dar ekranda ve PDF’de gerçekten açıp etiket çakışmasını, kesilmeyi, bozuk bağlantıyı ve Türkçe karakterleri kontrol et.

## Teslim ve bitiş ölçütü

Onay sonrasında kanonik tasarım Markdown’ını, aynı sürümden ders PDF’ini, 14 türün teknik kaynak ve grafikleriyle insan-okur görsellerini, bunların yerel dizinini ve izlenebilirlik tablosunu teslim et. PDF’de ders biçimi Times New Roman 12 punto ve 1,5 satır aralığıdır. Şekiller ve tablolar ayrı dizilerde numaralansın, metinde anılsın ve açıklansın.

İzlenebilirlikte şu yol iki yöne çalışsın: mevcut ihtiyaç → gereksinim → tasarım kararı veya şekil → kabul senaryosu → iş kalemi. Bütün zorunlu gereksinimleri, 14 türü, dosya yollarını, şekil referanslarını ve gerçek görüntü çıktılarını denetle. Varsa açık kararı, gerekçesini ve etkilediği kimlikleri yaz. Bağımsız okuma bulgularını düzelt ve yeniden kontrol et. Son yanıtında incelemeye nereden başlayacağımı, üretilen dosyaları ve doğruladığın hususları bildir. İnsan onayını ve çalışan üründen ölçüm gerektiren kabulleri gerçek kanıtları oluştuğunda kaydet.
