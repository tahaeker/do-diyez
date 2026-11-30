# VocalScope · Sistem Tasarım Raporu

**Aşama 3 · Sürüm 1.1 · 28 Kasım 2026**  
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

Fiziksel şemada 18 ilişkisel tablo vardır. Hesap, normalleştirilmiş e-posta ve Argon2id parola özetiyle oturumlara bağlanır ve erişimi belirler. Hedef ile deneme ayrı varlıklardır. Deneme ve özel sesinin kaydı, referansın kaynağı, sürümleri ve melodi bölümleriyle ayrı saklanır. Sürümün zaman serisi bölümleri ölçülebilen ses ile boşlukları taşır. Analiz, kullanılan referans, kanıt aralığı, ölçüm ve bulgu arasındaki yabancı anahtarlar kaynaklar arası karışmayı önler. Özet ve dayanakları eğilimi izlenebilir kılar. İşlem anahtarı ile silme kayıtları eşzamanlılık ve geri yüklemeyi yönetir. Anahtarlar, çokluklar, indeks gerekçeleri ve örnek sorgu [veri sözlüğünde](tasarim/sozlesmeler/veri-sozlugu.md), uygulanabilir kısıtlar [PostgreSQL şemasında](tasarim/sozlesmeler/veri-modeli.sql) yer alır.

**Bir bulgunun izini sürmek.** Sunucu oturumdan sahibini çözer. Bulgunun ölçümüne, o ölçümün kanıt aralığına, analize ve D1 denemesine gider. Kullanıcının D1'in sahibi olduğunu ve silme durumunu doğrular. D1'in örnek zamanındaki aralığı özel sesten çözer. Karşılık gelen referans istendiğinde ayrıca analiz girdisinin kullandığı R1 sürümü ve R1'in kendi aralığı doğrulanır. Bu sıra, aynı saniyedeki başka bir kaydın veya yeni bir analiz sürümünün sesinin açılmasını önler.

**TK-06 · Dinleme ve gelişim için farklı kanıt iste.** Geçerli bir aralığı açmak için bulgu, hedef veya ölçüm gerekmez. İki ayrı denemede seçili aralıklar nitel A/B dinleme için yeterlidir. A ve B'nin sırası, aralığı ve varsa hedef, pasaj ve ton farkları ayrı etiketlenir. Sayısal kıyas için ortak hedef, aynı pasaj, uyumlu ton temeli, ölçek, geçerli ölçüm ve karşılaştırılabilir analiz tanımı gerekir. Eski sürümler ancak aynı tanıma göre hesaplanmışsa eşdeğer sayılır. Bir denemenin iki analizi kanıt sayısını artırmaz.

Eğilim en az üç ayrı denemeye ve her biri için açılabilen kesite dayanır. Aynı ölçünün hedefe mutlak uzaklığı zaman sırasıyla karşılaştırılır. Belirsizlik sınırı ölçüm sürümüne ve etiketli kalibrasyona bağlıdır. Komşu iki denemedeki fark için iki ölçünün 95. yüzdelik belirsizlik payları toplanır. Bu paylardan biri bilinmiyorsa sayısal yön yayımlanmaz. Ardışık uzaklık farkları bu sınır içinde kalıyorsa durağan, anlamlı farkların hepsi aynı yöndeyse yaklaşma veya uzaklaşma, iki yöndeyse karışık yazılır. Örneğin +600, +350, +100 ms geçiş farkları, her iki azalma belirsizliği aşıyorsa hedefe yaklaşmayı destekler. Bir kesit silinir ve en az üç karşılaştırılabilir deneme kalırsa özet kalan kanıtlardan yeniden hesaplanır. İki deneme kalırsa eğilim kaldırılır. İki deneme dinlenebilir.

## 5. Servis, süreklilik ve gizlilik

**TK-07 · Kalıcı işlemleri yinelemeye ve silinmeye dayanıklı kıl.** Tarayıcı aynı gönderimin işlem anahtarını korur. Sunucu sahibini, işlemi, anahtarı ve isteğin içerik özünü bağlar. Aynı anahtar ve aynı içerik aynı kaynağı verir. Aynı anahtarla başka içerik çatışma döndürür. Birden çok eşzamanlı gönderim benzersizlik kısıtıyla sıralanır. Ses önce özel bir geçici nesneye bütünü doğrulanarak yazılır. Deneme, ses bağı ve istek sonucu tek veritabanı işlemiyle görünür kılınır. Kalıcılıktan önce hata olursa tamamlanmamış kayıt geçmişe düşmez. Sahipsiz geçici nesneler süreli temizlikle kaldırılır.

Saklanan deneme tek başına açılabilir. İlk veya sonraki analizi açıkça istemek mevcut deneme üzerinde bir sürüm açar. Durum okumak işi tekrar başlatmaz. İşçi beklemedeki sürümü `FOR UPDATE SKIP LOCKED` ile 60 saniyelik bir kirayla sahiplenir ve kirayı her 20 saniyede yeniler. Kira belirteci aynı işin iki kez yayımlanmasını önler. Analizin varsa referans dalı da aynı işlemde aynı belirteçle alınır. Kirası dolan `processing` satırını başka bir işçi yeni bir belirteçle doğrudan alabilir. İşçinin saatlik bakım döngüsündeki süpürücü, `queued_at` anından ölçülen `ANALYSIS_MAX_AGE` sınırını (varsayılan 30 dk) aşan beklemedeki veya işlenen sürümleri `processing_timed_out` koduyla başarısız yapar. Süreli sahiplenmeyi devralan işçi, sonuç yayımlamadan önce güncel sahiplenmeyi, denemeyi ve varsa referansı yeniden doğrular. Kontrol ve yayımlama aynı veritabanı işlemi içindedir. Silme ile yarışta kilit sırası sabittir. Önce silme tamamlanırsa geç sonuç atılır. Önce sonuç tamamlanırsa silme bu sonucu da erişimden çıkarır. Kendi sesinin durumu ile referans karşılaştırmasının durumu ayrı okunur. Hazır sürümün sonuç sorgusu başlangıç ve bitişle daraltılabilir. İzde zaman ve Hz ya da boşluk nedeni, bulguda ölçünün değeri ve birimi döner. Uzun izler için aynı sürümde kalınarak sonraki sonuç sayfası okunur.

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

Hesap `POST /accounts`, giriş `POST /session`, çıkış `DELETE /session` ile yönetilir. Hesap açma isteği her durumda aynı 202 yanıtını verir, böylece bir e-postanın kayıtlı olup olmadığı anlaşılmaz. Parola Argon2id ile özetlenir. Girişte yeni bir `__Host-vocalscope_session` çerezi verilir ve sunucu yalnız çerezin SHA-256 özetini saklar. Oturum 7 gün hareketsizlikte veya girişten 30 gün sonra kapanır, parola değişince hesabın bütün oturumları iptal edilir. Sahiplik liste, analiz, kesit tanımı ve ses baytları istenirken ayrı ayrı denetlenir. İstemciden gelen kullanıcı kimliği yetki kanıtı yerine geçmez. Oturum çerezi korumalıdır. Durum değiştiren isteklerde tarayıcı kaynağı ve oturum doğrulanır. Özel nesne anahtarı genel URL'ye dönüşmez. İstemciye özel ses için kalıcı, yetkiyi atlayan bir oynatma bağlantısı verilmez. Sonraki oynatma ve kısmi içerik isteklerinde sahiplik yeniden denetlenir. Özel yanıtlara paylaşımlı önbellek uygulanmaz. Oturum kapanınca oynatıcı durur ve geçici kaynaklar bırakılır.

Silme onayında sunucu erişimi keser, etkilenen özetleri geçersizleştirir ve silme izini kaydeder. Sonraki özet sorgusu kalan kaynaklarla yeniden hesap yapar veya yeterli kanıt yoksa yönü geri çeker. Aktif kopyalar en geç 24 saatte, yedek kopyalar en geç 30 günde silinecek şekilde planlanır. Silme defteri geri yüklenen yedeğin dışında korunur. Yedek izole alana yüklenir, defter yeniden uygulanır, eski işler ve nesneler temizlenir, ancak sonra erişim açılır. Bir özel referans silinirse o kaynağın sesi, melodi sürümleri, ona bağlı karşılaştırma ve eğilim dayanakları geri çekilir. Kullanıcının kendi kaydı, kendi ses ölçümleri ve referanstan bağımsız aralıkları açılmaya devam eder.

**TK-08 · Dış açıklamanın sınırını sunucuda uygula.** Uyumlu ölçüm varsa sunucu yerel cümleyi önce üretebilir. Dış hizmet kullanıldığında izin listesi yeni bir ileti oluşturur. Örneğin nota geçişi için yalnız hedef kodu, işaretli gecikme değeri ve sabit ms birimi yeterlidir. Ses, dosya, kimlik, zaman damgası, ses aralığı bağlantısı, serbest hedef metni ve şarkı sözleri dış isteğe girmez. Yanıtın ölçü türü, işareti, birimi, yönü ve sayısal değeri yerel kayıtla doğrulanır. Açıklanamayan neden, çalışma talimatı, yanlış işaret veya gecikmiş yanıt atılır. Seçili aralığın metni sunucuda eklenir. Süre aşımı ve kesintide yerel açıklama açılır. Yetersiz ölçüm yalnız neden etiketi üretir.

