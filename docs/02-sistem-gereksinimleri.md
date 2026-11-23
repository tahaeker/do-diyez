# Görsel ses analizi için sistem gereksinimleri

**VocalScope · Yazılım Mühendisliği Dönem Projesi · Aşama 2**

**Sistem Gereksinimleri Raporu · Sürüm 1.0 · 23 Kasım 2026**

Proje ekibi: Sude Yıldırım (230201075) ve Yasin Taha Eker (230201042).

## 1. Ürünün amacı ve sistem sınırı

Kullanıcı, sesinin bir cümle veya melodi boyunca nasıl değiştiğini görür. Örneğin nakaratta hedef notanın yükseldiği anı seçer, aynı anda kendisinin hangi notayı tuttuğunu görür ve kendi kaydından o geçişi dinler. Denemeyi başka bir tonda söylemeyi seçmişse karşılaştırma bu niyeti izler. Söyleyişin sanatsal etkisini kullanıcı değerlendirir.

İlk sürüm, masaüstü tarayıcıda mikrofon kaydı, canlı grafik ve kayıt sonrası inceleme sunar. Telefon tarayıcısında kişisel geçmişi açma, analiz sonuçlarını inceleme ve seçili bölümü dinleme desteklenir. Sistemin birincil kullanıcısı kayıt sahibidir. Konuşmacı, oyuncu, tiyatro sanatçısı, şarkıcı ve opera sanatçısı aynı çalışma alanını farklı amaçlarla kullanır.

**Ürün sınırı.** Mikrofon ve ses oynatıcı tarayıcının parçasıdır. Ürün, kayıtları, referansları, analizleri ve ölçümlere dayanan açıklamaları yönetir. İsteğe bağlı dış açıklama hizmeti, yalnız izin verilen ölçümleri ve kimlik bilgisi içermeyen çalışma hedefini alabilir. KDG-01 ürün kararı uyarınca canlı ekran gözlemleri gösterir. Kayıt sonrasında kullanıcı bir aralığı seçtiğinde olgusal açıklama açılır.

**Bu raporun kullanımı.** Kimlikli maddeler ilk sürümün kabul edilecek yükümlülükleridir. Yanlarındaki KAB kodları karşılık gelen kabul senaryosunu gösterir. Kaynak ihtiyaç, doğrulama yöntemi, sorumlu, iş kalemi ve beklenen kanıt aynı sürümün [Doğrulama ve İş Planı](02-dogrulama-ve-is-plani.md) belgesinde izlenir. Sayısal eşikler sınanacak ürün hedefleridir. İnsan incelemesi ile çalışan üründen alınacak test sonuçları ayrıca kaydedilir.

## 2. Kullanıcı ihtiyaçları ve çalışma akışları

**Konuşma akışı.** Bir oyuncu önceki sözcükle “bugün” arasındaki durağı inceler. Birinci ve ikinci okuyuşta aynı bölümü seçer. Durak süresini ve iki ses kesitini karşılaştırır. Serbest keşifte referans seçmek gerekmez.

**Müzik akışı.** Kullanıcı hazır bir örneği veya çalgılı bir şarkı kaydını seçer. Referans hazır olduğunda canlı grafikte hedef melodiyle kendi sesini izler. İşaretlenen bölümde iki kaynağı ayrı ayrı dinler. Vokal melodisi güvenle seçilemeyen bir bölümde kendi kaydını incelemeye devam edebilir.

Tablo 1, ürünün sağladığı faydayı sekiz ihtiyaç altında toplar. Bir ölçüm veya servis değiştiğinde etkilenen ihtiyacı bu kimlikten başlayarak takip etmek mümkündür.

Tablo 1. İhtiyaçlar ve gözlenebilir sonuçları

