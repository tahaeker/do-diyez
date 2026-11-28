# VocalScope teknik şekilleri

`01.svg`–`15.svg` dosyaları 14 UML türünü gösterir. Sıra diyagramı iki ayrı senaryoya sahiptir. `E01.svg` ve `E02.svg` fiziksel varlık–ilişki ve veri akışı şekilleridir. SVG’leri yerel tarayıcıda internet bağlantısı olmadan açabilir, dar ekranda tarayıcı yakınlaştırmasıyla okuyabilirsin. Her dosyanın başlığı ve metin açıklaması SVG içinde yer alır.

## Kaynağı düzenle ve şekilleri üret

Metinleri, bağlantıları veya yerleşimi [Python kaynağında](../../../tools/render_uml.py) ilgili şeklin işlevinde düzenle. Depo kökünden şu komutu çalıştır.

```sh
python tools/render_uml.py
```

Üretici Python standart kitaplığını kullanır. Aynı dizine UTF-8 kodlu SVG dosyalarını yazar. SVG’ler de doğrudan düzenlenebilir açık vektör kaynağıdır. Kalıcı düzenlemeyi üreticiye işlemen sonraki üretimde değişikliği korur.

UML şekillerinde kullanılan kısa gösterimler, standart çerçeve ve bağımlılık anahtar sözcükleridir. Şekil E01, PostgreSQL şemasındaki [fiziksel veri modelinin](../sozlesmeler/veri-modeli.sql) kanıt yolunu gösterir. [OMG UML 2.5.1 belirtimi](https://www.omg.org/spec/UML/2.5.1/)