## 6. Kullanıcı arayüzü ve dağıtım

**TK-09 · Grafikteki her seçimi metinden de sun.** Çalışma ekranında sıralama hedef ve referans, mikrofon, canlı durum ve bitirme şeklindedir. Sonuçta kayıt adı ve sürümün ardından başlangıç/bitiş girişleri, bulgular ve ayrı oynatma düğmeleri gelir. Klavyeyle bir bulgu seçmek zaman alanlarını doldurur. Kullanıcı bu alanlara elle milisaniye girerek serbest bir aralık açabilir. Hatanın hangi sınırda olduğu aynı alanda okunur. Düğmenin erişilebilir adı kaynağı ve aralığı içerir. Hedef kesikli çizgi, kişisel iz düz çizgi, boşluk desen ve yazıyla sunulur. Ekran okuyucu kayıt durumunu ve tamamlanmış seçimi duyurur. Sürekli değişen her örneği seslendirmek odağı bozacağı için canlı verinin ayrıca metin özeti vardır. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

**TK-10 · İki kişilik ekibin işletebileceği bir dağıtım kullan.** Tarayıcı uygulamasına canlı alan adından HTTPS ile girilir. Aynı kökenli web servisi oturumu, sahipliği ve ses erişimini yönetir. Sürekli çalışan analiz işçisi uzun hesapları istek süresinden ayırır. PostgreSQL işlem sırasını ve ilişkileri, özel nesne deposu sesleri tutar. Yedek ve silme defteri erişimi kısıtlı alandadır. Dış açıklama yalnız sunucudan çağrılır. Ham ses bu sınırı geçmez. İlk tasarım modüler bir sunucu ve ayrı işçi sürecidir. Alan adı, barındırma sağlayıcısı, çalışma zamanı, analiz kütüphanesi ve dağıtım araçları [Yazılım Mimarisi ve Geliştirme Araçları Raporu](04-yazilim-mimarisi-ve-araclar.md)nda gerekçe ve maliyetle karara bağlanmıştır. Bu raporun şekillerinde görülen teknoloji adları o kararlara dayanır. Örneğin tek VPS üzerinde Docker Compose ile çalışan Caddy, FastAPI, analiz işçisi, PostgreSQL 18 ve Garage nesne deposu.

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

Tablo 4'te her zorunlu gereksinim bir satırdır. Örneğin IHT-04 → FR-06 → TK-03 ve U12 → KAB-06 → IS-04 yolu, bulgusuz bir aralığı doğru kaynaktan açmayı izler. Ters yönde U12'yi aramak aynı şeklin dayandığı bütün satırları getirir. Sürüm 1.1'de eklenen levhalar da aynı sütunda yer alır. Örneğin VER-04 satırı silme yaşam döngüsünü gösteren U03d'ye ve silme ile geç sonucun yarışını gösteren U11c'ye gider. Çalışma alanında her levhanın yanında aynı satırlardan üretilen kabul ve iş bağlantıları bulunur. Test girdisi, kabul adımları, kanıt ve iş sahibi [Doğrulama ve İş Planı](02-dogrulama-ve-is-plani.md) içinde aynı kimliklerle bulunur.

Tablo 4. Kaynak ihtiyaç, gereksinim, tasarım, kabul ve iş bağlantıları

| Kaynak ihtiyaç | Gereksinim | Karar ve görsel | Kabul | İş |
| --- | --- | --- | --- | --- |
| IHT-01 | FR-01 | TK-01 · U01, U02, U03c | KAB-01 | IS-01 |
| IHT-01, IHT-06 | FR-02 | TK-02, TK-07 · U02, U03c, U04c, U11, E03b | KAB-02 | IS-01 |
| IHT-02 | FR-03 | TK-01, TK-03 · U02, U15 | KAB-03 | IS-02 |
| IHT-03 | FR-04 | TK-04 · U01, U03b, U04b, U07, U08, U14 | KAB-04 | IS-03 |
| IHT-03 | FR-05 | TK-03, TK-04 · U02b, U04, U04b, U12 | KAB-05 | IS-03 |
| IHT-04 | FR-06 | TK-03, TK-05 · U08, U12, U13 | KAB-06 | IS-04 |
| IHT-04 | FR-07 | TK-05, TK-08 · U07, U10, U12, U12b | KAB-07 | IS-04 |
| IHT-05 | FR-08 | TK-06 · U05, U14 | KAB-08 | IS-05 |
| IHT-05 | FR-09 | TK-05, TK-06 · U04, U04c, U05, U14, E01, E03b | KAB-09 | IS-05 |
| IHT-05 | FR-10 | TK-02, TK-09 · U01, U03 | KAB-10 | IS-05 |
| IHT-03 | OLC-01 | TK-04 · U02b, U03b, U04, U04b, U12 | KAB-11 | IS-03 |
| IHT-02, IHT-04 | OLC-02 | TK-03, TK-05 · U02, U02b, U08 | KAB-12 | IS-02 |
| IHT-02, IHT-04 | OLC-03 | TK-01, TK-04 · U02b, U03, U08, U15 | KAB-13 | IS-02 |
| IHT-04, IHT-06 | VER-01 | TK-05 · U04, U05, U10, U13, E01, E03b | KAB-14 | IS-04 |
| IHT-05, IHT-06 | VER-02 | TK-05, TK-07 · U03, U04c, U05, U11, U11b, E03 | KAB-15 | IS-04 |
| IHT-06 | VER-03 | TK-07 · U01, U04b, U09, U10, U11c, U13, E02, E03 | KAB-16 | IS-01 |
| IHT-06 | VER-04 | TK-06, TK-07 · U03, U03d, U04c, U09, U11c, E01, E03b | KAB-17 | IS-05 |
| IHT-01, IHT-06 | SRV-01 | TK-07 · U02b, U03, U07, U11b, U14, E03 | KAB-18 | IS-04 |
| IHT-06 | SRV-02 | TK-08 · U06, U07, U09, U10, U12b, E02 | KAB-19 | IS-06 |
| IHT-06 | SRV-03 | TK-08 · U06, U07, U12b, U14, E02 | KAB-20 | IS-06 |
| IHT-02 | NFR-01 | TK-01, TK-03 · U15 | KAB-03 | IS-02 |
| IHT-04 | NFR-02 | TK-03 · U12, U15 | KAB-06 | IS-04 |
| IHT-07 | NFR-03 | TK-09 · U02, U12 | KAB-21 | IS-07 |
| IHT-07 | NFR-04 | TK-09, TK-10 · U01, U09 | KAB-22 | IS-07 |
| IHT-04, IHT-07 | NFR-05 | TK-06, TK-09 · U12, U14 | KAB-23 | IS-07 |
| IHT-08 | KST-01 | TK-05, TK-07 · U04, U04b, U04c, U05, E01, E03, E03b | KAB-24 | IS-08 |
| IHT-08 | KST-02 | TK-10 · U07, U09 | KAB-25 | IS-08 |
| IHT-08 | KST-03 | TK-10 · U06, U09 | KAB-26 | IS-00 |

## 9. İnceleme ve sonraki teslim

Sürüm 1.0'ın bağımsız belge incelemesinde 28 iz satırı kaynak matrisle karşılaştırıldı. İki ayrı okuyuşun 280 ve 320 ms durakları etiketlendi. +220 ms bulgusunun D1'in A2 analizine ait olduğu, kesite 100 ms ön pay ekleyince önceki notanın da duyulabildiği ve eski fakat geçerli analiz sürümünün erişilebilir kaldığı örnekler düzeltildi. Fiziksel şema geçici bir PostgreSQL ortamında 18 tablo kurdu. İki sentetik hesapla sahiplik ve sürüm ilişkileri, aralık sınırları ve referans silindiğinde bağımsız ses ölçüsünün korunması sınandı.

Sürüm 1.1 üç değişiklik getirir. Birincisi, teknik çizimler derinleştirildi. Sınıflar tipli öznitelik, işlem, numaralandırma ve kısıt taşır. Sıra diyagramları sözleşmedeki gerçek yolları, yanıt kodlarını ve alt, opt, par parçalarını gösterir. Dağıtım çizimi seçilen teknolojileri, portları ve ağları adlandırır. İkincisi, 11 ek levha eklendi: işçi boru hattı, üç durum makinesi, iki sınıf görünümü, üç sıra diyagramı ve 18 tablonun tamamını gösteren iki fiziksel şema levhası. Böylece rapor 28 levha ve 45 şekil içerir. Üçüncüsü, sözleşmelere kimlik doğrulama eklendi. OpenAPI sözleşmesi artık 14 yol ve 20 işlem içerir, `accounts` tablosu e-posta ve parola özeti taşır ve tablo sayısı 18'de kalır. Sözleşme YAML olarak ayrıştırıldı, bütün `$ref` bağlantıları çözüldü ve örnekler şemalarla denetlendi. Her teknik çizim üretilirken yazı çakışması, tuval taşması ve 14 pikselden küçük yazı denetlenir. Basılı en küçük yazı 7,5 puntonun altına düşmez. Bu sonuçlar tasarım eklerinin inceleme kaydıdır.

