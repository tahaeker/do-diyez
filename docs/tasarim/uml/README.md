# VocalScope teknik şekilleri

`01.svg`–`15.svg` dosyaları 14 UML türünü gösterir. Sıra diyagramı iki ayrı senaryoya sahiptir. `E01.svg` ve `E02.svg` fiziksel varlık–ilişki ve veri akışı şekilleridir. SVG’leri yerel tarayıcıda internet bağlantısı olmadan açabilir, dar ekranda tarayıcı yakınlaştırmasıyla okuyabilirsin. Her dosyanın başlığı ve metin açıklaması SVG içinde yer alır.

## Kaynağın yerleşimi

Şekilleri [`tools/uml/`](../../../tools/uml/) paketi üretir. [`tools/render_uml.py`](../../../tools/render_uml.py) yalnız giriş noktasıdır.

| Modül | İçerik |
| --- | --- |
| `core.py` | Renk paleti, `Diagram` sınıfı, çizim yardımcıları ve lint denetimi |
| `c4.py` | C4 modeli yardımcıları: kişi, sistem, kapsayıcı, bileşen, sınır, ilişki, gösterim |
| `behavior.py` | 01 kullanım durumu, 02 ve 02b etkinlik, 03, 03b, 03c ve 03d durum makinesi |
| `structural.py` | 04, 04b ve 04c sınıf, 05 nesne, 06 paket, 07 bileşen, 08 birleşik yapı, 09 dağıtım, 10 profil |
| `interaction.py` | 11, 11b, 11c, 12 ve 12b sıra, 13 iletişim, 14 etkileşime genel bakış, 15 zamanlama |
| `data.py` | E01 kanıt zinciri, E02 veri akışı, E03 ve E03b 18 tablonun tamamı (SQL şemasından okunur) |

Her aile modülü `FIGURES = {"kod": işlev}` sözlüğü verir. Kod, SVG dosyasının adıdır. Yardımcıların kullanım örnekleri `core.py` ve `c4.py` içindeki açıklamalarda yer alır.

## Şekilleri üret

Metinleri, bağlantıları veya yerleşimi ilgili şeklin işlevinde düzenle. Depo kökünden şu komutu çalıştır.

```sh
python tools/render_uml.py                 # tüm şekilleri bu klasöre yazar
python tools/render_uml.py --only 04,E01   # yalnız seçilen kodları üretir
python tools/render_uml.py --out /tmp/uml  # çıktıyı başka klasöre yazar
python tools/render_uml.py --strict        # lint uyarısı varsa 1 koduyla çıkar
```

Üretici Python standart kitaplığını kullanır ve UTF-8 kodlu SVG yazar. Şekiller aile sırasıyla, aile içinde kod sırasıyla üretilir. Aynı kod iki ailede tanımlıysa üretim başlamadan hata verir.

Lint, SVG’yi değiştirmeden standart hata akışına uyarı yazar. Şu durumları bildirir:

- İki metin kutusu çakışıyor.
- Bir öğe tuvalin dışına taşıyor.
- Yazı boyu 13’ten küçük.
- Halesiz bir metin kutunun kenarını kesiyor.

Metin genişliği Arial ölçüleriyle tahmin edilir. Çizgi üstündeki haleli etiketler yalnız başka metinlerle karşılaştırılır.

## Yeni şekil ekle

1. Şekli ait olduğu aile modülüne bir işlev olarak yaz. Mevcut bir şeklin ikinci görünümü için harf eki kullan, örneğin sınıf şeklinin ayrıntısı için `04b`, yeni bir ek şekil için `E03`.
2. İşlevde `Diagram("04b", "Sınıf", başlık, açıklama, yükseklik, width=1200)` oluştur ve sonunda `d.write()` çağır. Genişlik 1600’e kadar çıkabilir.
3. İşlevi modülün `FIGURES` sözlüğüne `"04b": işlev` olarak ekle.
4. `python tools/render_uml.py --only 04b --strict` ile üret ve uyarıları gider.

SVG’ler doğrudan düzenlenebilir açık vektör kaynağıdır. Kalıcı düzenlemeyi üreticiye işlemen sonraki üretimde değişikliği korur.

UML şekillerinde kullanılan kısa gösterimler, standart çerçeve ve bağımlılık anahtar sözcükleridir. Şekil E01, PostgreSQL şemasındaki [fiziksel veri modelinin](../sozlesmeler/veri-modeli.sql) kanıt yolunu gösterir. [OMG UML 2.5.1 belirtimi](https://www.omg.org/spec/UML/2.5.1/)
