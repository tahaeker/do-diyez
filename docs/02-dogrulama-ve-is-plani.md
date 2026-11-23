# Aşama 2 · Doğrulama ve İş Planı

**VocalScope · Sürüm 1.0 · 23 Kasım 2026**

[Sistem gereksinimleri](02-sistem-gereksinimleri.md) davranışları ve sınırları tanımlar. Bu plan, her gereksinimin nasıl sınanacağını, hangi kanıtın saklanacağını ve işi kimin üstleneceğini gösterir. Kayıt sırasında canlı grafik, kayıt sonrasında seçili bölüme ait ölçüm ve olgusal açıklama doğrulanır.

**İnceleme durumu.** Sürüm 1.0 insan çapraz okumasına hazırdır. KAB ile başlayan senaryolar planlandı. Çalışan üründe ölçüm ve katılımcı oturumu henüz yapılmadı. Eşikler, pilotta sınanacak ürün hedefleridir.

## Test düzeni ve kanıt

**Tarayıcı ve ortam.** Windows üzerinde Chrome ve Edge, macOS üzerinde Safari ayrı masaüstü profilleridir. KAB-03 ve KAB-06 için her profilde ön plandaki sekme, 60 Hz ekran, kablolu kulaklık, olağan mikrofon ayarı ve taban ağ profili kullanılır. Taban ağının indirme/yükleme sınırı 20/5 Mbit/s, gidiş dönüş süresi 40 ms’dir. Aynı oturum 2/0,5 Mbit/s ve 150 ms ile de denenir. Bu ikinci koşul, kesintide davranışı teşhis etmek için ayrı raporlanır. Android Chrome ve iOS Safari’de geçmişten sonuç ve sese ulaşma sınanır. Cihaz modeli, işlemci, mikrofon, ses örnekleme hızı, ekran yenileme hızı, ağ profili, işletim sistemi, tarayıcının tam kararlı sürümü ve uygulama sürümü her koşuda kaydedilir.

**Ses örnekleri.** İlk kabul seti için temiz vokal, çalgılı şarkıda ayırt edilebilir vokal, Türkçe konuşma ve üç negatif grupta (sessizlik, yalnız çalgı, ayırt edilemeyen vokal) grup başına en az 12 kesit planlanır. Konuşmada en az dört konuşmacı ve 30 etiketli durak, her pozitif müzik grubunda en az dört ses ve dört farklı eser kullanılır. Çalgılı grupta şarkıcının önde olduğu ve çalgıların baskın olmasına rağmen şarkıcının seçilebildiği örnekler bulunur. Hazır örnekler ile kullanıcı şarkıları, farklı ses bölgeleri, oktavlar ve tempolar temsil edilir. Kabul koşusu, tam şarkının kesitini testte belirtilen özgün karışımdan okur. Örnek sayıları iki kişilik ekip için başlangıç tahminidir.

**Etiket ve tekrar üretilebilirlik.** İzinli kaynağın dosya özeti, örnekleme hızı, kesit başlangıcı ve sonu, kullanım izni ve set sürümü tutulur. Aynı kişinin, eserin veya karışıma ait tekil vokal kaydının çeşitlemeleri geliştirme ve kapalı kabul setlerine bölünmez. Bir kişi sesli/ölçülemez bölgeleri, nota perdesini, geçişi, durak uçlarını ve heceleri işaretler. İkinci kişi etiketleri bağımsız dinleme ve ölçümle denetler. Varsa eşzamanlı özgün vokal izi etiket hazırlamak için kullanılabilir. Anlaşmazlık dinlenerek karara bağlanır. Çözülemeyen örnek ve nedeni set sabitlenmeden kaydedilir. Kabul sonuçları görüldükten sonra zor örnekler paydadan çıkarılamaz.

**Zaman ölçümü.** KAB-03 için her masaüstü profiline zamanı bilinen en az 100 ses olayı verilir. Başlangıç, olayın ilk ses örneğinin yakalanma anıdır. Bitiş, karşılık gelen noktanın ekranda ilk sunulduğu karedir. Ses örnek sayacı ve sunulan kare bilgisi aynı monoton zaman eksenine bağlanır. Bağ doğrulanamıyorsa ses ve ekranı aynı anda gözleyen harici kayıtla kalibre edilir. Çizim isteğinin verildiği an yeterli kanıt sayılmaz. Görünmeyen elverişli olay sonsuz gecikmeyle sıralanır. Küçükten büyüğe sıralanan gecikmelerde 0,95 × olay sayısı yukarı yuvarlanarak p95’in sırası bulunur. 300 ms sınırı canlı izle kullanıcının duyduğu olay arasındaki gecikmeyi sınırlamak içindir.

KAB-06 için her masaüstü profilinde en az 100 etiketli olayın yarısı müzik, yarısı konuşmadır. Olay etiketi ve gerçekten oynatılan ilk ses örneği, kendi dosyalarının zaman ekseninde karşılaştırılır. Kaydı ve eşlenen referansı ayrı ölç. Zamanı doğru kaynakta ±150 ms içinde açılanların sayısını denenen olay sayısına böl. Kayıp olay paydada kalır. Yanlış denemeyi veya yanlış kaynağı açan bir işlem, zaman oranı yeterli olsa da işlevsel kabulü geçemez. Bu tolerans seçilen anın dinlenebilmesi içindir. Nota perdesi için kullanılan 50 cent eşiği bağımsızdır.

