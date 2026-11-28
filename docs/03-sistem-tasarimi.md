# VocalScope · Sistem Tasarım Raporu

**Aşama 3 · Sürüm 1.0 · 26 Kasım 2026**  
Sude Yıldırım (230201075) ve Yasin Taha Eker (230201042)

## 1. Kullanıcı neyi görebilir, neyi dinleyebilir?

Bir şarkıcı nakaratı kaydederken ikinci notaya geç kaldığını grafikte sezer. Kaydı bitirir, geçişin çevresini seçer, önce kendi söyleyişini, sonra parçadaki karşılığını dinler. Bir oyuncu ise bir repliğin iki okuyuşunu hedef belirlemeden arka arkaya dinler. İki durumda da yorumun son sözü kullanıcıya aittir. Tasarımın temel birimi, kaynağı bilinen ve tekrar dinlenebilen bir **ses aralığıdır**.

Bu rapor, [Ürün Tanımı](01-urun-tanimi.md), [Sistem Gereksinimleri Raporu](02-sistem-gereksinimleri.md) ve [Doğrulama ve İş Planı](02-dogrulama-ve-is-plani.md) sürüm 1.0'ı tasarıma dönüştürür. KDG-01 kararı kayıt sırasında canlı görsel iz, kayıt sonrasında olgusal açıklama öngörür. “İzle, sonra dinle” akışında hedef çizgisi kayıt sırasında görünür. Deneme ve referans seslerinin oynatma kontrolleri kayıt bitince açılır. Böylece referans hoparlörden mikrofona tekrar girmez.

Tasarımın somut ekleri [çevrimdışı görsel çalışma alanı](calisma-alani/tasarim.html), [servis sözleşmesi](tasarim/sozlesmeler/openapi.yaml), [ilişkisel şema](tasarim/sozlesmeler/veri-modeli.sql) ve [veri sözlüğüdür](tasarim/sozlesmeler/veri-sozlugu.md). Bu belge, kodlama öncesi üç ders raporunun ikincisidir. Resmî teslim, insan incelemesi ve çalışan ürünün kabul sonuçları ayrı kanıt gerektirir. [Ders yönergesi](taslak/project-proposal-guidelines%20%281%29.pdf)

## 2. Cihaz, kullanıcı ve sistem sınırı

**TK-01 · Kaydı ve canlı izi tarayıcıda tut.** Masaüstünde kullanıcı çalışma biçimini seçer, isterse hedef ve referans ekler, sonra “Kayda başla” ile mikrofon iznini ister. Tarayıcı izin, aygıt ve güncel kayıt durumunu metinle bildirir. Sesin ilk örneği denemenin sıfır noktasıdır. Ekranda kendi sesi düz, hedef kesikli çizilir. Ölçülemeyen alan tarama ve neden etiketi taşır. Referans hazırlanırken kullanıcının kendi izi çalışır. Mikrofon kapanırsa kayıt durur, yakalanan bölümün süresi görünür. Kullanıcı mevcut kısmı açıkça kaydedebilir, vazgeçebilir veya geçmişine dönebilir.

**TK-02 · Kaydetme kararını görünür kıl.** “Bitir ve kaydet” yakalamayı kapatır. Ses kalıcı olarak kabul edilene kadar ekranda “Gönderiliyor” veya “Kaydetmek için yeniden dene” görünür. Geçici ses ve işlem anahtarı yeniden deneme boyunca o sekmede tutulur. Sekmeyi kapatmak gönderilmemiş sesi kaybettirebileceği için bu durumda ayrılmadan önce kullanıcıya bildirilir. Bağlantı kesildiğinde açık oturumdaki yakalama ve yerel iz sürer. Korunan geçmişin açılması ve kalıcı kaydetme için sunucuya erişim gerekir.

Tablo 1, bir sesin mikrofondan geçmişe gidişinde her bileşenin sahibi olduğu kararı ve bir aksaklığın kullanıcıdaki karşılığını gösterir.

Tablo 1. Sistem sınırındaki sorumluluklar

| Bileşen | Sorumluluk | Aksaklıkta kullanıcının gördüğü |
| --- | --- | --- |
| Masaüstü tarayıcı | İzin, örnekleme, geçici ses, canlı ölçüm, çizim ve klavyeli seçim | Mikrofon veya izin hatası yazılır. Önceki kayıtlar açılabilir. |
| Web servisi | Oturum, sahiplik, istek tekrarı, geçmiş, oynatma ve silme | Gönderim yanıtı kaybolursa aynı işlem tekrar edilir. |
| Analiz işçisi | Referans melodisi hazırlama, sürümlü deneme ölçümleri ve kaynak eşlemesi | İşin gerçek durumu görünür. Saklanmış ses ayrıca dinlenir. |
| İlişkisel veritabanı ve özel ses deposu | Sahip, sürüm ve kanıt bağlantıları ile sesin kalıcı saklanması | Eksik ses başarı olarak bildirilmez. Silinmiş sesin erişimi kapanır. |
| İsteğe bağlı dış açıklama hizmeti | Seçili sayısal ölçülere dayanan sınırlı dil çıktısı | Yerel açıklama devreye girer. Saklanan kayıt ve grafik açılır. |

Telefonun ana girişi geçmiş listesidir. Listeden bir kaydı seçmek kaydın işlem durumunu, ölçüm listesini ve sesi açar. Windows Chrome, Windows Edge ve macOS Safari'de kayıt, canlı iz ve inceleme birlikte sınanır. Android Chrome ve iOS Safari'de geçmiş, sonuç ve oynatma sınanır. Hesaplar birbirinin özel sesine veya dosyadan hazırladığı referansa ulaşamaz. Hazır katalog örneği uygulamanın ortak referansıdır.

## 3. Ses, zaman ve karşılaştırma