İki kişilik ekipte ses ve veri sorumlusu ölçüm, eşleme ve şema kararlarını inceler. Arayüz ve yayın sorumlusu kayıt, erişilebilir seçim, kesit oynatma ve dağıtım kararlarını inceler. Karşılıklı incelemede her üye diğerinin senaryosunu uygular. Ürün sahibinin özellikle dinleyebileceği üç örnek, bulgusuz aralık, yeniden analiz edilmiş tek performans ve üçten az kanıtla geri çekilen eğilimdir. Gerçek kullanıcı gözlemleri ve ürün ölçümleri uygulama aşamasında Aşama 2 kabul kimliklerine işlenecektir.

Sekiz göreli iş günü planında ilk gün sınır ve örnek veriler, ikinci ve üçüncü gün veri/servis ile ses/zaman tasarımı paralel ilerler. Dördüncü ve beşinci gün UML ve okur görselleri aynı senaryolar üzerinden üretilir. Altıncı gün sözleşmeler ile izler birleştirilir. Yedinci gün bağımsız okuma ve düzeltme, sekizinci gün dizgi ve insan incelemesi öngörülür. Günler ekip için iş sırasını ifade eder. Üçüncü ders belgesi olan [Yazılım Mimarisi ve Geliştirme Araçları Raporu](04-yazilim-mimarisi-ve-araclar.md) bu tasarımın teknoloji, dağıtım ve geliştirme süreci kararlarını verir. Kodlamaya geçiş için üç raporun resmî teslim kaydı gerekir.

## 10. Diyagramları birlikte okumak

Her soru bir levhada yanıtlanır. Taban levhaların iki görseli vardır. İlkinde geliştirici ilişkiyi, durumu veya mesaj sırasını denetler. İkincisinde aynı olay kullanıcının duyduğu ya da ekranda gördüğü sonuçla anlatılır. Sürüm 1.1'de eklenen ek levhalar yalnız teknik çizimdir ve bir taban levhayı ayrıntılandırır. Örneğin U03c tarayıcıdaki kayıt ve kaydetme durumlarını, U11c ise silme ile geç sonucun yarışını gösterir. U01–U15 ve ekleri UML'nin 14 diyagram türünün hepsini kapsar. Etkinlik, durum makinesi, sınıf ve sıra türleri birden çok levhayla anlatılır. E01, E03 ve E03b fiziksel veriyi, E02 dış hizmete geçen bilgiyi ayrıntılandırır. Teknik çizimler [`tools/uml`](../tools/uml) paketindeki Python üreticisiyle SVG olarak üretilir. Fiziksel şema çizimleri sütunları doğrudan [PostgreSQL şemasından](tasarim/sozlesmeler/veri-modeli.sql) okur. Şekil numaraları levha sırasıyla ardışık ilerler. [OMG UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/)

Tablo 5 her görünümün şekil numaralarını verir. Taban levhada önce teknik çizim, ardından okur görseli gelir. Örneğin U12, denemenin ve şarkının farklı saniyelerden dinlendiğini Şekil 31 ve Şekil 32 ile gösterir. Bu iki kaynaktan dinlemede dış açıklamanın nasıl kurulduğunu ise ek levha U12b, Şekil 33 ile ayrıntılandırır.

Tablo 5. Diyagram levhalarının dizini

| Görünüm | Şekiller | Görünüm | Şekiller |
| --- | --- | --- | --- |
| U01 · Kullanım durumu | 1 ve 2 | U09 · Dağıtım | 23 ve 24 |
| U02 · Etkinlik | 3 ve 4 | U10 · Profil | 25 ve 26 |
| U02b · Etkinlik, Analiz işçisinin boru hattı | 5 | U11 · Sıra, Kaydetmeyi yineleme | 27 ve 28 |
| U03 · Durum makinesi | 6 ve 7 | U11b · Sıra, İşçi kirası ve yayın | 29 |
| U03b · Durum makinesi, Referans sürümünün hazırlanması | 8 | U11c · Sıra, Silme ile geç sonucun yarışı | 30 |
| U03c · Durum makinesi, Tarayıcıda kayıt ve kaydetme | 9 | U12 · Sıra, İki kaynağı dinleme | 31 ve 32 |
| U03d · Durum makinesi, Silme yaşam döngüsü | 10 | U12b · Sıra, Dış açıklama ve yerel yedek | 33 |
| U04 · Sınıf, Kanıt çekirdeği | 11 ve 12 | U13 · İletişim | 34 ve 35 |
| U04b · Sınıf, Referans ve eşleme | 13 | U14 · Etkileşime genel bakış | 36 ve 37 |
| U04c · Sınıf, Geçmiş, işlem anahtarı ve silme | 14 | U15 · Zamanlama | 38 ve 39 |
| U05 · Nesne | 15 ve 16 | E01 · Varlık–ilişki, Kanıt zinciri | 40 ve 41 |
| U06 · Paket | 17 ve 18 | E02 · Veri akışı, Dış açıklama sınırı | 42 ve 43 |
| U07 · Bileşen | 19 ve 20 | E03 · Varlık–ilişki, Fiziksel şema 1/2 | 44 |
| U08 · Birleşik yapı | 21 ve 22 | E03b · Varlık–ilişki, Fiziksel şema 2/2 | 45 |

### U01 · Kullanım durumu

**Hangi işi hangi cihazda yapabilirim?**

Şekil 1 ve Şekil 2 aynı olayı iki açıdan gösterir. Teknik çizim VocalScope sınırını iki bölgeye ayırır. "Yalnız masaüstü" bölgesinde referans seçme ya da yükleme, kayıt yapıp canlı izi izleme ve denemeyi kaydetme bulunur. "Masaüstü ve mobil" bölgesinde geçmişi açma, analiz isteyip durumunu izleme, kesiti dinleme, A/B karşılaştırma, gelişim özeti ve silme yer alır. Ziyaretçi yalnız hesap ve oturum açar. Kayıt sahibinin her özel işlemi «include» ile Oturumu doğrula durumunu içerir. Elipslerdeki kimlikler karşılanan gereksinimi gösterir. Örneğin Kesiti dinle FR-06'yı karşılar.

Referans kesitini dinle yalnız geçerli eşleme, Olgusal açıklamayı oku yalnız geçerli ölçüm varsa «extend» ile Kesiti dinle durumuna eklenir. Eşleme kurulamazsa kullanıcı yine kendi kesitini dinler. Dış açıklama hizmeti yalnız Açıklama üret durumuna katılır, hizmet yoksa yerel açıklama devreye girer. Zamanlayıcı aktif kopyaları en geç 24 saatte temizler ve yedekleri en geç 30 günde düşürür.

![Ziyaretçi, kayıt sahibi, dış hizmet ve zamanlayıcının cihaz bölgelerine ayrılmış kullanım durumları](tasarim/uml/01.svg)

Şekil 1. Ziyaretçi, kayıt sahibi, dış hizmet ve zamanlayıcının cihaz bölgelerine ayrılmış kullanım durumları

![Kayıt, inceleme ve dinlemenin masaüstü ile telefondaki karşılığı](tasarim/sunum/01.svg)

Şekil 2. Kayıt, inceleme ve dinlemenin masaüstü ile telefondaki karşılığı

### U02 · Etkinlik

**Kayıttan bir kesiti dinlemeye nasıl geçerim?**

Şekil 3 ve Şekil 4 aynı olayı iki açıdan gösterir. Teknik çizim dört kulvarla okunur: Tarayıcı, API, İşçi ve Depolar. "Kayıt sürüyor" kesilebilir bölgesinde PCM akışı çatallanır, ses biriktirme ve canlı iz aynı anda yürür. "Bitir ve kaydet" ya da "mikrofon kesildi" olayı bölgeyi keser. Tarayıcı WAV dosyasını kodlar, işlem anahtarı K'yı üretir ve `POST /attempts` isteğini `Idempotency-Key: K` ile gönderir. API ses ile deneme satırını tek işlemde yazar ve D1 kalıcı olur. 201 ya da 200 yanıtından sonra kullanıcı geçmişte D1'i görür, [24000, 24800) ms aralığını seçer ve `GET …/clip/audio` ile dinler.

Ağ hatası veya 503 yanıtında tarayıcı aynı K ile yeniden dener, böylece ikinci bir deneme oluşmaz. 401 yanıtında giriş istenir ve gönderim aynı K ile sürer. 409 çatışmayı, 413, 415 ve 422 kalıcı hatayı gösterir. İzin reddi veya aygıt yokluğunda durum yazılır ve geçmişe dönülür. Analiz yalnız istenirse 202 ile kuyruğa girer. İşçideki boru hattını U02b ayrıca gösterir.

![Tarayıcı, API, işçi ve depolar arasında kayıttan seçili kesiti dinlemeye etkinlik](tasarim/uml/02.svg)

Şekil 3. Tarayıcı, API, işçi ve depolar arasında kayıttan seçili kesiti dinlemeye etkinlik

![Mikrofon izninden hedef veya bulgu seçmeden kendi sesini dinlemeye](tasarim/sunum/02.svg)

Şekil 4. Mikrofon izninden hedef veya bulgu seçmeden kendi sesini dinlemeye

### U02b · Etkinlik · Analiz işçisinin boru hattı