**Ölçüm doğruluğu.** KAB-11 ve KAB-13’te ses ortak 10 ms zaman adımlarında değerlendirilir. Perde doğruluğunun paydası insan etiketine göre vokal bulunan bütün adımlardır. Pay, tahmini bulunan ve gerçek vokal perdesinden en fazla 50 cent sapan adımlardır. Aynı paydayla geçerli çıktı kapsamı da hesaplanır. Negatiflerin her birinde payda o gruptaki bütün adımlardır. Ölçüm verilmeyen sesli adım ve vokal yokken çizilen nota bu şekilde ayrı yakalanır. Çalgılı kaydın daha düşük hedefi karışımdan vokali seçme güçlüğünü hesaba katar. Her koşul için ham sayılar, oranlar ve kaynak başına sonuçlar saklanır.

Müzik hedefi için örnek kontrol: 440 Hz’lik referans iki yarım ses aşağı alındığında hedef yaklaşık 392 Hz olur. Bu tonda söylenen 392 Hz hedefe yaklaşık sıfır cent uzaklıktadır. Ölçüm doğruluğu insanın işaretlediği **gerçek söyleyişe**, kullanıcının müzikal farkı ise **seçilen hedefe** göre hesaplanır. Konuşmada durak eşlemesi önce en çok bire bir eşleşmeyi, eşitlikte en küçük toplam uç hatasını seçer. Bir gerçek durak iki kez sayılamaz. Konuşma hızı her kesitte hece sayısının duraklar dahil süreye bölümüdür. Hız hatası kesit hatalarının mutlak değerlerinin aritmetik ortalamasıdır.

**Açıklama ve eğilim.** KAB-07’de bir gözden geçiren kesiti dinler, bulgu cümlesindeki değeri, işareti, birimi, hedefi ve zaman aralığını denetler. KAB-09 yalnız karşılaştırılabilir ölçüleri ve farklı deneme kimliklerini sayar. Pilot setinde her ölçü türü ve ses koşulu için insan etiketine göre mutlak hata hesaplanır. İki denemedeki değişim için kullanılacak belirsizlik bandı, ilgili iki koşulun hata p95 değerlerinin toplamıdır. Bu değerler kapalı testten önce sürümlenir. Örneğin sırasıyla 600, 350 ve 100 ms geç başlayan üç girişte iki değişim de bu bandı aşıyorsa açıklama hedefe yaklaşmayı söyler. Sıra tersine çevrilirse sonuç uzaklaşmadır. Farklar bantta kalırsa durağanlık, anlamlı değişimler iki yönü de izlerse karışık yön bildirilir. Belirsizlik bandı doğrulanmamışsa sayısal iyileşme iddiası gösterilmez.

**İnsan doğrulaması.** Konuşma grubunun görevi bir sözcükten önceki durağın, müzik grubunun görevi bir nota geçişinin iki denemede nasıl değiştiğini bulmaktır. Her kişiye araç kullanımını tarif etmeyen aynı görev metni verilir. Doğru an önceden işaretli aralıkla, dinleme oynatılan sesle, açıklama ise kişinin kendi cümlesindeki yer ve yönün ilgili ses farkıyla uyuşmasıyla puanlanır. Yardım gereken adım başarısız yazılır. Her grup 6 kişi üzerinden ayrı değerlendirilir.

**Kanıt kaydı.** Her çalıştırmada KAB kimliği, test kaynağı ve sürümü, ortam, beklenen ve gözlenen sonuç, geçti/kaldı/çalıştırılmadı durumu, gözden geçiren ve kanıtın konumu tutulur. Testler başlangıçta “çalıştırılmadı” durumundadır. Erişim belirteçleri ve kişisel bilgiler kanıt kopyalarında maskelenir. Bir senaryo ancak bütün geçme koşulları ve kanıtı tamamlandığında kapatılır.

## Kabul senaryoları

### Kayıt, canlı grafik ve referans

| Kimlik | Önkoşul ve girdi | Adım | Beklenen sonuç | Saklanacak kanıt |
| --- | --- | --- | --- | --- |
| KAB-01 | Çalışan mikrofon, izin reddi, aygıt yokluğu ve kayıt sırasında aygıtın ayrılması | Her koşulda kayıt başlat. Çalışan kaydı durdur, ayrı bir kayıtta mikrofonu ayır ve geçmişe dön | İzinle kayıt başlar ve durur. Üç olumsuz koşul doğru durumla gösterilir ve geçmiş açılır | İzin, aygıt ve kayıt durumlarını gösteren ekran kayıtları |
| KAB-02 | Oturum açmış hesap, iki farklı performans ve bir saklama hatası | Bitir ve kaydet isteği kalıcı olarak işlendiğinde yanıtı düşür. Aynı anahtar ve içerikle eşzamanlı yeniden gönder, ardından aynı anahtarla farklı içerik gönder. İkinci performansı yeni anahtarla sakla. Başarısız ve saklanmadan kapatılan kayıtları kontrol et | Başarı kalıcı kabulden sonra görünür. Aynı işlem tek kalıcı deneme ve aynı kimliği döndürür. Farklı içerik açık çakışma alır. Yeni performans ayrı deneme olur. Hata yeniden denenebilir ve saklanmadan kapatılan kayıt geçmişe girmez | İstek ve yanıt dizisi, anahtar ve deneme eşlemeleri, geçmiş sayımı ve hata ekranı |
| KAB-03 | Her masaüstü profilinde etiketli olaylar, ölçülemeyen aralıklar, farklı perdede iki konuşma bölümü ve önceden hazırlanmış hedef melodi | Referanssız çalışmada ve hazır hedefle müzik çalışmasında ayrı ayrı en az 100 elverişli olayın ses alımından ilk ekran sunumuna kadar süresini ölç. Çizilmeyen olaya sonsuz gecikme ata. İki konuşma bölümünün izini karşılaştır | İz kayıt zamanıyla ilerler, ölçülemeyen aralıklar ayırt edilir. Konuşmada göreli perde hareketi hedef seçmeden görülebilir. Hazır referansta hedef ve ses etiketleri aynı zaman ekseninde görünür. Her profil ve çalışma biçiminde p95 en fazla 300 ms olur | Olay bazlı alım ve sunum zamanları, eksik olaylar, iki grafik ve profil bazında p95 |
| KAB-04 | Hazır örnek, vokal ve çalgı içeren WAV ve MP3, bozuk dosya ve vokali seçilemeyen bölüm | Her kaynağı hazırla ve kullanılabilir bölümleri karşılaştır. Hazırlık sırasında kendi sesini izle. Aynı hazırlama talebini tekrarla ve bozuk dosya ile belirsiz bölümü aç | Hazır örnek ve iki dosya türü ölçülebilir aralıklar sunar. Hazırlık sırasında kendi grafiği çalışır. Tekrar tek referans oluşturur. Bozuk dosyada okuma nedeni, seçilemeyen vokalde aralık bazında yetersiz ölçüm görünür | Kaynak ve bölüm etiketleri, referans kimliği ve sayısı, hazırlık grafiği ve hata ekranları |
| KAB-05 | Etiketli nota geçişleri, farklı kayıt giriş zamanı ve referans başlangıcı, ton ve oktav değişimi, eşlenemeyen pasaj | Referans ve kayıt başlangıcını ayrı değiştir, hedefi yeni tona aktar ve eşlenen pasajdaki erken ve geç olayları ölç. Eşlenemeyen pasajı seç | Aynı pasaj doğru konumlarda eşlenir. Hedef frekansı seçilen ton ve oktava göre değişir. Yerel erken ve geç farklar doğru işaretle korunur. Eşlenemeyen pasajda hedef farkı görünmez | İki zaman ekseni, hedef frekansları, beklenen ve gözlenen yerel farklar, eşleme durumu |

