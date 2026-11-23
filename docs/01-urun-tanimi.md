# Aşama 1 · Yapay zekâ destekli ses çalışmasının ürün tanımı

Uygulama, sesini tanımak, sınamak veya eğitmek isteyen kişinin kendi kayıtlarından öğrenmesini sağlar. Kullanıcı konuşurken veya şarkı söylerken sesinin canlı görsel izini zaman ekseninde takip eder. Kayıt bittikten sonra zaman ekseninde istediği aralığı seçer, dinler ve o aralıkta duyulan özelliklerin olgusal analizini görür. Aynı bölümü yeniden kaydedip iki denemeyi dinleyerek değişimi kendisi değerlendirebilir.

23 Kasım 2026 tarihli KDG-01 kararı, performans sırasında canlı görsel izi ve kayıt sonrasında seçilen aralığın analizini esas alır. Kullanıcı bu sayede performansı sırasında çalışmasına odaklanabilir ve analizi kaydı dinlerken inceleyebilir. Kararın kaydı [doğrulama ve iş planında](02-dogrulama-ve-is-plani.md) yer alır.

## Kimin hangi ihtiyacını karşılar?

İlk sunumuna hazırlanan bir konuşmacı bir kelimeyi öne çıkarmak, bir tiyatro oyuncusu aynı repliğin iki yorumunu karşılaştırmak isteyebilir. Bir şarkıcı nakarata girişini, bir opera sanatçısı ise bir pasajdaki nota geçişini çalışabilir. Sesini keşfetmeye yeni başlayan biri de uygulamayı açıp doğrudan kayıt yapabilir.

Bu kullanıcılar, kendi seslerinde ne duyulduğunu ve farklı bir denemeyle neyin değiştiğini kendi kayıtlarından anlamak ister.

## İlk sürümde kullanıcı deneyimi

| Kullanıcının amacı | Yaşayacağı deneyim |
| --- | --- |
| Kendi sesini keşfetmek | Bir hedef veya örnek seçmeden uygulamada konuşmasını ya da şarkı söyleyişini kaydeder. Kayıt sırasında sesinin canlı görsel izini takip eder. Kayıt bitince zaman ekseninden bir aralık seçip dinleyerek sesinin nerede tizleştiğini, konuşmasının nerede hızlandığını ya da tuttuğu notanın nasıl değiştiğini inceleyebilir. |
| Bir hedefle çalışmak | Bir sözcüğü vurgulamak veya melodideki geçişi yakalamak gibi bir hedef seçebilir. Şarkı çalışırken uygulamadaki hazır bir örneği veya şarkıcının çalgılarla birlikte duyulduğu, kendi seçtiği bir şarkı kaydını referans alır. Şarkı için bir ton seçerse karşılaştırma bu tona göre yapılır. Kayıt sırasında kendi sesini zaman eksenindeki canlı görsel izden takip eder. |
| İki denemeyi karşılaştırmak | Kayıt bitince zaman ekseninde bir aralık seçip dinler. Uygulama o aralıkta ne duyulduğunu ve varsa hedefe ya da referansa göre farkı açıklar. Kullanıcı aynı bölümü yeniden kaydeder ve iki denemenin ilgili aralıklarını dinleyerek değişimi değerlendirir. |
| Zaman içindeki gelişimini görmek | Kullanıcı kişisel kayıt geçmişinden önceki denemelerini açabilir. Aynı hedefle yapılan çalışmalara ilişkin gelişim özeti, tekrarlanan ve değişen gözlemleri ilgili kayıtlara ve zaman aralıklarına bağlar. Kullanıcı bu aralıkları her kayıtta ayrı ayrı dinleyebilir. |

## Analiz neye dayanır?

Analiz, kullanıcının seçtiği aralıkta duyulabilen veya ses izinde ölçülebilen özellikleri zaman bilgisiyle tarif eder. Bir hedef ya da referans varsa aradaki farkı açıklar. Örneğin sesin belirli bir hecede tizleştiğini gösterebilir. Ölçüm yetersiz kaldığında bunu belirtir ve kullanıcı yine aynı aralığı dinleyebilir.

Tek bir kayıt için verilen açıklama, gözlemin duyulduğu ana bağlanır. Örneğin gelişim özeti, son üç denemede nakarata giriş zamanının referansa yaklaştığını söylüyorsa kullanıcı üç kaydın da ilgili bölümünü açıp dinleyebilir.

![Tek kaydın analizi bir kayıt anına, gelişim özeti aynı hedefle yapılan farklı denemelerdeki anlara bağlanır.](gorseller/geri-bildirimin-dayanagi.svg)

## İki örnek çalışma

### Şarkı veya operada bir nota geçişi

Kullanıcı, seçtiği şarkının vokal melodisindeki iki notanın geçişini çalışır. Performans sırasında sesinin canlı görsel izini takip eder. Kayıt bittikten sonra zaman ekseninde geçişin yer aldığı aralığı seçer, dinler ve şu gözlemi okur.

> 0:24’te referans melodi ikinci notaya yükselirken sen hâlâ ilk notayı tutuyorsun. Bu anda sesin referansın altında kalıyor.

Kullanıcı geçişi yeniden kaydeder ve iki denemede ikinci notaya ne zaman ulaştığını karşılaştırır. Parçayı daha pes bir tonda çalışmayı seçerse karşılaştırma o tonu esas alır.

### Konuşma veya sahnede bir sözcüğe vurgu

Bir oyuncu, “Bunu **bugün** yapacağız” repliğinde *bugün* kelimesini öne çıkarmak ister. Repliği kaydeder, zaman ekseninden bu cümlenin aralığını seçer ve dinler. Analizde şu gözlemi görür.

> 0:18 dolayında “bunu” ile “bugün” arasında belirgin bir durak duyulmuyor.

Oyuncu ikinci denemede *bugün* kelimesinden önce kısa bir durak bırakmayı seçer. İki denemenin ilgili aralıklarını dinleyip amaçladığı vurguyu hangisinde daha iyi duyduğuna kendisi karar verir.

## Ürünün başarı ölçütü

Kullanıcı, çalışmanın sonunda seçtiği aralığı açıp analizin dayandığı anı kendi kaydında bulabilmelidir. Aynı bölümü yeniden kaydettiğinde iki denemede neyin değiştiğini dinleyerek açıklayabilmelidir. Bir hedefle birden fazla çalışma yaptıysa gelişim özetindeki gözlemleri dayanak kayıtlarında dinleyebilmelidir.