**İşçi bir analizi nasıl hesaplar ve ne zaman yayımlar?**

Şekil 5 soldan sağa okunur. İşçi D1'in bekleyen A2 sürümünü `FOR UPDATE SKIP LOCKED` ile alır ve 60 saniyelik bir kira kurar. Varsa analizin referans dalı da aynı işlemde ve aynı kira belirteciyle alınır. İşçi D1 sesini `attempt-audio` alanından getirir ve ffmpeg ile mono PCM'e çözer. Çatalda üç dal paralel yürür: librosa pYIN ile 10 ms adımlı perde ölçümü, Silero VAD ve hece çekirdekleriyle konuşma ölçümü ve referans varsa eşleme. Eşleme, U03b'de önceden hazırlanan R1 melodisini kullanır ve iki ankrajdan yerel gecikmeyi bulur, örneğin +220 ms. Birleşimden sonra kanıt aralıkları ile ölçümler kurulur, birimler ve aralıklar doğrulanır. Sonuç tek veritabanı işleminde ve yalnız `lease_token` eşleşir, kaynak silinmemişse yazılır.

Ölçüm yetersizse sürüm `insufficient` olur ve boşluk nedenlerini taşır. Yayın koşulu tutmazsa işlem geri alınır ve sonuç atılır. Geçici bir işleme hatası, `ANALYSIS_MAX_AGE` (varsayılan 30 dk, `queued_at` anından ölçülür) dolmadıysa işi beklemeye döndürür. Süre dolmuşsa veya hata kalıcıysa sürüm `failed` olur.

![Analiz işçisinin boru hattı: kira, paralel ölçüm, eşleme ve koşullu yayın](tasarim/uml/02b.svg)

Şekil 5. Analiz işçisinin boru hattı: kira, paralel ölçüm, eşleme ve koşullu yayın

### U03 · Durum makinesi

**İncelemem bekliyor, tamamlandı veya yetersiz görünüyorsa ne yapabilirim?**

Şekil 6 ve Şekil 7 aynı olayı iki açıdan gösterir. Teknik çizimde D1'in A2 analiz sürümü beklemede (`pending`) başlar. İşçi `claim` ile işi alır ve 60 saniyelik kira kurar, kira her 20 saniyede uzatılır. İşleniyor (`processing`) bileşik durumunda ses sırasıyla çözülür, ölçülür, referans varsa eşlenir ve yayımlanır. Yayın için kira belirteci eşleşmeli ve kaynak silinmemiş olmalıdır. Bu durumda sürüm hazır (`ready`) ya da ölçüm yetersiz (`insufficient`) olur. Kaynak silinmişse sonuç atılır. Dik bölgedeki referans dalı kendi durumunu taşır. Örneğin R1 işlenirken silinirse dal `reference_unavailable` koduyla başarısız olur, D1'in kendi ses sonuçları ise yayımlanır.

Kira dolduğunda `ANALYSIS_MAX_AGE` aşılmamışsa sürüm işleniyor durumunda kalır ve başka bir işçi onu yeni bir kira belirteciyle doğrudan alabilir. Süre aşılmışsa süpürücü sürümü `processing_timed_out` koduyla başarısız yapar. Kalıcı işleme hatasında `processing_failed` ya da `audio_unreadable` yazılır. Bu durumların hiçbiri saklanan sesi etkilemez. Kullanıcının eski işi sorgulaması salt okunurdur ve yeni analiz açmaz. Özel referansın kaldırılması kendi sesinin hazır sonucunu silmez.

![Analiz sürümünün durumları: kira, yayın koşulu ve referans dalının dik bölgesi](tasarim/uml/03.svg)

Şekil 6. Analiz sürümünün durumları: kira, yayın koşulu ve referans dalının dik bölgesi

![Aynı kaydın hazır, yetersiz ve başarısız sonuçlarda dinlenebilmesi](tasarim/sunum/03.svg)

Şekil 7. Aynı kaydın hazır, yetersiz ve başarısız sonuçlarda dinlenebilmesi

### U03b · Durum makinesi · Referans sürümünün hazırlanması

**Yüklediğim çalgılı referans ne zaman karşılaştırmaya hazır olur?**

Şekil 8, `uploadReference` isteğinin 202 yanıtıyla açılan bir referans sürümünü izler. Sürüm Yüklendi (`pending`) durumunda başlar. İşçi kirayı alınca Hazırlanıyor (`processing`) durumunda dosyanın kapsayıcısı, codec'i ve süresi doğrulanır. Geçerli dosyada vokal melodisi RMVPE ile çalgılı karışımdan doğrudan çıkarılır. htdemucs ile vokal ayırma yalnız değerlendirmede açılan isteğe bağlı bir ara adımdır. Bölütleme geçerli bölütleri ve neden etiketli boşlukları (`silent`, `instrumental`, `vocal_uncertain`) ayırır. Örneğin R1'de [40000, 40800) ms geçerli bir bölütse sürüm hazır olur ve melodisi sabitlenir. Hiç geçerli bölüt yoksa sürüm ölçüm yetersiz olur.

Dosya okunamıyorsa sürüm `audio_unreadable` ile başarısız olur. Kayıt sahibi özel referansı silerse sürüm hangi durumda olursa olsun Silindi'ye geçer. Erişim kapanır, bağlı karşılaştırmalar ve özet dayanakları geri çekilir. Katalog kaynağı kullanıcı tarafından silinemez. Aynı `Idempotency-Key` ile tekrarlanan yükleme aynı sürümü döndürür.

![Referans sürümünün hazırlanması: doğrulama, RMVPE ile melodi, bölütleme ve silme](tasarim/uml/03b.svg)

Şekil 8. Referans sürümünün hazırlanması: doğrulama, RMVPE ile melodi, bölütleme ve silme

### U03c · Durum makinesi · Tarayıcıda kayıt ve kaydetme

**Kaydı bitirdim ama bağlantı koptu; sesim kaybolur mu?**

Şekil 9 tek bir sekmedeki kaydı izler. Boşta durumundan "kayda başla" ile mikrofon izni istenir. `getUserMedia` reddi, izin reddi ya da aygıt yokluğu olarak ayrılır ve kullanıcı geçmişine dönebilir. İzin verilince Kayıt sürüyor durumunda PCM biriktirilir ve canlı iz çizilir. "Bitir" Kaydedilmemiş ses bileşik durumuna geçirir. Bu durumda WAV ve işlem anahtarı K sekmede tutulur, sayfadan ayrılmak isteyen kullanıcı uyarılır. Gönderiliyor durumunda `POST /attempts` aynı K ile gider. Ağ koparsa Yeniden denenebilir durumu "Kaydetmek için yeniden dene" düğmesini gösterir. Bekleme dolunca ya da kullanıcı düğmeye basınca aynı K yeniden gönderilir ve sunucu 200 ile aynı D1'i döndürür.

Mikrofon kayıt sırasında kesilirse Kısmi kayıt durumunda yakalanan süre gösterilir. Kullanıcı bu kısmı kaydedebilir ya da bırakabilir. 401 yanıtı Oturum gerekli durumuna götürür. Girişten sonra geçmiş (H) durumu üzerinden aynı K ile Gönderiliyor'a dönülür. 409 çatışma, 413, 415 ve 422 kalıcı hata olarak gösterilir.

![Tarayıcıda kayıt ve kaydetme: izin, kısmi kayıt, aynı anahtarla gönderim ve girişten dönüş](tasarim/uml/03c.svg)

Şekil 9. Tarayıcıda kayıt ve kaydetme: izin, kısmi kayıt, aynı anahtarla gönderim ve girişten dönüş

### U03d · Durum makinesi · Silme yaşam döngüsü

**Bir denemeyi sildiğimde nerede, ne zaman tamamen kaybolur?**

Şekil 10, D2 gibi bir denemenin ya da özel bir referansın silinmesini izler. Silme onaylanınca silme kararı yazılır, erişim hemen kapanır ve ilgili özetler geçersizleşir. Bu andan sonra `GET` isteği 404 alır. Tekrarlanan silme aynı durumda kalır ve yine 204 verir. Silme kararı `active_due_at = requested_at + 24 saat` değerini yazar. İşçinin saatlik temizlik döngüsü henüz silinmemiş bütün kararları işler ve `active_erased_at` alanını doldurur. `active_due_at` yalnız uyarı eşiğidir. Yedeklerdeki kopya, en eski yedek en çok 28 gün tutulduğu için 30 günlük sınırdan önce düşer.

Yedekten dönüşte veri önce izole bir alana yüklenir. Silme defteri yeniden uygulanır, eski işler ve nesneler temizlenir. Defterde kaydı olan kaynak yeniden silinir ve erişimi kapalı kalır. Erişim ancak bu adımlardan sonra açılır. Silme sırasında biten geç analiz sonucu, U03'teki yayın koşuluyla reddedilir.

![Silme yaşam döngüsü: erişimin kapanması, 24 saat ve 30 gün sınırları, izole yedek dönüşü](tasarim/uml/03d.svg)

Şekil 10. Silme yaşam döngüsü: erişimin kapanması, 24 saat ve 30 gün sınırları, izole yedek dönüşü

### U04 · Sınıf · Kanıt çekirdeği