### Dinleme, açıklama ve geçmiş

| Kimlik | Önkoşul ve girdi | Adım | Beklenen sonuç | Saklanacak kanıt |
| --- | --- | --- | --- | --- |
| KAB-06 | Sahibine bağlı etiketli müzik ve konuşma olayları, eşlenmiş referans, ikinci kullanıcı, geçersiz aralıklar ve bulgu içermeyen geçerli bir kesit | Bulgu üzerinden doğru denemenin kesitini ve varsa referansı ayrı ayrı dinle. Başlangıç ve bitiş örneklerini, boş, ters ve süre dışı aralıkları ve diğer kullanıcıyla erişimi dene. Bulgu olmayan yerde serbest aralık seçip kendi kaydını dinle. Etiketli olaylarda açılan zamanı ölç | Kesit, sürüm, ölçüm, birim ve açıklama doğru kaynağa bağlıdır. Bulgusuz geçerli seçimde kendi kaydının seçilen kesiti oynar. Her kesitin zamanı kendi ilk ses örneğine göre hesaplanır. Başlangıç dahil, bitiş hariçtir. Geçersiz aralık açıklanır ve oynatılmaz. Başkasına ses veya ölçüm dönmez. Olayların en az %95’inde mutlak zaman hatası en fazla 150 ms olur. Yanlış deneme, yanlış kaynak ve kayıp olay başarısızdır | Deneme, sahip, sürüm ve kaynak eşlemeleri, oynatma örnekleri, geçersiz istek yanıtları ve olay bazlı hata hesabı |
| KAB-07 | Ölçümü bilinen nota geçişi, konuşma durağı ve yetersiz ölçümlü kesit | Kayıt sırasında grafiği izle, kayıt sonrasında her bölümü seç. Açıklamayı ölçüm, birim, varsa seçili hedef ve dinlenen kesitle karşılaştır | Açıklamanın değeri ve yönü seçili aralıkla uyuşur. Yetersiz dayanak belirtilir. Kayıt sırasında gözlemler görünür. Nedene ilişkin tahmin veya çalışma talimatı bulgu olarak sunulmaz | Canlı ve kayıt sonrası ekranlar, üç kesitin ölçümleri ve metin incelemesi |
| KAB-08 | Aynı kullanıcıdan iki ayrı deneme, aynı hedefli eşleşen bölüm ve hedefsiz iki deneme ile hedef, pasaj veya ton farkı içeren örnekler | Aynı bölümü A/B sırasıyla oynat, hedefsiz iki kesiti de arka arkaya dinle, sonra her uyumsuz durumu ayrı aç ve karşılaştırmayı yeniden oku | Her kesit kendi deneme ve zaman etiketiyle doğru sırada oynar. Hedef seçmeden A/B dinlenebilir. Hedef, pasaj ve ton farkları görünür. Karşılaştırılabilir dayanak yoksa sayısal gelişim sonucu çıkmaz. Okuma yeni kayıt oluşturmaz | Deneme kimlikleri, bölüm etiketleri, oynatma kaydı, uyumsuzluk ekranları ve kayıt sayımı |
| KAB-09 | İyileşme, durağanlık, gerileme ve karışık yön için en az üç ayrı karşılaştırılabilir deneme. Farklı hedef ve pasaj, yeniden analiz ve yetersiz sayı örnekleri | Dört özeti aç ve her kaynak bölümünü dinle. Uygun kayıt sayısını üçten aza düşüren örnekleri ve yetersiz geçmişteki tekil denemeleri aç | Her yön ölçülerle uyumludur ve kullanılan tüm kayıt bölümleri açılır. En az üç farklı kayıt aynı hedef ve karşılaştırılabilir bölüme aittir. Yeniden analiz sayıyı artırmaz. Yetersizse mevcut sayı görünür, eğilim oluşmaz ve tekil kayıtlar incelenebilir | Uygunluk ve kayıt sayımı, dört özet, kaynak kesitleri ve yetersiz geçmiş ekranı |
| KAB-10 | Aynı sahibin hazır, bekleyen, işlenen, ölçümü yetersiz ve başarısız analizli kayıtları | Oturumu kapat, yeniden giriş yap. Geçmişi iki kez oku ve her denemeyi aç | Her kayıt gerçek durumuyla listelenir ve sesi açılır. Hazır sonuçlar doğru denemede görünür. Hazır olmayan kayıt sonuç hazırmış gibi gösterilmez. Okuma yeni kayıt oluşturmaz | Oturum ve deneme kimlikleri, geçmiş durumları, ses ve sonuç ekranları ile kayıt sayımı |

