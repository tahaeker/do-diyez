# Proje belgeleri için yazım ilkeleri

Projenin asıl kaynakları bu klasördeki güncel Markdown belgeleridir. [Aşama 1 ürün tanımı](01-urun-tanimi.md), ilk sürümün kullanıcıya sunacağı deneyimi açıklar. [Sistem gereksinimleri](02-sistem-gereksinimleri.md) sistemin sağlaması gereken davranışları, [doğrulama ve iş planı](02-dogrulama-ve-is-plani.md) ise bunların nasıl doğrulanacağını ve işin nasıl yürütüleceğini açıklar.

Bu klasörde hazırlanan belgeler, hem projeyi gözden geçiren kişinin hem de belgeyi kullanan yapay zekânın aynı anlamı çıkarabileceği şekilde yazılır.

[Sistem Tasarım Raporu](03-sistem-tasarimi.md) Aşama 3'ün ana kaynağıdır. Tasarım değiştiğinde ilgili gereksinim ve şekil kimliğini, karşılık gelen okur görselini ve gerekiyorsa veri veya servis sözleşmesini birlikte kontrol et. Markdown kaynağından PDF ve çalışma alanını yeniden üretme adımları [depo dizininde](../README.md) yer alır.

[Yazılım Mimarisi ve Geliştirme Araçları Raporu](04-yazilim-mimarisi-ve-araclar.md) dersin üçüncü belgesidir ve teknoloji, dağıtım ve araç kararlarının ana kaynağıdır. Bir teknoloji veya sürüm kararı değiştiğinde ilgili karar kaydını (MK), şekli, tasarım raporundaki dağıtım çizimini ve izlenebilirlik tablosunu birlikte güncelle. Değişiklikten sonra `python tools/check_reports.py` çalıştır.

- Açık Türkçe kullan. Bir kavramı belge boyunca aynı adla an ve gerekiyorsa ilk kullanımda kısaca açıkla.
- Okuyucunun aradığı bilgiyi bulabileceği başlıklar kullan. Bir davranışı veya kararı, kullanıcının ne yaptığını ve ne sonuç gördüğünü anlatan somut bir örnekle açıkla.
- Bir akış veya ilişki görselle daha kolay anlaşılıyorsa şema ekle. Görsele açıklayıcı bir alternatif metin yaz ve temel ilişkiyi belgenin metninde de anlat.