| İhtiyaç | Kullanıcı veya ekip için sonuç |
| --- | --- |
| IHT-01 · Kayıt | Kullanıcı bir deneme yapar ve saklamayı seçtiği kaydı tekrar açar. |
| IHT-02 · Canlı iz | Kullanıcı çalışma sırasında sesindeki değişimi ve ölçülemeyen bölgeleri ayırt eder. |
| IHT-03 · Müzik referansı | Kullanıcı seçtiği şarkının vokal melodisiyle, çalışmak istediği tonda karşılaştırma yapar. |
| IHT-04 · Dinlenebilir dayanak | Kullanıcı ölçümün ne anlama geldiğini, kendi sesinin ilgili bölümünü dinleyerek sınar. |
| IHT-05 · Kişisel geçmiş | Kullanıcı iki denemeyi karşılaştırır ve bir gelişim özetinin dayandığı kayıtları bulur. |
| IHT-06 · Veri ve süreklilik | Kayıt sahibi verisine erişimi denetler. Kesinti veya yeniden deneme geçmişini bozmaz. |
| IHT-07 · Erişilebilir inceleme | Kullanıcı, cihazına ve erişim yöntemine uygun biçimde ölçüme ve sese ulaşır. |
| IHT-08 · Ders teslimi | Ekip, alan adında çalışan uygulamayı ve dersin istediği belgeleri kanıtlarıyla sunar. |

## 3. Kayıt, canlı iz ve müzik referansı

**FR-01 · Mikrofonla kayıt (KAB-01).** Kullanıcı başlatmayı seçtiğinde sistem mikrofon iznini kontrol ederek kayıt durumunu göstermelidir. Kullanıcı kaydı bitirebilir. İzin reddedildiğinde, aygıt bulunamadığında veya mikrofon bağlantısı kesildiğinde gerçek durum görünür. Kullanıcı mevcut geçmişine dönebilir.

**FR-02 · Denemeyi saklama (KAB-02).** Oturum açmış kullanıcının “Bitir ve kaydet” işlemi, alınan ses için kişisel geçmişte bir kalıcı deneme oluşturmalıdır. Kayıt kalıcı olarak kabul edildiğinde başarı gösterilir. Bağlantı yanıt gelmeden kesilirse aynı işlem tekrarlandığında sistem aynı denemeyi döndürür. Saklama başarısızsa kullanıcıya yeniden deneme olanağı sunulur.

**FR-03 · Canlı görsel iz (KAB-03).** Masaüstünde kayıt sürerken sistem, kullanıcının sesinden elde edilen geçerli ölçümleri kayıt zamanına göre ilerleyen grafikte göstermelidir. Kendi sesini izlemek için hedef veya referans gerekmez. Konuşurken sesli bölümlerin perde hareketi, şarkı söylerken perdenin seyri görünür. Hazırlanmış bir referans seçildiyse eşlenebilen hedef melodi aynı zaman eksenine eklenir. Ölçülemeyen aralıklar grafikte ayırt edilir. Gecikme hedefi NFR-01 ile ölçülür.

**FR-04 · Referans kaynağı (KAB-04).** Sistem hem hazır örneğin hem de kullanıcının sağladığı, şarkıcı ve çalgıların birlikte duyulduğu WAV veya MP3 kaydının vokal melodisini karşılaştırma için kullanabilmelidir. Referans hazırlanırken kendi sesinin grafiği kullanılabilir. Dosya okunamıyorsa nedeni, vokal seçilemiyorsa ilgili aralık için yetersiz ölçüm durumu gösterilir.

**FR-05 · Aynı müzik bölümünü karşılaştırma (KAB-05).** Sistem, kullanıcının seçtiği tonu ve eşlenen müzik bölümünü esas alarak hedef ve söylenen melodiyi karşılaştırmalıdır. Kullanıcı özgün tona göre yukarı veya aşağı kaç yarım ses çalışacağını seçer. Varsayılan fark sıfırdır, bir oktav 12 yarım sestir. Referansın başlangıç konumu ile kullanıcının kayda giriş zamanı ayrı tutulur. Bölümler eşlendikten sonra yerel nota geçişindeki erken veya geç giriş korunur. Eşleme kurulamazsa bu bölüm için hedef farkı verilmez.