### Ses ölçüleri

| Kimlik | Önkoşul ve girdi | Adım | Beklenen sonuç | Saklanacak kanıt |
| --- | --- | --- | --- | --- |
| KAB-11 | 10 ms ızgarada etiketli temiz ve ayırt edilebilir çalgılı vokal. Hedefin üstü, altı ve farklı oktav örnekleri | Her etiketli sesli dilimde tahmini etiket frekansıyla karşılaştır. Mutlak hatası en fazla 50 cent olan dilimleri ve geçerli ölçüm verilen dilimleri ayrı ayrı tüm etiketli sesli dilimlere böl. Seçilen tona aktarılmış hedefe göre gösterilen farkı formülle kontrol et | Doğruluk temiz vokalde en az %90, çalgılıda %80. Kapsama sırasıyla en az %95 ve %85. Temel frekans Hz ve hedef farkı cent olarak gösterilir. Fark 1200 × log₂(ölçülen frekans / aktarılmış hedef frekansı) değerine ve işaretine uyar. Bir yarım ses 100 cent, oktav farkı 1200 cent olarak gözlenir | Dilim bazlı etiket, tahmin ve cent hatası, dört oran ve işaret, aktarım, oktav örnekleri |
| KAB-12 | Etiketli heceler, en az 200 ms duraklar ve en az 5 saniyelik konuşma bölümleri ve temel frekansları karşılaştırılabilir iki sesli bölüm | Durakları başlangıç ve bitiş ayrı ayrı ±150 ms içinde olacak biçimde bire bir eşle. Hızı, duyulabilir hece sayısını duraklar dahil toplam süreye bölerek karşılaştır. İki sesli bölümde gösterilen perde değişimini etiketli Hz değerleriyle karşılaştır | Eşleşenlerin etiketli duraklara ve bildirilen duraklara oranı ayrı ayrı en az %90. Hızın ortalama mutlak hatası en fazla 0,5 hece/s. Durak ms ve hız hece/s olarak görünür. Göreli perde değişimi hedef ya da nota seçmeden Hz cinsinden doğru yönde gösterilir | Zaman etiketleri, bire bir eşleşme dökümü, iki oran, hız hatası ve birim örnekleri ile iki bölümün Hz değerleri |
| KAB-13 | Sessizlik, yalnız çalgı ve vokali seçilemeyen bölümlerle temiz ve seçilebilir çalgılı vokal etiketleri | Ortak 10 ms ızgarasında negatif dilimlerde yanlış vokal perdesi oranını hesapla. Geçerli iki nota arasındaki boşluğu ve neden etiketini incele. Grupları ayrı raporla | Üç negatif grubun her birinde yanlış vokal perdesi en fazla %5. Sessizlik ve seçilemeyen vokal neden etiketiyle görünür. Grafik belirsiz aralığı kesintisiz çizgiyle doldurmaz | Ayrı grup raporları, negatif dilim sayımları ve neden etiketli grafik |

### Veri ve servisler

