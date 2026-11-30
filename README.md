# VocalScope · Görsel ses analizi

VocalScope, konuşma veya şarkı çalışırken kendi sesinin hareketini izlemek ve daha sonra seçtiği anı dinleyerek incelemek isteyen kişiler için tasarlanan bir web uygulamasıdır. Bu depo projenin ortak çalışma dizinidir.

**Kodlama öncesi üç ders raporu hazır.** Aşama 2 Sistem Gereksinimleri Raporu sürüm 1.0, Aşama 3 Sistem Tasarım Raporu sürüm 1.1 ve Aşama 4 Yazılım Mimarisi ve Geliştirme Araçları Raporu sürüm 1.0 olarak birbirine bağlandı. Tasarım raporu 28 UML levhası ve 45 şekil içerir. Mimari raporu teknoloji yığınını, tek VPS üzerinde Docker Compose dağıtımını ve geliştirme sürecini karara bağlar. İnsan incelemesi, resmî teslim teyidi ve çalışan ürünün kabul sonuçları bekleniyor. Kodlamaya üç raporun resmî teslim kaydından sonra geçilir.

## Görsel çalışma alanı

Depoyu klonladıktan sonra bilgisayarındaki [görsel çalışma alanını](docs/calisma-alani/tasarim.html) tarayıcıda aç. Sayfalar çevrimdışı çalışır. Üstteki gezinme çubuğundan gereksinimler, doğrulama planı ve sistem tasarımı arasında geçiş yapabilirsin.

| Okumak istediğin konu | Görsel anlatım | Ana kaynak |
| --- | --- | --- |
| Ses grafiği nasıl okunur? Hedefi iki yarım ses aşağı almak perde ve zaman farklarını nasıl etkiler? | [Ses analizini okumak](docs/calisma-alani/index.html) | [Sistem Gereksinimleri Raporu](docs/02-sistem-gereksinimleri.md) · [Ders için PDF](docs/02-sistem-gereksinimleri.pdf) |
| Bir gereksinimi kim, hangi örnekle ve hangi kanıtla sınayacak? | [Doğrulama ve iş planını incelemek](docs/calisma-alani/dogrulama.html) | [Doğrulama ve İş Planı](docs/02-dogrulama-ve-is-plani.md) |
| Aynı ses iki kez incelendiğinde ne olur? Hangi kayıt aralığı bir bulguyu kanıtlar? | [Sistem tasarımını 28 levhayla incelemek](docs/calisma-alani/tasarim.html) | [Sistem Tasarım Raporu](docs/03-sistem-tasarimi.md) · [Ders için PDF](docs/03-sistem-tasarimi.pdf) |
| Hangi teknolojiler, hangi sunucuda, hangi araçlarla çalışır? | [Mimari ve araçları incelemek](docs/calisma-alani/mimari.html) | [Yazılım Mimarisi ve Geliştirme Araçları Raporu](docs/04-yazilim-mimarisi-ve-araclar.md) · [Ders için PDF](docs/04-yazilim-mimarisi-ve-araclar.pdf) |

GitHub’da da görülebilen ilk örnekte kesikli çizgi hedefi, düz çizgi kişinin söyleyişini gösterir. Yerel çalışma alanında tonu değiştirip hedefi ve örnek denemeyi arka arkaya dinleyebilirsin.

![Hedef nota 24,00 saniyede, örnek deneme 24,22 saniyede yükselir. Özgün tonda ikinci nota yaklaşık 200 cent pestir.](docs/calisma-alani/gorseller/nota-gecisi.png)

İkinci örnekte grafiğin gecikmesi için hangi ölçümün kanıt olarak saklanacağı görülür. Yerel sayfada aynı ilişkiyi 28 gereksinimin her biri için arayabilirsin.

![Canlı iz ihtiyacı IHT-02, gecikme gereksinimi NFR-01 ve KAB-03 üzerinden olay dökümü kanıtına ve IS-02 işine bağlanır.](docs/calisma-alani/gorseller/kanit-zinciri.png)