## 4. Dinlenebilir açıklama ve denemeler arası karşılaştırma

**FR-06 · Seçilen aralığı dinleme (KAB-06).** Kullanıcı zaman ekseninde bir bulguyu veya kendi belirlediği geçerli bir aralığı seçtiğinde sistem o denemenin seçili ses kesitini oynatmalıdır. Ölçülemeyen bir aralık da dinlenebilir. Geçerli bir referans eşlemesi varsa karşılık gelen referans kesiti ayrıca dinlenebilir. Her kaynağın başlangıcı kendi ilk ses örneğidir. Aralık başlangıcı dahil, bitişi hariçtir. Boş, ters veya kayıt süresinin dışındaki aralık oynatmaya açılmaz.

**FR-07 · Olgusal açıklama (KAB-07).** Her açıklama seçili aralıktaki ölçümü, birimini ve varsa seçilmiş hedefi esas almalıdır. Örneğin kullanıcı, “24. saniyede referans ikinci notaya geçti. Kendi kaydında bu geçiş 220 ms sonra duyuluyor” ifadesini iki kesiti dinleyerek kontrol edebilir. Dayanak yetersizse açıklama bunu belirtir. Ölçülmeyen bir sebep veya çalışma talimatı bulgu olarak sunulamaz.

**FR-08 · İki denemeyi karşılaştırma (KAB-08).** Kayıt sahibi, hedef belirtmeden kaydettiği denemeler dahil, iki ayrı denemeden seçtiği bölümleri arka arkaya dinleyebilmelidir. Kullanıcı hangi denemeyi ve hangi aralığı dinlediğini görebilir. Hedef, pasaj veya ton farklıysa bu fark görünür. Sayısal gelişim karşılaştırması için aynı hedef, aynı bölüm ve karşılaştırılabilir ölçü gerekir.

**FR-09 · Dayanaklı geçmiş özeti (KAB-09).** Bir eğilim ifadesi, aynı hedef ve karşılaştırılabilir bölüm için en az üç farklı kayıtlı denemeye dayanmalıdır. Özette kullanılan her denemenin ilgili bölümü açılabilir. Yön, seçilmiş hedefe uzaklıktaki değişimden belirlenir. Ölçüm belirsizliği içinde kalan farktan iyileşme çıkarılmaz. Hedefe yaklaşma, durağanlık, uzaklaşma veya karışık yön ayrı ifade edilir. Kanıt yetersizse kullanıcı mevcut denemeleri tek tek inceleyebilir.

**FR-10 · Kişisel geçmişi açma (KAB-10).** Kayıt sahibi yeni bir oturumda önceki denemelerini ve durumlarını görebilmeli, seçilen denemenin sesine ve hazır sonuçlarına erişebilmelidir. Henüz analiz edilmemiş kayıt geçmişte gerçek işlem durumuyla listelenir.

## 5. Ses ölçülerinin anlamı ve geçerliliği

**OLC-01 · Müzikte perde doğruluğu (KAB-11).** Perde, sesin tizliği veya pesliğidir. Temel frekans Hz ile, hedefe göre fark cent ile gösterilir. Yüz cent bir yarım sestir. Seçilen ton kadar kaydırılmış hedef frekansına göre fark, 1200 × log₂(ölçülen frekans / hedef frekansı) olarak hesaplanır. İşaret pozitifse ses hedefin üstünde, negatifse altındadır. Aynı nota adının farklı oktavları farklı frekanslardır.