| Kimlik | Önkoşul ve girdi | Adım | Beklenen sonuç | Saklanacak kanıt |
| --- | --- | --- | --- | --- |
| KAB-14 | Referanslı ve referanssız bulgular ile birden çok bulgulu özet | Her bulguyu kaynağına kadar izle. Gerekli bağlantıların her birini eksik bırakan örneklerde bulguyu veya özet iddiasını aç | Bulgu tek bir sahip, deneme, analiz sürümü, geçerli aralık ve ölçüme bağlanır. Referanslı bulguda referans sürümü, kendi aralığı ve seçili ton da çözülür. Özet kaynakları açılır. Kaynak halkası eksik iddia yayımlanmaz | Maskelenmiş kaynak zincirleri, özet bağlantıları ve eksik halka örneklerinin yanıtları |
| KAB-15 | Analiz edilmiş tek deneme ve önceki sürüme bağlı bulgu | Açıkça yeni analiz iste. Yanıtı kes ve aynı isteği işlem sırasında ve sonuç hazırken tekrarla. Eski bulguyu yeniden aç ve geçmişi say | Yeni analiz aynı denemede ayrı sonuç sürümü oluşturur. Tekrar mevcut işlem veya sonucu döndürür. Eski bulgu kendi sürümündeki ölçümü açar. Geçmişte bir performans kalır | Deneme, işlem ve sürüm kimlikleri, eski bulgunun ölçümü ve geçmiş sayımı |
| KAB-16 | İki hesap ve birine ait özel deneme, referans, kesit, sonuç ve özet | Kaynakların her birini liste, servis ve doğrudan bağlantıyla sahip ve ikinci hesap olarak açmayı dene. Oturumu bitirip önceki bağlantıları tekrar aç | Her özel kaynak yalnız geçerli oturumu olan sahibine döner. Diğer hesap ve biten oturumla özel içerik dönmez. Yeni geçerli sahip oturumuyla erişim açılır | Kaynak, hesap, oturum ve erişim yolu bazında maskelenmiş istek ve yanıtlar |
| KAB-17 | Özete kaynak olan deneme, sürmekte olan analiz, aktif ve yedek kopyalar. Ayrı bir örnekte saklanan denemeye bağlı özel referans | Sahip olarak silmeyi onayla. Hemen ses, kesit, sonuç ve özet yollarını sorgula. Gecikmiş analizi tamamlat, silmeyi tekrarla ve başka denemeleri aç. Yeterli ve yetersiz kalan özetleri, depo temizliğini ve yedek dönüşünü izle. Ayrı örnekte yalnız referansı sil ve ilgili karşılaştırmayı, özeti ve denemenin sesini aç | Silinen deneme ve türevleri erişim ve özetten hemen çıkar. Gecikmiş iş silineni geri getirmez. Tekrar aynı durumu korur ve diğer denemeler açılır. Yeterli kaynakla özet yeniden hesaplanır, yetersizse eğilim kaldırılır. Aktif kopyalar en geç 24 saatte, yedek kopyalar en geç 30 günde silinir. Geri yüklemede silme kararları erişimden önce uygulanır. Özel referans silinince ona dayanan karşılaştırma ve özet geri çekilir, denemenin özgün sesi oynatılabilir | Onay ve erişim zamanları, iş ve tekrar yanıtları, iki özet, depo zaman kayıtları ve geri yükleme sırası, referans silme sonrası karşılaştırma, özet ve oynatma |
| KAB-18 | Hazır, ölçüm yetersiz ve başarısız olacak analizler. Bekleyen ve geciken işler | Deneme, hedef, pasaj, ton ve referans sürümüyle analiz başlat. Ayarları değiştir, bağlantıyı kes, ilk istekle tekrar dene. Her son durumu, durum sorgusunu ve başarısız analizden sonra sesi açmayı dene | İlk işlem ilk isteğin hedefi, pasajı, tonu, referans ve yöntem sürümünü korur. Sahip gerçek durum geçişini izler. Kesinti sonrası aynı iş bulunur. Okuma yeni iş açmaz. Başarısız analizde kayıt sesi açılır | İlk istekle sonuçtaki ayarlar, durum dizisi, iş kimlikleri ve sayımı, son durum ekranları ve oynatma |
| KAB-19 | Dış hizmet etkinse izinli yerel ölçümler, yasak alanlar ve kontrollü doğru, yanlış değerli ve ters yönlü yanıtlar | Hizmet kapalıyken dış istek sayısını, etkinse gönderilen isteğin tüm alanlarını incele. Dış yanıtta değeri veya yönü ayrı ayrı değiştir ve doğru yanıtın kaynağını aç | Hizmet kapalıysa dış istek sayısı sıfırdır. Etkinse yalnız gerekli sayısal ölçüler, sabit birim adları ve önceden tanımlı kimliksiz hedef kodu gönderilir. Ham ses, şarkı, tam döküm, serbest hedef metni, dosya adı, erişim bağlantısı, kullanıcı ve kayıt kimliği çıkmaz. Aykırı değer ve yön gösterilmez. Uyumlu açıklamanın kanıt bağlantısını ürün seçili aralık için kendi verisinden kurar | Maskelenmiş ağ yükü, alan bazlı izin listesi denetimi, kontrollü yanıtlar ve ürünün kanıt bağlantısı |
| KAB-20 | Dış hizmet yanıt vermiyor. Geçerli ölçümlü ve ölçümü yetersiz kayıtlar | Kesinti sırasında kayıt, oynatma, grafik ve hazır ölçümleri kullan. İki açıklama durumunu aç. Hizmet dönünce aynı açıklamayı yeniden dene ve geçmişi say | Temel işlevler çalışır. Geçerli ölçü varsa yerel değerle birlikte seçili aralık ve ölçüye dayalı en az bir olgusal açıklama gösterilir. Üretilemeyen açıklama ayırt edilir. Tekrar yeni kayıt veya geçmiş denemesi oluşturmaz | Kesinti zamanları, dört işlevin kanıtı, iki açıklama durumu ve önceki ve sonraki geçmiş sayımı |

### Cihaz ve kullanıcı kabulü

| Kimlik | Önkoşul ve girdi | Adım | Beklenen sonuç | Saklanacak kanıt |
| --- | --- | --- | --- | --- |
| KAB-21 | Klavye, ekran okuyucu ve hedef, kullanıcı sesi, ölçüm boşluğu içeren grafik | Klavyeyle kayıt başlat ve durdur. Bulgu, zaman aralığı, ölçüm ve oynatma kontrolüne git. Grafik metnini ve renk kullanılmadan üç gösterimi kontrol et | Kayıt durumları metinle tanınır. Klavye ve ekran okuyucuyla bulgu, zaman aralığı, ölçüm ve dinleme kontrolü tanınır ve oynatma başlatılır. Grafik metinle okunur, üç gösterim etiket veya çizgi biçimiyle ayırt edilir | Görev kontrol listesi, ekran okuyucu çıktısı, metin ve renk dışı gösterim örnekleri |
| KAB-22 | Windows Chrome ve Edge, macOS Safari, Android Chrome ve iOS Safari. Oturum açmış hesap | Üç masaüstü profilinde kayıt, canlı iz ve incelemeyi tamamla. İki mobil profilde geçmişten sonuç aç ve seçili kesiti oynat | Her profil kendi görevlerinin tümünü tamamlar. Kararlı tarayıcı sürümü ve gerçek cihaz veya test ortamı kaydedilir | Profil bazında tarayıcı sürümü, cihaz veya ortam, görev sonuçları ve ekran kayıtları |
| KAB-23 | Altı konuşma ve altı müzik katılımcısı. Her akış için işaretli olay ve duyulabilir fark içeren A/B denemeleri | Her katılımcıya uygun görev yönergesini ver. Doğru anı bulmasını, kesiti ve iki denemeyi dinlemesini, duyduğu A/B farkını kendi sözleriyle anlatmasını gözle | Her grupta en az 5/6 kişi yardım almadan doğru anı bulur, dinler ve duyulabilir A/B farkını kendi sözleriyle tarif eder. Yardım ve başarısız adımlar ayrı kaydedilir | Kimliksiz adım çizelgesi, fark tarifleri, gözlemci yardım kaydı ve iki ayrı başarı sayımı |