**Bir bulguyu hangi ses kaydı kanıtlıyor?**

Şekil 11 ve Şekil 12 aynı olayı iki açıdan gösterir. Teknik çizim yukarıdan aşağıya, Account'tan Finding'e doğru okunur. Dolu elmas bütünün tarafındadır. Bir Attempt tam bir AttemptAudio'yu ve sıfır veya daha çok Analysis sürümünü taşır. Sürüm EvidenceWindow'ları, aralık Measurement'ları, ölçüm en çok bir Finding'i taşır. Öznitelikler SQL sütunlarının camelCase karşılığıdır, örneğin `startMs: int` ve `state: WorkState`. Kısıt bölmeleri kuralları yazar: `{0 ≤ startMs < endMs ≤ attemptDurationMs}`, `{state = processing ⇔ leaseToken ≠ null}` ve `{unit = unitOf(code)}`. Örnekte B1 bulgusu M1 ölçümüne, M1 [24000, 24800) ms aralığına, aralık ise D1'in A2 sürümüne bağlıdır.

Referans eşlemesi olmadan da deneme aralığı geçerlidir. Referans alanları yalnız Şekil 13'teki dal açıldığında dolar. D1'in eski A1 sürümündeki bulgu yeni A2 sürümünün ölçümüne kendiliğinden bağlanmaz, çünkü her ölçüm kendi sürümünün aralığına aittir.

![Kanıt çekirdeğinin sınıfları, çoklukları, işlemleri ve kısıtları](tasarim/uml/04.svg)

Şekil 11. Kanıt çekirdeğinin sınıfları, çoklukları, işlemleri ve kısıtları

![220 ms geçiş bulgusundan ilk kayıttaki dinlenebilir aralığa dönüş](tasarim/sunum/04.svg)

Şekil 12. 220 ms geçiş bulgusundan ilk kayıttaki dinlenebilir aralığa dönüş

### U04b · Sınıf · Referans ve eşleme

**Şarkının ve denemenin farklı saniyeleri aynı geçişe nasıl bağlanır?**

Şekil 13, kanıt çekirdeğinin referans tarafını ayrıntılandırır. Kesik çerçeveli kutular Şekil 11'de ayrıntılanan sınıflardır. ReferenceSource'un `kind` değeri sahibi belirler: `{kind = catalog ⇒ owner = null}` ve `{kind = uploaded ⇒ owner ≠ null}`. Her kaynağın bir veya daha çok ReferenceVersion'ı vardır. Her sürüm kendi saatinde ReferenceTrackSegment'ler taşır ve her parça ya PitchFrame dizisi ya da boşluk nedeni içerir. Bir Analysis en çok bir AnalysisReferenceInput açar. Bu dal iki bağımsız ankrajı saklar ve `toReferenceMs` ile `localDelay` işlemlerini sağlar. Örnekte ankrajlar 23900 ve 39900 ms'dir. Geçiş denemede 24220, referansta 40000 ms'de olduğunda yerel fark (24220 − 23900) − (40000 − 39900) = +220 ms olur.

Alttaki «dataType» kutuları kimliği olmayan değer nesneleridir. MsInterval yarı açık aralığı, Semitones ton kaydırmasını, Cents hedefe göre farkı, PitchFrame tek perde karesini tanımlar. −2 yarım ses seçildiğinde hedef frekans 2^(−2/12) ile çarpılır. Referans dalı silinse de AnalysisTrackSegment'ler ve kendi ses ölçüleri kalır, çünkü bunlar dala değil analiz sürümüne bağlıdır.

![Referans kaynağı, sürüm, iz parçaları ve iki saatli eşleme dalı](tasarim/uml/04b.svg)

Şekil 13. Referans kaynağı, sürüm, iz parçaları ve iki saatli eşleme dalı

### U04c · Sınıf · Geçmiş, işlem anahtarı ve silme

**Geçmiş özeti, tekrar edilen istek ve silinen kayıt hangi kayıtlarla izlenir?**

Şekil 14, kanıt çekirdeğine bağlı üç destek yapısını gösterir. HistorySummary bir sahibin aynı hedef, bölüm, ton, ölçü, yöntem ve belirsizlik profili grubundaki yönünü tutar: toward, away, stable veya mixed. SummaryEvidence her dayanak denemeden tek bulgu ve hedefe uzaklık taşır. `{count(distinct attemptId) ≥ 3}` kısıtı eğilimi en az üç ayrı denemeye bağlar. IdempotencyRecord sahip, işlem, kapsam ve anahtar dörtlüsüyle birincil anahtar kurar. `match(digest)` aynı özet için ilk sonucu, farklı özet için çatışmayı, silinmiş sonuç için 404'ü verir. DeletionTombstone, kaynağın satırı silindikten sonra da kalır ve temizlik tarihlerini tutar: `activeDueAt ≤ requestedAt + 24 h` ve `backupDueAt ≤ requestedAt + 30 d`. Örneğin D2 silinirse özet başlığı aynı işlemde geçersizleşir ve kalan iki dayanakla eğilim gösterilmez.

Analiz isteğinde anahtarın kapsamı denemedir, kayıt ve referans yüklemede hesaptır. Kaynak silindiğinde istek özeti boşaltılır ve `retiredAt` yazılır. Aynı anahtarla gelen geç bir tekrar yeni kayıt açamaz.

![Geçmiş özeti, işlem anahtarı ve silme kararı sınıfları](tasarim/uml/04c.svg)

Şekil 14. Geçmiş özeti, işlem anahtarı ve silme kararı sınıfları

### U05 · Nesne

**Aynı ses iki kez analiz edilirse geçmişimde kaç deneme görünür?**

Şekil 15 ve Şekil 16 aynı olayı iki açıdan gösterir. Nesne diyagramı bir anın fotoğrafıdır. Altı çizili her kutu bir nesnedir ve yuvalarında örnek değerler durur. K1'in D1, D2 ve D3 adlı üç ayrı denemesi vardır. D1'in tek sesi S1'e A1 ve A2 sürümleri bağlıdır. A2 `semitones = −2` ile R1 referans sürümüne dayanır. W1 deneme saatinde [24000, 24800) ms, referans saatinde [40000, 40800) ms aralığını eşler. M1 `transition_delay = 220 ms` ölçer ve B1 bu ölçüme dayanır. Okur görselinin solunda tek ses şeridine iki inceleme notu ilişir, sağda ikinci bir okuyuş ikinci ses şeridini ekler.

Eğilim sayımı ayrı denemeleri sayar. D1 iki sürümüyle de bir kez sayılır. Üç kayıt olsa bile hedef, bölüm ve ton uyumu ile dinlenebilir kanıt eksikse eğilim gösterilmez.