## Yeni çalışma ortamında başlama

```sh
git clone https://github.com/tahaeker/do-diyez.git
cd do-diyez
```

Depo özeldir. Yeni ortamın GitHub hesabı veya Git bağlantısı için depoya okuma erişimi gerekir. Güncel aşamayı üstteki durum satırından ve aşağıdaki numaralı kaynaklardan oku. [Aşama 3 devir metni](docs/03-asama-devir-promptu.md) tasarım başlamadan önce kullanılan planlama ve görsel teslim ölçütlerini belgeler.

## Kaynakların sırası

1. [Aşama 1 ürün tanımı](docs/01-urun-tanimi.md) kullanıcıyı ve hedeflenen deneyimi tarif eder. KDG-01 ile kayıt sırasında canlı grafik ve kayıt sonrasında olgusal açıklama kararı kayda geçmiştir.
2. [Aşama 2 sistem gereksinimleri](docs/02-sistem-gereksinimleri.md) ilk sürümün davranışlarını ve kalite hedeflerini belirtir. [Doğrulama ve İş Planı](docs/02-dogrulama-ve-is-plani.md) ihtiyaç, gereksinim, kabul, kanıt ve iş arasındaki bağı kurar.
3. [Aşama 3 sistem tasarımı](docs/03-sistem-tasarimi.md) kararları, malzemeleri ve her gereksinimin tasarımdaki karşılığını açıklar. [Veri sözlüğü](docs/tasarim/sozlesmeler/veri-sozlugu.md), [PostgreSQL şeması](docs/tasarim/sozlesmeler/veri-modeli.sql) ve [OpenAPI sözleşmesi](docs/tasarim/sozlesmeler/openapi.yaml) fiziksel ve davranışsal ayrıntıları taşır.
4. [Aşama 4 yazılım mimarisi ve geliştirme araçları](docs/04-yazilim-mimarisi-ve-araclar.md) teknoloji yığınını, dağıtımı, güvenliği, CI/CD hattını ve test stratejisini karara bağlar. Şekillerinin kaynağı [mimari şekiller](docs/mimari/sekiller) klasöründedir.
5. [Ders yönergesi](docs/taslak/project-proposal-guidelines%20%281%29.pdf) üç raporun biçimini ve teslim koşullarını tanımlar. Öneri dosyaları ve önceki HTML demo proje geçmişini gösterir.

## Tasarım çıktılarının yeniden üretilmesi

Okur görsellerinin düzenlenebilir kaynağı [sunum SVG’leridir](docs/tasarim/sunum). Teknik çizimler için [üretim notlarına](docs/tasarim/uml/README.md) bak. Ana metin, görsel alt yazıları ve izler tek [Markdown kaynağında](docs/03-sistem-tasarimi.md) tutulur. Python 3 ile depo kökünde aşağıdaki komutları çalıştır. Yalnız görsel çalışma alanı için ikinci komuta `--atlas-only` eklenebilir.

```sh
python tools/render_uml.py --strict
python tools/publish_design.py
python tools/render_architecture.py --strict
python tools/publish_architecture.py
python tools/check_reports.py
```

İlk iki komut tasarım raporunun şekillerini, PDF'ini ve çalışma alanını üretir. Sonraki ikisi mimari raporu için aynı işi yapar. Son komut iki raporu salt okunur olarak denetler: şekil ve tablo numaraları, metindeki atıflar, iz tablosu, SVG okunurluğu, bağlantılar, sözleşme sayıları ve PDF yazı tipi.

PDF üretimi Chromium tabanlı bir tarayıcıyı, Times New Roman yazı tipini ve Python için `pypdf` paketini kullanır. Tarayıcı otomatik bulunamazsa `--browser` ile çalıştırılabilir dosyanın yolu verilir.