Etiketli sesli zaman dilimlerinin tamamı üzerinden, insan etiketindeki perdeye göre mutlak ölçüm hatası en fazla 50 cent olan dilimlerin oranı temiz vokalde en az %90, vokali seçilebilir çalgılı kayıtta en az %80 olmalıdır. Geçerli çıktı kapsamı bu iki grupta ayrıca en az %95 ve %85 olmalıdır. Bu oranlar sistemin ölçüm doğruluğunu gösterir. Ölçüm düzeni, melodi ve seslilik değerlendirme yaklaşımından yararlanır. [mir_eval melodi ölçüleri](https://mir-eval.readthedocs.io/stable/api/melody.html)

**OLC-02 · Konuşmada perde, durak ve hız (KAB-12).** Sistem seçili konuşma bölümünde sesli kısımların perdesini Hz, durağın süresini milisaniye ve hızı saniye başına duyulabilir hece sayısıyla açıklamalıdır. Böylece kullanıcı aynı sözcüğün iki sesli bölümünde perdenin yükseldiğini veya düştüğünü hedef nota seçmeden görebilir. Kabul setinde en az 200 ms olan durakların iki ucu da etikete ±150 ms içinde düşerse bire bir eşleşme sayılır. Eşleşenlerin gerçek duraklara ve ayrı olarak bildirilen duraklara oranı en az %90 olmalıdır. En az beş saniyelik etiketli bölümlerde duraklar dahil hızın ortalama mutlak hatası en fazla 0,5 hece/s olmalıdır.

**OLC-03 · Ölçüm boşluğu (KAB-13).** Sistem, sessizlik ve vokalin ayırt edilemediği bölgeleri neden etiketiyle göstermelidir. Belirsiz bölüm iki geçerli nota arasında kesintisiz bir eğriyle doldurulmaz. Sessizlik, yalnız çalgı ve vokalin ayırt edilemediği karışım gruplarının her birinde yanlış vokal perdesi gösterilen zaman dilimlerinin oranı en fazla %5 olmalıdır. Temiz, çalgılı ve negatif gruplar ayrı raporlanır. Ortak değerlendirme zaman adımı 10 ms’dir.

## 6. Kayıtların kaynağı ve yaşam döngüsü

**VER-01 · Bulgunun kaynağı (KAB-14).** Her bulgu tek bir kayıt sahibine, denemeye, analiz sürümüne, geçerli zaman aralığına ve onu destekleyen ölçüme bağlanmalıdır. Referanslı bulgu ayrıca referans sürümüne, referansın kendi aralığına ve seçilen tona bağlanır. Bir gelişim özeti birden çok bulguyu kaynak gösterebilir. Kaynak zincirinin bir halkası eksikse iddia yayımlanmaz.

**VER-02 · Yeniden analiz (KAB-15).** Aynı ses üzerinde açıkça istenen yeni analiz, aynı deneme altında ayırt edilebilir bir sonuç sürümü oluşturmalıdır. Eski bir bulgu kendi sürümündeki ölçümle açılır. Aynı istek kesinti nedeniyle yeniden gönderilmişse mevcut işlem veya sonuç döner. Aynı sesin yeniden analiz edilmesi geçmişte ikinci bir performans sayılmaz.

**VER-03 · Sahiplik ve erişim (KAB-16).** Ürün, özel kayıtları, kullanıcıya ait referansları, ses kesitlerini, sonuçları ve geçmiş özetlerini yalnızca sahibi için erişilebilir kılmalıdır. Doğrudan açılan bir bağlantı da aynı denetime tabidir. Oturum sona erdiğinde bu kaynaklara yeniden erişmek için geçerli kullanıcı oturumu gerekir.

**VER-04 · Silinen deneme (KAB-17).** Kullanıcı silmeyi onayladığında deneme, sesi ve türetilmiş sonuçları dinleme, sorgulama ve özet üretiminden hemen çıkarılmalıdır. Sürmekte olan bir analiz sonradan bu kaydı geri getiremez. Kalan kaynaklar yeterliyse özet yeniden hesaplanır, yetersizse eğilim kaldırılır. Çalışma hedefi aktif depolardaki kopyaların en geç 24 saatte, yedek kopyaların en geç 30 günde silinmesidir. Bir yedek geri yüklendiğinde silme kararları kullanıcı erişiminden önce uygulanır.

Kullanıcı yalnızca yüklediği özel referansı silerse aynı erişim ve silme süreleri referansa da uygulanır. Bu referansı gerektiren karşılaştırma ve özet dayanakları geri çekilir. Kullanıcının kendi deneme sesi ve referanstan bağımsız ölçümleri erişilebilir kalır.

**Saklama varsayımı.** Kişisel geçmişin kalıcı birimi, oturum açmış kullanıcının “Bitir ve kaydet” ile sakladığı denemedir. Kayıt, sahibi silene kadar hesabında tutulur. Mantıksal ilişkiler Aşama 3’te fiziksel tablolara ve depolama kararlarına dönüştürülecektir.

Tablo 2, bir özette görülen “üç deneme” ifadesinin nasıl sayıldığını ve tek bir bulgunun hangi sese götürdüğünü açıklar.

Tablo 2. Kayıt, ölçüm ve açıklama arasındaki ilişkiler

| İlişki | Anlamı |
| --- | --- |
| Sahip → deneme | Her deneme bir kişiye ve bir özgün ses kaydına aittir. Kişi aynı hedef için birden çok deneme saklayabilir. |
| Deneme → analiz | Bir denemenin sıfır veya daha çok analiz sürümü olabilir. Her sürüm başladığı andaki hedefi, seçili pasajı, tonu ve varsa referans sürümünü korur. |
| Analiz → bulgu | Bir analiz birden çok aralıkta ölçüm üretebilir. Her bulgu kendi sürümündeki ölçümü ve sesi gösterir. Referans kullanıldığında iki kaynağın aralığı ayrı tutulur. |
| Özet → kanıt | Bir eğilim için en az üç ayrı denemeden karşılaştırılabilir bulgu gerekir. Aynı denemenin iki analizi bu sayıya yalnız bir kez girer. |

## 7. Web servislerinde işlem sınırları

Tablo 3, işlem sınırından hangi bilginin geçtiğini, kullanıcının hangi yanıtı bekleyebileceğini ve kesinti sonrasındaki davranışı tanımlar. Bütün özel işlemlerde istek yapan kullanıcının ilgili kaynağa erişim yetkisi doğrulanır. Okuma işlemini tekrarlamak kayıt oluşturmaz.

Tablo 3. Web işlemlerinin girdileri ve gözlenebilir sonuçları

| İşlem ve girdi | Sonuç, hata ve yeniden deneme davranışı |
| --- | --- |
| Denemeyi sakla · Ses, isteğe bağlı hedef, işlem anahtarı | Kişisel deneme ve saklama durumu döner. Yanıt kaybolursa aynı anahtar ve aynı içerikle işlemin sonucu alınır. Aynı anahtarla farklı içerik açık çakışma üretir. |
| Referansı hazırla · Örnek seçimi veya sahibinin ses dosyası | Kullanılabilirlik ve ölçülebilen aralıklar bildirilir. Bozuk dosya ile ayırt edilemeyen vokal farklı sonuçlardır. Aynı talep ikinci referans oluşturmaz. |
| Analiz iste veya durumunu oku · Deneme ve işlem anahtarı | Hedef, pasaj, ton, analizde kullanılacak yöntem sürümü ve varsa referans sürümü istekle sabitlenir. Durum sorgusunda veya aynı isteğin tekrarında aynı işlem bulunur. Başarısız analizden sonra denemenin sesi erişilebilir kalır. |
| Kesiti aç · Deneme, analiz sürümü ve aralık | Kaynağa bağlı ses, ölçüm, birim ve açıklama döner. Geçersiz aralık açıklanır. Başkasına ait ses veya ölçüm dönmez. |
| Karşılaştırmayı veya geçmişi oku · Sahibi ve seçili denemeler | Eşleşen kesitler ve erişilebilir dayanaklar döner. Yetersiz geçmişte mevcut sayı bildirilir. |
| Kaynağı sil · Sahibinin onayı, deneme veya özel referans | Silinen kaynağa erişim kapanır. Özetler güncellenir. Tekrarlanan silme aynı son durumu korur. |

**SRV-01 · Analiz durumunun izlenmesi (KAB-18).** Her analiz, sahibinin sorgulayabildiği bir işlem durumuna sahip olmalıdır. İşlem beklemede veya işleniyor durumundan hazır, ölçüm yetersiz ya da başarısız durumuna geçer. Geçici bağlantı kaybında dönülen durum gerçek işlemi izler. Yeni bir işlem denemesi ile mevcut durumu sorgulama birbirinden ayırt edilir.

## 8. Dış açıklama hizmeti ve kesintide kullanım

**SRV-02 · Dışarıya aktarılabilecek ölçüler (KAB-19).** Harici bir yapay zekâ kullanılırsa uygulamanın istek içeriği, gerekli sayısal ölçüler, bunların sabit birim adları ve önceden tanımlı, kimlik bilgisi içermeyen hedef koduyla sınırlı olmalıdır. Örneğin “nota geçişi” hedefi için perdenin işaretli cent farkı ve geçiş gecikmesinin ms değeri gönderilebilir. Her veri alanı bu izin listesine göre denetlenir.

Ham ses, şarkı kaydı, tam konuşma dökümü, serbest metin hedef, dosya adı, erişim bağlantısı ve kullanıcı ya da kayıt kimlikleri ürünün denetiminde kalır. Dış hizmetten dönen bir açıklamayı kullanıcıya göstermeden önce ürün, açıklamadaki ölçüyü ve yönü kendi seçili zaman aralığıyla karşılaştırır. Kanıt bağlantısını ürün kendi verisiyle kurar.

**SRV-03 · Dış hizmet kesintisi (KAB-20).** Dış açıklama hizmeti yanıt veremediğinde kullanıcı kayıt, oynatma, grafik ve hazır ölçümlerini kullanmaya devam edebilmelidir. Geçerli ölçüm varsa ürün kendi verisiyle seçili aralığı, değeri ve birimi belirten olgusal açıklamayı verir. Ölçüm yetersizse bu durum gösterilir. Yeniden deneme kayıt veya geçmişte yeni bir deneme oluşturmaz.

**Bir açıklamanın izlediği yol.** Kullanıcı, kendi denemesinde 24,0–24,8 saniye aralığını seçer. Ürün bu aralıktaki geçişi, eşlenen referans aralığıyla karşılaştırır. Dışarıda bir metin üretilecekse yalnız izinli hedef ve ölçüler gönderilir. Kullanıcı açıklamayı açtığında kendi kaydında 24,0 saniyeye, referansta ise eşlemenin gösterdiği zamana gider. İki dosyanın zaman değerlerinin eşit olması gerekmez.

## 9. Kalite ve kullanıcı kabulü

**NFR-01 · Canlı grafiğin gecikmesi (KAB-03).** Ölçülebilir bir ses olayının alınması ile karşılık gelen iz noktasının ekranda ilk görünmesi arasındaki gecikmenin 95. yüzdeliği her masaüstü test profilinde en fazla 300 ms olmalıdır. Her profilde en az 100 işaretli olay kullanılır. Görünmeyen elverişli olay başarısız sayılır. Ölçüm koşulları ve yüzdelik hesabı iş planında sabitlenir.

**NFR-02 · Kayıt ile işaretin uyumu (KAB-06).** Önceden etiketli bir olay seçilip oynatıldığında olayın gerçek kayıt zamanı ile açılan an arasındaki mutlak hata, olayların en az %95’inde 150 ms’yi geçmemelidir. Yanlış deneme, yanlış kaynak ya da kayıp olay başarısızdır. Zaman doğruluğu, nota doğruluğundan ayrı ölçülür.

**NFR-03 · Erişilebilir inceleme (KAB-21).** Kullanıcı, klavye ve ekran okuyucuyla bir bulguya gidip zaman aralığını, ölçümü ve dinleme kontrolünü tanıyabilmelidir. Grafiklerin metin karşılığı bulunur. Hedef, kullanıcı sesi ve ölçüm boşluğu renk dışında etiket veya çizgi biçimiyle ayırt edilir. Kayda başlama ve durma durumları metinle de sunulur. Seçilen kontroller WCAG 2.2’nin klavye, metin seçeneği ve renkle bilgi aktarımı ölçütlerinden yararlanır. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

**NFR-04 · Cihaz kapsamı (KAB-22).** Masaüstünde Windows Chrome, Windows Edge ve macOS Safari’de kayıt, canlı iz ve inceleme akışı tamamlanabilmelidir. Android Chrome ile iOS Safari’de geçmiş, sonuç inceleme ve kesit oynatma doğrulanır. Test tarihinde kullanılan kararlı tarayıcı sürümü ve gerçek cihaz ya da test ortamı kanıta yazılır.

**NFR-05 · Kullanıcıyla doğrulama (KAB-23).** Konuşma ve müzik görevleri ayrı değerlendirilir. Her biri altı katılımcıdan oluşan iki grupta en az beşer kişi, yardım almadan işaretli anı bulmalı, dinlemeli ve iki deneme arasındaki duyulabilir farkı kendi sözleriyle açıklayabilmelidir. Katılımcı performansının yorumu kendisine aittir. Bu küçük kabul çalışması için gözlemci yardımı ve başarısız adımlar da kaydedilir.

## 10. Proje kısıtları ve inceleme

**KST-01 · İlişkisel veri modeli (KAB-24).** İki kişilik proje, gerçek ürün ilişkilerini taşıyan en az on tablo içeren bir ilişkisel veritabanı kullanmalıdır. Tasarım raporundaki ilişkiler kurulu şemayla karşılaştırılır. Ölçümü ses aralığına, aralığı denemeye, denemeyi sahibine bağlayan örnek bir sorgu bu kanıtı tamamlar.

**KST-02 · Canlı teslim (KAB-25).** Uygulama bir alan adında, barındırma veya bulut ortamında çalışmalıdır. Bağımsız bir tarayıcı oturumunda alan adına erişim ve temel kayıt–inceleme akışı teslim kanıtıdır.

**KST-03 · Kodlama öncesi belgeler (KAB-26).** Sistem Gereksinimleri Raporu, kapsamlı UML diyagramları içeren Sistem Tasarım Raporu ve ayrı Yazılım Mimarisi ve Geliştirme Araçları Raporu kodlamadan önce teslim edilmelidir. Bu belge dahil üç rapor Times New Roman 12 punto ve 1,5 satır aralığıyla dizilir. Şekil ve tablolar kendi dizilerinde numaralandırılır, metinde açıkça anılıp açıklanır. Bu rapor üç belgenin ilkidir. [Dersin proje yönergesi](taslak/project-proposal-guidelines%20%281%29.pdf)

**İnceleme durumu.** 1.0 sürümü insan çapraz incelemesine sunulur. İlk sürüm için benimsenen ölçüm eşiklerinin gerekçesi, test profilleri ve değişiklik yöntemi iş planında yer alır. Ürün testleri, alan adı kanıtı ve resmî teslim kaydı kendi aşamalarında gerçek kanıtlarla tamamlanır.

**Yöntem ve başvuru belgeleri.** Gereksinimlerin kaynağı ve kabul koşulu için ISO/IEC/IEEE 29148, ürün kalite özellikleri için ISO/IEC 25010 esas alınmıştır. Doğrulama planında ihtiyacı, gereksinimi ve kanıtı bağlamak için NASA gereksinim doğrulama matrisi yaklaşımı kullanılmıştır. [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) · [ISO/IEC 25010:2023](https://www.iso.org/standard/78176.html) · [NASA doğrulama matrisi](https://www.nasa.gov/reference/appendix-d-requirements-verification-matrix/)

İlk sürümün kullanıcıya sağladığı fayda [Aşama 1 ürün tanımı](01-urun-tanimi.md) belgesinde, deney düzeni ve sorumluluklar [Aşama 2 doğrulama ve iş planı](02-dogrulama-ve-is-plani.md) belgesinde açıklanır.