![Üç deneme ve D1'in iki analiz sürümü: örnek değerlerle nesneler](tasarim/uml/05.svg)

Şekil 15. Üç deneme ve D1'in iki analiz sürümü: örnek değerlerle nesneler

![Bir okuyuşa iki inceleme notu veya iki ayrı okuyuş](tasarim/sunum/05.svg)

Şekil 16. Bir okuyuşa iki inceleme notu veya iki ayrı okuyuş

### U06 · Paket

**Prova defterindeki kayıt, inceleme ve geçmiş birbirine nasıl bağlanır?**

Şekil 17 ve Şekil 18 aynı olayı iki açıdan gösterir. Teknik çizim kod paketlerini gösterir: tarayıcıdaki web, sunucudaki api, ayrı süreç olan worker, ortak shared ve dağıtım dosyalarını tutan infra. Kesik oklar bağımlılıktır. «import» içe alınan adları alan pakette de görünür kılar, «access» yalnız o pakette kullanır. api içinde bağımlılık içe doğrudur: http application'ı, application domain ile ports'u, adapters ports'u kullanır. domain hiçbir çerçeveye, veritabanına veya ağ paketine bağlı değildir ve yalnız ortak model değer tiplerini kullanır. Okur görselindeki Kayıt, İnceleme ve Geçmiş sayfaları web.routes paketindedir ve aynı API istemcisi üzerinden aynı sözleşmeyi kullanır.

Port arayüzleri ortak `shared.ports` paketindedir. api ve worker bu paketi içe alır, worker api paketine hiç bağlanmaz ve uygulama servislerini görmez. shared.contracts `openapi.yaml` dosyasından üretildiği için tarayıcı ve sunucu aynı yol ve şemaları kullanır. Oyuncu 'bugün' öncesini tekrar dinlediğinde kendi kaydı ve süre ölçümü yerel sistemde kalır.

![Kod paketleri, «import» ve «access» bağımlılıkları ile içe doğru bağımlılık kuralı](tasarim/uml/06.svg)

Şekil 17. Kod paketleri, «import» ve «access» bağımlılıkları ile içe doğru bağımlılık kuralı

![Kayıt, inceleme ve geçmiş sayfaları arasında bir repliğin izini sürmek](tasarim/sunum/06.svg)

Şekil 18. Kayıt, inceleme ve geçmiş sayfaları arasında bir repliğin izini sürmek

### U07 · Bileşen

**Dış açıklama hizmeti yanıt vermezse neyi inceleyebilirim?**

Şekil 19 ve Şekil 20 aynı olayı iki açıdan gösterir. Teknik çizimde top sağlanan, yarım çember gereken arayüzdür. İkisinin buluştuğu yer bağlantıdır, sınırdaki kareler porttur. Tarayıcı uygulaması IAttemptAPI ile REST `/api/v1` işlemlerini, IClipStream ile bayt aralıklı kesit sesini alır. API servisleri ve analiz işçisi IAttemptRepository, IJobQueue ve IObjectStore arayüzlerini PostgreSQL ve Garage uyarlayıcılarından alır. API alt sistemi AttemptService, ReferenceService, AnalysisService, ClipService, ComparisonService, SummaryService, DeletionService ve ExplanationService bileşenlerinden oluşur. ExplanationService'in gerektirdiği IExplanationProvider'ı iki bileşen sağlar: AnthropicAdapter ve LocalTemplate. Repliğin ikinci okuyuşunda 320 ms durak ölçümü hazırsa dış hizmet sustuğunda da LocalTemplate bu ölçümden olgusal cümleyi kurar ve kesit IClipStream'den çalar. İlk okuyuşun 280 ms'lik durağı bölüm 3'te yer alır.

Dış hizmet kapalıysa veya 4 saniye içinde doğrulanmış yanıt gelmezse yerel şablon devreye girer. Ölçüm de yetersizse açıklama yalnız neden etiketini gösterir. Kayıt ve oynatma yolu bundan etkilenmez.

![Alt sistemler, adlı arayüzler ve dış açıklama için yerel yedek](tasarim/uml/07.svg)

Şekil 19. Alt sistemler, adlı arayüzler ve dış açıklama için yerel yedek

![Hizmet kesildiğinde bir durağı ölçüsünden ve kendi sesinden incelemek](tasarim/sunum/07.svg)

Şekil 20. Hizmet kesildiğinde bir durağı ölçüsünden ve kendi sesinden incelemek

### U08 · Birleşik yapı

**Şarkıda vokalin duyulabildiği ve seçilemediği yerler nasıl ayrılır?**

Şekil 21 ve Şekil 22 aynı olayı iki açıdan gösterir. Teknik çizimdeki dış çerçeve AnalysisWorker sınıfıdır. Kenardaki tipli portlar (jobPort, storePort, dbPort) işi, sesi ve sonucu içerideki parçalara devreder. Bağlayıcılar üzerindeki adlar akan veriyi gösterir. decoder PCM üretir. pitch kendi sesin için librosa pYIN ile PitchFrame dizisi ve ölçülemeyen bölümler için GapSegment çıkarır. melody parçası yalnız referans hazırlama işinde çalışır ve RMVPE ile çıkardığı hedef PitchFrame dizisini `reference_track_segments` tablosuna yazar. Analiz işinde aligner bu hazır melodiyi dbPort üzerinden okur, iki ankrajla eşler ve Alignment ile Measurement verir. Vokalin ayırt edilemediği referans bölümü `vocal_uncertain` boşluğu olur. Okur görselinde hedef çizgisi orada kesilir, kendi sesin ise dinlenebilir kalır.

separator parçası [0..1] çoklukludur ve varsayılan yolda yoktur. htdemucs yalnız değerlendirmede aday olarak çalışır. publisher sonucu yayımlamadan önce kirayı ve kaynağın silinmediğini yeniden denetler, geç kalan işin sonucu yayımlanmaz.

![Analiz işçisinin portları, parçaları ve parçalar arasında akan veriler](tasarim/uml/08.svg)

Şekil 21. Analiz işçisinin portları, parçaları ve parçalar arasında akan veriler

![Vokali seçilebilen pasaj ile hedef çizgisinin kesildiği pasaj](tasarim/sunum/08.svg)

Şekil 22. Vokali seçilebilen pasaj ile hedef çizgisinin kesildiği pasaj

### U09 · Dağıtım

**Sesim hangi ortamda kalır ve hesabımdan nasıl açılır?**

Şekil 23 ve Şekil 24 aynı olayı iki açıdan gösterir. Teknik çizimde üç boyutlu kutular düğümdür. Masaüstü ve mobil tarayıcı alan adını DNS'te çözer ve yalnız Caddy'ye 443 portundan HTTPS ile bağlanır. Hetzner Cloud CPX42 sunucusunda Ubuntu 26.04 LTS, onun üstünde Docker Engine ve Compose çalışır. caddy edge ağında isteği api'ye iletir. api, worker, postgres, garage ve backup internal ağındadır. «artifact» kutuları çalışan imajları ve dosyaları gösterir: statik web paketi caddy'de, API imajı ve Alembic geçişleri api'de, işçi imajı worker'dadır. Özel ses yalnız garage'da durur. Okur görselindeki korumalı ses deposu bu kapsayıcıdır.

Dışarı iki yol çıkar. Dışarı çıkış yalnız `egress` ağına bağlı kapsayıcılara açıktır. backup, Storage Box'a SFTP ile yedekleri ve yalnız eklenen silme defterini yazar; en eski yedek en çok 28 gündür ve 30 günlük sınırın altında kalır. api, Anthropic API'ye HTTPS ile yalnız izin listesindeki sayıları gönderir. Bir ses bağlantısını başka hesaba göndermek sesin erişim hakkını devretmez. Alan adının gerçek istemciyle çalıştığı yayın kabulünde kanıtlanır.

![Tek VPS üstünde Docker Compose dağıtımı, ağlar ve uzak düğümler](tasarim/uml/09.svg)

Şekil 23. Tek VPS üstünde Docker Compose dağıtımı, ağlar ve uzak düğümler

![Tarayıcıdan kişisel ses deposuna ve dışarı gidebilen ölçülere bakış](tasarim/sunum/09.svg)

Şekil 24. Tarayıcıdan kişisel ses deposuna ve dışarı gidebilen ölçülere bakış

### U10 · Profil

**Hangi varlık özel ses taşır, hangisi dinlenebilir kanıt gerektirir?**

Şekil 25 ve Şekil 26 aynı olayı iki açıdan gösterir. Teknik çizimin solundaki «profile» VocalScope paketi dört stereotip tanımlar. Dolu üçgenli sürekli çizgi uzantıdır ve stereotipin hangi üstsınıfı genişlettiğini gösterir. PrivateAudio, Evidence ve Versioned UML::Class'ı, Sensitive ise UML::Property'yi genişletir. Etiket tanımları türü ve varsayılan değeriyle yazılır, örneğin `retentionActive: Duration = 24 h` ve `retentionBackup: Duration = 30 d`. Sağdaki Veri Modeli profili «apply» ile uygular. AttemptAudio «PrivateAudio», ReferenceVersion «PrivateAudio, Versioned», Analysis «Versioned», Finding «Evidence» olarak işaretlenir. Okur görselindeki kilit PrivateAudio'yu, kulaklık Evidence'ı karşılar.

Kulaklıkla açılan bulgu `requiresWindow = true` ve `requiresVersion = true` gereği bir kayıt aralığına ve analiz sürümüne bağlı olmalıdır. Özel sesin kilidi her oynatmada sahipliğin ve geçerli oturumun denetlenmesini gerektirir.

![VocalScope profili, etiket tanımları ve veri modeline uygulanması](tasarim/uml/10.svg)

Şekil 25. VocalScope profili, etiket tanımları ve veri modeline uygulanması

![Kilit ve kulaklık simgelerinden sahipliğe ve kaynağa ulaşmak](tasarim/sunum/10.svg)

Şekil 26. Kilit ve kulaklık simgelerinden sahipliğe ve kaynağa ulaşmak

### U11 · Sıra · Kaydetmeyi yineleme

**Kaydetme yanıtı bana ulaşmadıysa tekrar basınca ne olur?**

Şekil 27 ve Şekil 28 aynı olayı iki açıdan gösterir. Sıra diyagramı yukarıdan aşağıya okunur. UploadQueue sesi `Idempotency-Key: K` ile gönderir. API önce oturumu çözer. Sonra sesi `tmp-uploads` alanına alır, içerik özeti Özet1'i hesaplar ve sesi çözerek doğrular. Ayraç tek veritabanı işlemini gösterir. Bu işlem tekrar kaydını, D1 denemesini ve ses satırını yazar, sesi `attempt-audio` alanına kopyalar ve kayıtları birlikte görünür kılar. 201 yanıtı kaybolur. Aynı K ve aynı sesle yapılan tekrar, kaydı kilit altında bulur ve 200 ile aynı D1'i döndürür.

Aynı anahtarla başka ses gönderilirse 409 `idempotency_conflict` döner. D1 silinmişse tekrar 404 alır ve yeni deneme açılmaz. Eşzamanlı iki aynı istekte ikincisi benzersizlik kısıtında bekler ve birinci kesinleşince aynı D1'i alır. Boyut, biçim veya çözme hatası 413, 415 ya da 422 alır ve kalıcı bir şey yazılmaz. Yeni bir okuyuşta üretilen yeni anahtar ise ayrı bir deneme açar.

![Tekrar anahtarı, tek veritabanı işlemi ve kayıp yanıttan sonra aynı D1](tasarim/uml/11.svg)

Şekil 27. Tekrar anahtarı, tek veritabanı işlemi ve kayıp yanıttan sonra aynı D1

![Bağlantı kesildikten sonra geçmişte bir kez görülen ilk okuyuş](tasarim/sunum/11.svg)

Şekil 28. Bağlantı kesildikten sonra geçmişte bir kez görülen ilk okuyuş

### U11b · Sıra · İşçi kirası ve yayın

**İşçi takılırsa analiz iki kez mi yayımlanır?**

Şekil 29 dört yaşam çizgisini izler: Garage, İşçi 1, PostgreSQL ve İşçi 2. İşçi 1 her 2 saniyede `FOR UPDATE SKIP LOCKED` ile bekleyen ilk işi arar. A2 satırına `lease_token = T1` yazar ve 60 saniyelik kira alır. İşlerken kirayı aynı belirteç koşuluyla yeniler. İşçi 1 durursa kira dolar ve İşçi 2 aynı satırı T2 ile kiralar. Sonucun yayımlanması tek bir işlemdir. Bu işlem kilitleri sahip, deneme ve analiz sırasıyla alır. Ardından kirayı ve denemenin silinmediğini denetler. Kanıt satırları ile `ready` durumu aynı `COMMIT` ile görünür olur.

Geç dönen İşçi 1, `WHERE lease_token = T1` koşuluyla 0 satır bulur, işlemini geri alır ve sonucu atar. Böylece aynı analizin iki sonucu oluşmaz. `ANALYSIS_MAX_AGE` tükenirse iş `failed` ve `processing_timed_out` ile biter, yarım kanıt görünmez.

![Kira belirteci, süresi dolan kira ve tek işlemde kanıt yayını](tasarim/uml/11b.svg)

Şekil 29. Kira belirteci, süresi dolan kira ve tek işlemde kanıt yayını

### U11c · Sıra · Silme ile geç sonucun yarışı

**Sildiğim deneme, o an biten analizle geri gelir mi?**

Şekil 30'daki `par` parçası iki işlemi gösterir: sahibin `DELETE /attempts/D1` isteği ve işçinin yayın işlemi. İkisi aynı anda başlar ve kilitleri aynı sırayla ister: hesap, D1 denemesi, A2 analizi. Bu yüzden biri bekler ve kilitlenme oluşmaz. `alt` parçası iki sonucu ayırır. Silme önce kesinleşirse işçi silme kararını görür ve işlemini geri alır. Yayın önce kesinleşirse silme işlemi yeni sonucu da erişimden kaldırır. Silme işlemi aynı işlemde silme kararını yazar, özet başlıklarını kaldırır ve tekrar kayıtlarını `retired_at` ile emekliye ayırır.

Silmeden sonra `GET …/clip` isteği 404 alır ve bu yanıt var olmayan kaynağın yanıtıyla aynıdır. Sahip silmeyi tekrarlarsa 204, başka bir hesap aynı silmeyi denerse 404 alır. Fiziksel temizlik en geç 24 saatte, yedek temizliği en geç 30 günde tamamlanır.

![Aynı kilit sırası, iki sonuç dalı ve silme sonrası 404 ile 204](tasarim/uml/11c.svg)

Şekil 30. Aynı kilit sırası, iki sonuç dalı ve silme sonrası 404 ile 204

### U12 · Sıra · İki kaynağı dinleme

**Aynı nota geçişi neden iki oynatıcıda farklı saniyede?**

Şekil 31 ve Şekil 32 aynı olayı iki açıdan gösterir. Teknik çizimde ClipPlayer `GET /attempts/D1/clip?analysisId=A2&findingId=B1` ister. API bulgudan denemeye uzanan zinciri tek sorguda okur: B1, M1, kanıt aralığı, A2 ve D1. Sorgu oturumdan çözülen sahibe ve silinmemiş kaynağa bağlıdır. Yanıt D1 için [24000, 24800), R1 için [40000, 40800) ms ve +220 ms ölçümünü içerir. Ses adresleri API yoludur. Her `clip/audio` isteği `source=attempt` veya `source=reference` ile ayrı gelir. Her istekte yetki yeniden denetlenir, Garage'dan bayt aralığı okunur ve 206 yanıtı `no-store` ile döner.

Referans kesiti ikinci notada başlar. Geçişten önceki sesi de duymak için başlangıç iki kaynakta 100 ms geri alınabilir. Satır bulunamazsa 404 döner ve bu yanıt başka sahip, silinmiş kaynak ve olmayan kaynak için aynıdır. Geçersiz seçim 422, karşılanamayan bayt aralığı 416 alır. Referansa erişim kalkarsa ya da eşleme geçersizse yalnız kendi kesiti çalar.

![Bulgu zinciri sorgusu, iki ayrı kaynak saati ve yeniden denetlenen 206 akışları](tasarim/uml/12.svg)

Şekil 31. Bulgu zinciri sorgusu, iki ayrı kaynak saati ve yeniden denetlenen 206 akışları

![D1 ve R1 için farklı başlangıçlar ve aynı pasajda +220 ms geçiş](tasarim/sunum/12.svg)

Şekil 32. D1 ve R1 için farklı başlangıçlar ve aynı pasajda +220 ms geçiş

### U12b · Sıra · Dış açıklama ve yerel yedek

**Dış açıklama gecikirse ya da yanlış derse ne görürüm?**

Şekil 33'teki ExplanationService açıklamayı üç durumdan birine göre kurar. Dış hizmet kapalıysa LocalTemplate yerel cümleyi üretir ve dış istek sayısı sıfırdır. Ölçüm yetersizse yalnız neden etiketi döner. Hizmet açık ve ölçüm geçerliyse AllowList yeni bir yük kurar: `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}`. AnthropicAdapter bu yükü Messages API'ye yapılandırılmış çıktı (`output_config.format`, JSON şeması) ve 4 saniyelik süre sınırıyla gönderir. Yanıtın ölçü türü, işareti, birimi ve değeri M1 ile eşleşirse açıklama `verified_external` durumuyla gösterilir. Aralık metnini ve kesit bağlantısını yine ürün ekler.

Doğrulama başarısız olursa, yanıt 4 saniyeyi aşarsa, 5xx dönerse veya bağlantı kesilirse aynı yerel cümle `local` durumuyla gösterilir. Yüke ses, referans içeriği, döküm, serbest metin, dosya adı, zaman aralığı, kimlik ve bağlantı girmez. Kayıt ve oynatma dış çağrıyı beklemez.

![İzin listeli yük, yapılandırılmış dış yanıt ve yerel yedek](tasarim/uml/12b.svg)

Şekil 33. İzin listeli yük, yapılandırılmış dış yanıt ve yerel yedek

### U13 · İletişim

**Özel kesit bağlantısını başka bir hesap açarsa ne olur?**

Şekil 34 ve Şekil 35 aynı olayı iki açıdan gösterir. Teknik çizimdeki numaralar çağrı sırasını verir. ClipPlayer isteği ClipController'a gönderir. 1.1 adımında SessionGuard oturumu çözer. 1.2 adımında OwnershipQuery zinciri yükler ve 1.2.1 adımında AttemptRepository SQL birleştirmesini yapar. 1.3 adımında kesit kurulur. Ses isteğinde 2.1 yetkiyi yeniden denetler, 2.2 ve 2.2.1 adımları bayt aralığını ObjectStoreAdapter aracılığıyla Garage'dan okur.

1.1a adımında oturum yoksa 401 döner ve kullanıcıdan giriş istenir. 1.2a adımında başka sahip, silinmiş veya olmayan kaynak aynı 404 gövdesini alır. Böylece D1'in varlığı açığa çıkmaz.

![Oturum, sahiplik zinciri ve depo okuması için numaralı mesajlar](tasarim/uml/13.svg)

Şekil 34. Oturum, sahiplik zinciri ve depo okuması için numaralı mesajlar

![Aynı ses bağlantısını sahibi ve başka bir hesap açtığında gördükleri](tasarim/sunum/13.svg)

Şekil 35. Aynı ses bağlantısını sahibi ve başka bir hesap açtığında gördükleri

### U14 · Etkileşime genel bakış

**Tek kayıttan iki denemeyi dinlemeye ve geçmiş özetine nasıl giderim?**

Şekil 36 ve Şekil 37 aynı olayı iki açıdan gösterir. Teknik çizim bir etkinlik akışıdır ve düğümleri etkileşimlerdir. `ref` çerçeveleri ayrıntılı sıra levhalarına gönderme yapar, `sd` çerçeveleri kısa etkileşimi yerinde gösterir. Akış U11 ile başlar. Analiz istenirse tarayıcı 202 alır ve durumu döngüde okur, işçi ise U11b'yi çalıştırır. Sonuç hazırsa ve bulgu varsa U12 açılır, istenirse U12b izler. Aksi durumda seçili aralık dinlenir.

İki deneme seçilirse `GET /comparisons` A/B kesitlerini verir. Aynı hedef ve bölümde en az üç ayrı uyumlu deneme varsa `GET /history/summary` açılır. Değişimler belirsizlik içinde kalırsa sonuç durağandır. Silme onaylanırsa U11c çalışır ve akış biter.

![Kaydetme, analiz kirası, dinleme, açıklama, A/B, özet ve silme etkileşimlerinin akışı](tasarim/uml/14.svg)

Şekil 36. Kaydetme, analiz kirası, dinleme, açıklama, A/B, özet ve silme etkileşimlerinin akışı

![Bir ses kesitinden iki okuyuşa ve kanıtlı gelişim özetine](tasarim/sunum/14.svg)

Şekil 37. Bir ses kesitinden iki okuyuşa ve kanıtlı gelişim özetine

### U15 · Zamanlama

**Canlı izin gecikmesiyle dinlediğim anın sapması nasıl ayrılır?**

Şekil 38 ve Şekil 39 aynı olayı iki açıdan gösterir. Teknik çizimin üst çerçevesi tek bir ses olayını beş zaman çizgisinde izler. Gecikme şu adımlardan oluşur: yaklaşık 20 ms giriş tamponu, 48 kHz'de 2048 örneklik 42,7 ms perde penceresi, 5 ms'den kısa hesap, en çok 16,7 ms rAF beklemesi ve yaklaşık 33 ms sunum. Toplam yaklaşık 120 ms'dir. Kabul ölçütü bu tek örnek değildir: her masaüstü profilinde en az 100 olayda p95 ≤ 300 ms gerekir (KAB-03, NFR-01). Alt çerçeve D1 dosya saatini gösterir. 24000 ms etiketi 24080 ms'de açılır ve 80 ms'lik sapma 150 ms sınırının içindedir.

Görünmeyen elverişli olay canlı testin paydasında kalır ve başarısız sayılır. Oynatma ölçütü olayların en az %95'inde mutlak sapmanın 150 ms'yi geçmemesidir (KAB-06, NFR-02). 24220 ms'deki +220 ms nota geçişi farkı ayrı bir ölçümdür, oynatma hatası değildir.

![Tek olayın yaklaşık 120 ms canlı iz gecikmesi ve D1 dosya saatinde 80 ms oynatma sapması](tasarim/uml/15.svg)

Şekil 38. Tek olayın yaklaşık 120 ms canlı iz gecikmesi ve D1 dosya saatinde 80 ms oynatma sapması

![Yaklaşık 120 ms canlı çizim ile +80 ms oynatma sapmasını ayrı okumak](tasarim/sunum/15.svg)

Şekil 39. Yaklaşık 120 ms canlı çizim ile +80 ms oynatma sapmasını ayrı okumak

### E01 · Varlık–ilişki · Kanıt zinciri

**Bir bulgudan kendi sesime hangi kayıtlarla geri dönerim?**

Şekil 40 ve Şekil 41 aynı olayı iki açıdan gösterir. Teknik çizim fiziksel şemanın kanıt zincirini kaz ayağı gösterimiyle verir. Her tabloda sütun adı, SQL türü ve PK, FK, UK, NN işaretleri vardır. Aynı numaralı FK sütunları tek bir bileşik yabancı anahtardır. Örneğin `measurements` tablosundaki `window_id`, `owner_id`, `attempt_id` ve `analysis_id` birlikte bir `evidence_windows` satırına bağlanır. Bu yüzden bir ölçüm başka sahibin, denemenin veya analizin aralığına yazılamaz. Turuncu yol KAB-24 sorgusunu izler: D1'in A2 analizindeki +220 ms ölçümünden kişinin [24000, 24800) ms aralığına, oradan A2 analizine, özgün sese, D1 denemesine ve hesaba.

Referans dalı isteğe bağlıdır. Analiz başına en çok bir `analysis_reference_inputs` satırı vardır ve bu satır R1 sürümüne bağlanır. Aralığın dört `reference_*` alanı ya hep boştur ya hep doludur. Örnekte bu alanlar R1'in [40000, 40800) ms kesitini taşır. Referans silinse de turuncu yol kısalmaz ve kişinin kendi kesiti ile ölçümü erişilebilir kalır.

![Bulgu, ölçüm, aralık, analiz, ses, deneme ve hesap tablolarının bileşik anahtarları ve KAB-24 sorgu yolu](tasarim/uml/E01.svg)

Şekil 40. Bulgu, ölçüm, aralık, analiz, ses, deneme ve hesap tablolarının bileşik anahtarları ve KAB-24 sorgu yolu

![Kayıt fişleriyle +220 ms bulgusundan kendi sesine dönmek](tasarim/sunum/E01.svg)

Şekil 41. Kayıt fişleriyle +220 ms bulgusundan kendi sesine dönmek

### E02 · Veri akışı · Dış açıklama sınırı

**Kendi sesim hakkında açıklama yazılırken hangi bilgi paylaşılır?**

Şekil 42 ve Şekil 43 aynı olayı iki açıdan gösterir. Teknik çizim Gane–Sarson gösterimli düzey 1 veri akışıdır ve kesik çerçeve VocalScope güven sınırıdır. Dış hizmetle sınırı yalnız iki akış geçer. Giden akış 3.0 sürecinden çıkar ve yalnız hedef kodunu ve bir ölçü alanını taşır: `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}`. Gelen akış JSON biçimindeki önerilen metindir. Yük 2.0 sürecinde DS3 izin listesi kataloğundaki hedef kodu, ölçü adı ve birimle yeniden kurulur. D1 denemesinin sesi DS2 Garage deposunda kalır ve 6.0 süreci sesi yalnız yetkili kesit olarak aynı kökenden sunar.

Önerilen metin 4.0 sürecinde gönderilen ölçüyle karşılaştırılır. Değeri veya yönü aykırı olan metin atılır ve 5.0 yerel şablonu açıklamayı kendi ölçümünden üretir. 4 saniyelik süre aşımı, hata ve kapalı hizmet de 5.0'a düşer. DS4 denetim günlüğü içerik saklamaz, yalnız anonim kabul, ret ve düşüş sayaçlarını tutar.

![Güven sınırını geçen izinli yük, doğrulanan veya atılan yanıt, yerel şablon ve yetkili kesit akışları](tasarim/uml/E02.svg)

Şekil 42. Güven sınırını geçen izinli yük, doğrulanan veya atılan yanıt, yerel şablon ve yetkili kesit akışları

![Dışarı giden zarf ve kişisel kayıtta kalan bilgiler](tasarim/sunum/E02.svg)

Şekil 43. Dışarı giden zarf ve kişisel kayıtta kalan bilgiler

### E03 · Varlık–ilişki · Fiziksel şema 1/2

**Kurulu şemanın bütün tabloları ve ilişkileri raporla aynı mı?**

Şekil 44 ve Şekil 45 PostgreSQL şemasındaki 18 tablonun hepsini bütün sütunlarıyla gösterir. Tablolar okunabilir yazıyla bir sayfaya sığmadığı için iki levhaya bölünmüştür. Şekil 44 kimlik, katalog, referans ve deneme-analiz bölgelerindeki 11 tabloyu içerir. Kaz ayağı uçlarındaki çokluklar SQL'den türetilir: zorunlu FK ebeveyn ucunda 1, boş olabilen FK 0..1 verir. FK sütunları çocuğun bir anahtarını kapsıyorsa çocuk ucu 0..1 olur. `attempts` ile `attempt_audio` ise ertelenmiş ters FK ile tam bire birdir. KST-01 incelemesinde iki levha kurulu şemanın tablo tanımlarıyla satır satır karşılaştırılır.

Çizim sütunları şemadan okuyarak üretildiği için şemaya eklenen bir sütun veya FK levhaya otomatik girer. Şemada olmayan bir ad çizilmek istenirse üretim hata verir. Örneğin `accounts` tablosunda kimlik doğrulama için eklenen `email`, `password_hash` ve `password_changed_at` sütunları burada görünür.

![Fiziksel şema 1/2: kimlik, katalog, referans ve deneme-analiz tablolarının bütün sütunları ve ilişkileri](tasarim/uml/E03.svg)

Şekil 44. Fiziksel şema 1/2: kimlik, katalog, referans ve deneme-analiz tablolarının bütün sütunları ve ilişkileri

### E03b · Varlık–ilişki · Fiziksel şema 2/2

**Kanıt, geçmiş ve işletim tabloları şemanın geri kalanına nasıl bağlanır?**

Şekil 45 kanıt, geçmiş ve işletim bölgelerindeki 7 tabloyu içerir. Kesik çerçeveli tablolar Şekil 44'teki hedeflerin yalnız birincil anahtarıdır. Örneğin `findings.measurement_id` benzersiz olduğundan bir ölçüme en çok bir bulgu dayanır. `summary_evidence` birincil anahtarı (`summary_id`, `attempt_id`) aynı denemenin iki analizinden iki dayanak yazılmasını engeller.

Üç kimlik bilerek FK değildir. `deletion_tombstones.resource_id` silinen deneme ya da referansı, `idempotency_records.scope_id` ve `result_id` ise işlem türüne göre hesap, deneme veya sonuç kimliğini tutar. Fiziksel satır silindikten sonra da kalmaları gerektiği için bu alanlar bir tabloya bağlanmaz. Sahiplik bu tablolarda `owner_id` FK'sı ve işlem kuralıyla denetlenir.

![Fiziksel şema 2/2: kanıt, geçmiş ve işletim tablolarının bütün sütunları ve ilişkileri](tasarim/uml/E03b.svg)

Şekil 45. Fiziksel şema 2/2: kanıt, geçmiş ve işletim tablolarının bütün sütunları ve ilişkileri