### Ders teslimi

| Kimlik | Önkoşul ve girdi | Adım | Beklenen sonuç | Saklanacak kanıt |
| --- | --- | --- | --- | --- |
| KAB-24 | Kurulu ürün veritabanı, tasarım raporu ve üründe üretilmiş örnek kayıt | Şema ve tasarım ilişkilerini karşılaştır. Kurulu veritabanında gerçek ürün kaydını kullanan, ölçümü ses aralığına, aralığı denemeye ve denemeyi sahibine bağlayan sorguyu çalıştır | En az on ilişkisel tablo ürün ilişkilerini taşır. Uygulanan ilişkiler tasarımla örtüşür. Sorgu örneğin doğru ölçümünü, aralığını, denemesini ve sahibini döndürür | Kurulu şema, tablo sayımı, ilişki karşılaştırması, sorgu ve maskelenmiş sonuç |
| KAB-25 | Barındırma veya bulut ortamına bağlı alan adı | Bağımsız tarayıcı oturumunda alan adından uygulamayı aç, kayıt oluştur ve kaydın inceleme ekranını ve kesitini aç | Alan adı yayınlanan uygulamayı açar. Bağımsız oturumda temel kayıt ve inceleme akışı tamamlanır | Tarihli alan adı, ortam bilgisi ve kayıt ile inceleme ekranları |
| KAB-26 | Üç ders raporu, teslim makbuzları, biçim kılavuzu ve ilk uygulama kodu kaydı | Gereksinim, tasarım ve mimari ile geliştirme araçları raporlarının teslim tarihlerini ilk uygulama koduyla karşılaştır. Tasarımın UML kapsamını, rapor biçimini ve şekil ile tablo atıflarını incele | Üç ayrı rapor kodlama öncesi teslim edilir. Tasarım raporu kapsamlı UML diyagramları içerir. Gereksinim raporu dahil üç belgede Times New Roman 12 punto ve 1,5 satır aralığı kullanılır. Şekiller ve tablolar ayrı dizilerde numaralanır, metinde anılır ve açıklanır | Üç teslim kaydı, ilk uygulama kodu tarihi, UML ve biçim kontrol çizelgesi |

## İhtiyaç, gereksinim, kabul ve iş matrisi

Her satır iki yönde izlenir. Örneğin seçilen anı dinleme ihtiyacı IHT-04, FR-06 ile bir ürün davranışına dönüşür. KAB-06’nın kanıtı doğru kaydın doğru anının gerçekten çalındığını gösterir. IS-04 satırı bu kanıtın sahibini, bağımlılıklarını ve hedef gününü verir. Tabloda her zorunlu gereksinimin bir satırı vardır.

IHT-01–IHT-05’in kaynağı [ürün tanımı](01-urun-tanimi.md) ve KDG-01 kararıdır. IHT-06 ve IHT-07 ürün sahibinin Aşama 2 kapsamına aldığı veri, süreklilik ve erişim beklentilerinden gelir. IHT-08’in kaynağı [ders yönergesidir](taslak/project-proposal-guidelines%20%281%29.pdf). Eşikler ve süreler proje ekibinin bu ihtiyaçlar için önerdiği kabul kararlarıdır.

| Kaynak ihtiyaç | Gereksinim | Kabul | İş | Yöntem |
| --- | --- | --- | --- | --- |
| IHT-01 | FR-01 | KAB-01 | IS-01 | Mikrofon durumlarıyla işlev testi |
| IHT-01, IHT-06 | FR-02 | KAB-02 | IS-01 | Kesinti ve eşzamanlı tekrar testi |
| IHT-02 | FR-03 | KAB-03 | IS-02 | Kayıt sırasında grafik gözlemi |
| IHT-03 | FR-04 | KAB-04 | IS-03 | Hazır örnek ve iki dosya türüyle test |
| IHT-03 | FR-05 | KAB-05 | IS-03 | Ton ve zaman farkı ölçümü |
| IHT-04 | FR-06 | KAB-06 | IS-04 | İki kaynaktan kesit oynatma |
| IHT-04 | FR-07 | KAB-07 | IS-04 | Açıklamayı dinleme ve ölçümle karşılaştırma |
| IHT-05 | FR-08 | KAB-08 | IS-05 | İki denemenin kesitlerini dinleme |
| IHT-05 | FR-09 | KAB-09 | IS-05 | Eğilim hesabı ve kanıt incelemesi |
| IHT-05 | FR-10 | KAB-10 | IS-05 | Yeni oturumda erişim testi |
| IHT-03 | OLC-01 | KAB-11 | IS-03 | Etiketli melodide doğruluk ve kapsam hesabı |
| IHT-02, IHT-04 | OLC-02 | KAB-12 | IS-02 | Etiketli konuşmada perde, durak ve hız karşılaştırması |
| IHT-02, IHT-04 | OLC-03 | KAB-13 | IS-02 | Negatif ses örneklerinde hata ölçümü |
| IHT-04, IHT-06 | VER-01 | KAB-14 | IS-04 | Kaynak ve sürüm ilişkilerini inceleme |
| IHT-05, IHT-06 | VER-02 | KAB-15 | IS-04 | Yeniden analiz ve istek tekrarı testi |
| IHT-06 | VER-03 | KAB-16 | IS-01 | İki kullanıcı ve kapalı oturum testi |
| IHT-06 | VER-04 | KAB-17 | IS-05 | Silme, gecikmiş analiz ve yedekten dönüş testi |
| IHT-01, IHT-06 | SRV-01 | KAB-18 | IS-04 | Analiz durum geçişlerini izleme |
| IHT-06 | SRV-02 | KAB-19 | IS-06 | Dış isteği ve dönen açıklamayı inceleme |
| IHT-06 | SRV-03 | KAB-20 | IS-06 | Hizmet kesintisi ve düzelme testi |
| IHT-02 | NFR-01 | KAB-03 | IS-02 | Ses alımı ile ekran sunumu arasında p95 ölçümü |
| IHT-04 | NFR-02 | KAB-06 | IS-04 | Etiketli zaman ile oynatılan anı karşılaştırma |
| IHT-07 | NFR-03 | KAB-21 | IS-07 | Klavye ve ekran okuyucu ile görev testi |
| IHT-07 | NFR-04 | KAB-22 | IS-07 | Cihaz ve tarayıcı bazında görev testi |
| IHT-04, IHT-07 | NFR-05 | KAB-23 | IS-07 | Yardımsız katılımcı gözlemi |
| IHT-08 | KST-01 | KAB-24 | IS-08 | Kurulu şema ve örnek sorgu incelemesi |
| IHT-08 | KST-02 | KAB-25 | IS-08 | Canlı alan adında bağımsız oturum |
| IHT-08 | KST-03 | KAB-26 | IS-00 | Üç raporun biçim, teslim ve tarih incelemesi |