**TK-03 · Her sesi kendi saatinde tut.** Tarayıcı örnek sayısını ve gerçek örnekleme hızını birlikte tutar. Kayıt içi süre, ilk örnekten itibaren örnek sayısının saniyedeki örnek sayısına bölünmesiyle bulunur. Çizim saati ve ağ isteğinin bitiş anı kaydın başlangıcını belirlemez. Kod çözme ya da yeniden örnekleme gecikmesi zaman çizelgesine taşınıyorsa başlangıç ofseti kalibrasyonla bulunur. Zaman bilgisi özel sesin saklanan veya çözülen sürümüne bağlanır. Farklı örnekleme hızında aynı pasaj aynı medya zamanına açılmalıdır. [W3C Web Audio API](https://www.w3.org/TR/webaudio-1.0/)

Hizmet sınırında bütün aralıklar tamsayı milisaniye ve **[başlangıç, bitiş)** biçimindedir. Başlangıç dahildir, bitiş hariçtir. Geçerlilik koşulu sıfır ≤ başlangıç < bitiş ≤ ilgili kaynağın süresidir. Ardışık kesitler ortak sınırdaki örneği iki kez oynatmaz. Oynatıcı milisaniyeyi ilgili sesin çözülen örnek dizisine çevirir. MP3 paketine yaklaşık atlama sonrası ilk istenen örneğe kadar çözüp kırpmak zaman kaymasını önler.

**TK-04 · Tonu ve zamanı bağımsız karşılaştır.** Referans hazırlanırken kaynak türü, sürümü, geçerli vokal bölgeleri, kaynak zamanları ve frekansları saklanır. Dosyada WAV/MP3 kapsayıcısı ve çözülebilir ses doğrulanır. Çalgılı yüklemede baskın vokal adayları süreklilik ve belirsizlik bakımından değerlendirilir. Kabul setinde sınanacak güven eşiği işlemci sürümüne bağlanır. Sessizlik, yalnız çalgı ve ayırt edilemeyen vokal ayrı işaretlenir. Kullanıcı eşleme kurulamayan bölümde de kendi sesini dinleyebilir.

Pasaj eşlemesi, referansın seçili başlangıcı ile denemenin girişini ortak bir işaret veya çevredeki güvenilir notalarla bağlar. İlk sürüm iki güvenilir işaret arasındaki kısa pasajı aynı yerel hızda karşılaştırır. Tempo kayarsa yeni bir bağımsız işaretle yeni pasaj eşlenir veya ilgili bölüm yetersiz gösterilir. İncelenen geçiş bu eşlemeyi doğrulayan bağımsız işaretlerden dışarıda tutulur. Geçişi kendi kendisine tam hizalamak ölçülmek istenen gecikmeyi siler. Güvenilir bağımsız işaret yoksa eşleme yetersiz gösterilir. Kayda başlamadan kullanıcı referansta pasaj girişini seçer. Kayıtta o pasaja geldiğinde masaüstünde giriş işareti bırakabilir. Bu iki işaret canlı hedef için ilk eşlemeyi verir. Kullanıcı giriş işareti bırakmazsa canlı ekranda kendi izi sürer. Kayıt sonrasında işçi çevredeki bağımsız nota veya durak örüntüsünü kontrol eder. Tutarlı ikinci işaret bulunamazsa kesin geçiş farkı yayımlamaz. Kayıt sonundaki doğrulanmış eşlemenin kaynağı ve sürümü sonuçla saklanır.

**Müzik örneği.** D1 denemesinde [24.000, 24.800) ms, R1 referansında [40.000, 40.800) ms aynı pasajdır. Pasaj başlangıcı daha önce D1'de 23.900 ms ve R1'de 39.900 ms olarak belirlenmiştir. Bu örnekte iki eksenin hızı aynıdır. Referansın ikinci notası 40.000 ms'de başlar. Denemedeki 24.220 ms geçişi kendi ekseninde 24.000 ms beklenen girişten **220 ms geçtir**. İki seçili kesit ayrı düğmelerle açılır. Bu seçim referansta ikinci notanın başını çalar. Önceki notadan geçişi de duymak isteyen kullanıcı başlangıcı 100 ms geri alır. D1 [23.900, 24.800) ve R1 [39.900, 40.800) ms olur. Böylece her iki kayıtta önceki notanın sonu da duyulur.

Ton seçimi bir tamsayı yarım ses farkıdır, varsayılanı sıfırdır. Aktarılmış hedef, özgün Hz × 2^(yarım ses / 12) ile bulunur. Hedef 440 Hz, seçim −2 ise yeni hedef yaklaşık 392 Hz olur. 392 Hz söyleyen bir kişi özgün hedefin yaklaşık 200 cent altında, seçtiği hedefin yaklaşık 0 cent yakınındadır. İşaretli perde farkı 1200 × log₂(ölçülen Hz / aktarılmış hedef Hz) değeridir. Pozitif değer daha tiz, negatif değer daha pes anlamına gelir. Yerel +220 ms geçiş farkı iki tonda da korunur. Referans düğmesi saklanan özgün kesiti oynatır ve bunu etiketler. Ton seçimi karşılaştırma hedefini değiştirir.

**Konuşma örneği.** “Bunu bugün yapacağız” repliğinin ilk okuyuşunda 18.420–18.700 ms arası 280 ms'lik bir durak olabilir. Etiketlenmiş sesli bölümlerde perde Hz ile gösterilir. İki sesli bölüm arasındaki yön aynı kişinin kaydındaki değişimi anlatır. Hece hızı, seçili pencerede duyulabilir hece sayısının duraklar dahil pencerenin saniye cinsinden süresine bölünmesidir. Örneğin altı saniyede 15 hece 2,5 hece/s eder. Kanıt bir sözcüğün önünde durulduğunu gösterebilir. Vurgunun oyuncunun istediği duyguyu taşıdığına oyuncu iki kaydı dinleyerek karar verir.

## 4. Ses kaydı, analiz sürümü ve kanıt

**TK-05 · Her bulguyu sürümlü ve dinlenebilir kıl.** Deneme, kullanıcının bir kez söylediği performanstır. Aynı ses için iki analiz sürümü bulunabilir. Her analiz kendi işlemci sürümünü, çalışma bağlamını, ölçümlerini ve gerekirse kullanılan referans sürümünü taşır. Yeni sürüm tamamlanırken önceki hazır sürüm açılabilir. Sürüm seçiminde geçmişteki bulgunun kaynağı korunur. Ölçüm, belirli bir aralık, tür, sayısal değer ve sabit birim taşır. Yetersiz bölge neden kodu taşır. Sıfır Hz ile kodlanan sessizlik geçerli bir perde sayılmaz.

Fiziksel şemada 18 ilişkisel tablo vardır. Hesap ve oturum erişimi belirler. Hedef ile deneme ayrı varlıklardır. Deneme ve özel sesinin kaydı, referansın kaynağı, sürümleri ve melodi bölümleriyle ayrı saklanır. Sürümün zaman serisi bölümleri ölçülebilen ses ile boşlukları taşır. Analiz, kullanılan referans, kanıt aralığı, ölçüm ve bulgu arasındaki yabancı anahtarlar kaynaklar arası karışmayı önler. Özet ve dayanakları eğilimi izlenebilir kılar. İşlem anahtarı ile silme kayıtları eşzamanlılık ve geri yüklemeyi yönetir. Anahtarlar, çokluklar, indeks gerekçeleri ve örnek sorgu [veri sözlüğünde](tasarim/sozlesmeler/veri-sozlugu.md), uygulanabilir kısıtlar [PostgreSQL şemasında](tasarim/sozlesmeler/veri-modeli.sql) yer alır.

**Bir bulgunun izini sürmek.** Sunucu oturumdan sahibini çözer. Bulgunun ölçümüne, o ölçümün kanıt aralığına, analize ve D1 denemesine gider. Kullanıcının D1'in sahibi olduğunu ve silme durumunu doğrular. D1'in örnek zamanındaki aralığı özel sesten çözer. Karşılık gelen referans istendiğinde ayrıca analiz girdisinin kullandığı R1 sürümü ve R1'in kendi aralığı doğrulanır. Bu sıra, aynı saniyedeki başka bir kaydın veya yeni bir analiz sürümünün sesinin açılmasını önler.

**TK-06 · Dinleme ve gelişim için farklı kanıt iste.** Geçerli bir aralığı açmak için bulgu, hedef veya ölçüm gerekmez. İki ayrı denemede seçili aralıklar nitel A/B dinleme için yeterlidir. A ve B'nin sırası, aralığı ve varsa hedef, pasaj ve ton farkları ayrı etiketlenir. Sayısal kıyas için ortak hedef, aynı pasaj, uyumlu ton temeli, ölçek, geçerli ölçüm ve karşılaştırılabilir analiz tanımı gerekir. Eski sürümler ancak aynı tanıma göre hesaplanmışsa eşdeğer sayılır. Bir denemenin iki analizi kanıt sayısını artırmaz.

Eğilim en az üç ayrı denemeye ve her biri için açılabilen kesite dayanır. Aynı ölçünün hedefe mutlak uzaklığı zaman sırasıyla karşılaştırılır. Belirsizlik sınırı ölçüm sürümüne ve etiketli kalibrasyona bağlıdır. Komşu iki denemedeki fark için iki ölçünün 95. yüzdelik belirsizlik payları toplanır. Bu paylardan biri bilinmiyorsa sayısal yön yayımlanmaz. Ardışık uzaklık farkları bu sınır içinde kalıyorsa durağan, anlamlı farkların hepsi aynı yöndeyse yaklaşma veya uzaklaşma, iki yöndeyse karışık yazılır. Örneğin +600, +350, +100 ms geçiş farkları, her iki azalma belirsizliği aşıyorsa hedefe yaklaşmayı destekler. Bir kesit silinir ve en az üç karşılaştırılabilir deneme kalırsa özet kalan kanıtlardan yeniden hesaplanır. İki deneme kalırsa eğilim kaldırılır. İki deneme dinlenebilir.

## 5. Servis, süreklilik ve gizlilik

**TK-07 · Kalıcı işlemleri yinelemeye ve silinmeye dayanıklı kıl.** Tarayıcı aynı gönderimin işlem anahtarını korur. Sunucu sahibini, işlemi, anahtarı ve isteğin içerik özünü bağlar. Aynı anahtar ve aynı içerik aynı kaynağı verir. Aynı anahtarla başka içerik çatışma döndürür. Birden çok eşzamanlı gönderim benzersizlik kısıtıyla sıralanır. Ses önce özel bir geçici nesneye bütünü doğrulanarak yazılır. Deneme, ses bağı ve istek sonucu tek veritabanı işlemiyle görünür kılınır. Kalıcılıktan önce hata olursa tamamlanmamış kayıt geçmişe düşmez. Sahipsiz geçici nesneler süreli temizlikle kaldırılır.

Saklanan deneme tek başına açılabilir. İlk veya sonraki analizi açıkça istemek mevcut deneme üzerinde bir sürüm açar. Durum okumak işi tekrar başlatmaz. İşçi beklemedeki sürümü sahiplenirken bir işlem kimliğiyle aynı işin iki kez yayımlanmasını önler. Süreli sahiplenmeyi devralan işçi, sonuç yayımlamadan önce güncel sahiplenmeyi, denemeyi ve varsa referansı yeniden doğrular. Kontrol ve yayımlama aynı veritabanı işlemi içindedir. Silme ile yarışta kilit sırası sabittir. Önce silme tamamlanırsa geç sonuç atılır. Önce sonuç tamamlanırsa silme bu sonucu da erişimden çıkarır. Kendi sesinin durumu ile referans karşılaştırmasının durumu ayrı okunur. Hazır sürümün sonuç sorgusu başlangıç ve bitişle daraltılabilir. İzde zaman ve Hz ya da boşluk nedeni, bulguda ölçünün değeri ve birimi döner. Uzun izler için aynı sürümde kalınarak sonraki sonuç sayfası okunur.

Tablo 2 hangi kullanıcı işleminin hangi kaynakla sonuçlandığını gösterir. Tam yol parametreleri, dönüş şemaları, durum kodları, yetki ve yeniden deneme kuralları [OpenAPI sözleşmesinde](tasarim/sozlesmeler/openapi.yaml) yer alır. Sözleşme biçimi [OpenAPI 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) tanımını izler.

Tablo 2. İşlemlerin kalıcı etkisi ve geri dönüş yolu

| Kullanıcının işlemi | Servisin yanıtı | Tekrar veya istisna |
| --- | --- | --- |
| Kaydet, geçmişi aç | Bir deneme kimliği ve o denemenin güncel durumu | Kayıp yanıt aynı anahtarla alınır. Yeni performans yeni anahtar kullanır. |
| Referansı seç veya yükle | Katalog veya özel kaynak, belirli sürüm, hazırlık durumu ve melodi izi | Hazırlık sürerken kendi sesinin izi ve kaydı kullanılabilir. |
| Yeniden analiz et, durumu oku | Yeni sürüm ve beklemede, işleniyor, hazır, yetersiz ya da başarısız durumu | Sorgulama salt okunurdur. Başarısız sürümden özgün ses açılabilir. |
| Bir kesiti incele ve dinle | Deneme aralığı ve varsa yetkili referans sürümündeki eşleme | Ölçümsüz aralık açılır. Geçersiz sınır reddedilir. Her ses ayrı istenir. |
| A/B dinle veya özeti aç | İki etiketli kesit ya da her iddia için ayrı kaynak kesitleri | Karşılaştırılamaz bağlam belirtilir. Yeterli kanıt yoksa eğilim gösterilmez. |
| Silmeyi onayla | Erişimin kapanması ve etkilenen kanıtların geri çekilmesi | Yinelenen silme ek sonuç üretmez. Gecikmiş yayın kaydı geri getiremez. |

Sahiplik liste, analiz, kesit tanımı ve ses baytları istenirken ayrı ayrı denetlenir. İstemciden gelen kullanıcı kimliği yetki kanıtı yerine geçmez. Oturum çerezi korumalıdır. Durum değiştiren isteklerde tarayıcı kaynağı ve oturum doğrulanır. Özel nesne anahtarı genel URL'ye dönüşmez. İstemciye özel ses için kalıcı, yetkiyi atlayan bir oynatma bağlantısı verilmez. Sonraki oynatma ve kısmi içerik isteklerinde sahiplik yeniden denetlenir. Özel yanıtlara paylaşımlı önbellek uygulanmaz. Oturum kapanınca oynatıcı durur ve geçici kaynaklar bırakılır.

Silme onayında sunucu erişimi keser, etkilenen özetleri geçersizleştirir ve silme izini kaydeder. Sonraki özet sorgusu kalan kaynaklarla yeniden hesap yapar veya yeterli kanıt yoksa yönü geri çeker. Aktif kopyalar en geç 24 saatte, yedek kopyalar en geç 30 günde silinecek şekilde planlanır. Silme defteri geri yüklenen yedeğin dışında korunur. Yedek izole alana yüklenir, defter yeniden uygulanır, eski işler ve nesneler temizlenir, ancak sonra erişim açılır. Bir özel referans silinirse o kaynağın sesi, melodi sürümleri, ona bağlı karşılaştırma ve eğilim dayanakları geri çekilir. Kullanıcının kendi kaydı, kendi ses ölçümleri ve referanstan bağımsız aralıkları açılmaya devam eder.

**TK-08 · Dış açıklamanın sınırını sunucuda uygula.** Uyumlu ölçüm varsa sunucu yerel cümleyi önce üretebilir. Dış hizmet kullanıldığında izin listesi yeni bir ileti oluşturur. Örneğin nota geçişi için yalnız hedef kodu, işaretli gecikme değeri ve sabit ms birimi yeterlidir. Ses, dosya, kimlik, zaman damgası, ses aralığı bağlantısı, serbest hedef metni ve şarkı sözleri dış isteğe girmez. Yanıtın ölçü türü, işareti, birimi, yönü ve sayısal değeri yerel kayıtla doğrulanır. Açıklanamayan neden, çalışma talimatı, yanlış işaret veya gecikmiş yanıt atılır. Seçili aralığın metni sunucuda eklenir. Süre aşımı ve kesintide yerel açıklama açılır. Yetersiz ölçüm yalnız neden etiketi üretir.

## 6. Kullanıcı arayüzü ve dağıtım

**TK-09 · Grafikteki her seçimi metinden de sun.** Çalışma ekranında sıralama hedef ve referans, mikrofon, canlı durum ve bitirme şeklindedir. Sonuçta kayıt adı ve sürümün ardından başlangıç/bitiş girişleri, bulgular ve ayrı oynatma düğmeleri gelir. Klavyeyle bir bulgu seçmek zaman alanlarını doldurur. Kullanıcı bu alanlara elle milisaniye girerek serbest bir aralık açabilir. Hatanın hangi sınırda olduğu aynı alanda okunur. Düğmenin erişilebilir adı kaynağı ve aralığı içerir. Hedef kesikli çizgi, kişisel iz düz çizgi, boşluk desen ve yazıyla sunulur. Ekran okuyucu kayıt durumunu ve tamamlanmış seçimi duyurur. Sürekli değişen her örneği seslendirmek odağı bozacağı için canlı verinin ayrıca metin özeti vardır. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

**TK-10 · İki kişilik ekibin işletebileceği bir dağıtım kullan.** Tarayıcı uygulamasına canlı alan adından HTTPS ile girilir. Aynı kökenli web servisi oturumu, sahipliği ve ses erişimini yönetir. Sürekli çalışan analiz işçisi uzun hesapları istek süresinden ayırır. PostgreSQL işlem sırasını ve ilişkileri, özel nesne deposu sesleri tutar. Yedek ve silme defteri erişimi kısıtlı alandadır. Dış açıklama yalnız sunucudan çağrılır. Ham ses bu sınırı geçmez. İlk tasarım modüler bir sunucu ve ayrı işçi sürecidir. Alan adının adı, barındırma sağlayıcısı, çalışma zamanı, analiz kütüphanesi ve dağıtım araçlarının seçimi üçüncü raporda gerekçe ve maliyetle karara bağlanacaktır.

Yayın kabulü için ekip bağımsız bir tarayıcı oturumunda alan adını açacak, yetkili kullanıcıyla kayıt–inceleme yolunu tamamlayacak ve ortamı kaydedecektir. Kontrollü servis kesintisi, gecikmiş iş ve izole yedekten dönüş denemesinde tarih, sürüm ve anonim olay sayıları tutulur. Ses veya kişisel metin günlük kanıtına eklenmez. Bunlar çalıştırılacak ürün kontrolleridir.

## 7. Hangi belirsizlik hangi kanıtla kapanır?

Tablo 3, sayısal hedeflerin sınanacağı koşulları ve sonucu okuyacak rolü verir. Ölçüm onayı için sürümlenmiş örnek seti, etiketleme yöntemi, örnek sayısı ve başarısız olaylar raporlanır. Bu metindeki D1 ve R1 değerleri örnek veridir. [Aşama 2 kabul protokolleri](02-dogrulama-ve-is-plani.md)

Tablo 3. Tasarım kararlarını sınayacak kanıtlar

| Öncelik ve konu | Karar yöntemi ve kabul hedefi | Kanıt sahibi |
| --- | --- | --- |
| 1 · Canlı gecikme | Ses alımından ilk gerçekten görünür kareye geçen süre. Her masaüstü profilinde ve çalışma biçiminde en az 100 işaretli olay. Görünmeyen elverişli olay +∞. Sıralı dizide tavan(0,95 × N) değeri ≤300 ms. | Arayüz ve ses rolleri · KAB-03 |
| 1 · Doğru sesi açma | Bilinen iki eksende açılan gerçek sesi ölç. Olayların ≥%95'i ±150 ms içinde. Yanlış kaynak, deneme veya eksik olay başarısızdır. Ses ve ekran olaylarını ortak saatle ya da kalibre edilmiş dış kayıtla bağla. | Bağımsız doğrulayıcı · KAB-06 |
| 1 · Çalgılı referans | 10 ms ızgarada mutlak hata ≤50 cent olan kareleri bütün etiketli vokal karelerine böl. Temiz vokal ≥%90, seçilebilir karışım ≥%80. Aynı paydada gösterim ≥%95 ve ≥%85. Her negatif grupta hatalı perde ≤%5. | Ses rolü · KAB-11, KAB-13 |
| 2 · Konuşma | ≥200 ms etiketli durakta iki sınırı da ±150 ms ile bire bir eşle. Kesinlik ve duyarlılık ayrı ayrı ≥%90. Duraklar dahil ≥5 s pencerelerde ortalama mutlak hız hatası ≤0,5 hece/s. | Ses rolü · KAB-12 |
| 1 · Yetki ve kalıcılık | İki hesap, kayıp kaydetme yanıtı, eşzamanlı istek, oturum sonu, silme sırasında sonuç ve yedekten dönüş. Kesit, kaynak ve özetin gerçek durumunu ayrı denetle. | Veri ve doğrulama rolleri · KAB-02, KAB-15, KAB-16, KAB-17 |
| 2 · Anlaşılırlık ve cihaz | Konuşmada 6 ve müzikte 6 katılımcı. Her grupta ≥5 kişi anı yardımsız bulur, dinler ve iki denemenin farkını açıklar. Klavye, ekran okuyucu ve beş cihaz/tarayıcı profili ayrıca sınanır. | İnsan gözlemci · KAB-21, KAB-22, KAB-23 |

Çalgılı referans için ilk teknik deneyde anlaşılır vokal, baskın çalgı ve örtüşen sesler ayrı etiketlenir. Sadece sesin bulunduğu karelerde hata hesaplanırsa zor örnekler gizlenebilir. Bu nedenle doğruluk, gösterim oranı ve negatif gruplardaki yanlış pozitifler birlikte saklanır. İşçi için yöntem ve eşik seçimi bu deneyin sonucuna bağlıdır. [Melodi değerlendirme ölçüleri](https://mir-eval.readthedocs.io/stable/api/melody.html)

## 8. Gereksinimden tasarıma, tasarımdan kabule

Tablo 4'te her zorunlu gereksinim bir satırdır. Örneğin IHT-04 → FR-06 → TK-03 ve U12 → KAB-06 → IS-04 yolu, bulgusuz bir aralığı doğru kaynaktan açmayı izler. Ters yönde U12'yi aramak aynı şeklin dayandığı bütün satırları getirir. Çalışma alanında her görsel çiftinin yanında aynı satırlardan üretilen kabul ve iş bağlantıları bulunur. Test girdisi, kabul adımları, kanıt ve iş sahibi [Doğrulama ve İş Planı](02-dogrulama-ve-is-plani.md) içinde aynı kimliklerle bulunur.

Tablo 4. Kaynak ihtiyaç, gereksinim, tasarım, kabul ve iş bağlantıları

| Kaynak ihtiyaç | Gereksinim | Karar ve görsel | Kabul | İş |
| --- | --- | --- | --- | --- |
| IHT-01 | FR-01 | TK-01 · U01, U02 | KAB-01 | IS-01 |
| IHT-01, IHT-06 | FR-02 | TK-02, TK-07 · U02, U11 | KAB-02 | IS-01 |
| IHT-02 | FR-03 | TK-01, TK-03 · U02, U15 | KAB-03 | IS-02 |
| IHT-03 | FR-04 | TK-04 · U01, U07, U08, U14 | KAB-04 | IS-03 |
| IHT-03 | FR-05 | TK-03, TK-04 · U04, U12 | KAB-05 | IS-03 |
| IHT-04 | FR-06 | TK-03, TK-05 · U08, U12, U13 | KAB-06 | IS-04 |
| IHT-04 | FR-07 | TK-05, TK-08 · U07, U10, U12 | KAB-07 | IS-04 |
| IHT-05 | FR-08 | TK-06 · U05, U14 | KAB-08 | IS-05 |
| IHT-05 | FR-09 | TK-05, TK-06 · U04, U05, U14, E01 | KAB-09 | IS-05 |
| IHT-05 | FR-10 | TK-02, TK-09 · U01, U03 | KAB-10 | IS-05 |
| IHT-03 | OLC-01 | TK-04 · U04, U12 | KAB-11 | IS-03 |
| IHT-02, IHT-04 | OLC-02 | TK-03, TK-05 · U02, U08 | KAB-12 | IS-02 |
| IHT-02, IHT-04 | OLC-03 | TK-01, TK-04 · U03, U08, U15 | KAB-13 | IS-02 |
| IHT-04, IHT-06 | VER-01 | TK-05 · U04, U05, U10, U13, E01 | KAB-14 | IS-04 |
| IHT-05, IHT-06 | VER-02 | TK-05, TK-07 · U05, U11 | KAB-15 | IS-04 |
| IHT-06 | VER-03 | TK-07 · U01, U09, U10, U13, E02 | KAB-16 | IS-01 |
| IHT-06 | VER-04 | TK-06, TK-07 · U03, U09, E01 | KAB-17 | IS-05 |
| IHT-01, IHT-06 | SRV-01 | TK-07 · U03, U07, U14 | KAB-18 | IS-04 |
| IHT-06 | SRV-02 | TK-08 · U06, U07, U09, U10, E02 | KAB-19 | IS-06 |
| IHT-06 | SRV-03 | TK-08 · U06, U07, U14, E02 | KAB-20 | IS-06 |
| IHT-02 | NFR-01 | TK-01, TK-03 · U15 | KAB-03 | IS-02 |
| IHT-04 | NFR-02 | TK-03 · U12, U15 | KAB-06 | IS-04 |
| IHT-07 | NFR-03 | TK-09 · U02, U12 | KAB-21 | IS-07 |
| IHT-07 | NFR-04 | TK-09, TK-10 · U01, U09 | KAB-22 | IS-07 |
| IHT-04, IHT-07 | NFR-05 | TK-06, TK-09 · U12, U14 | KAB-23 | IS-07 |
| IHT-08 | KST-01 | TK-05, TK-07 · U04, U05, E01 | KAB-24 | IS-08 |
| IHT-08 | KST-02 | TK-10 · U07, U09 | KAB-25 | IS-08 |
| IHT-08 | KST-03 | TK-10 · U06, U09 | KAB-26 | IS-00 |

## 9. İnceleme ve sonraki teslim

Bağımsız belge incelemesinde 28 iz satırı kaynak matrisle karşılaştırıldı. İki ayrı okuyuşun 280 ve 320 ms durakları etiketlendi. +220 ms bulgusunun D1'in A2 analizine ait olduğu, kesite 100 ms ön pay ekleyince önceki notanın da duyulabildiği ve eski fakat geçerli analiz sürümünün erişilebilir kaldığı örnekler düzeltildi. OpenAPI sözleşmesindeki 12 yol, 16 işlem ve 19 örnek şema denetiminden geçti. Fiziksel şema geçici bir PostgreSQL ortamında 18 tablo kurdu. İki sentetik hesapla sahiplik ve sürüm ilişkileri, aralık sınırları ve referans silindiğinde bağımsız ses ölçüsünün korunması sınandı. Bu sonuçlar tasarım eklerinin inceleme kaydıdır.

İki kişilik ekipte ses ve veri sorumlusu ölçüm, eşleme ve şema kararlarını inceler. Arayüz ve yayın sorumlusu kayıt, erişilebilir seçim, kesit oynatma ve dağıtım kararlarını inceler. Karşılıklı incelemede her üye diğerinin senaryosunu uygular. Ürün sahibinin özellikle dinleyebileceği üç örnek, bulgusuz aralık, yeniden analiz edilmiş tek performans ve üçten az kanıtla geri çekilen eğilimdir. Gerçek kullanıcı gözlemleri ve ürün ölçümleri uygulama aşamasında Aşama 2 kabul kimliklerine işlenecektir.

Sekiz göreli iş günü planında ilk gün sınır ve örnek veriler, ikinci ve üçüncü gün veri/servis ile ses/zaman tasarımı paralel ilerler. Dördüncü ve beşinci gün UML ve okur görselleri aynı senaryolar üzerinden üretilir. Altıncı gün sözleşmeler ile izler birleştirilir. Yedinci gün bağımsız okuma ve düzeltme, sekizinci gün dizgi ve insan incelemesi öngörülür. Günler ekip için iş sırasını ifade eder. Sonraki ders teslimi **Yazılım Mimarisi ve Geliştirme Araçları Raporu**dur. Kodlamaya geçiş için üç raporun resmî teslim kaydı gerekir.

## 10. Diyagramları birlikte okumak

Her sorunun iki görseli vardır. İlkinde geliştirici ilişkiyi, durumu veya mesaj sırasını denetleyebilir. İkincisinde aynı olay kullanıcının duyduğu ya da ekranda gördüğü sonuçla anlatılır. U01–U15, UML'nin 14 diyagram türünü kapsar. Kaydetme ve iki kaynaktan dinleme ayrı sıra diyagramlarıdır. E01 ve E02 fiziksel veriyi ve dış hizmete geçen bilgiyi ayrıntılandırır. Şekil numaraları teknik ve okur görselinde ardışık ilerler. [OMG UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/)

Tablo 5'te her görünümün önce teknik çizim, ardından okur görseli için şekil numarası bulunur. Örneğin U12, denemenin ve şarkının farklı saniyelerden dinlendiğini Şekil 23 ve Şekil 24 ile gösterir.

Tablo 5. Diyagram çiftlerinin dizini

| Görünüm | Şekiller | Görünüm | Şekiller |
| --- | --- | --- | --- |
| U01 · Kullanım durumu | 1 ve 2 | U10 · Profil | 19 ve 20 |
| U02 · Etkinlik | 3 ve 4 | U11 · Sıra, kaydetme | 21 ve 22 |
| U03 · Durum makinesi | 5 ve 6 | U12 · Sıra, dinleme | 23 ve 24 |
| U04 · Sınıf | 7 ve 8 | U13 · İletişim | 25 ve 26 |
| U05 · Nesne | 9 ve 10 | U14 · Etkileşime genel bakış | 27 ve 28 |
| U06 · Paket | 11 ve 12 | U15 · Zamanlama | 29 ve 30 |
| U07 · Bileşen | 13 ve 14 | E01 · Varlık–ilişki | 31 ve 32 |
| U08 · Birleşik yapı | 15 ve 16 | E02 · Veri akışı | 33 ve 34 |
| U09 · Dağıtım | 17 ve 18 |  |  |

### U01 · Kullanım durumu

**Hangi işi hangi cihazda yapabilirim?**

Şekil 1 ve Şekil 2 aynı olayı iki açıdan gösterir. Kayıt sahibi masaüstünde mikrofonu ve canlı izi kullanır. Hem masaüstünde hem telefonda geçmişi, sonucu ve kesiti açar. Dış hizmet yalnız açıklama hazırlanmasına katılır.

Aynı kullanıcı kendi sesini hedef seçmeden kaydedebilir. Eşleme yoksa şarkının karşılık gelen kesiti sunulmaz.

![Kayıt sahibini ve dış açıklama hizmetini sistemin sınırında gösteren kullanım durumları](tasarim/uml/01.svg)

Şekil 1. Kayıt sahibini ve dış açıklama hizmetini sistemin sınırında gösteren kullanım durumları

![Kayıt, inceleme ve dinlemenin masaüstü ile telefondaki karşılığı](tasarim/sunum/01.svg)

Şekil 2. Kayıt, inceleme ve dinlemenin masaüstü ile telefondaki karşılığı

### U02 · Etkinlik

**Kayıttan bir kesiti dinlemeye nasıl geçerim?**

Şekil 3 ve Şekil 4 aynı olayı iki açıdan gösterir. Etkinlikte ses biriktirme ve ekrana iz çizme aynı anda yürür. Kayıt kalıcı olarak saklanınca sesi dinlemek mümkün olur. Kullanıcı analiz istediğinde iş ayrı yürür.

Mikrofon izni reddedilirse kayıt başlamaz. Geçmiş açılabilir. Kaydedilmiş seste bulgu oluşmasa bile zaman alanlarından bir kesit seçilebilir.

![Mikrofon izni, paralel yakalama ve çizim ile kaydetme ve dinleme yolları](tasarim/uml/02.svg)

Şekil 3. Mikrofon izni, paralel yakalama ve çizim ile kaydetme ve dinleme yolları

![Mikrofon izninden hedef veya bulgu seçmeden kendi sesini dinlemeye](tasarim/sunum/02.svg)

Şekil 4. Mikrofon izninden hedef veya bulgu seçmeden kendi sesini dinlemeye

### U03 · Durum makinesi

**İncelemem bekliyor, tamamlandı veya yetersiz görünüyorsa ne yapabilirim?**

Şekil 5 ve Şekil 6 aynı olayı iki açıdan gösterir. Bir analiz isteği beklemede başlar. İşçi sahiplenince işleniyor durumuna geçer. Sonuç hazır, ölçüm yetersiz veya başarısız olabilir. Bu durumlar saklanan sesin erişim durumundan bağımsızdır.

Kullanıcı eski işi sorguladığında yeni analiz açılmaz. Silinen denemeye ait gecikmiş sonuç yayımlanamaz. Özel referansın kaldırılması kendi sesinin hazır sonucunu silmez.

![Analiz durumları, sonuç yayımlama koşulu ve silme yarışı](tasarim/uml/03.svg)

Şekil 5. Analiz durumları, sonuç yayımlama koşulu ve silme yarışı

![Aynı kaydın hazır, yetersiz ve başarısız sonuçlarda dinlenebilmesi](tasarim/sunum/03.svg)

Şekil 6. Aynı kaydın hazır, yetersiz ve başarısız sonuçlarda dinlenebilmesi

### U04 · Sınıf

**Bir bulguyu hangi ses kaydı kanıtlıyor?**

Şekil 7 ve Şekil 8 aynı olayı iki açıdan gösterir. Çokluklar bir denemenin özgün sesini ve o sese ait birden fazla analiz sürümünü ayırır. Ölçüm ve bulgu, analiz sürümü ile kanıt aralığına bağlıdır. Referanslı karşılaştırmada ikinci kaynağın sürümü ve zaman aralığı da gerekir.

Bir referans eşlemesi olmadan deneme aralığı yine geçerlidir. D1'in eski sürümündeki bulgu yeni sürümün ölçümüne kendiliğinden bağlanmaz.

![Sahip, deneme, sürüm, ölçüm, bulgu ve kaynak aralıklarının çoklukları](tasarim/uml/04.svg)

Şekil 7. Sahip, deneme, sürüm, ölçüm, bulgu ve kaynak aralıklarının çoklukları

![220 ms geçiş bulgusundan ilk kayıttaki dinlenebilir aralığa dönüş](tasarim/sunum/04.svg)

Şekil 8. 220 ms geçiş bulgusundan ilk kayıttaki dinlenebilir aralığa dönüş

### U05 · Nesne

**Aynı ses iki kez analiz edilirse geçmişimde kaç deneme görünür?**

Şekil 9 ve Şekil 10 aynı olayı iki açıdan gösterir. Nesne diyagramı bir anın fotoğrafıdır. D1, D2 ve D3 ayrı performanslardır. D1'in A1 ve A2 sürümleri tek sese bağlıdır. Okur görselinin solunda tek ses şeridine iki inceleme notu ilişir. Sağda ikinci bir okuyuş ikinci ses şeridini ekler.

İki inceleme notu aynı performansa bağlanabilir. Teknik örnekte üçüncü okuyuşun da eklenmesiyle D3 oluşur. Üç kayıt olsa bile hedef ve bölüm uyumu ile dinlenebilir kanıtlar eksikse eğilim gösterilemez.

![Örnek D1, D2, D3 denemeleri ve D1'e bağlı iki analiz sürümü](tasarim/uml/05.svg)

Şekil 9. Örnek D1, D2, D3 denemeleri ve D1'e bağlı iki analiz sürümü

![Bir okuyuşa iki inceleme notu veya iki ayrı okuyuş](tasarim/sunum/05.svg)

Şekil 10. Bir okuyuşa iki inceleme notu veya iki ayrı okuyuş

### U06 · Paket

**Prova defterindeki kayıt, inceleme ve geçmiş birbirine nasıl bağlanır?**

Şekil 11 ve Şekil 12 aynı olayı iki açıdan gösterir. Kesikli bağımlılık oku, bir paketin diğerinin tanımladığı işleve dayandığını gösterir. Geçmişteki bir kaydı açmak inceleme ve kayıt bilgilerinin ortak kurallarını kullanır. Dış açıklama uyarlayıcısı izinli ölçü sözleşmesine bağlıdır.

Oyuncu 'bugün' öncesini tekrar dinlediğinde kendi kaydı ve süre ölçümü yerel sistemde kalır. Dış açıklama kullanılamadığında geçmiş ve inceleme yolu açıktır.

![Arayüz, kayıt, analiz, inceleme, geçmiş ve açıklama paketlerinin bağımlılıkları](tasarim/uml/06.svg)

Şekil 11. Arayüz, kayıt, analiz, inceleme, geçmiş ve açıklama paketlerinin bağımlılıkları

![Kayıt, inceleme ve geçmiş sayfaları arasında bir repliğin izini sürmek](tasarim/sunum/06.svg)

Şekil 12. Kayıt, inceleme ve geçmiş sayfaları arasında bir repliğin izini sürmek

### U07 · Bileşen

**Dış açıklama hizmeti yanıt vermezse neyi inceleyebilirim?**

Şekil 13 ve Şekil 14 aynı olayı iki açıdan gösterir. Sunucu, tarayıcı ve işçi hangi işi hangi arayüz üzerinden alacağını bilir. Analiz sonuçları kalıcıdır. Açıklama bileşeni yerel şablonla bir sonuç üretebildiği için dış sağlayıcı kesintisinde temel kayıt ve inceleme sürer.

Repliğin ikinci okuyuşunda 320 ms durak ölçümü hazırdır. İlk okuyuşun 280 ms'lik durağı bölüm 3'te yer alır. Kullanıcı bu süreyi okuyup kendi sesindeki durağı dinleyebilir. Ölçüm de yetersizse ekranda neden görünür.

![Tarayıcının, uygulamanın, işçinin ve isteğe bağlı açıklamanın arayüzleri](tasarim/uml/07.svg)

Şekil 13. Tarayıcının, uygulamanın, işçinin ve isteğe bağlı açıklamanın arayüzleri

![Hizmet kesildiğinde bir durağı ölçüsünden ve kendi sesinden incelemek](tasarim/sunum/07.svg)

Şekil 14. Hizmet kesildiğinde bir durağı ölçüsünden ve kendi sesinden incelemek

### U08 · Birleşik yapı

**Şarkıda vokalin duyulabildiği ve seçilemediği yerler nasıl ayrılır?**

Şekil 15 ve Şekil 16 aynı olayı iki açıdan gösterir. İşçinin sınırındaki portlar iş ve verinin nereden geçtiğini gösterir. İçeride kaynak doğrulama, ses ölçümü, eşleme ve kanıt yazma farklı parçalardır. Yayın parçası sonucu görünür kılmadan önce işin ve kaynağın hâlâ geçerli olduğunu denetler.

Şarkıda vokal örtüldüğünde hedef çizgisi o bölümde kesilir. Kullanıcıya belirsizlik nedeni gösterilir. Kendi ses kesiti ve referanstan bağımsız ölçüleri incelemeye açık kalır.

![Analiz işçisinin portları, iç parçaları ve bağlayıcıları](tasarim/uml/08.svg)

Şekil 15. Analiz işçisinin portları, iç parçaları ve bağlayıcıları

![Vokali seçilebilen pasaj ile hedef çizgisinin kesildiği pasaj](tasarim/sunum/08.svg)

Şekil 16. Vokali seçilebilen pasaj ile hedef çizgisinin kesildiği pasaj

### U09 · Dağıtım

**Sesim hangi ortamda kalır ve hesabımdan nasıl açılır?**

Şekil 17 ve Şekil 18 aynı olayı iki açıdan gösterir. Tarayıcı alan adına HTTPS ile bağlanır. Web servisi ve işçi ilişkisel kayıtlar ile özel ses deposunu kullanır. Dış hizmet ayrı bir ortamdır. Okur görseli aynı sınırı kullanıcının cihazından ve hesabından izler.

Bir ses bağlantısını başka hesaba göndermek sesin erişim hakkını devretmez. Alan adı ve gerçek istemci ile çalıştığını kanıtlamak yayın kabulünde yapılır.

![Tarayıcı, HTTPS alan adı, sunucu, işçi, özel depolar ve dış hizmet](tasarim/uml/09.svg)

Şekil 17. Tarayıcı, HTTPS alan adı, sunucu, işçi, özel depolar ve dış hizmet

![Tarayıcıdan kişisel ses deposuna ve dışarı gidebilen ölçülere bakış](tasarim/sunum/09.svg)

Şekil 18. Tarayıcıdan kişisel ses deposuna ve dışarı gidebilen ölçülere bakış

### U10 · Profil

**Hangi varlık özel ses taşır, hangisi dinlenebilir kanıt gerektirir?**

Şekil 19 ve Şekil 20 aynı olayı iki açıdan gösterir. UML profili, modeldeki sınıflara iki proje kuralı ekler. Stereotip, UML üstmodelindeki Class öğesini genişletir. Model bir sınıfı özel ses veya izlenebilir kanıt olarak işaretlediğinde ilgili erişim ve kaynak koşulları incelenebilir.

Kulaklık işaretiyle açılan bulgunun bir kayıt aralığı olmalıdır. Özel sesin kilidi ise her oynatmada sahipliğin ve geçerli oturumun denetlenmesini gerektirir.

![Stereotiplerin Class üstmodeline uzantısı ve veri modelinde uygulanması](tasarim/uml/10.svg)

Şekil 19. Stereotiplerin Class üstmodeline uzantısı ve veri modelinde uygulanması

![Kilit ve kulaklık simgelerinden sahipliğe ve kaynağa ulaşmak](tasarim/sunum/10.svg)

Şekil 20. Kilit ve kulaklık simgelerinden sahipliğe ve kaynağa ulaşmak

### U11 · Sıra · Kaydetmeyi yineleme

**Kaydetme yanıtı bana ulaşmadıysa tekrar basınca ne olur?**

Şekil 21 ve Şekil 22 aynı olayı iki açıdan gösterir. Sıra diyagramı yukarıdan aşağıya okunur. Ses ve deneme sunucuda kalıcılaştıktan sonra tarayıcıya dönüş kaybolur. Aynı işlem anahtarı ve içerikle tekrar gönderim önceki D1'i bulur.

Aynı anahtarla başka ses gönderilirse çatışma döner. Yeni bir okuyuşta üretilen yeni anahtar ise ayrı bir deneme açar.

![Kayıp yanıt, aynı anahtarla tekrar ve tek kalıcı deneme](tasarim/uml/11.svg)

Şekil 21. Kayıp yanıt, aynı anahtarla tekrar ve tek kalıcı deneme

![Bağlantı kesildikten sonra geçmişte bir kez görülen ilk okuyuş](tasarim/sunum/11.svg)

Şekil 22. Bağlantı kesildikten sonra geçmişte bir kez görülen ilk okuyuş

### U12 · Sıra · İki kaynağı dinleme

**Aynı nota geçişi neden iki oynatıcıda farklı saniyede?**

Şekil 23 ve Şekil 24 aynı olayı iki açıdan gösterir. Bulgu A2 sürümüne ve D1 kaydına aittir. D1'in 24,00–24,80 saniyesi, R1'in 40,00–40,80 saniyesiyle eşlenir. Her oynatma isteği kendi sesinin saatini ve güncel yetkisini kullanır.

Referans kesiti ikinci notada başlar. Geçişten önceki sesi de duymak için başlangıcı iki kaynakta 100 ms geri alabilirsin. Referansa erişim kalkarsa kendi kaydının geçerli aralığı yine açılır. Örnekte 24,22 saniyedeki yerel geçişin +220 ms farkı korunur.

![Bulgudan iki ayrı kaynak saatine giden yetkili istekler](tasarim/uml/12.svg)

Şekil 23. Bulgudan iki ayrı kaynak saatine giden yetkili istekler

![D1 ve R1 için farklı başlangıçlar ve aynı pasajda +220 ms geçiş](tasarim/sunum/12.svg)

Şekil 24. D1 ve R1 için farklı başlangıçlar ve aynı pasajda +220 ms geçiş

### U13 · İletişim

**Özel kesit bağlantısını başka bir hesap açarsa ne olur?**

Şekil 25 ve Şekil 26 aynı olayı iki açıdan gösterir. İletişim diyagramında numaralı mesajlar nesneler arasındaki çağrı sırasını verir. Tarayıcı, oturum ve sahiplik denetimi, kaynak sürümü ve özel depo sonucunda yalnız yetkili ses aralığını alır.

Oturum kapanmışsa kullanıcıdan giriş istenir. Başka bir kullanıcıya özel kaydın varlığını veya sesini açığa çıkaran yanıt verilmez.

![Kesit isteyen nesneler arasında numaralı yetki, kaynak ve oynatma mesajları](tasarim/uml/13.svg)

Şekil 25. Kesit isteyen nesneler arasında numaralı yetki, kaynak ve oynatma mesajları

![Aynı ses bağlantısını sahibi ve başka bir hesap açtığında gördükleri](tasarim/sunum/13.svg)

Şekil 26. Aynı ses bağlantısını sahibi ve başka bir hesap açtığında gördükleri

### U14 · Etkileşime genel bakış

**Tek kayıttan iki denemeyi dinlemeye ve geçmiş özetine nasıl giderim?**

Şekil 27 ve Şekil 28 aynı olayı iki açıdan gösterir. Çerçeveli etkileşimlere yapılan göndermeler, kaydetme ve kesit dinleme gibi ayrıntılı akışların hangi sırada kullanılabileceğini gösterir. Kullanıcı tek kayıtta durabilir, A/B dinleyebilir veya yeterli kanıt varsa özetini açabilir.

İki hedefsiz deneme arka arkaya dinlenebilir. Özet için en az üç ayrı uyumlu denemenin erişilebilir kesitleri gerekir. Değişimler belirsizlik içinde kalırsa sonuç durağandır. Yaklaşma veya uzaklaşma ancak değişim bu sınırı aştığında bildirilir.

![Kaydetme, analiz, dinleme ve isteğe bağlı karşılaştırma etkileşimlerinin devri](tasarim/uml/14.svg)

Şekil 27. Kaydetme, analiz, dinleme ve isteğe bağlı karşılaştırma etkileşimlerinin devri

![Bir ses kesitinden iki okuyuşa ve kanıtlı gelişim özetine](tasarim/sunum/14.svg)

Şekil 28. Bir ses kesitinden iki okuyuşa ve kanıtlı gelişim özetine

### U15 · Zamanlama

**Canlı izin gecikmesiyle dinlediğim anın sapması nasıl ayrılır?**

Şekil 29 ve Şekil 30 aynı olayı iki açıdan gösterir. Canlı örnekte ilk ses ile ekrandaki ilk görünür iz arası 240 ms'dir. Oynatma örneğinde 24.000 ms işaretine karşılık 24.080 ms açılır. +80 ms oynatma sapması kayıttaki nota geçişinin +220 ms farkından bağımsızdır.

Görünmeyen elverişli olay canlı testin paydasında kalır. Tek örnek kabul sonucu sağlamaz. Her masaüstü profilinde canlı p95 ve oynatma isabet oranı kendi protokolüyle hesaplanır.

![Canlı örnekleme, görünür kare ve ayrı dosya saatinde oynatma sapması](tasarim/uml/15.svg)

Şekil 29. Canlı örnekleme, görünür kare ve ayrı dosya saatinde oynatma sapması

![240 ms canlı çizim ile +80 ms oynatma sapmasını ayrı okumak](tasarim/sunum/15.svg)

Şekil 30. 240 ms canlı çizim ile +80 ms oynatma sapmasını ayrı okumak

### E01 · Varlık–ilişki · Kanıt zinciri

**Bir bulgudan kendi sesime hangi kayıtlarla geri dönerim?**

Şekil 31 ve Şekil 32 aynı olayı iki açıdan gösterir. Fiziksel şemanın bu kesitinde ilişkisel tablo adlarını ve çoklukları izleyin. Hesap denemeyi, deneme özgün sesi ve analizleri, analiz kanıt aralığını, aralık ölçümü, ölçüm bulguyu bağlar. Eşlenmiş aralıkta referans sürümü ayrıca bilinir.

D1'i analiz eden A2 sürümünde +220 ms'lik bulgu kişinin 24,00–24,80 saniyesine ve R1'in 40,00–40,80 saniyesine götürür. Kişisel sesinin kaynağı yeniden analizle değişmez.

![Fiziksel şemanın hesap, deneme, ses, sürüm, aralık, ölçüm ve bulgu ilişkileri](tasarim/uml/E01.svg)

Şekil 31. Fiziksel şemanın hesap, deneme, ses, sürüm, aralık, ölçüm ve bulgu ilişkileri

![Kayıt fişleriyle +220 ms bulgusundan kendi sesine dönmek](tasarim/sunum/E01.svg)

Şekil 32. Kayıt fişleriyle +220 ms bulgusundan kendi sesine dönmek

### E02 · Veri akışı · Dış açıklama sınırı

**Kendi sesim hakkında açıklama yazılırken hangi bilgi paylaşılır?**

Şekil 33 ve Şekil 34 aynı olayı iki açıdan gösterir. Veri akışı çiziminde ok etiketleri sınırı geçen bilgiyi adlandırır. Sunucu yalnız gereken ölçüyü, sabit birimi ve kimliksiz hedefi aktarır. Dönüş yerel ölçüyle karşılaştırılarak kabul edilir veya atılır.

Örnekte nota geçişi, +220 ve ms gönderilebilir. D1'in sesi ve nerede dinleneceği içeride kalır. Yanıt yoksa veya ters yön bildiriyorsa kullanıcı geçerli yerel açıklamayı okuyup sesi dinler.

![Özel ses, ölçü seçimi, dış istek ve doğrulanan veya yerel açıklama akışları](tasarim/uml/E02.svg)

Şekil 33. Özel ses, ölçü seçimi, dış istek ve doğrulanan veya yerel açıklama akışları

![Dışarı giden zarf ve kişisel kayıtta kalan bilgiler](tasarim/sunum/E02.svg)

Şekil 34. Dışarı giden zarf ve kişisel kayıtta kalan bilgiler
