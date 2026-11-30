# Mimari raporu şekilleri

`A01.svg`–`A16.svg` dosyaları 04 mimari raporunun şekilleridir. Her dosyada başlık (`<title>`) ve iki-üç cümlelik metin açıklaması (`<desc>`) bulunur; açıklama PDF'te alt metin olur.

Şekilleri [`tools/render_architecture.py`](../../../tools/render_architecture.py) üretir. Üretici `tools/uml` çekirdeğini (`core.Diagram`, yerleşim yardımcıları, lint) kullanır ve o paketi değiştirmez. Depo kökünden çalıştır:

```sh
python tools/render_architecture.py                  # tüm şekiller → docs/mimari/sekiller
python tools/render_architecture.py --only A03,A08   # yalnız seçilen kodlar
python tools/render_architecture.py --out /tmp/a     # başka klasöre yazar
python tools/render_architecture.py --strict         # lint uyarısı varsa 1 koduyla çıkar
```

Şekiller dikey A4 gövdesine 172 mm genişlik, en çok 210 mm yükseklikle basılır. Bu yüzden genişlik 940 px, en küçük yazı 15 px ve yükseklik en çok 1140 px tutulur. Basılı punto `yazı_px × min(172/W, 210/H) × 2,835` en az 7,5 olmalıdır. Üretici her şekil için bu değeri yazar ve sınırın altındaki yazıyı lint uyarısı sayar.

Bir şekli değiştirmek için ilgili `aNN()` işlevini düzenle, `--only` ve `--strict` ile yeniden üret. SVG'yi elle düzenlersen değişiklik sonraki üretimde kaybolur.