## İş paylaşımı ve teslim sırası

İki kişilik ekip için önerilen paylaşımda bir üye rapor, uygulama arayüzü ve yayın rollerini, diğer üye ses ölçümü, analiz ve veri rollerini üstlenir. Doğrulama sorumlusu ilgili işin uygulamasını yazmayan üyedir. Her işte sorumlu rol aşağıdaki tabloda, beklenen kanıt ise ilgili KAB satırının son sütunundadır. Uzman alt ajanların belge ve ölçüm incelemeleri ekip üyelerinin çapraz okumasına girdi olur. İnsan onayı, etiketleme ve katılımcı gözlemi ilgili insan sahibine aittir.

| İş | Teslim edilecek iş | Sahip | Bağımlılık | Göreli hedef | Doğrulama yöntemi |
| --- | --- | --- | --- | --- | --- |
| IS-00 | Gereksinimler, doğrulama planı ve dersin üç rapor teslim kapısı | Rapor sorumlusu | Ürün tanımı, ders kılavuzu, çapraz okuma | Aşama 2 G6. Üçüncü rapor teslimi U1 öncesi | Teslim/biçim ve tarih incelemesi, KAB-26 |
| IS-01 | Kayıt izni, bilinçli kayıt, yeniden deneme ve sahiplik | Uygulama geliştiricisi | IS-00 kapsamında üç rapor teslimi | U4 | Masaüstü işlev ve erişim sınaması, KAB-01, KAB-02, KAB-16 |
| IS-02 | Referanssız canlı grafik, gecikme, konuşma ölçümü ve belirsizlik | Ses ölçümü sorumlusu | IS-01 | U9 | Kapalı sette süre ve ölçüm değerlendirmesi, KAB-03, KAB-12, KAB-13 |
| IS-03 | Hazır ve çalgılı referans, ton/zaman eşlemesi ve nota ölçümü | Ses ölçümü sorumlusu | IS-01, IS-02 | U14 | Etiketli nota ve kaynak karşılaştırması, KAB-04, KAB-05, KAB-11 |
| IS-04 | Kesit, olgusal açıklama, ölçüm dayanağı ve analiz sürümleri | Analiz geliştiricisi | IS-02, IS-03 | U19 | Eşzamanlama, açıklama incelemesi ve hata testi, KAB-06, KAB-07, KAB-14, KAB-15, KAB-18 |
| IS-05 | Deneme karşılaştırması, geçmiş, kanıtlı özet ve silme | Veri geliştiricisi | IS-01, IS-04 | U24 | Geçmiş, erişim ve yaşam döngüsü sınaması, KAB-08, KAB-09, KAB-10, KAB-17 |
| IS-06 | Dış istek veri sınırı ve açıklama hizmeti kesintisi | Analiz geliştiricisi | IS-04 | U23 | Dış yük ve kesinti testi, KAB-19, KAB-20 |
| IS-07 | Erişilebilirlik, tarayıcı matrisi ve insan doğrulaması | Doğrulama sorumlusu | IS-05, IS-06 | U29 | Erişilebilirlik incelemesi ve katılımcı görevleri, KAB-21, KAB-22, KAB-23 |
| IS-08 | İlişkisel şema doğrulaması ve alan adında canlı yayın | Yayın sorumlusu | IS-05, IS-06, IS-07 | U30 | Şema ve yayın ortamında temel akış, KAB-24, KAB-25 |

### Aşama 2 teslim takvimi

| İş günü | Çıktı | Sahip |
| --- | --- | --- |
| G1 | Düzeltilmiş ürün tanımı, kapsam kararı, kullanıcı senaryoları ve ihtiyaç kimlikleri | Sistem ve gereksinim rolleri |
| G2 | İşlevsel gereksinimler, normal akış ve hata davranışları | Gereksinim rolü |
| G3 | Kayıt yaşam döngüsü, veri ilişkileri ve servis sınırları | Gereksinim ve veri rolleri |
| G4 | Ses ölçüleri, örnek grupları, kalite hedefleri ve başarısızlık koşulları | Ses ölçümü ve doğrulama rolleri |
| G5 | Gereksinim–test–iş eşleştirmesi, riskler, öncelik ve bağımlılıklar | Sistem ve doğrulama rolleri |
| G6 | İki ekip üyesinin çapraz okuması, düzeltme kayıtları ve PDF’nin görsel kontrolü | Rapor sorumlusu ve diğer ekip üyesi |

G1–G6 altı iş günlük belge hazırlama tahminidir. U1, üç ders raporunun teslimi belgelendikten sonraki ilk uygulama iş günüdür. U4–U30 bu tarihten sayılan aday hedeflerdir. Öncelik önce kalıcı kayıt ile bağımsız canlı ölçüme, sonra müzik eşlemesi ve dinlenebilir bulgulara verilir. IS-05 ve IS-06, ortak ölçüm ve kaynak zinciri hazır olduğunda ayrı yürütülebilir. Silmenin aktif depo ve yedek süreleri ayrıca izlenir. KAB-17’nin gerçek yedek temizleme kaydı 30 günlük süre dolana kadar bekliyorsa kabul açık kalır. Geri yükleme denemesi U24 içinde yapılır.

## Riskler ve karar kaydı

| Risk | Erken belirti | Kontrol | Sahip |
| --- | --- | --- | --- |
| Çalgının perde olarak izlenmesi | Çalgılı koşulda doğruluk düşer, negatif karelerde perde görünür | Kapalı sette çalgılı ve negatif koşulları ayrı izle. Belirsizliği görünür kıl ve hatayı KAB-11 ile KAB-13’te birlikte değerlendir | Ses ölçümü sorumlusu |
| Grafiğin gecikmesi veya oynatma kayması | Tarayıcıya göre p95 artar ya da kesit yanlış ana götürür | Zaman kaynağını ölçülebilir tut, her tarayıcıda KAB-03 ve KAB-06’yı uygula | Uygulama geliştiricisi |
| Açıklamanın ölçümden uzaklaşması | Sağlık veya niyet çıkarımı, öneri ya da kanıtsız kesinlik | KAB-07’de metni kesit ve ölçümle çapraz oku. KAB-19’da gönderilen alanları denetle | Analiz geliştiricisi |
| Silinen kaydın özet veya yedekten görünmesi | Eski bağlantı, özet veya geri yükleme kayıt erişimi verir | KAB-17’de tüm erişim yüzeylerini ve geri yüklemeyi sına | Veri geliştiricisi |
| Dış istekte kimlik veya ses bulunması | İzin listesinde olmayan bir alan gönderilir ya da serbest hedef metni yükte görülür | İsteği göndermeden reddet. KAB-19’u kişisel bilgiyi temsil eden sentetik işaretlerle yinele. Hizmet kapalıyken dış açıklama isteği sayısının sıfır olduğunu doğrula | Analiz geliştiricisi |
| Kabul verisinin geliştirmeye sızması | Aynı kişi veya şarkı iki sette görünür | Kapalı seti kişi ve şarkı kimlikleriyle ayır ve set sürümünü kanıta bağla | Doğrulama sorumlusu |
| Ders teslim kapısının atlanması | Üçüncü teslim belgesi oluşmadan uygulama işi açılır | Rapor makbuzları ve başlangıç tarihini KAB-26 ile doğrula | Rapor sorumlusu |

**KDG-01 · Canlı grafik ve kayıt sonrası açıklama · 23 Kasım 2026.** Ürün sahibinin Aşama 2 kararı, önceki canlı koçluk ve egzersiz önerisi beklentisini değiştirdi. Kullanıcı kayıt sırasında performansına odaklanır ve sesinin hareketini izler. Sonra seçtiği aralıktaki açıklamayı duyulan sesle sınar. Kapsam kararı ürün tanımına, FR-03, FR-06 ve FR-07’ye işlendi. Masaüstü kaydın birincil platformudur. Telefonda geçmiş ve sonuçlar incelenir. Dış hizmete gönderilebilecek ölçüler SRV-02’de sınırlanır.

**Plan varsayımları.** Üç ayrı denemenin eğilime dayanak olması, aktif kopya için 24 saat ve yedek için 30 gün silme hedefleri, örnek sayıları ve U günleri mühendislik tahminidir. Tarih ve sayılar insan çapraz okumasında ürün sahibi ve ekip tarafından gözden geçirilir. Canlı grafik ve zaman uyumu eşikleri kapalı kabul seti açılmadan önce pilot gerekçesiyle birlikte kayda alınır.

**Aşama 2 teslim kaydı.** Kapanışta iki ekip üyesi rapor ve planın aynı sürümünü okur. Her bulgu için etkilenen kimlik, karar, düzeltilen sürüm ve tekrar kontrol sonucu yazılır. Kritik kapsam, veri sınırı veya geçme ölçütü açık kalmışsa belge kabulü açık tutulur. Bu sürümde insan incelemesi ve resmî teslim teyidi beklenmektedir. Dersin diğer iki raporu, ürün testleri ve yayın kanıtı sonraki teslimlere aittir.

Gereksinim veya eşik değiştiğinde öneriyi, gerekçeyi, kararı veren kişiyi ve tarihi kaydet. Etkilenen IHT, gereksinim, KAB ve IS kimliklerini matristen çıkar. İnsan gözden geçiren onayından sonra sistem gereksinimleriyle bu planı birlikte güncelle. Kimlikleri koru, test seti ve protokol sürümünü kaydet, etkilenen kabulleri yeniden çalıştır. Kapalı set sonucu görüldükten sonra eşik değişirse eski sonucu sakla ve yeni kabulü yeni kapalı örneklerle doğrula.
