# VocalScope · Yazılım Mimarisi ve Geliştirme Araçları Raporu

**Aşama 4 · Sürüm 1.0 · 28 Kasım 2026**  
Sude Yıldırım (230201075) ve Yasin Taha Eker (230201042)

## 1. Amaç, kapsam ve okuma yolu

Bir şarkıcı masaüstünde “Kayda başla” düğmesine basar ve nakaratı söyler. Tarayıcı sesi yakalar, perdeyi ölçer ve ilk iz noktasını yaklaşık 120 ms içinde ekrana çizer. Kullanıcı “Bitir ve kaydet” dediğinde ses, sekmede tutulan bir işlem anahtarıyla sunucuya gider. Sunucu sesi özel nesne deposuna, denemeyi ilişkisel veritabanına yazar ve D1 kimliğini döndürür. Kullanıcı analiz istediğinde ayrı çalışan işçi işi kuyruktan alır. İşçi, D1'in [24000, 24800) ms kanıt aralığında referansa göre +220 ms geç bir nota geçişi ölçer ve bu bulguyu yayımlar. Kullanıcı bulguyu seçtiğinde sunucu sahipliği ve kanıt zincirini yeniden denetler, depodan yalnız o aralığın baytlarını okur. R1 referansının [40000, 40800) ms kesiti ayrı bir istekle açılır. Dış açıklama hizmeti açıksa sınırı yalnız “nota geçişi, +220, ms” bilgisi geçer. Bu rapor, bu yolun her adımını hangi yazılımın, hangi süreçte ve hangi araçla yürüteceğini karara bağlar.

Rapor, dersin kodlama öncesi istediği üç belgenin üçüncüsüdür ve ayrı bir belge olarak teslim edilir. [Ürün Tanımı](01-urun-tanimi.md) kullanıcının yaşayacağı deneyimi anlatır. [Sistem Gereksinimleri Raporu](02-sistem-gereksinimleri.md) 28 gereksinim kimliğini tanımlar. Bunlar FR-01–FR-10, OLC-01–OLC-03, VER-01–VER-04, SRV-01–SRV-03, NFR-01–NFR-05 ve KST-01–KST-03 kimlikleridir. [Doğrulama ve İş Planı](02-dogrulama-ve-is-plani.md) KAB-01–KAB-26 kabul senaryolarını, IS-00–IS-08 işlerini ve U günü takvimini verir. [Sistem Tasarım Raporu](03-sistem-tasarimi.md) TK-01–TK-10 tasarım kararlarını ve UML görünümlerini içerir. TK-10, alan adı, barındırma, çalışma zamanı, analiz kütüphanesi ve dağıtım aracı seçimlerini bu rapora bırakmıştır. Bu rapor TK-10'u ve KST-03'ün “ayrı mimari ve araçlar raporu” koşulunu kapatır. Biçim koşulları [ders yönergesinden](taslak/project-proposal-guidelines%20%281%29.pdf) gelir.

Bu rapor dört konuda karar verir. İlki teknoloji yığını ve sürüm ilkesidir. İkincisi mimari biçim, yani bileşenler ve aralarındaki bağımlılık yönüdür. Üçüncüsü dağıtım, ortamlar, yedek ve işletimdir. Dördüncüsü depo düzeni, geliştirme süreci, kalite kapıları ve test stratejisidir. Ölçülmüş sonuç vermez. Rapordaki 300 ms, ±150 ms, %90 ve benzeri bütün sayılar, uygulama sırasında ilgili KAB senaryosuyla sınanacak hedeflerdir. Gecikme bütçesindeki 120 ms ve maliyet tablosundaki token sayıları da ölçüme dayanmayan tahminlerdir. Bunlar ilk pilotla gerçek değerlerle değiştirilir.

Kararlar MK-01–MK-18 kimlikleriyle anılır. Her kararın bağlı olduğu gereksinim ve kabul kimliği 3. bölümdeki karar matrisinde, bütün gereksinimlerin bileşen ve araç karşılığı 13. bölümde yer alır. Okur önce 2. bölümdeki mimari etkenleri, sonra 3. bölümdeki kararları okuyabilir. 4–7. bölümler tarayıcı, sunucu, işçi ve veri katmanlarını; 8–10. bölümler dağıtım, güvenlik ve işletimi; 11–12. bölümler geliştirme sürecini ve testi anlatır. 14. bölüm riskleri, maliyeti ve takvimi, 15. bölüm kodlamaya geçiş kapısını verir. Rapor boyunca 03 ile aynı terimler kullanılır. **Deneme** kullanıcının bir kez söylediği performanstır. **Analiz sürümü** bir denemenin bir analizidir. **Kanıt aralığı** bir ölçümün dayandığı [başlangıç, bitiş) ms aralığıdır. **Ölçüm** sayısal değer ve birimdir. **Bulgu** ölçümün kullanıcıya sunulan cümlesidir. **Referans sürümü** hazırlanmış bir referans kaynağıdır. **İşçi** analiz sürecidir. **Kira** işçinin bir işi süreli olarak sahiplenmesidir.

## 2. Mimari etkenler

Mimariyi en çok etkileyen gereksinimler, yanlış seçilmiş bir yapının sonradan düzeltilmesi pahalı olanlardır. Örneğin NFR-01'in 300 ms sınırı, perde ölçümünün sunucuya gidip gelmesini baştan dışlar. VER-04'ün 30 günlük yedek sınırı ise yedek aracının saklama ayarını belirler. Tablo 1, on etkeni kaynak kimliğiyle ve mimarinin bu etkene verdiği yanıtla listeler.

Tablo 1. Mimari etkenler ve mimarinin yanıtı

| Etken | Kaynak kimlik | Mimari yanıt |
| --- | --- | --- |
| Canlı iz gecikmesi p95 ≤ 300 ms | NFR-01, FR-03, KAB-03 | Perde tarayıcıda, AudioWorklet ve Web Worker içinde ölçülür. Ağ yolu yoktur. Tahmini bütçe 120 ms. |
| Oynatma isabeti ±150 ms | NFR-02, FR-06, KAB-06 | Kayıt WAV/PCM olarak saklanır. Milisaniye, örnek sayısına çevrilir. Codec ön dolgusu yoktur. |
| Her baytta sahiplik | VER-03, KAB-16 | Ses yalnız API'den akar. Her istek ve her Range parçası oturum ve sahiplikle denetlenir. Nesne deposunun genel URL'si yoktur. |
| Silmede 24 saat ve 30 gün | VER-04, KAB-17 | İşçideki saatlik bakım döngüsü. En eski yedek en çok 28 gün (sınır 30 gün). Silme defteri yedek kümesinin dışındadır. |
| Dış dil modeli sınırı ve kesinti | SRV-02, SRV-03, KAB-19, KAB-20 | `ExplanationProvider` portu, izin listesi, şemalı yanıt, 4 s süre sınırı ve yerel şablon. Varsayılan sağlayıcı yereldir. |
| Analiz sürümleri | VER-01, VER-02, KAB-14, KAB-15 | Analiz sürümü işlemci sürümünü taşır. Yayın, kira belirteci denetimiyle tek veritabanı işleminde yapılır. |
| Kayıp yanıtta tek deneme | FR-02, SRV-01, KAB-02, KAB-18 | İşlem anahtarı (`Idempotency-Key`), istek özeti ve benzersizlik kısıtı. Tarayıcı anahtarı sekmede korur. |
| Erişilebilirlik ve cihazlar | NFR-03, NFR-04, KAB-21, KAB-22 | React Aria bileşenleri ve grafiğin metin karşılığı. Otomatik uçtan uca testler Chromium ve WebKit'te, beş cihaz profili KAB-22'de elle sınanır. |
| İlişkisel veri ve canlı alan adı | KST-01, KST-02, KAB-24, KAB-25 | PostgreSQL 18'de 18 tablo. Caddy ile otomatik HTTPS ve `.app` alan adı. |
| İki kişilik ekip ve küçük bütçe | KST-03, IS-00–IS-08 | Tek VPS, Docker Compose ve modüler monolit. Ek kuyruk sunucusu yoktur. Aylık gider yaklaşık €63 ve küçük bir kullanım bedelidir. |

Tablo 1'in ilk iki satırı birbirine bağlıdır. Canlı iz için tarayıcı ses bloklarını zaten bellekte tuttuğundan aynı bloklar kayıt dosyasına da dönüşür. Böylece ekranda gösterilen sesle saklanan ses aynı örnek sayacına dayanır. Örneğin kullanıcı kayıtta 24,22 saniyede ikinci notaya geçtiyse bu an saklanan WAV dosyasının 48 kHz'de 1.162.560. örneğidir. Kesit oynatılırken de aynı örnekten başlanır. Son satır ise diğer bütün yanıtları sınırlar. Her ek süreç, her ek veritabanı ve her ek bulut hizmeti, iki kişinin izleyip yedeklemesi gereken bir parçadır. Bu nedenle bir gereksinimi mevcut bileşenlerle karşılamak, yeni bir altyapı bileşeni eklemekten önce değerlendirildi. 3. bölümdeki karar kayıtları bu ilkenin hangi seçimde nasıl uygulandığını gösterir.

## 3. Mimari biçim ve karar kayıtları

### 3.1 Modüler monolit, altıgen çekirdek ve ayrı işçi

Sistem tek bir kod tabanından üretilen iki süreçten oluşur. Web API, kullanıcı isteklerine kısa sürede yanıt verir. Analiz işçisi ise saniyeler sürebilen ses hesaplarını istek süresinin dışında yapar. İki süreç aynı alan paketini (`packages/domain-py`) paylaşır. Böylece aralık kuralı, cent farkı ve eğilim için en az üç deneme koşulu tek yerde tanımlanır. API'nin içi altıgen düzendedir. Alan modeli ve uygulama servisleri çerçeveden bağımsızdır. Veritabanı, nesne deposu ve dil modeli yalnız port arayüzleri üzerinden kullanılır. Port arayüzleri ortak alan paketinde tanımlıdır. Bu yüzden API ve işçi aynı arayüzleri içe aktarır, işçi ise `services/api` paketine hiç bağlanmaz. Mikroservis yapısı, iki kişilik ekip için ayrı dağıtım, ayrı izleme ve servisler arası sözleşme yükü getirdiği için reddedildi. Sunucusuz yapı da reddedildi. Ses dosyalarının uzun çözümü ve ONNX modellerinin soğuk başlatılması sunucusuz işlev sınırlarıyla uyuşmaz. Ayrıca kuyruk ve silme yarışı, tek veritabanı işlemiyle çözülebilecekken dağıtık bir koordinasyon sorununa dönüşürdü.

Şekil 1, VocalScope'u C4 bağlam düzeyinde tek bir yazılım sistemi olarak gösterir. Şekil soldan sağa okunur. Solda üç kişi vardır: kayıt sahibi, oturumsuz ziyaretçi ve geliştirici ekip. Sağda beş dış sistem bulunur: GitHub, Anthropic API, uzak yedek deposu, DNS sağlayıcı ve Let's Encrypt. Her okun etiketi ilişkiyi ve köşeli parantez içinde teknolojiyi verir. Örneğin Anthropic'e giden ok “[HTTPS, JSON şema, 4 s]” etiketini taşır. Bu etiket, dış açıklamanın yalnız şemalı bir JSON isteği olduğunu ve 4 saniyede yanıt gelmezse beklenmediğini söyler. Şeklin altındaki not, sistemin e-posta göndermediğini belirtir. E-posta yalnız giriş kimliğidir, bu yüzden SMTP hizmeti bağlanmaz. Parola sıfırlama ilk sürümde yalnız yönetici komutuyla yapılır (MK-15).

![VocalScope'un kayıt sahibi, ziyaretçi ve geliştiricilerle, Anthropic API, yedek deposu, DNS, Let's Encrypt ve GitHub ile ilişkisi](mimari/sekiller/A01.svg)

Şekil 1. VocalScope ve çevresindeki kişi ve sistemler (C4 bağlam görünümü)

Şekil 2, aynı sistemin içini C4 kapsayıcı düzeyinde açar. Kullanıcı tarayıcısındaki tek sayfa uygulamaya (React 19.3) girer. Bu uygulama bütün isteklerini kenar sunucusuna (Caddy 2.11) yapar. Caddy `/api/v1` yolunu iç ağdaki Web API'ye (FastAPI, Python 3.14) iletir, diğer yolları statik dosya olarak sunar. API ve analiz işçisi aynı PostgreSQL 18 veritabanına SQL ile, aynı Garage nesne deposuna S3 API ile bağlanır. İş kuyruğu ayrı bir sunucu değildir. `analyses` ve `reference_versions` satırlarındaki `state` ve `lease_until` alanlarıdır. Yedek işi veritabanını ve nesneleri şifreleyip uzak depoya SFTP ile kopyalar. İzleme yığını ölçümleri ve günlükleri toplar. Anthropic'e giden tek ok API'den çıkar. Tarayıcı ve işçi dış dil modeline hiç bağlanmaz. Bu ayrım SRV-02'nin “dış istek yalnız sunucudan” koşulunu yapı düzeyinde sağlar.

![Tarayıcı uygulamasının Caddy üzerinden API'ye, API ile işçinin PostgreSQL ve Garage'a, yedek işinin uzak depoya bağlandığı kapsayıcı görünümü](mimari/sekiller/A02.svg)

Şekil 2. Kapsayıcılar ve aralarındaki protokoller (C4 kapsayıcı görünümü)

### 3.2 Teknoloji yığını karar matrisi

Tablo 2, on sekiz kararı alan, seçim, değerlendirilen seçenekler ve kararı belirleyen ölçütle özetler. Belirleyici ölçüt sütunu, seçeneklerden hangisinin hangi gereksinim yüzünden öne çıktığını gösterir. Örneğin nesne deposunda MinIO'nun elenmesi bir zevk tercihi değildir. Topluluk sürümünün deposu Nisan 2026'da arşivlendi ve hazır imajları artık yayımlanmıyor ([minio/minio](https://github.com/minio/minio)).

Tablo 2. Teknoloji yığını karar matrisi

| Alan | Seçim | Değerlendirilen seçenekler | Belirleyici ölçüt |
| --- | --- | --- | --- |
| MK-01 · Mimari biçim | Modüler monolit, altıgen API, ayrı işçi | Mikroservis, sunucusuz işlevler | İki kişilik işletim, tek işlemde tutarlılık |
| MK-02 · Ön yüz | React 19.3, TypeScript 6.0, Vite 8, React Router 8, TanStack Query 5, Tailwind 4, React Aria | Vue/Nuxt, Svelte, Radix UI | Erişilebilir hazır bileşenler (NFR-03) |
| MK-03 · Tarayıcı sesi | AudioWorklet, Web Worker, pitchy (McLeod), uPlot | ScriptProcessor, sunucuda ölçüm | 300 ms p95 (NFR-01) |
| MK-04 · Kayıt biçimi | WAV, PCM 16-bit, mono, gerçek hız | MediaRecorder ile Opus/WebM | ±150 ms isabet (NFR-02) |
| MK-05 · API | Python 3.14, FastAPI 0.165, Pydantic 2, Uvicorn | Django, Litestar | Ses kütüphaneleriyle aynı dil |
| MK-06 · Sözleşme | OpenAPI 3.1.1, Spectral, oasdiff, Schemathesis, openapi-fetch | Koddan üretilen şema | Kırıcı değişikliği PR'de yakalamak (SRV-01) |
| MK-07 · Veri | PostgreSQL 18, SQLAlchemy 2.1, psycopg 3, Alembic | PostgreSQL 19, MySQL | Kararlı sürüm, UUIDv7 kimlikler (KST-01) |
| MK-08 · Kuyruk | PostgreSQL tablo kuyruğu, `SKIP LOCKED`, 60 s kira | Celery + Redis, Procrastinate | Silme yarışını tek işlemde çözmek (VER-04) |
| MK-09 · Analiz | ffmpeg, librosa pYIN, RMVPE, Silero VAD, kendi hece kodu | CREPE, Basic Pitch, Demucs varsayılanı | Lisans ve kapalı set sonucu (OLC-01–03) |
| MK-10 · Nesne deposu | Garage 2.6, üç özel bucket (nesne kabı) | MinIO CE, SeaweedFS, Hetzner Object Storage | Bakımlı, tek düğüm, sürümleme yok |
| MK-11 · Yedek | pgBackRest 2.60, restic 0.20, Storage Box | WAL-G, Borg | 30 günlük sınır, geri yükleme tatbikatı |
| MK-12 · Kenar | Caddy 2.11, caddy-ratelimit | Nginx + certbot, Traefik | Otomatik HTTPS, kısa yapılandırma |
| MK-13 · Barındırma | Hetzner CPX42, Ubuntu 26.04, Docker 29, Compose v5 | CCX23, yönetilen PaaS | Sabit aylık gider, AB'de veri |
| MK-14 · Alan adı | `.app`, CAA kaydı | `.com`, `.dev` | HSTS ön yüklemeli alan (KST-02) |
| MK-15 · Kimlik | Opak `__Host-` çerezi, Argon2id | JWT, dış kimlik sağlayıcı | Sunucuda iptal edilebilir oturum (VER-03) |
| MK-16 · Dış açıklama | `ExplanationProvider`, Anthropic SDK, `claude-opus-5-5` | Yalnız yerel şablon, başka sağlayıcı | Şemalı çıktı, kapatılabilir bayrak (SRV-02) |
| MK-17 · Gözlemlenebilirlik | structlog, OpenTelemetry, Prometheus, Grafana, Loki, Alloy | Promtail, barındırılan APM | Gizli veri günlüğe girmez |
| MK-18 · Tedarik zinciri | SOPS + age, SHA ile sabit Actions, Dependabot, cosign | Düz `.env`, etiketle sabitleme | 2026 Trivy olayı |

Tablo 2'de bazı seçimlerin gerekçesi bir sürüm ayrıntısına dayanır. TypeScript 7.0 en yeni sürümdür, ancak typescript-eslint ve openapi-typescript paketleri henüz 6.0 dizisine bağlıdır. Bu yüzden derleme ve kod üretimi 6.0 ile yapılır. TypeScript 7 yalnız hızlı tip denetimi için isteğe bağlı kalır ([TypeScript 6.0 duyurusu](https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/)). React Router 8, v6'nın desteği bittiği için seçildi ([React Router v8](https://remix.run/blog/react-router-v8)). Vite 8, derlemeyi Rolldown'a taşıdı ([Vite 8 duyurusu](https://vite.dev/blog/announcing-vite8)). Tailwind 4'ün en düşük tarayıcı sürümleri (Safari 16.4) NFR-04 profilleriyle uyumludur ([Tailwind uyumluluk](https://tailwindcss.com/docs/compatibility)). Python 3.13 artık yalnız güvenlik düzeltmesi aldığı için çalışma zamanı 3.14'tür ([Python sürüm durumu](https://devguide.python.org/versions/)). PostgreSQL 19.0 bu rapordan dokuz gün önce çıktı. Bu nedenle 18 kullanılır ve 19.2 sonrası yeniden değerlendirilir ([PostgreSQL sürüm politikası](https://www.postgresql.org/support/versioning/)).

### 3.3 Sürüm ilkesi

Bu rapordaki sürümler 28 Kasım 2026'da paketlerin kendi kayıt sistemlerinden ve proje sayfalarından doğrulandı. Sürümler ilk uygulama kaydında kilit dosyalarıyla (uv.lock, pnpm-lock.yaml, imaj digest’leri) sabitlenir. Bağımlılık bildiriminde ana ve küçük sürüm yazılır, yama sürümü kilit dosyasından gelir. Örneğin FastAPI `fastapi==0.165.*` olarak bildirilir. FastAPI hâlâ 0.x dizisindedir ve Ekim 2026'daki küçük sürümlerde form ve gövde anlamını değiştiren düzeltmeler yayımlandı ([FastAPI sürüm notları](https://fastapi.tiangolo.com/release-notes/)). Bu yüzden küçük sürüm yükseltmesi ayrı bir PR'de, sözleşme testleriyle yapılır. Kapsayıcı imajları etiketle değil `@sha256:` özetiyle çekilir. Node.js 26 LTS (Nisan 2029'a kadar destekli) ve pnpm 12 `packageManager` alanıyla sabitlenir ([Node.js sürümleri](https://nodejs.org/about/releases/)). Dependabot haftalık güncelleme PR'leri açar. Her PR, 11. bölümdeki bütün kalite kapılarından geçmeden birleşmez.

### 3.4 Karar kayıtları

Aşağıdaki paragraflar, sonradan değiştirilmesi en pahalı sekiz kararı mimari karar kaydı biçiminde verir. Her kayıt bağlamı, kararı ve kararın kabul edilen sonuçlarını içerir. Bir karar değişirse yeni kayıt eski kimliği anar ve eski kayıt silinmez.

**MK-01 · Modüler monolit ve ayrı işçi.** *Bağlam.* İki kişilik ekip tek VPS üzerinde canlı iz dışındaki bütün sunucu işini yürütecek. Bir ses analizi saniyeler sürebilir, ancak oturum ve geçmiş istekleri hızlı yanıt vermelidir. *Karar.* Tek depo, tek alan paketi, iki süreç: Web API ve analiz işçisi. API içinde altıgen düzen uygulanır, alan modeli hiçbir çerçeveyi içe aktarmaz. *Sonuç.* Silme ile geç gelen sonuç arasındaki yarış aynı veritabanında kilit sırasıyla çözülür. İşçi yavaşladığında API yanıt vermeye devam eder. Bedeli, iki sürecin aynı alan paketi sürümüyle birlikte dağıtılması zorunluluğudur. Bu nedenle API ve işçi imajları aynı commit'ten üretilir.

**MK-03 ve MK-04 · Tarayıcıda ölçüm ve WAV kaydı.** *Bağlam.* NFR-01, sesten ekrana p95 ≤ 300 ms ister. NFR-02 ise saklanan seste ±150 ms isabet ister. Opus gibi sıkıştırılmış biçimler başta ön dolgu (pre-skip) örnekleri ekler ve çözücüye göre zamanı kaydırabilir. *Karar.* Perde tarayıcıda AudioWorklet ve Web Worker ile ölçülür. Kayıt sıkıştırılmadan, mono 16-bit PCM WAV olarak ve aygıtın gerçek örnekleme hızıyla gönderilir. MediaRecorder kullanılmaz. *Sonuç.* 48 kHz'de bir dakikalık kayıt yaklaşık 5,8 MB olur. Bu, sıkıştırılmış biçimin yaklaşık on katıdır. Karşılığında bir milisaniyenin bayt konumu doğrudan hesaplanır ve kesit için çözme gerekmez. Yükleme süresi taban ağ profilinde (5 Mbit/s yukarı) bir dakikalık kayıt için yaklaşık 9 saniyedir. Bu süre “Gönderiliyor” durumunda kullanıcıya gösterilir.

**MK-08 · Kuyruk olarak PostgreSQL.** *Bağlam.* VER-02 aynı isteğin tekrarında aynı işin dönmesini, VER-04 silinen denemenin geç sonucunun yayımlanmamasını ister. Bu iki koşul, iş durumu ile denemenin silme durumunun aynı anda ve tutarlı okunmasını gerektirir. *Karar.* İş kuyruğu `analyses`, `reference_versions` ve `analysis_reference_inputs` tablolarındaki durum alanlarıdır. İşçi işi `FOR UPDATE SKIP LOCKED` ile kapar, 60 saniyelik kirayı her 20 saniyede uzatır. Deneme sayacı tutulmaz. İşin son sınırı, `queued_at` anından ölçülen `ANALYSIS_MAX_AGE` ayarıdır (varsayılan 30 dakika). *Sonuç.* Redis veya ayrı bir aracı yoktur, yedeklenecek ikinci bir durum deposu da yoktur. Bedeli, saniyede yüzlerce işe ölçeklenmemesidir. İlk sürümün beklenen yükü dakikada birkaç iştir. Bu yük tablo kuyruğu için küçüktür.

**MK-09 · Analiz kütüphaneleri.** *Bağlam.* OLC-01 çalgılı kayıtta ≤50 cent doğruluğun %80, OLC-03 negatif gruplarda yanlış perdenin ≤%5 olmasını ister. librosa 1.0 MP3 okuma yolunu kaldırdı ([librosa değişiklik günlüğü](https://librosa.org/doc/latest/changelog.html)). Demucs ağırlıklarının lisansı belirsizdir. *Karar.* Çözme ffmpeg ile yapılır. Kendi sesin perdesi için librosa pYIN, çalgılı referansın vokal melodisi için RMVPE kullanılır. RMVPE referans hazırlama işinde bir kez çalışır. Duraklar için Silero VAD, hece hızı için kendi kodumuz kullanılır. Kaynak ayırma (htdemucs) varsayılan yolda değildir, yalnız değerlendirmede aday olarak denenir. *Sonuç.* GPL lisanslı kütüphane yalnız çevrimdışı `eval` grubunda kullanılır; ffmpeg derlemesinin lisansı 6.3'teki koşula bağlıdır. Yöntem seçimi kesin değildir. Bir yöntem KAB-11–KAB-13 eşiklerini kapalı sette geçmezse yayına alınmaz ve yedek aday (torchcrepe) denenir.

**MK-10 · Garage nesne deposu.** *Bağlam.* Ses dosyaları veritabanına konmayacak kadar büyüktür ve VER-03 gereği hiçbir zaman genel URL ile açılmamalıdır. MinIO topluluk sürümü artık bakılmıyor. *Karar.* Tek düğümlü Garage 2.6 ile üç özel bucket kullanılır: `attempt-audio`, `reference-audio`, `tmp-uploads`. Geliştirmede aynı `ObjectStore` portunun dosya sistemi uyarlayıcısı da kullanılabilir. *Sonuç.* Garage nesne sürümlemesi ve nesne kilidi sunmaz ([Garage S3 uyumluluğu](https://garagehq.deuxfleurs.fr/documentation/reference-manual/s3-compatibility/)). Silme için bu bir avantajdır: silinen nesnenin gizli bir eski sürümü kalmaz. Bedeli, yedeklerin S3 sürümlemesine dayanamamasıdır. Nesneler bu yüzden restic ile ayrıca yedeklenir.

**MK-11 · Yedek ve silme defteri.** *Bağlam.* VER-04 aktif kopyaların 24 saatte, yedek kopyaların 30 günde silinmesini ve geri yüklemede silme kararlarının erişimden önce uygulanmasını ister. *Karar.* PostgreSQL pgBackRest ile, nesneler restic ile şifreli olarak Hetzner Storage Box'a yedeklenir. En eski yedek en çok 28 gün yaşar (sınır 30 gün). Silme defteri yalnız ekleme yapılan bir dosyadır ve yedek kümesinin dışında tutulur. *Sonuç.* Eski bir yedekten dönüldüğünde defter yeniden oynatılır ve silinmiş kayıt kullanıcı erişimi açılmadan yeniden silinir. pgBackRest Nisan–Mayıs 2026'da üç hafta “bakımı bırakıldı” durumunda kaldı, sonra sponsor desteğiyle yeniden etkinleşti ([pgBackRest](https://pgbackrest.org/)). Bu risk için yedek plan WAL-G 3'tür.

**MK-13 · Tek VPS ve Docker Compose.** *Bağlam.* KST-02 canlı alan adında çalışan bir uygulama ister. Ekip, aylık gideri öngörülebilir ve verisi Avrupa Birliği'nde kalan bir ortam tercih etti. *Karar.* Hetzner Cloud CPX42 (8 paylaşımlı vCPU, 16 GB, Finlandiya), Ubuntu 26.04 LTS, Docker Engine 29 ve Compose v5 kullanılır. Staging aynı makinede ayrı bir compose projesidir. *Sonuç.* Bütün sistem tek bir makinenin arızasına bağlıdır. Bu risk 14. bölümde yedekten yeni makineye dönüş süresiyle yönetilir. Paylaşımlı vCPU'da komşu yük analiz süresini uzatabilir. İşçinin kuyruk ölçümleri bunu gösterirse adanmış 4 vCPU'lu CCX23'e (yaklaşık €73,49/ay) geçilir ([Hetzner Cloud fiyatları](https://www.hetzner.com/cloud/regular-performance/)).

**MK-16 · Dış açıklama portu.** *Bağlam.* SRV-02 dışarı yalnız izinli sayısal alanların gitmesini, SRV-03 dış hizmet kesildiğinde ürünün çalışmayı sürdürmesini ister. FR-07 açıklamanın ölçümden ayrılmamasını şart koşar. *Karar.* `ExplanationProvider` portunun iki uyarlayıcısı vardır: `LocalTemplate` ve `AnthropicAdapter`. Hangisinin kullanılacağını `EXPLANATION_PROVIDER=local|anthropic` bayrağı seçer, varsayılan `local`'dir. Anthropic uyarlayıcısı `claude-opus-5-5` modelini düşük effort (akıl yürütme düzeyi) ile ve yapılandırılmış çıktıyla çağırır. *Sonuç.* Bayrak kapalıyken dış istek sayısı sıfırdır ve KAB-19'un ilk adımı doğrudan sınanabilir. Açıkken her yanıt yerel ölçümle karşılaştırılır. Uyuşmayan, geç gelen veya reddedilen yanıt yerine yerel şablon gösterilir. Ayrıntılar 9. bölümdedir.

## 4. Tarayıcı mimarisi

### 4.1 Ses boru hattı ve gecikme bütçesi

Tarayıcıda iki yol aynı ses bloklarını paylaşır. Canlı iz yolu her bloğu perde ölçümüne ve çizime taşır. Kayıt yolu aynı blokları biriktirir ve “Bitir ve kaydet” anında tek bir dosyaya dönüştürür. Şekil 3 bu iki yolu üstte ve altta, gecikme bütçesini en altta gösterir. Kutuların köşeli parantezi bileşenin hangi iş parçacığında çalıştığını söyler. Örneğin CaptureWorklet ses iş parçacığında, PitchWorker ayrı bir Web Worker'da, TraceRenderer ana iş parçacığındadır. Ölçüm ve çizim ayrı iş parçacıklarında olduğu için yoğun bir React güncellemesi perde hesabını bekletmez.

![Mikrofon sesinin AudioWorklet, Web Worker ve çizim adımlarından ekrana, aynı blokların WAV dosyası ve işlem anahtarıyla sunucuya gittiği boru hattı](mimari/sekiller/A03.svg)

Şekil 3. Tarayıcı ses boru hattı ve gecikme bütçesi

Canlı yolda `getUserMedia` mikrofonu yankı giderme, gürültü bastırma ve otomatik kazanç kapalı olarak açar. Bu işlemler perdeyi değiştirebilir ve gecikme ekler. CaptureWorklet, tarayıcının sabit 128 karelik ses kuantumlarını alır ve bir halka arabelleğe yazar. 48 kHz'de bir kuantum 2,7 ms'dir. Arabellekte 2048 örnek biriktiğinde paket `MessagePort` ile PitchWorker'a gider. PitchWorker, McLeod yöntemini uygulayan pitchy kütüphanesiyle temel frekansı ve açıklık değerini hesaplar. Açıklık 0,9'un altındaysa nokta yerine boşluk ve neden döner. TraceRenderer yeni noktaları `requestAnimationFrame` içinde uPlot tuvaline çizer. Hedef kesikli, kişinin izi düz çizgiyle çizilir, boşluk desenle gösterilir (TK-09).

Gecikme bütçesi Şekil 3'ün alt şeridindeki beş parçanın toplamıdır. Giriş gecikmesi (aygıt ve `AudioContext.baseLatency`) yaklaşık 20 ms'dir. Perde penceresi 2048 / 48 000 = 42,7 ms'dir. Hesap 5 ms'nin altındadır. Bir sonraki çizim karesini bekleme 60 Hz ekranda en çok 16,7 ms'dir. Kompozisyon ve ekrana sunum yaklaşık 33 ms'dir. Toplam 20 + 42,7 + 5 + 16,7 + 33 ≈ 117 ms, yuvarlak 120 ms'dir. NFR-01'in 300 ms sınırına yaklaşık 180 ms pay kalır. 44,1 kHz çalışan bir aygıtta pencere 46,4 ms olur ve toplam yaklaşık 4 ms artar. Bu bütçe bir tahmindir. Gerçek değer KAB-03 düzeneğinde her masaüstü profilinde en az 100 işaretli olayla ölçülür. Ara adımlar `performance.mark` ile `vs:capture`, `vs:pitch` ve `vs:draw` adlarıyla işaretlenir. Üretimde tarayıcıdan gecikme telemetrisi toplanmaz. Ölçüm yalnız test düzeneğinde yapılır.

### 4.2 Örnekleme hızı

`AudioContext` örnekleme hızı belirtilmeden açılır ve uygulama gerçek hızı `ctx.sampleRate` değerinden okur. Safari ve iOS çoğu donanımda 48 kHz kullanır. WebKit hata kayıtları, istenen hızın aygıt hızından farklı olabildiğini ve AudioWorklet ile 44,1 kHz zorlandığında bozulma oluştuğunu bildirir ([WebKit 274507](https://bugs.webkit.org/show_bug.cgi?id=274507)). Firefox'ta ise aygıttan farklı hızla açılmış bir bağlama mikrofon bağlamak hata verir ([Bugzilla 1388586](https://bugzilla.mozilla.org/show_bug.cgi?id=1388586)). Bu yüzden hız hiçbir yerde varsayılmaz. WAV başlığına gerçek hız yazılır. Sunucu analiz için sesi 16 kHz'e indirir, ancak kayıt içi zaman her zaman özgün örnek sayısı bölü özgün hızdır (TK-03). Örneğin 48 kHz'deki 1.152.000. örnek ile 44,1 kHz'deki 1.058.400. örnek aynı 24.000 ms anıdır. Bluetooth kulaklığa geçiş gibi bir aygıt değişikliği bağlam hızını değiştirirse kayıt durur ve kullanıcıya “Ses aygıtı değişti, yakalanan bölümü kaydedebilirsin” bildirilir (FR-01).

### 4.3 Kayıt biçimi ve gönderim

PCM biriktirici blokları kayıt boyunca Float32 olarak toplar. WavEncoder bitişte bunları mono, 16-bit PCM WAV dosyasına çevirir. Deneme yüklemesi yalnız `audio/wav` kabul eder. Referans yüklemesi ise WAV veya MP3 olabilir (FR-04). İlk sürümde bir denemenin en uzun süresi 10 dakikadır. Bu süre 48 kHz'de yaklaşık 58 MB eder ve Caddy'deki 64 MB gövde sınırının altında kalır. Geçici ses yalnız sekme belleğinde tutulur. IndexedDB veya başka bir kalıcı tarayıcı deposuna yazılmaz, çünkü ortak bir bilgisayarda sahibinden habersiz kalabilir.

UploadQueue, “Bitir ve kaydet” anında rastgele bir UUID işlem anahtarı üretir ve dosyayla birlikte sekme belleğinde saklar. ApiClient dosyayı `POST /api/v1/attempts` ile multipart olarak `Idempotency-Key` başlığıyla gönderir. Sunucu yeni deneme için 201, aynı anahtar ve aynı içerikli tekrar için 200 döner. Bağlantı yanıt gelmeden koparsa UploadQueue aynı anahtar ve aynı baytlarla 1, 2, 4 ve 8 saniye arayla yeniden dener. Sonra “Kaydetmek için yeniden dene” düğmesini gösterir. Gönderilmemiş bir kayıt varken sekme kapatılmak istenirse `beforeunload` olayı tarayıcının ayrılma uyarısını açar (TK-02). Kullanıcı yeni bir okuyuş kaydettiğinde yeni anahtar üretilir. Böylece KAB-02'deki iki ayrı performans iki ayrı deneme olur, kayıp yanıtın tekrarı ise tek deneme kalır.

### 4.4 Kesit oynatma

ClipPlayer bir kesiti `GET /api/v1/attempts/{attemptId}/clip/audio` ile ister. Sunucu, istenen [başlangıç, bitiş) aralığını kapsayan kısa bir WAV yanıtı döndürür. ClipPlayer bu yanıtı `decodeAudioData` ile çözer ve `AudioBufferSourceNode` ile tam ilk örnekten çalar. Uzun kayıtların tamamı ise `<audio>` öğesiyle ve HTTP Range istekleriyle akıtılır. Safari medya öğelerinde sunucunun bayt aralığı desteğini zorunlu tuttuğu için API `Accept-Ranges: bytes` döner. D1 kesiti ve R1 kesiti iki ayrı düğmedir ve her biri kendi kaynağının saatini kullanır. D1'in 24.000 ms anı R1'in 40.000 ms anına eşlenir, ancak iki istek birbirinden bağımsızdır (FR-06). Oturum kapandığında oynatıcı durur ve çözülmüş tamponlar bırakılır.

### 4.5 Mobil kapsam

NFR-04 uyarınca Android Chrome ve iOS Safari'de geçmiş, sonuç inceleme ve kesit oynatma desteklenir, kayıt desteklenmez. Uygulama aynı tek sayfa uygulamadır. Telefonda ana giriş geçmiş listesidir. Kayıt ekranına ancak ekran genişliği masaüstü düzenine uygunsa ve tarayıcı AudioWorklet desteği bildiriyorsa geçilir. Aksi halde “Bu cihazda kayıt desteklenmiyor. Geçmişini açıp kayıtlarını dinleyebilirsin” metni görünür. Ayrım kullanıcı aracısı dizesine dayanmaz, çünkü bu dize tarayıcılar arasında güvenilir değildir. Telefonda 280 ms ve 320 ms duraklı iki okuyuş açılabilir ve A/B dinlenebilir. Bu kullanım KAB-22'de iki mobil profilde sınanır.

### 4.6 Erişilebilirlik

Etkileşimli denetimler React Aria Components ile kurulur. Düğmeler, başlangıç ve bitiş milisaniyesi için sayı alanları, ton seçimi için kaydırıcı ve silme onayı için iletişim kutusu klavye odağını ve ARIA rollerini hazır getirir. Radix UI da değerlendirildi. React Aria, klavye ve ekran okuyucu davranışlarının ayrıntılı belgelenmesi nedeniyle seçildi. Tailwind yalnız görünümü belirler. Renk tek başına anlam taşımaz: hedef kesikli çizgi ve “hedef” etiketi, kişinin izi düz çizgi, boşluk desen ve neden metniyle gösterilir (NFR-03).

Ekran okuyucuya duyuru yalnız durum değişiminde yapılır. Kayıt başladı, durdu, gönderiliyor, kaydedildi ve seçim tamamlandı gibi değişimler `aria-live="polite"` bölgesiyle bildirilir. Sürekli değişen perde değerleri seslendirilmez. Bunun yerine grafiğin yanında her saniye güncellenen bir metin özeti bulunur. Örneğin “Son 3 saniye: 392 Hz civarı, hedefin 12 cent altı. 1 boşluk: sessizlik.” Kullanıcı bu metne istediği an odaklanıp okuyabilir. Bir bulguyu klavyeyle seçmek başlangıç ve bitiş alanlarını 24000 ve 24800 ile doldurur. Oynatma düğmesinin erişilebilir adı “D1 kaydını 24,00–24,80 saniye arasında oynat” biçimindedir. Uçtan uca testlerde axe-core bu kuralları her sayfada denetler. Ekran okuyucu ve klavye görevleri ayrıca KAB-21'de elle sınanır.

### 4.7 Üretilmiş API istemcisi ve sunucu durumu

Web istemcisi sözleşmeyi elle yazmaz. openapi-typescript, `contracts/openapi.yaml` dosyasından `schema.d.ts` tiplerini üretir. ApiClient bu tiplerle openapi-fetch üzerine kuruludur. Bir alanın adı sözleşmede değişirse TypeScript derlemesi kırılır ve hata PR'de görülür. Üretilen dosya depoda tutulur. CI dosyayı yeniden üretir ve fark varsa başarısız olur. Sunucu verisi TanStack Query önbelleğinde tutulur. Analiz durumu sorgusu yalnız `pending` ve `processing` durumlarında 2 saniyede bir yenilenir. Durum `ready`, `insufficient` veya `failed` olunca yenileme durur. Böylece KAB-18'in “okuma yeni iş açmaz” koşulu istemcide de korunur: durum okumak her zaman `GET` isteğidir. Sayfa geçişleri React Router 8'in veri yönlendirici kipinde tanımlanır.

## 5. Sunucu mimarisi

### 5.1 Altıgen düzen

Web API'nin bileşenleri Şekil 4'te C4 bileşen düzeyinde, altıgen düzende gösterilir. Şeklin ortasında uygulama çekirdeği vardır: uygulama servisleri, alan modeli ve port arayüzleri. Alan modeli ve port arayüzleri ortak alan paketinde (`packages/domain-py`) durur. İşçi aynı portları bu paketten içe aktarır ve `services/api` paketini hiç içe aktarmaz. Solda sürücü uyarlayıcılar, yani ara katmanlar ve FastAPI yönlendiricileri bulunur. Sağda sürülen uyarlayıcılar, yani PostgreSQL, S3, Anthropic, yerel şablon ve saat bulunur. Bütün bağımlılık okları içe, alan modeline doğrudur. Örneğin ClipService, Garage'ı doğrudan bilmez. `ObjectStore` portunu çağırır ve üretimde bu portu boto3 tabanlı S3 istemcisi gerçekleştirir. Birim testlerinde aynı port bellek içi bir sahteyle değiştirilir. Bu yön, `app/domain` paketinin hiçbir çerçeveyi içe aktarmamasıyla korunur ve import-linter ile CI'da denetlenir.

![Web API'de yönlendiricilerin uygulama servislerini, servislerin alan modeli ve portları kullandığı, PostgreSQL, S3, Anthropic ve yerel şablon uyarlayıcılarının portları gerçekleştirdiği altıgen düzen](mimari/sekiller/A04.svg)

Şekil 4. Web API bileşenleri: altıgen düzen

Uygulama servisleri işlem başına bir sınıftır: AttemptService, ReferenceService, AnalysisService, ClipService, ComparisonService, SummaryService, ExplanationService ve DeletionService. Her servis bir veritabanı işleminin sınırını belirler. Yönlendiriciler yalnız HTTP biçimini Pydantic modellerine çevirir ve hata kodlarını sözleşmedeki `Problem` gövdesine dönüştürür. Kimlikler uygulama tarafında Python 3.14'ün `uuid.uuid7()` işleviyle üretilir. PostgreSQL 18'in `uuidv7()` işlevi eşdeğer bir seçenektir. Bu kimlikler zamana göre sıralı olduğundan geçmiş listesinin indeksinde yerellik sağlar. Uvicorn, üretimde tek bir eşzamansız (async) süreçle 8000 numaralı iç portta çalışır.

### 5.2 Bir isteğin yaşamı

Bir kesit isteği, sahiplik ve kanıt zincirinin hangi sırayla denetlendiğini gösteren en iyi örnektir. Kullanıcı +220 ms bulgusunun D1 düğmesine basar. Tarayıcı şu isteği gönderir: `GET /api/v1/attempts/D1/clip/audio?analysisId=A2&findingId=B1&source=attempt` ve `Range: bytes=0-65535`. İstek aşağıdaki adımlardan geçer.

1. Caddy TLS'i sonlandırır, hız sınırını ve başlıkları uygular, isteği `api:8000` adresine iletir.
2. Ara katman istek kimliği atar ve `__Host-vocalscope_session` çerezinin SHA-256 özetini `sessions` tablosunda arar. Oturum yoksa, iptal edilmişse veya süresi dolmuşsa 401 döner.
3. ClipService sahibi oturumdan alır. İstemciden gelen hiçbir kullanıcı kimliği kullanılmaz. D1'in bu sahibe ait ve silinmemiş olduğunu doğrular. Değilse 404 döner. Başkasına ait kaynak ile var olmayan kaynak aynı yanıtı alır.
4. Kanıt zinciri çözülür: B1 bulgusu, ölçümü, kanıt aralığı, A2 analiz sürümü ve D1. Zincirin bir halkası eksikse 404 döner (VER-01). Aralık [24000, 24800) olarak bulunur.
5. Aralık örnek konumuna çevrilir. 48 kHz mono 16-bit dosyada 24.000 ms, 1.152.000. örnek ve 44 baytlık başlıktan sonraki 2.304.000. bayttır. Bitiş 24.800 ms ise 2.380.800. bayttır.
6. ObjectStore, Garage'dan yalnız bu bayt aralığını S3 Range okumasıyla ister. API, kesit için yeni bir 44 baytlık WAV başlığı üretir ve sanal kesit dosyasının istenen ilk 65.536 baytını döndürür.
7. Yanıt `206 Partial Content`, `Content-Range`, `Accept-Ranges: bytes` ve `Cache-Control: no-store` taşır. Sonraki Range parçası için 2–6. adımlar yeniden çalışır.

Bu sıra, aynı saniyedeki başka bir denemenin veya yeni bir analiz sürümünün sesinin açılmasını önler (03, TK-05). Referans kesiti `source=reference` ile istenir. Bu durumda 4. adım ayrıca A2'nin kullandığı R1 sürümünü ve R1'in [40000, 40800) aralığını doğrular. Kesitin MP3 kaynaktan gelmesi zamanı kaydırmasın diye işçi, referans hazırlığında özgün dosyanın yanına mono PCM bir oynatma kopyası yazar. Referans kesitleri bu kopyadan aynı bayt hesabıyla okunur.

### 5.3 Kimlik ve oturum

Hesap e-posta ve parolayla açılır. `POST /accounts` her durumda 202 döner. E-postanın kayıtlı olup olmadığı yanıttan anlaşılamaz. Parola argon2-cffi ile Argon2id olarak özetlenir. Kütüphanenin RFC 9106 düşük bellek profili kullanılır: 3 geçiş, 64 MiB bellek ve 4 iş parçacığı. Giriş başarılıysa sunucu 32 baytlık rastgele bir belirteç üretir. Belirteci `__Host-vocalscope_session` çerezine `HttpOnly`, `Secure`, `SameSite=Lax` ve `Path=/` ile yazar. Veritabanında yalnız belirtecin SHA-256 özeti tutulur. Oturum 7 gün hareketsizlikte veya 30 günlük mutlak sürede biter. Çıkış ve parola değişikliği oturum satırını iptal eder. JWT bu nedenle seçilmedi: sunucuda anında iptal edilebilen bir oturum VER-03'ün “oturum bitince erişim kapanır” koşulunu doğrudan sağlar.

Durum değiştiren her istekte, hesap açma ve giriş dahil, `Origin` başlığı alan adıyla karşılaştırılır. Uyuşmazsa 403 `origin_rejected` döner. `SameSite=Lax` bu denetimin ikinci katmanıdır. Hız sınırı iki yerde uygulanır. Caddy, `caddy-ratelimit` eklentisiyle hesap açma ve giriş isteklerini IP başına dakikada 10 ile sınırlar. Bu eklenti standart Caddy imajında yoktur. Bu yüzden `xcaddy` ile özel bir imaj derlenir ve özetiyle sabitlenir. Uygulama ise başarısız girişleri e-posta ve IP çifti başına 15 dakikada 5 denemeyle sınırlar. API tek süreçte çalıştığı için bellek içindeki sayaç kesindir. İkinci bir süreç eklenirse sayaç PostgreSQL'e taşınır. Hesap kilitleme yoktur, böylece başka biri yanlış parola deneyerek bir hesabı kilitleyemez. Sınır aşılınca 429 ve `Retry-After` döner. Parola sıfırlama e-postası olmadığından ilk sürümde sıfırlama yalnız `vocalscope-admin reset-password` yönetici komutuyla yapılır.

### 5.4 Kilit sırası, işlem anahtarı ve yükleme

Eşzamanlı işlemler kilitlenmeye girmesin diye bütün yazma işlemleri satırları aynı sırayla kilitler: önce hesap, sonra deneme, sonra analiz. Referans kaynağı gerekiyorsa denemeden sonra ve analizden önce kilitlenir. DeletionService ile işçinin yayın işlemi bu sırayı izler. Silme önce tamamlanırsa işçi yayın sırasında denemeyi silinmiş bulur ve sonucu atar. Yayın önce tamamlanırsa silme bu sonucu da erişimden çıkarır. İki durumda da kullanıcı silinmiş bir denemenin sonucunu görmez (KAB-17).

İşlem anahtarı `idempotency_records` tablosunda sahip, işlem, kapsam ve anahtar dörtlüsüyle saklanır. Denemede istek özeti, ses baytlarının SHA-256 özeti ile normalleştirilmiş alanlardan hesaplanır. Multipart sınırı ve dosya adı özete girmez. İlk istek satırı ekler. Aynı anahtarla gelen ikinci istek satırı kilit altında bulur. Özet aynıysa ilk deneme kimliği 200 ile döner. Özet farklıysa 409 `idempotency_conflict` döner. Yükleme yolu da bu kurala uyar. Gövde akış halinde `tmp-uploads` bucket'ına yazılır ve aynı anda özet hesaplanır. Ardından WAV başlığı, süre ve çözülebilirlik doğrulanır. Nesne `attempt-audio` altına benzersiz anahtarla kopyalanır. Deneme, ses satırı ve işlem anahtarı kaydı tek veritabanı işleminde kesinleşir. İşlem kesilirse bağlantısız geçici nesne, işçi kapsayıcısındaki saatlik bakım döngüsüyle silinir. Garage'ın `tmp-uploads` için bir günlük sona erme kuralı da ikinci bir güvencedir.

### 5.5 Sözleşme önce gelen akış

Servis sözleşmesi kodun önündedir. [OpenAPI sözleşmesi](tasarim/sozlesmeler/openapi.yaml) hesap ve oturum işlemleri dahil 14 yol ve 20 işlem tanımlar ve 43 şema içerir. Sunucu yolu `/api/v1`'dir. Şekil 5, bir API değişikliğinin dört kulvardaki yolunu gösterir: sözleşme, web, API ve CI kapısı. Değişiklik her zaman `contracts/openapi.yaml` dosyasında başlar. Spectral, her işlemde `operationId`, örnek ve `Problem` hata gövdesi bulunmasını denetler. Web kulvarında openapi-typescript tipleri üretir ve `tsc` istemciyi derler. API kulvarında FastAPI uygulamasının `app.openapi()` çıktısı dışa aktarılır. oasdiff iki karşılaştırma yapar. İlki main ile PR'deki sözleşme arasında kırıcı fark arar. İkincisi sözleşme ile uygulamanın ürettiği şema arasındaki farkı arar. Son olarak Schemathesis çalışan API'ye sözleşmeden türetilmiş istekler gönderir. Şema dışı bir yanıt kapıyı kırmızıya çevirir.

![Sözleşme değişikliğinin Spectral, tip üretimi, oasdiff ve Schemathesis kapılarından geçerek birleştirildiği etkinlik akışı](mimari/sekiller/A05.svg)

Şekil 5. Sözleşme önce gelen API iş akışı

Şekil 5'in sağ altındaki sürüm kuralı, sözleşmenin uzun ömürlü kalmasını sağlar. `/api/v1` içinde bir alan silinmez ve isteğe bağlı bir alan zorunlu yapılmaz. Kırıcı bir değişiklik ancak `/api/v2` yoluyla gelir. Örneğin geçmiş listesine yeni bir `durationMs` alanı eklemek uyumludur ve oasdiff bunu geçirir. Mevcut `state` alanının adını değiştirmek kırıcıdır ve PR birleştirilemez. Kapıların tamamı yeşil olmadan squash birleştirme yapılmaz. İlk uygulama kaydında [Sistem Tasarım Raporu](03-sistem-tasarimi.md)ndaki sözleşme dosyaları depo kökündeki `contracts/` klasörüne taşınır ve tek kaynak olur. Tasarım raporundaki bağlantılar aynı kayıtta güncellenir.

## 6. Analiz işçisi

### 6.1 Boru hattı

Şekil 6'nın üst bölümü üretim işçisinin her iş için izlediği altı adımı, alt bölümü çevrimdışı değerlendirme düzeneğini gösterir. Adımlar soldan sağa ve yukarıdan aşağıya numaralıdır. İşçi önce işi kapar (1), sesi ffmpeg ile mono PCM, 16 kHz ve 10 ms ızgaraya çözer (2). Sonra kendi kaydının perdesini pYIN ile (3a), konuşmanın duraklarını ve hızını VAD ve hece çekirdeği ile (4) hesaplar. Referansın vokal melodisi (3b) analiz işinde yeniden hesaplanmaz. RMVPE, referans hazırlama işinde bir kez çalışır ve melodiyi `reference_track_segments` tablosuna yazar. Analiz işi yalnız bu hazır melodiyi okur. Ton ve oktav kaydırmasını yapar ve pasajı iki bağımsız ankrajla aynı yerel hızda eşler (5). İncelenen geçiş bu ankrajların dışında tutulur, böylece +220 ms gibi bir gecikme eşleme sırasında silinmez (03, TK-04). Son olarak kanıtı tek işlemde yayımlar (6). SourceSeparator kutusu “0..1” çokluğuyla isteğe bağlıdır. htdemucs yalnız değerlendirmede aday olarak denenir.

![Analiz işçisinin kuyruktan iş kapma, çözme, perde, durak, eşleme ve tek işlemde yayın adımları ile aynı boru hattını etiketli setlerde çalıştıran değerlendirme düzeneği](mimari/sekiller/A06.svg)

Şekil 6. Analiz işçisi ve değerlendirme düzeneği

Somut bir iş şöyle ilerler. Kullanıcı D1 için ton −2 yarım ses ve R1 referansıyla analiz ister. API, A2 analiz sürümünü ve referans dalını `pending` durumunda yazar ve 202 döner. İşçi A2'yi kapar ve D1 sesini Garage'dan okur. pYIN, 24.220 ms'de ikinci notaya geçişi bulur. R1'in hazırlık sırasında RMVPE ile çıkarılmış ve `reference_track_segments` tablosundan okunan melodisi 40.000 ms'de ikinci notaya geçer. Hedef 440 Hz ise −2 yarım ses kaydırmasıyla 440 × 2^(−2/12) ≈ 392 Hz olur. Eşleme D1'in 24.000 ms beklenen girişini R1'in 40.000 ms'sine bağlar ve geçiş farkı +220 ms çıkar. İşçi kanıt aralığını, `transition_delay` ölçümünü ve bulguyu yazar, A2'yi `ready` yapar. Bütün bu yazılar tek bir işlemdir.

### 6.2 Kuyruk, kira ve üst süre

İşçi, analiz satırını ve varsa referans dalı satırını (`analysis_reference_inputs`) aynı işlemde ve aynı kira belirteciyle kapar. Kapma sorgusu bekleyen veya kirası dolmuş en eski işi `SKIP LOCKED` ile seçer. Böylece iki işçi aynı satırı beklemeden farklı işlere geçer.

```sql
WITH next AS (
  SELECT id FROM analyses
  WHERE (state = 'pending'
         OR (state = 'processing' AND lease_until < now()))
    AND queued_at > now() - make_interval(mins => :max_age_min)
  ORDER BY queued_at
  FOR UPDATE SKIP LOCKED
  LIMIT 1
)
UPDATE analyses a
SET state = 'processing',
    lease_token = :token,
    lease_until = now() + interval '60 seconds'
FROM next WHERE a.id = next.id
RETURNING a.id, a.attempt_id;
-- Aynı işlemde: analysis_reference_inputs satırı aynı :token ile kiralanır.
```

Kira 60 saniyedir. İşçi her 20 saniyede bir heartbeat (kira yenileme sinyali) gönderir: `lease_until` alanını `lease_token` eşleşmesi koşuluyla uzatır. Uzatma sıfır satır etkilerse işi başkası devralmıştır ve işçi hesabı bırakır. Bir işçi çökerse kira en geç 60 saniyede dolar. Kirası dolmuş `processing` satırı `pending` durumuna dönmez. Başka bir işçi onu yeni bir belirteçle doğrudan yeniden kapar ([veri sözlüğü](tasarim/sozlesmeler/veri-sozlugu.md)). Eski işçinin geç yayını belirteç denetiminde atılır ve `publish_discards_total` sayacı artar. Deneme sayacı yoktur. İşin son sınırı `ANALYSIS_MAX_AGE` uygulama ayarıdır. Varsayılan değer 30 dakikadır ve `queued_at` anından ölçülür. Kapma sorgusu süresi dolmuş işi almaz. Bu işlerin durumunu işçi kapsayıcısındaki saatlik bakım döngüsü kapatır.

```sql
UPDATE analyses
SET state = 'failed', error_code = 'processing_timed_out', finished_at = now()
WHERE state IN ('pending', 'processing')
  AND queued_at <= now() - :max_age;
-- Aynı süpürme referans dallarına (analizin queued_at değeriyle)
-- ve reference_versions satırlarına da uygulanır.
```

Süre dolan işin durumu `failed`, hata kodu `processing_timed_out` olur. Bu kod sözleşmede tanımlıdır. Geçici bir işleme hatası (örneğin Garage'a erişimin bir an kesilmesi) işi, üst süre geçmemişse `pending` durumuna geri koyar. Kalıcı bir hata işi doğrudan `failed` yapar. Çözülemeyen bir dosya buna örnektir ve `audio_unreadable` koduyla biter.

Yayın işlemi 5.4'teki kilit sırasını izler: hesap, deneme, analiz. Yayından önce kira belirteci, kira süresi, denemenin silinmemiş olması ve referans dalı varsa referans sürümünün hâlâ erişilebilir olması denetlenir. Her dalın durumu ayrı yayımlanır. Analiz sırasında özel referans silinirse referans dalı `failed` ve `reference_unavailable` koduyla biter. Denemenin kendi perde, durak ve hız sonuçları yine yayımlanır (FR-04, VER-04). “Geri çekildi” saklanan bir durum değildir. Silinmiş referansa dayanan sonuçlar okuma sorgularında süzülür. Kullanıcı açısından sonuç şudur: R1'i silen kişi D1'in +220 ms karşılaştırmasını artık göremez, ancak D1'in kendi sesini ve kendi perde ölçümlerini açmaya devam eder.

### 6.3 Ölçüm yöntemleri ve lisanslar

Tablo 3, her analiz kütüphanesinin işçideki kullanımını, lisansını ve hangi kabul senaryosunun yöntemi doğrulayacağını verir. Lisans sütunu, üretim imajına girecek bileşenlerde güçlü copyleft lisans bulunmamasını göstermek için tutulur. GPL lisanslı bir aracın kullanımı yalnız çevrimdışı karşılaştırmayla sınırlıdır.

Tablo 3. Analiz kütüphaneleri, lisansları ve doğrulayan kabuller

| Kütüphane | Kullanım | Lisans | Doğrulayan kabul |
| --- | --- | --- | --- |
| ffmpeg ≥ 8 | WAV ve MP3 çözme, 16 kHz'e indirme, oynatma kopyası | LGPL/GPL (derlemeye bağlı) | KAB-04 |
| librosa 1.0 (pYIN) | Kendi kaydının perdesi ve sesli olasılığı | ISC | KAB-05, KAB-11, KAB-12 |
| RMVPE (onnxruntime 1.32) | Referans hazırlığında, çalgılı karışımdan vokal melodisi (bir kez) | Kod Apache-2.0, ağırlık MIT | KAB-04, KAB-11, KAB-13 |
| Silero VAD 6 (ONNX) | Konuşmada sesli bölge ve durak | MIT | KAB-12, KAB-13 |
| Hece çekirdeği (kendi kodu) | de Jong–Wempe yöntemine dayanan hece hızı | Proje lisansı | KAB-12 |
| pitchy 4.1 (tarayıcı) | Canlı izde McLeod perdesi | MIT | KAB-03 |
| htdemucs (Demucs 4.1) | Kaynak ayırma, yalnız değerlendirme adayı | Kod MIT, ağırlık belirsiz | KAB-11, KAB-13 |
| torchcrepe | pYIN yetersiz kalırsa yedek aday | MIT | KAB-11 |
| mir_eval 0.8 | Perde doğruluğu ve kapsam ölçütleri | MIT | KAB-11, KAB-13 |
| praat-parselmouth | Yalnız çevrimdışı referans karşılaştırması | GPL-3.0 | KAB-12 (yardımcı) |

Tablo 3'teki iki lisans notu yayın kararını etkiler. RMVPE ağırlıklarının MIT etiketli dağıtımı vardır ([RMVPE](https://github.com/Dream-High/RMVPE)), ancak eğitim verisinin kaynağı belgelenmemiştir. Bu not model kartıyla birlikte `eval/` raporuna yazılır. Demucs'un özgün deposu arşivlendi ve bakım `adefossez/demucs` deposuna geçti. README, ağırlıkların araştırma amaçlı bir veri setiyle eğitildiğini belirtir ([Demucs](https://github.com/adefossez/demucs)). Bu nedenle htdemucs varsayılan yola alınmaz. Ders projesinde değerlendirme adayı olarak kalır. praat-parselmouth GPL-3.0'dır ([lisans dosyası](https://github.com/YannickJadoul/Parselmouth/blob/master/LICENSE)). Yalnız `eval` bağımlılık grubunda bulunur ve üretim imajına girmez. ffmpeg'in dağıtım paketi GPL seçenekleriyle derlenmiş olabilir. İmajlar GHCR'de özel tutulduğu ve yalnız sunucuda çalıştığı için bu bir dağıtım sayılmaz. İmajlar herkese açılırsa LGPL derlemesine geçilir. Silero VAD'ın ONNX çeşidi PyTorch gerektirmez ([Silero VAD](https://github.com/snakers4/silero-vad)). Bu yüzden üretim imajında PyTorch yoktur ve modeller onnxruntime CPU ile çalışır.

### 6.4 İşlemci sürümü ve değerlendirme düzeneği

Her analiz sürümü, onu üreten işlemcinin sürümünü taşır. Bu değer `processor_version` adıyla üretilir ve şemada `method_version` sütununa yazılır. Değer, işçi paket sürümü ile kullanılan model dosyalarının SHA-256 özetinden oluşur. Örneğin `worker-0.4.0+pyin-librosa-1.0.1+rmvpe-9f2c41d0`. Aynı sesin yeni bir işlemciyle yeniden analizi aynı denemenin altında yeni bir analiz sürümü açar (VER-02). Eski sürümün bulgusu kendi ölçümüyle açılmaya devam eder. Eğilim hesabı yalnız aynı tanımla hesaplanmış ölçümleri karşılaştırır (FR-09).

Değerlendirme düzeneği `eval/` klasöründedir ve üretimdeki boru hattının aynısını etiketli setlerde çalıştırır. Set manifesti her dosyanın özetini, örnekleme hızını, kesit sınırlarını, kullanım iznini ve set sürümünü taşır. Kapalı kabul seti kişi ve eser kimliğine göre ayrılır. Aynı şarkıcı veya şarkı hem geliştirme hem kabul setinde bulunamaz ([İş Planı, test düzeni](02-dogrulama-ve-is-plani.md)). Perde doğruluğu ve kapsam mir_eval'in melodi ölçütleriyle 50 cent toleransta ve 10 ms ızgarada hesaplanır ([mir_eval melodi](https://mir-eval.readthedocs.io/stable/api/melody.html)). Negatif gruplardaki yanlış perde oranı sessizlik, yalnız çalgı ve ayırt edilemeyen vokal için ayrı raporlanır. Durak eşlemesi kendi kodumuzdur. Her iki ucun ±150 ms içinde olduğu bire bir eşleşmeleri en çoklar, eşitlikte toplam uç hatasını en aza indirir. Rapor `eval/reports/<processor_version>.json` dosyasına yazılır. Bir işlemci sürümü ancak KAB-11, KAB-12 ve KAB-13 eşiklerini kapalı sette geçerse üretime alınır. Örneğin temiz vokalde ≤50 cent oranı %90'ın, çalgılı vokalde %80'in altında kalırsa sürüm yayımlanmaz.

## 7. Veri ve depolama

### 7.1 PostgreSQL 18, roller ve göçler

[İlişkisel şema](tasarim/sozlesmeler/veri-modeli.sql) 18 tablodan oluşur ve KST-01'in en az on tablo koşulunu aşar. Anahtarlar, çokluklar ve indeks gerekçeleri [veri sözlüğünde](tasarim/sozlesmeler/veri-sozlugu.md) yer alır. Uygulama veritabanına üç ayrı rolle bağlanır. `vs_migrate` şemanın sahibidir ve yalnız göç işinde kullanılır. `vs_api` tablolarda okuma ve yazma yetkisine sahiptir, tablo oluşturamaz. `vs_worker` deneme ve referans satırlarını okur, kuyruk alanlarını günceller ve kanıt tablolarına ekleme yapar. Hesap tablosunda yalnız `id` sütununu görür (`GRANT SELECT (id), UPDATE (id)`), çünkü yayın işlemi kilitleri hesap satırından başlatır; `email`, `password_hash` ve `sessions` kapalıdır. Böylece işçide bir açık olsa bile parola özetlerine ulaşılamaz. Bağlantılar psycopg 3 ve SQLAlchemy 2.1 ile kurulur. Bağlantı havuzu API süreci başına 10 bağlantıyla sınırlıdır.

Göçler Alembic ile yönetilir. Taban göç, `veri-modeli.sql` dosyasının ilk uygulama kaydındaki içeriğini göç dosyasına gömer. Böylece sözleşme dosyası sonradan değişse de taban göç değişmez. Sonraki her şema değişikliği hem yeni bir göçle hem de sözleşme dosyasıyla aynı PR'de gelir. CI, göç zinciriyle kurulan şemayı sözleşme dosyasından kurulan şemayla `pg_dump --schema-only` çıktısı üzerinden karşılaştırır. Fark sıfır olmalıdır.

```sh
# Taban göçün oluşturulması (bir kez)
uv run alembic revision --rev-id 0001 -m "taban sema"
#  -> migrations/versions/0001_taban_sema.py içine veri-modeli.sql gömülür
# Her ortamda dağıtımdan önce çalışan göç işi
uv run alembic upgrade head
# CI göç kapısı: boş PostgreSQL 18 üzerinde ileri, geri ve yeniden ileri
uv run alembic upgrade head && uv run alembic downgrade base && uv run alembic upgrade head
```

Üretimde göçler genişlet-daralt kuralına uyar. Yeni sütun önce boş değerli eklenir, uygulama yeni sütunu yazmaya başlar, eski sütun ancak bir sonraki sürümde kaldırılır. Bu kural, 11. bölümde anlatılan otomatik geri dönüşte önceki imajın yeni şemayla çalışabilmesini sağlar.

### 7.2 Garage bucket'ları

Garage üç özel bucket tutar. `attempt-audio` denemelerin özgün WAV dosyalarını, `reference-audio` kullanıcı referanslarının özgün dosyalarını ve oynatma kopyalarını, `tmp-uploads` ise doğrulanmamış yüklemeleri tutar. Nesne anahtarı tahmin edilemeyen bir UUIDv7'dir ve kullanıcı adı veya dosya adı içermez. API ve işçi ayrı erişim anahtarlarıyla bağlanır. Her anahtar yalnız gerektiği bucket'lara yetkilidir. S3 portu (3900) yalnız iç ağdadır ve hiçbir bucket genel web erişimine açık değildir. Tarayıcı Garage'a hiçbir zaman doğrudan bağlanmaz. Bu yüzden imzalı URL de üretilmez. Her bayt 5.2'deki sahiplik denetiminden geçerek API üzerinden akar. Bunun bedeli, ses trafiğinin API sürecinden geçmesidir. İlk sürümün kullanıcı sayısında bu yük küçüktür. Kesitler genellikle 1 MB'tan kısadır.

### 7.3 Yedek, geri yükleme ve silme defteri

Şekil 7 üç şeridi bir arada gösterir. Üst şerit yedek akışıdır. PostgreSQL, Garage ve DeletionService soldadır. Bunların verisi pgBackRest, restic ve silme defteri üzerinden sağdaki Storage Box'ın üç klasörüne gider. Orta şerit, bir silme onayından sonraki saatleri 0'dan 30 güne kadar bir zaman çizelgesinde verir. Alt şerit, beş adımlı geri yükleme tatbikatıdır.

![PostgreSQL ve Garage yedeklerinin şifreli olarak uzak depoya gittiği, silme defterinin yedek kümesinin dışında tutulduğu ve geri yüklemede defterin erişimden önce yeniden oynatıldığı akış](mimari/sekiller/A07.svg)

Şekil 7. Yedek, geri yükleme ve silme defteri

Takvim şöyledir. pgBackRest WAL kayıtlarını sürekli arşivler ve `archive_timeout` 60 saniyedir. Bu yüzden veri kaybı penceresi en çok bir dakikadır. Tam yedek her pazar 02:30'da, fark yedek diğer günler 02:30'da alınır. Saklama `retention-full-type=time` ve 21 gündür. Bu ayar son 21 güne her ana dönülebilmesini sağlar. Bunun için 21 günden eski en yeni tam yedek de tutulur, bu yüzden en eski yedek en çok 28 gün yaşar (sınır 30 gün). restic her gün 03:30'da çalışır. Önce Garage'ın metadata anlık görüntüsü alınır, sonra metadata ve veri blokları yedeklenir. Ardından `forget --keep-within 28d --prune` eski anlık görüntüleri siler. İki havuz da istemci tarafında AES-256 ile şifrelenir. Şifre anahtarları yedeklerle aynı yerde tutulmaz. Hedef, SFTP ile 23 numaralı porttan bağlanılan Hetzner Storage Box BX11'dir ([Storage Box](https://www.hetzner.com/storage/storage-box/)). Klasörler `/pgbackrest`, `/restic` ve `/ledger` adını taşır. Yedek işi kapsayıcısında zamanlayıcı supercronic'tir.

Silme defteri `deletion-ledger.jsonl` adlı, yalnız ekleme yapılan bir dosyadır. Defter, `api` kapsayıcısına bağlı `ledger` biriminde durur. API'deki DeletionService, silme işlemini commit etmeden önce deftere bir satır ekler ve dosyayı fsync ile diske yazar. Satır yalnız kaynak türünü, kaynak kimliğini ve zamanı içerir. Ses, metin veya e-posta içermez. Bu sıranın nedeni şudur. Deftere yazılıp commit edilemeyen bir silme, kullanıcının zaten istediği bir silmenin geri yüklemede tekrarlanmasına yol açar. Bu zararsızdır. Tersi ise, yani commit edilmiş ama deftere girmemiş bir silme, eski yedekten dönüldüğünde silinmiş bir kaydı geri getirirdi. `backup` kapsayıcısı aynı birimi okur ve yeni satırları uzak kopyaya ekler. Gönderim başarısız olursa her dakika yeniden dener. Gecikme 5 dakikayı aşarsa uyarı verilir.

### 7.4 Silme süreleri nasıl karşılanır?

VER-04'ün iki süresi farklı mekanizmalarla karşılanır. Kullanıcı D3'ü silmeyi onayladığında (t0) erişim aynı işlemde kesilir. `deletion_tombstones` satırı ve defter satırı yazılır, D3'e dayanan özetler geçersizleşir. Silme kaydına `active_due_at` = `requested_at` + 24 saat yazılır. İşçi kapsayıcısındaki saatlik bakım döngüsü, `active_erased_at` alanı boş olan bütün silme kayıtlarını son tarihi beklemeden temizler. D3'ün Garage nesnesini ve türetilmiş satırlarını siler, `active_erased_at` alanını yazar. Döngü saatte bir çalıştığı için aktif kopya en geç yaklaşık bir saatte silinir. `active_due_at` yalnız uyarı eşiğidir: bu süreyi geçip hâlâ temizlenmemiş bir kayıt uyarı üretir. Yedekler için D3, kendisini içeren son yedek kopyanın süresi dolana kadar şifreli yedekte kalır, ancak hiçbir kullanıcı yolundan erişilemez. En eski yedek en çok 28 gün yaşadığı için bu süre 30 günlük sınırın altındadır. Yedek işi her saklama turundan sonra en eski kalan yedeğin başlangıç zamanını okur. Bu zamandan önce silinmiş kayıtların `backup_erased_at` alanını doldurur. KAB-17'nin yedek kanıtı bu alanın doldurulduğu kayıttır. Bu kayıt silmeden yaklaşık 28 gün sonra oluşur. O güne kadar kabul açık kalır.

### 7.5 Geri yükleme tatbikatı

Geri yükleme ayda bir ve ayrıca U24'te tatbik edilir. Adımlar Şekil 7'nin alt şeridindeki sırayı izler.

1. Ayrı bir compose projesi yalıtılmış ağda kurulur. Dış trafik ve Anthropic bağlantısı kapalıdır.
2. `pgbackrest restore` ile veritabanı, `restic restore` ile Garage verisi geri yüklenir.
3. Silme defteri yedek anından sonraki satırlardan itibaren yeniden oynatılır. Silinen kaynaklar yeniden silinir, etkilenen özetler geçersizleşir.
4. Doğrulama yapılır. Tablo sayımları karşılaştırılır. Defterdeki her kimlik için API 404 döner. Örnek bir kesit açılır ve KAB-17 kanıt adımları uygulanır.
5. Ancak bundan sonra Caddy yönlendirmesi açılır. Süre ve sonuç `docs/runbooks/` altındaki geri yükleme kaydına yazılır.

Tatbikatın hedefi, bir makine kaybında üretimi yeni bir VPS üzerinde 4 saat içinde açabilmektir. Bu süre ilk tatbikatta ölçülür ve gerekiyorsa adımlar kısaltılır.

## 8. Dağıtım ve ortamlar

### 8.1 Tek VPS üzerinde Compose topolojisi

Şekil 8, üretim makinesini UML dağıtım görünümünde gösterir. Dış kutu Hetzner Cloud CPX42 aygıtıdır. Hemen altındaki satır güvenlik duvarı kurallarını verir. İçeride `vocalscope` compose projesinin kapsayıcıları ağlara ayrılır. `edge` ağında Caddy, API ve Grafana bulunur. Caddy `ops.<alan-adı>` isteklerini Grafana'ya bu ağdan iletir. `internal` ağında API, işçi, PostgreSQL, Garage, yedek işi ve `ops` profilindeki izleme yığını bulunur. `internal` ağı `internal: true` ile tanımlanır, yani bu ağdan dışarı çıkış yoktur. `backup` ve `grafana` ayrıca dışa açık `egress` ağına bağlıdır; diğer kapsayıcıların dışarı çıkışı yoktur, `api` yalnız Anthropic çağrısı için `egress` ağına da bağlıdır. Şekil 8 bu üçüncü ağı kırmızı bir hat olarak çizer. `egress` port yayımlamaz, yalnız dışarı çıkış içindir: yedeklerin SFTP ile Storage Box'a, açıklama isteğinin HTTPS ile Anthropic API'ye ve uyarıların ekip sohbetine gitmesi bu ağdan geçer. Staging projesinin de aynı üç ağı vardır: `stg_edge`, `stg_internal` ve `stg_egress`. Dışarıya yalnız Caddy'nin 80 ve 443 portları yayımlanır. PostgreSQL'in 5432 ve Garage'ın 3900 portu yayımlanmaz. Şeklin alt bandı aynı makinedeki staging projesini özetler.

![Tek Hetzner VPS üzerinde edge ve internal ağlarına ayrılmış Caddy, API, işçi, PostgreSQL, Garage, yedek ve izleme kapsayıcıları ile ayrı staging projesi](mimari/sekiller/A08.svg)

Şekil 8. Docker Compose topolojisi: tek VPS

Şekil 8'deki her kapsayıcının bir sağlık denetimi vardır. API için bu `GET /healthz` ucudur. Bu uç yalnız iç ağda açıktır ve sözleşmede yer almaz, çünkü kullanıcıya yönelik bir işlem değildir. PostgreSQL için `pg_isready`, Garage için 3903 portundaki sağlık ucu kullanılır. İşçi, son kira uzatması veya boşta bekleme kaydı 60 saniyeden eskiyse sağlıksız sayılır. `migrate` kapsayıcısı API imajından tek sefer çalışır ve `alembic upgrade head` komutunu yürütür. API ve işçi, `migrate` başarıyla bitmeden başlamaz. Kapsayıcılar uid 10001 ile, root olmadan ve salt okunur kök dosya sistemiyle çalışır. Aşağıdaki kısa alıntı işçi tanımının ana satırlarını gösterir.

```yaml
services:
  worker:
    image: ghcr.io/${GH_ORG}/vocalscope-worker@${WORKER_DIGEST}
    command: ["vocalscope-worker", "--concurrency", "2"]
    user: "10001:10001"
    read_only: true
    tmpfs: ["/tmp:size=512m"]
    env_file: [/run/vocalscope/production.env]   # sops -d ile tmpfs'e açılır
    networks: [internal]
    depends_on:
      migrate: {condition: service_completed_successfully}
      postgres: {condition: service_healthy}
    deploy:
      resources:
        limits: {cpus: "4", memory: 6g}
    healthcheck:
      test: ["CMD", "vocalscope-worker", "healthcheck", "--max-age", "60"]
networks:
  edge: {}
  internal: {internal: true}
  egress: {}   # yalnız api, backup ve grafana bağlanır
```

Kaynak sınırları makinenin 8 vCPU ve 16 GB belleğini paylaştırır. Üretim işçisi 4 CPU ve 6 GB ile sınırlıdır ve aynı anda en çok iki iş yürütür. Staging işçisi 1 CPU ve 2 GB alır. Kalan kaynak API, veritabanı, Garage ve izleme yığını içindir. Birimler adlandırılmış Docker birimleridir. Üretimde `caddy_data`, `web_dist`, `pg_data`, `garage_meta`, `garage_data`, `ledger`, `prom_data` (15 gün) ve `loki_data` (14 gün) kullanılır. Staging'in birimleri `stg_pg_data` ve `stg_garage_data` adını taşır. Docker'ın yayımlanan portları UFW kurallarını atladığı bilinen bir davranıştır ([Docker ve Ubuntu güvenlik duvarı](https://docs.docker.com/engine/install/ubuntu/)). Bu yüzden yalnız Caddy port yayımlar. Ayrıca Hetzner'in bulut güvenlik duvarında aynı kurallar tekrarlanır.

### 8.2 Ortamlar ve yükseltme yolu

Tablo 4, dört kalıcı ortamı ve geri yükleme tatbikatı için kurulan geçici ortamı, amaçları, tetikleyicileri ve kullandıkları veriyle listeler. Ortamlar arasındaki temel kural şudur: CI bir imajı bir kez derler, staging ve üretim aynı özeti çeker ve yeniden derlemez.

Tablo 4. Ortamlar

| Ortam | Amaç | Tetikleyici | Veri |
| --- | --- | --- | --- |
| Yerel | Geliştirme, hata ayıklama | Geliştirici | Tohum verisi. Anthropic kapalı, `LocalTemplate` |
| CI (geçici) | Her PR'de kapılar | PR açılması veya güncellenmesi | Her koşuda sıfırdan `postgres:18` ve sentetik veri |
| Staging | Birleşme sonrası duman testi | main'e birleşme | Yalnız sentetik veri, ayrı Anthropic test anahtarı |
| Üretim | Gerçek kullanıcılar | `v*` etiketi ve diğer üyenin onayı | Gerçek kullanıcı verisi |
| Yalıtılmış geri yükleme | Tatbikat (7.5) | Ayda bir ve U24 | Yedekten dönen veri, dış trafik kapalı |

Şekil 9 aynı yolu soldan sağa dört kutuyla gösterir. Kutuların altındaki oklar tetikleyiciyi söyler: `git push` ve PR, main'e birleşme, `v*` etiketi ve onay. Orta bant değişmez imaj özetini, alt bant yapılandırma ve gizli bilgilerin nasıl taşındığını gösterir. Gizli olmayan ayarlar `infra/env/<ortam>.env` dosyasındadır. Alan adı, sınırlar ve `EXPLANATION_PROVIDER` gibi özellik bayrakları burada tutulur. Gizli bilgiler `infra/secrets/<ortam>.sops.yaml` dosyasında SOPS ve age ile şifrelidir. Her ortamın ayrı bir age anahtarı vardır. Dağıtım betiği dosyayı `sops -d` ile tmpfs'e açar ve compose'a verir. Gizli bilgi imaja ve günlüğe girmez. Örneğin üretim veritabanı parolası değiştiğinde yalnız şifreli dosya güncellenir, imaj yeniden derlenmez.

![Yerelden CI'a, staging'e ve onayla üretime aynı imaj özetinin terfi ettiği ortamlar ve şifreli yapılandırma yolu](mimari/sekiller/A09.svg)

Şekil 9. Ortamlar ve yükseltme yolu

Aynı yapılandırma şeması her ortamda pydantic-settings ile doğrulanır. Eksik ya da fazla anahtar uygulamayı başlatmaz. Böylece staging'de denenmiş bir ayarın üretimde yanlış adla yazılması dağıtım anında yakalanır. Üretimin age anahtarı yalnız VPS'te ve iki ekip üyesinin parola yöneticisinde tutulur.

### 8.3 Alan adı, DNS ve TLS

Alan adı `.app` uzantılıdır. Bu üst düzey alanın tamamı tarayıcıların HSTS ön yükleme listesindedir. Yani her `.app` adresi tarayıcıda yalnız HTTPS ile açılır ([.app kayıt kuruluşu](https://www.registry.google/domains/app/)). Bu özellik, mikrofon izninin yalnız güvenli bağlamda verilmesiyle de örtüşür. Örnek ad `vocalscope.app`'tir. Uygunluğu satın alma anında doğrulanır. Yıllık bedel kayıt firmasına göre yaklaşık 12–20 ABD dolarıdır. Üç ad kullanılır: `<alan-adı>`, `staging.<alan-adı>` ve `ops.<alan-adı>`. Grafana `ops` adının arkasında ve giriş zorunludur. DNS'te A ve AAAA kayıtları VPS adresini gösterir. CAA kaydı yalnız Let's Encrypt'in sertifika vermesine izin verir (`0 issue "letsencrypt.org"`). Kayıt firması destekliyorsa DNSSEC açılır. Caddy sertifikayı ACME ile kendisi alır ve yeniler. Sertifika durumu VPS dışındaki izleyiciyle ayrıca denetlenir. KAB-25'in kanıtı, bağımsız bir tarayıcı oturumunda bu alan adından yapılan kayıt ve incelemedir.

### 8.4 Ana makine sağlamlaştırma

Ubuntu 26.04 LTS standart destek olarak 2031'e kadar güvenlik güncellemesi alır ([Ubuntu 26.04 duyurusu](https://lists.ubuntu.com/archives/ubuntu-announce/2026-April/000323.html)). Güvenlik güncellemeleri `unattended-upgrades` ile kendiliğinden uygulanır. Çekirdek yeniden başlatması gerektiğinde bakım penceresinde elle yapılır. SSH yalnız anahtarla açılır, parola ile giriş ve root girişi kapalıdır. fail2ban SSH denemelerini engeller. UFW yalnız 22/tcp, 80/tcp ve 443/tcp+udp portlarına izin verir. Dağıtım, yalnız Docker grubuna üye bir `deploy` kullanıcısıyla yapılır. Docker grubu üyeliği pratikte kök yetkisine yakındır. Bu yüzden dağıtım anahtarı yalnız GitHub'ın `production` ortamında saklanır ve yalnız onaylanmış dağıtım işinde kullanılır.

### 8.5 Kapasite notu

CPX42'nin 16 GB belleği, işçinin iki eşzamanlı işi (her biri ONNX modeli ve bir dakikalık ses için birkaç yüz MB) ile PostgreSQL, Garage ve izleme yığınını rahatça taşır. Disk boyutu planın sunduğu NVMe alanıdır ve satın alma anında kayda geçer. Bir dakikalık deneme 5,8 MB olduğundan 100 GB, yaklaşık 17.000 dakikalık kayda karşılık gelir. Disk doluluğu %80'i geçince uyarı verilir. Aylık maliyetin tamamı 14. bölümdeki maliyet tablosundadır.

## 9. Güvenlik ve gizlilik

### 9.1 Katmanlı savunma

Şekil 10, savunmayı altı katman halinde gösterir: kenar, uygulama, veri, ana makine, tedarik zinciri ve dış dil modeli sınırı. Her kutu katmanın kendi denetimlerini listeler. Şeklin altındaki okuma notu önemlidir: bir katman diğerinin yerine geçmez. Örneğin Caddy'nin hız sınırı aşılsa bile uygulama her istekte sahipliği yeniden denetler. Uygulama hatalı bir sorgu yazsa bile `vs_worker` rolü hesap tablosunu okuyamaz.

![Kenar, uygulama, veri, ana makine, tedarik zinciri ve dış dil modeli katmanlarında ayrı ayrı uygulanan güvenlik denetimleri](mimari/sekiller/A10.svg)

Şekil 10. Güvenlik katmanları

Kenar katmanının başlıkları Caddy yapılandırmasında tanımlanır. Aşağıdaki alıntı ana satırları gösterir. `microphone=(self)` mikrofonu yalnız uygulamanın kendi kökenine açar. CSP, betiklerin ve bağlantıların yalnız aynı kökenden yüklenmesine izin verir. AudioWorklet modülü de aynı kökenden yüklendiği için ek bir izin gerekmez. Hesap açma ve giriş uçlarına hız sınırı, deneme yükleme ucuna gövde sınırı uygulanır.

```caddyfile
{
	order rate_limit before basic_auth
}
{$SITE_DOMAIN} {
	header {
		Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
		Content-Security-Policy "default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'"
		Permissions-Policy "microphone=(self), camera=(), geolocation=()"
		X-Content-Type-Options "nosniff"
		Referrer-Policy "no-referrer"
		-Server
	}
	request_body /api/v1/attempts* {
		max_size 64MB
	}
	rate_limit {
		zone auth {
			match {
				method POST
				path /api/v1/accounts /api/v1/session
			}
			key {remote_host}
			events 10
			window 1m
		}
	}
	handle /api/v1/* {
		reverse_proxy api:8000
	}
	handle {
		root * /srv/web
		try_files {path} /index.html
		file_server
	}
}
```

### 9.2 Tehdit özeti

Tablo 5, STRIDE sınıflarına göre en önemli tehditleri, ürüne özgü bir örnekle, önlemle ve önlemi sınayan kabul senaryosuyla verir. Örneğin bilgi sızması satırı, ikinci bir hesabın D1'in kesit bağlantısını açmayı denemesidir. Bu durum KAB-16'da sınanır.

Tablo 5. STRIDE tehdit özeti

| Tehdit | Örnek | Önlem | Kabul |
| --- | --- | --- | --- |
| Kimlik taklidi | Çalınmış çerezle başkasının geçmişini açmak | `__Host-` ve `HttpOnly` çerez, sunucuda özet, 7/30 gün süre, çıkışta iptal | KAB-16 |
| Kimlik taklidi | Parola deneme saldırısı | Argon2id, Caddy ve uygulamada hız sınırı, kilitleme yok | KAB-16 |
| Kurcalama | Aynı işlem anahtarıyla başka ses göndermek | İstek özeti, 409 çatışma, benzersizlik kısıtı | KAB-02 |
| Kurcalama | Değiştirilmiş bir CI aksiyonu | Tam commit SHA, cosign imzası, Trivy taraması | CI iş akışı kaydı |
| İnkâr | “Silmedim” itirazı veya silinen kaydın yedekten dönmesi | Silme izi, yalnız ekleme yapılan defter | KAB-17 |
| Bilgi sızması | Başka hesabın kesitini doğrudan bağlantıyla açmak | Her istekte ve Range parçasında sahiplik, 404, `no-store` | KAB-06, KAB-16 |
| Bilgi sızması | Dış dil modeline kimlik veya ses gitmesi | İzin listesi, varsayılan kapalı bayrak, alan denetimi | KAB-19 |
| Hizmet engelleme | Çok büyük yükleme veya yoğun analiz isteği | 64 MB gövde sınırı, 10 dakika süre, kuyruk ve işçi sınırı | KAB-18 |
| Yetki yükseltme | İşçide bir açıkla hesap verisine ulaşmak | Ayrı veritabanı rolleri, root olmayan kapsayıcı, iç ağ | KAB-16 |

Tablo 5'teki kurcalama satırlarından ikincisi 2026'da yaşanan bir olaya dayanır. Mart 2026'da Trivy'nin yayın kimlik bilgileri çalındı ve `trivy-action` etiketlerinin büyük bölümü kimlik bilgisi çalan koda yönlendirildi ([GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)). Etiketle sabitlenen bir aksiyon bu nedenle güvenli değildir. Bütün aksiyonlar tam commit SHA'sıyla sabitlenir ve güncellemeleri Dependabot önerir. Bu önlemin kanıtı CI iş akışı kaydıdır.

### 9.3 Kişisel veri ve KVKK

Ses kaydı kişisel veridir. Ürün kişiyi sesinden tanımlamaz ve sesi kimlik doğrulama için kullanmaz. Toplanan veri en aza indirilir: e-posta, parola özeti, denemeler, referanslar, analiz sonuçları ve oturum kayıtları. Ad, telefon veya konum istenmez. Hesap açma ekranında bir aydınlatma metni bulunur. Metin hangi verinin neden işlendiğini, saklama süresini (kullanıcı silene kadar, yedekte en çok 30 gün) ve silme yolunu açıklar. Barındırma Finlandiya'dadır. Bu, Türk mevzuatı açısından kişisel verinin yurt dışına aktarılması anlamına gelir. Aydınlatma metni bunu açıkça belirtir. Aktarımın hukuki dayanağı, gerçek kullanıcı kabul edilmeden önce danışmanla netleştirilir. Bu nokta 15. bölümde açık karar olarak izlenir. Kabul ve katılımcı oturumlarında yalnız izinli ve sentetik ses kullanılır.

### 9.4 Dış dil modeli sınırı

Dış açıklama varsayılan olarak kapalıdır. `EXPLANATION_PROVIDER=anthropic` yapıldığında ExplanationService önce yerel ölçümden bir izin listesi iletisi kurar. İletinin biçimi veri sözlüğündeki şekli izler: `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}`. Hedef kodu, ölçü alanının adı, işaretli değer ve sabit birim dışında alan yoktur. Ses, dosya adı, kullanıcı veya kayıt kimliği, zaman damgası, kesit bağlantısı, serbest hedef metni ve şarkı sözleri iletiye girmez (SRV-02). İzin listesi dışında bir alan iletiye eklenmeye çalışılırsa istek gönderilmeden reddedilir. Anthropic Python SDK'sı `claude-opus-5-5` modelini çağırır. Effort `output_config.effort` ile `low` olarak verilir. Bu model düşünmeyi kapatmaya izin vermez, bu yüzden en düşük maliyet düşük effort'la sağlanır. `max_tokens` 1024 ile sınırlıdır. Yanıt biçimi `output_config.format` ile JSON şemasına bağlanır ve SDK'nın `client.messages.parse()` yardımcısı yanıtı bir Pydantic modeline ayrıştırır ([yapılandırılmış çıktı](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)).

Yapılandırılmış çıktı şeması sayısal aralık kısıtı taşıyamaz. Bu yüzden hedef kodu, ölçü alanı, değer, birim ve yön denetimi sunucu kodunda yapılır. Dönen değer yerel değerle aynı değilse, işaret ters ise, birim `ms` değilse veya metin izin verilmeyen bir sayı ya da çalışma talimatı içeriyorsa yanıt atılır. Seçili aralığın metni (“24,00–24,80 s”) her zaman sunucuda eklenir. Böylece kanıt bağlantısını dış hizmet değil ürün kurar. SDK'da `max_retries=0` verilir, yani SDK kendiliğinden yeniden denemez. SDK'nın süre sınırı her deneme için ayrı işlediğinden ExplanationService ayrıca toplam 4 saniyelik bir üst süre uygular. `stop_reason` değeri `refusal` veya `max_tokens` ise, süre dolarsa ya da hizmet hata dönerse kullanıcıya yerel şablonun cümlesi gösterilir. Açıklamanın durumu sözleşmedeki `local`, `verified_external`, `insufficient` veya `unavailable` değeriyle döner. Başka bir modele otomatik geçiş kullanılmaz. Ret durumunda da yerel şablon yeterlidir ve dışarı giden veri tek bir sağlayıcıyla sınırlı kalır.

Anthropic'in API belgeleri, ticari API girdi ve çıktılarının varsayılan olarak model eğitiminde kullanılmadığını belirtir. Saklama süresi Anthropic'in veri saklama politikasına bağlıdır. Belgelere göre kötüye kullanım incelemesi için işaretlenen içerik daha uzun tutulabilir. Sıfır veri saklama yalnız ayrı bir sözleşmeyle sağlanır ([API ve veri saklama](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention), [kuruluş verisinin saklanması](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)). Gönderilen ileti kimlik içermediği için saklama süresi kişiyle ilişkilendirilebilir bir veri doğurmaz. Yine de aydınlatma metni dış hizmetin adını ve giden alanları yazar. API anahtarı yalnız API kapsayıcısında, şifreli gizli dosyadan gelir. Staging ayrı ve harcama sınırı düşük bir anahtar kullanır.

### 9.5 Kabul edilen risk: disk şifrelemesi

Ana makinenin disklerinde ayrı bir şifreleme katmanı yoktur. Bu, bilinçli olarak kabul edilmiş bir risktir. Sağlayıcı tarafında fiziksel diske erişen biri veritabanı ve ses dosyalarını okuyabilir. Yedekler ise istemci tarafında AES-256 ile şifrelenir. Bu yüzden uzak depoya erişen biri veriyi okuyamaz. LUKS ile tam disk şifrelemesi, açılışta anahtar girişi ve uzaktan kilit açma düzeni gerektirdiği için ilk sürümün dışında bırakıldı. Sonraki bir iyileştirme olarak 14. bölümdeki risk tablosunda izlenir.

## 10. Gözlemlenebilirlik ve işletim

Şekil 11, ölçüm ve günlüklerin kaynaklardan panolara ve uyarılara akışını gösterir. Solda beş kaynak vardır: API, işçi, Caddy, Garage ve dışa aktarıcılar. Günlükler stdout üzerinden Alloy'a, oradan Loki'ye gider. Ölçümler Prometheus tarafından 15 saniyede bir kazınır. Grafana iki depoyu sorgular, panoları ve uyarı kurallarını çalıştırır. Sağ üstteki Uptime Kuma VPS dışındadır ve alan adını ve sertifikayı 60 saniyede bir dışarıdan denetler. Alttaki dört kutu temel ölçümleri, uyarı kurallarını, gizlilik kuralını ve runbook listesini verir.

![API, işçi, Caddy ve Garage günlüklerinin Alloy ile Loki'ye, ölçümlerinin Prometheus'a aktığı, Grafana'nın uyarı ürettiği ve dış izleyicinin alan adını denetlediği gözlemlenebilirlik akışı](mimari/sekiller/A11.svg)

Şekil 11. Gözlemlenebilirlik: ölçüm, günlük ve uyarı

API ve işçi structlog ile JSON günlük yazar. Her satır `request_id` ve `trace_id` taşır. OpenTelemetry Python ölçümleri `/metrics` ucunda sunar. İz deposu kurulmadı. Tempo kullanılmıyor. OpenTelemetry izleri geliştirmede konsola yazılır, sonradan bir depo eklenebilir. Promtail Mart 2026'da desteğin dışına çıktığı için günlük toplayıcı Grafana Alloy'dur ([Promtail](https://grafana.com/docs/loki/latest/send-data/promtail/)). Loki 4.0 henüz aday sürümdedir, bu yüzden 3.7 tek süreç kipinde kullanılır. Temel ölçümler şunlardır.

- `http_request_duration_seconds`: yol şablonu başına istek süresi, p95 panoda izlenir.
- `analysis_queue_depth` ve en eski bekleyen işin yaşı.
- `lease_takeovers_total` ve `publish_discards_total`: kira devri ve atılan geç yayın sayısı.
- `explanation_fallback_total`: yerel şablona düşen açıklama sayısı.
- `backup_last_success_timestamp_seconds`: son başarılı yedeğin zamanı.
- `node_filesystem_avail_bytes`: diskteki boş alan.

Uyarı kuralları Şekil 11'deki eşiklerle tanımlanır. Kuyruk derinliği 10 dakika boyunca 20'nin üstündeyse, 5xx oranı 5 dakika boyunca %2'yi aşarsa, disk doluluğu %80'i geçerse ve son başarılı yedek 26 saatten eskiyse uyarı verilir. Sertifikanın bitimine 14 günden az kaldığında Uptime Kuma uyarır. Kira devri sayısı 15 dakikada olağan düzeyin üstüne çıkarsa da uyarı verilir. Bu durum işçinin çöktüğünü veya bellek sınırına takıldığını gösterir. Uyarılar ekip sohbet kanalına web kancasıyla gider. E-posta kullanılmaz. Örneğin bir gece yedek işi Storage Box'a bağlanamazsa ertesi gün 04:30'da “son başarılı yedek > 26 saat” uyarısı gelir. Ekip “yedek eski veya başarısız” runbook'unu açar.

Günlüklerin gizliliği bir kalite kapısıdır. Günlüğe ses, serbest metin, e-posta ve açık kimlik yazılmaz. Kimlikler kısaltılmış özetle maskelenir. Alloy, kaçabilecek e-posta biçimli dizeleri Loki'ye göndermeden önce maskeler. Uçtan uca testlerde sentetik bir işaret e-postası kullanılır ve Loki'de bu işaretin bulunmadığı denetlenir. KAB-17 ve KAB-25'in işletim kanıtları tarih, sürüm ve anonim olay sayılarıyla tutulur (03, TK-10). Günlükler 14, ölçümler 15 gün saklanır. Runbook'lar `docs/runbooks/` altındadır. Her biri belirtiyi, ilk bakılacak panoyu, adımları ve kapanış kaydını içerir.

- **Kuyruk birikti.** Kira devri artışını ve işçi belleğini kontrol et, işçiyi yeniden başlat, gerekirse eşzamanlı iş sayısını düşür.
- **Yedek eski veya başarısız.** Storage Box bağlantısını ve kotasını denetle, yedeği elle başlat, defter gecikmesini kontrol et.
- **Disk doluyor.** `tmp-uploads` temizliğini ve Loki birimini kontrol et, eski imajları temizle.
- **Sertifika yenilenmedi.** Caddy günlüğünde ACME hatasını, DNS ve CAA kaydını denetle.
- **Anthropic kesintisi.** `EXPLANATION_PROVIDER=local` yap. Ürün yerel şablonla sürer (KAB-20).
- **Geri yükleme.** 7.5'teki beş adım.

## 11. Depo yapısı, geliştirme süreci ve araçlar

### 11.1 Monorepo

Bütün kod, sözleşmeler, altyapı tanımları, değerlendirme düzeneği ve raporlar tek bir Git deposunda birlikte sürümlenir. Şekil 12 klasörleri altı sütunda gösterir ve en alttaki iki kutu bağımlılık kuralını ve araçları verir. `apps/web` tek sayfa uygulamadır. `services/api` ve `services/worker` iki Python sürecidir. `packages/domain-py` ikisinin ortak alan modelidir. `contracts/` sözleşmenin tek kaynağıdır. `infra/` compose, Caddy, yedek ve izleme yapılandırmasını, `eval/` etiketli set manifestlerini ve değerlendirme raporlarını tutar. Bağımlılık yönü tek taraflıdır. Örneğin `services/worker` alan paketini kullanır, ancak `services/api` paketini içe aktaramaz. Port arayüzleri de alan paketinde olduğu için işçinin buna ihtiyacı yoktur. `app/domain` hiçbir çerçeveyi içe aktarmaz. Bu kurallar import-linter ile CI'da denetlenir. Klasör adları İngilizce koddur, açıklamalar ve raporlar Türkçedir.

![Web uygulaması, API, işçi, ortak alan paketi, sözleşmeler, altyapı, değerlendirme düzeneği ve raporların tek depodaki yeri ve bağımlılık yönü](mimari/sekiller/A12.svg)

Şekil 12. Monorepo yapısı

Web tarafı pnpm 12 çalışma alanıyla, Python tarafı uv çalışma alanıyla yönetilir. Kök dizindeki `Makefile`, sık kullanılan komutları iki ekosistem için tek adla sunar. Örneğin `make check` lint, tip denetimi ve birim testlerini çalıştırır. `.devcontainer/` tanımı, VS Code Dev Containers ile Node 26, Python 3.14, ffmpeg ve PostgreSQL istemcisinin kurulu olduğu aynı ortamı iki ekip üyesine verir. pre-commit kancaları ruff, biçim ve gizli bilgi taramasını commit'ten önce çalıştırır.

### 11.2 Dal ve sürüm akışı

Akış trunk tabanlıdır. Şekil 13'te yatay çizgi korumalı `main` dalıdır. Üstündeki kısa çizgiler özellik ve düzeltme dallarıdır, altındaki çizgi bir acil düzeltme dalıdır. Dal adı işin kimliğini taşır, örneğin `feat/IS-02-live-trace`. Dal en çok iki gün yaşar. Daha uzun bir iş, özellik bayrağı arkasında main'e parça parça girer. PR, diğer ekip üyesinin onayı ve bütün CI denetimlerinin yeşil olmasıyla squash olarak birleştirilir. Squash başlığı Conventional Commits biçimindedir, örneğin `feat(IS-02): canlı iz boşluk nedeni`. Her birleşme staging'e gider. Üretim sürümü `vMAJOR.MINOR.PATCH` etiketiyle açılır. Şekilde v0.3.0 ve v0.4.0 olağan sürümlerdir. v0.3.1 ise v0.3.0 etiketinden açılan `hotfix/v0.3.1` dalından çıkan acil düzeltmedir ve main'e geri taşınır. Sürüm notu commit başlıklarından git-cliff ile üretilir. main'e doğrudan itme, zorla itme ve imzasız etiket kapalıdır.

![Korumalı main dalına kısa ömürlü dalların squash ile birleştiği, etiketlerin üretime çıktığı ve acil düzeltmenin etiketten açılıp main'e geri taşındığı akış](mimari/sekiller/A13.svg)

Şekil 13. Dal ve sürüm akışı (trunk tabanlı)

### 11.3 CI/CD hattı

Şekil 14 hattı üç sütunda gösterir: PR açıldığında, main'e birleşmede ve `v*` etiketinde. PR sütunundaki yedi iş paralel çalışır ve hepsi zorunlu durum denetimidir: lint, birim, sözleşme, göç, uçtan uca, güvenlik ve imaj derleme. Birleşme kapısı bu yedi denetimin yeşil olmasını ve diğer üyenin onayını ister. main sütununda imaj GHCR'ye itilir ve cosign ile imzalanır. Staging'e SSH ile `docker compose pull` ve `up -d --wait` komutlarıyla dağıtılır. Ardından `@smoke` etiketli Playwright testleri `staging.<alan-adı>` üzerinde koşar. Duman testi geçmezse sürüm etiketi açılmaz. Etiket sütununda GitHub'ın `production` ortamı, onayı diğer ekip üyesinin vermesini ister. Göç işi, aynı özetle dağıtım ve 5 dakikalık sağlık denetimi bunu izler. Sağlık denetimi başarısız olursa hat önceki imaj özetini kendiliğinden yeniden başlatır. Genişlet-daralt kuralı sayesinde eski imaj yeni şemayla çalışır.

![PR'de yedi paralel kalite denetimi, main'de imaj itme, staging dağıtımı ve duman testi, etikette onaylı üretim dağıtımı ve otomatik geri dönüş](mimari/sekiller/A14.svg)

Şekil 14. CI/CD hattı ve kalite kapıları

Aşağıdaki alıntı, güvenlik işinin bir aksiyonu tam commit SHA'sıyla nasıl çağırdığını gösterir. Örnekteki SHA yer tutucudur. Gerçek değer ilk iş akışı kaydında yazılır ve sonraki güncellemeleri Dependabot önerir. Yorumdaki sürüm yalnız okuru bilgilendirir. İş, varsayılan olarak yalnız okuma yetkisiyle çalışır.

```yaml
jobs:
  security:
    runs-on: ubuntu-24.04
    permissions: {contents: read}
    steps:
      - uses: actions/checkout@<40-haneli-commit-sha>        # v5
      - uses: aquasecurity/trivy-action@<40-haneli-commit-sha> # v0.36.0
        with:
          scan-type: fs
          severity: HIGH,CRITICAL
          ignore-unfixed: true
          exit-code: "1"
      - run: uv run pip-audit --strict
      - run: pnpm audit --audit-level high
```

### 11.4 Geliştirme araçları

Tablo 6, geliştirme sürecinde kullanılan araçları amaçları, sürüm ilkeleri ve lisanslarıyla listeler. Sürüm ilkesi sütunu, aracın sürümünün nerede sabitlendiğini söyler. Örneğin uv'nin sürümü hem CI iş akışında hem Dockerfile'da aynı değerle yazılır. Böylece yerelde ve CI'da aynı kilit dosyası çözümü elde edilir.

Tablo 6. Geliştirme araçları

| Araç | Amaç | Sürüm ilkesi | Lisans |
| --- | --- | --- | --- |
| Git, GitHub | Sürüm kontrolü, PR, CODEOWNERS | Barındırılan hizmet | GPL-2.0 / hizmet |
| GitHub Projects | IS-00–IS-08 iş panosu | Barındırılan hizmet | Hizmet |
| GitHub Actions, GHCR | CI/CD, imaj kaydı | Aksiyonlar tam SHA ile | Hizmet |
| uv 0.13 | Python paket ve ortam yönetimi | CI ve Dockerfile'da sabit, `uv.lock` | MIT / Apache-2.0 |
| ruff 0.17 | Python lint ve biçim | `uv.lock` | MIT |
| mypy 2.4 | Python tip denetimi (kapı) | `uv.lock` | MIT |
| ty (beta) | Hızlı tip denetimi, yalnız bilgi | Kapı değil | MIT |
| import-linter | Katman bağımlılık kuralı | `uv.lock` | BSD-2-Clause |
| pytest, Hypothesis | Birim ve bütünleşme testi | `uv.lock` | MIT / MPL-2.0 |
| Node 26 LTS, pnpm 12 | Web çalışma zamanı ve paketler | `packageManager`, `pnpm-lock.yaml` | MIT |
| TypeScript 6.0, typescript-eslint | Web tip ve lint denetimi | `pnpm-lock.yaml` | Apache-2.0 / MIT |
| Vitest 5 | Web birim testi | `pnpm-lock.yaml` | MIT |
| Playwright 1.65 | Uçtan uca ve duman testi | `pnpm-lock.yaml`, tarayıcı imajı özetle | Apache-2.0 |
| axe-core 4.14 | Otomatik erişilebilirlik denetimi | `pnpm-lock.yaml` | MPL-2.0 |
| Spectral 6 | Sözleşme lint'i | `pnpm-lock.yaml` | Apache-2.0 |
| oasdiff 1.41 | Kırıcı sözleşme farkı | İkili sürüm CI'da sabit | Apache-2.0 |
| Schemathesis 4 | Çalışan API'yi sözleşmeyle sınama | `uv.lock` | MIT |
| openapi-typescript, openapi-fetch | Web istemci tipleri | `pnpm-lock.yaml` | MIT |
| Alembic 1.20 | Veritabanı göçleri | `uv.lock` | MIT |
| Trivy 0.76, pip-audit, pnpm audit | Açık ve bağımlılık taraması | Aksiyon SHA, ikili özetle doğrulanır | Apache-2.0 / MIT |
| Dependabot | Bağımlılık ve aksiyon güncellemeleri | Haftalık PR | Hizmet |
| SOPS 3.13, age 1.3 | Gizli bilgi şifreleme | İkili sürüm sabit | MPL-2.0 / BSD-3-Clause |
| cosign, git-cliff | İmaj imzası, sürüm notu | İkili sürüm sabit | Apache-2.0 / MIT |
| pre-commit | Commit öncesi denetim | `.pre-commit-config.yaml` | MIT |
| VS Code, Dev Containers, Docker Desktop | Ortak yerel ortam | Kapsayıcı tanımı depoda | MIT / ticari koşul |
| Bruno, DBeaver | API ve veritabanı istemcisi | Yerel kurulum | MIT / Apache-2.0 |

Tablo 6'daki ty, Astral'ın yeni tip denetleyicisidir. Henüz 0.0.x beta sürümündedir ve kararlı bir API sözü vermez. Bu yüzden yalnız bilgi amaçlı çalışır ve kapı mypy'dir. axe-core'un MPL-2.0 lisansı dosya düzeyinde copyleft'tir. Yalnız geliştirme bağımlılığı olduğu için ürün koduna etkisi yoktur. Docker Desktop yalnız yerel geliştirmede ve kendi lisans koşullarıyla kullanılır. Sunucuda Docker Engine çalışır.

### 11.5 Kalite kapıları

Tablo 7, birleştirme ve yayın kapılarını aracı, eşiği ve hangi hatayı engellediğiyle verir. Eşikler ölçülebilirdir ve CI'da otomatik denetlenir. Tek istisna insan incelemesidir. Örneğin göç kapısı, `alembic downgrade` adımı eksik bir göçün main'e girmesini engeller. Böyle bir göç, geri dönüş gerektiğinde üretimde fark edilirdi.

Tablo 7. Kalite kapıları

| Kapı | Araç | Eşik | Engellediği |
| --- | --- | --- | --- |
| Lint | ruff, mypy, eslint, tsc, import-linter | 0 hata | Tip hatası, katman ihlali |
| Birim | pytest, Hypothesis, Vitest | Tüm testler geçer. Alan paketinde satır kapsamı ≥ %90 | Aralık, cent ve eğilim kuralında gerileme |
| Sözleşme | Spectral, oasdiff, Schemathesis | 0 hata, 0 kırıcı fark, 0 şema dışı yanıt | Sözleşmeden sapma (SRV-01) |
| Göç | Alembic, `pg_dump` farkı | İleri–geri–ileri başarılı, şema farkı 0 | Geri alınamayan göç |
| Uçtan uca | Playwright, axe-core | Kritik akışlar Chromium ve WebKit'te geçer. 0 ciddi erişilebilirlik ihlali | Kayıt ve oynatma gerilemesi (NFR-03) |
| Güvenlik | Trivy, pip-audit, pnpm audit | Düzeltmesi olan yüksek ve kritik açık 0 | Bilinen açıklı bağımlılık |
| İmaj | Docker Buildx | Derleme başarılı, root olmayan kullanıcı | Çalışmayan imaj |
| İnceleme | CODEOWNERS | Diğer üyenin onayı | Tek kişinin denetimsiz değişikliği |
| Staging | Playwright `@smoke` | Duman testi geçer | Bozuk sürümün etiketlenmesi |
| Üretim | `/healthz`, duman testi | 5 dakika sağlıklı | Bozuk sürümün yerinde kalması |
| İşlemci sürümü | `eval/` düzeneği | KAB-11–KAB-13 eşikleri | Doğruluğu düşük yöntemin yayını |

Tablo 7'nin son satırı PR kapısı değil, yayın kapısıdır. İşçinin perde yöntemini veya model dosyasını değiştiren bir PR, kapalı set raporu olmadan `processor_version` değerini üretimde değiştiremez. Uçtan uca testler Chromium ve WebKit motorlarında koşar. Edge ve gerçek Safari profilleri KAB-22'de ayrıca elle sınanır.

## 12. Test stratejisi

Şekil 15, testleri sekiz düzeyli bir piramit olarak gösterir. Tabanda çok sayıda hızlı birim testi, tepede az sayıda yavaş ve pahalı insan gözlemi vardır. Her düzeyin sağında araçlar, solunda o düzeyde sınanan kabul kimlikleri yazar. Birim düzeyi bir KAB'ı tek başına kapatmaz. Aralık [startMs, endMs), cent formülü ve eğilim kuralı gibi üst düzeylerin dayandığı kuralları besler. Örneğin 1200 × log₂(392 / 392) = 0 cent sonucu bir Hypothesis özellik testidir. Aynı formül KAB-11'de etiketli setle bir kez daha sınanır.

![Birim testlerinden insan gözlemine uzanan sekiz test düzeyi ve her düzeyde sınanan kabul kimlikleri](mimari/sekiller/A15.svg)

Şekil 15. Test piramidi ve kabul eşlemesi

Bütünleşme testleri gerçek bir PostgreSQL 18 ile çalışır, sahte veritabanı kullanılmaz. Çünkü kira, `SKIP LOCKED` ve kilit sırası davranışı ancak gerçek veritabanında doğru sınanır. Örneğin bir test iki işçiyi aynı işe saldırtır ve yalnız birinin yayımladığını doğrular. Başka bir test, yayın sürerken denemeyi siler ve geç sonucun atıldığını doğrular. Dış dil modeli bütünleşme testlerinde sahte bir `ExplanationProvider` ile değiştirilir. Bu sahte, doğru, yanlış değerli ve ters yönlü yanıtları sırayla verir (KAB-19). Tablo 8, her kabul senaryosunun ana test düzeyini ve aracını verir.

Tablo 8. Kabul senaryoları, test düzeyleri ve araçlar

| Kabul | Test düzeyi | Araç ve kanıt |
| --- | --- | --- |
| KAB-01 | Uçtan uca | Playwright, sahte mikrofon ve izin reddi |
| KAB-02 | Bütünleşme, uçtan uca | pytest ile eşzamanlı tekrar, Playwright ile düşürülen yanıt |
| KAB-03 | Başarım | Gecikme düzeneği, ekran yakalama, profil başına ≥100 olay |
| KAB-04 | İşçi bileşeni | Etiketli WAV, MP3 ve bozuk dosya |
| KAB-05 | İşçi bileşeni | Ton, oktav ve eşleme örnekleri |
| KAB-06 | Uçtan uca, başarım | Playwright ile iki kaynak, oynatma kayması ölçümü |
| KAB-07 | Elle | Açıklama metni ile kesitin çapraz okunması |
| KAB-08 | Uçtan uca | A/B oynatma ve uyumsuzluk ekranları |
| KAB-09 | Bütünleşme | Dört yön ve yetersiz sayı örnekleri |
| KAB-10 | Uçtan uca | Yeniden giriş ve beş durum |
| KAB-11 | İşçi bileşeni | `eval/`, mir_eval, kapalı set |
| KAB-12 | İşçi bileşeni | `eval/`, durak eşleme kodu, hece hızı |
| KAB-13 | İşçi bileşeni | `eval/`, negatif gruplar |
| KAB-14 | Bütünleşme | Kaynak zinciri ve eksik halka örnekleri |
| KAB-15 | Bütünleşme | Yeniden analiz ve işlem anahtarı tekrarı |
| KAB-16 | Sözleşme | Schemathesis, iki hesaplı istek seti |
| KAB-17 | İşletim | Silme, temizlik kaydı ve geri yükleme tatbikatı |
| KAB-18 | Bütünleşme | Kira devri, üst süre, durum dizisi |
| KAB-19 | Bütünleşme | Sahte sağlayıcı, maskelenmiş ağ yükü |
| KAB-20 | Bütünleşme | Kesinti benzetimi, yerel şablon |
| KAB-21 | Uçtan uca | axe-core ve klavye görevleri, ekran okuyucu elle |
| KAB-22 | Elle | Beş tarayıcı profili, sürüm kaydı |
| KAB-23 | İnsan gözlemi | 6 konuşma ve 6 müzik katılımcısı |
| KAB-24 | İşletim | Kurulu şema, tablo sayımı, örnek sorgu |
| KAB-25 | İşletim | Alan adında bağımsız oturum, duman testi |
| KAB-26 | Elle | Üç teslim kaydı ve ilk kod kaydının tarihi |

Tablo 8'deki işçi bileşeni satırları, kapalı setin kabul öncesi açılmaması kuralına bağlıdır ([İş Planı, etiket ve tekrar üretilebilirlik](02-dogrulama-ve-is-plani.md)). Geliştirme sırasında yalnız geliştirme seti çalıştırılır. Kapalı set yalnız bir işlemci sürümünün yayın adayı olduğu anda ve bir kez çalıştırılır. Sonuç `eval/reports/` altında saklanır. Kabul kanıtlarının her biri KAB kimliği, test kaynağı, ortam, beklenen ve gözlenen sonuç ve geçti, kaldı veya çalıştırılmadı durumuyla kaydedilir. Başlangıçta bütün senaryolar “çalıştırılmadı” durumundadır.

## 13. İzlenebilirlik

Tablo 9, yirmi sekiz gereksinimin her birini bu raporun kararına, karşılayan bileşene, kullanılan araca veya kanıta ve kabul senaryosuna bağlar. Tablo iki yönde okunur. Örneğin NFR-02'den başlayan okur MK-04'e ve WavEncoder ile ClipPlayer bileşenlerine, oradan KAB-06'ya ulaşır. Ters yönde Garage'ı değiştirmek isteyen biri MK-10'u arayarak etkilenen satırları bulur: FR-06, VER-03 ve VER-04. Kaynak ihtiyaçlar ve iş kalemleri [Doğrulama ve İş Planı](02-dogrulama-ve-is-plani.md) matrisinde, tasarım kararları ve UML görünümleri [Sistem Tasarım Raporu](03-sistem-tasarimi.md)nda aynı kimliklerle yer alır. Fiziksel şemanın tasarım raporundaki varlık–ilişki görünümleri E03 ve E03b'dir.

Tablo 9. Gereksinim, karar, bileşen, araç ve kabul izi

| Gereksinim | MK | Bileşen | Araç veya kanıt | Kabul |
| --- | --- | --- | --- | --- |
| FR-01 | MK-02, MK-03 | CaptureWorklet, kayıt ekranı | Playwright, sahte mikrofon | KAB-01 |
| FR-02 | MK-04, MK-05, MK-07 | UploadQueue, AttemptService | `idempotency_records`, pytest | KAB-02 |
| FR-03 | MK-03 | PitchWorker, TraceRenderer | pitchy, uPlot, `performance.mark` | KAB-03 |
| FR-04 | MK-09 | ReferenceService, referans hazırlama işi | ffmpeg, RMVPE | KAB-04 |
| FR-05 | MK-09 | İşçi eşleme adımı | İki ankrajlı pasaj eşleme, ton kaydırma | KAB-05 |
| FR-06 | MK-04, MK-10 | ClipService, ClipPlayer | Range okuma, Playwright | KAB-06 |
| FR-07 | MK-16 | ExplanationService | LocalTemplate, şemalı çıktı | KAB-07 |
| FR-08 | MK-05 | ComparisonService | `GET /comparisons` | KAB-08 |
| FR-09 | MK-01, MK-07 | SummaryService, alan paketi | `history_summaries`, Hypothesis | KAB-09 |
| FR-10 | MK-02, MK-15 | Geçmiş sayfası, oturum | TanStack Query, Playwright | KAB-10 |
| OLC-01 | MK-09 | İşçi perde adımı | pYIN, RMVPE, mir_eval | KAB-11 |
| OLC-02 | MK-09 | İşçi konuşma adımı | Silero VAD, hece çekirdeği | KAB-12 |
| OLC-03 | MK-03, MK-09 | İşçi, TraceRenderer | Boşluk nedeni, negatif gruplar | KAB-13 |
| VER-01 | MK-07 | Kanıt zinciri sorgusu | Bileşik yabancı anahtarlar | KAB-14 |
| VER-02 | MK-08, MK-09 | AnalysisService, işçi | `processor_version`, kira belirteci | KAB-15 |
| VER-03 | MK-10, MK-12, MK-15 | Ara katman, ClipService | Çerez, sahiplik denetimi, Schemathesis | KAB-16 |
| VER-04 | MK-08, MK-10, MK-11 | DeletionService, yedek işi | Silme defteri, pgBackRest, restic | KAB-17 |
| SRV-01 | MK-06, MK-08 | Durum ucu, kuyruk | oasdiff, Schemathesis | KAB-18 |
| SRV-02 | MK-16 | AnthropicAdapter | İzin listesi, sahte sağlayıcı | KAB-19 |
| SRV-03 | MK-16, MK-17 | ExplanationProvider portu | 4 s sınır, `explanation_fallback_total` | KAB-20 |
| NFR-01 | MK-03 | Tarayıcı boru hattı | Gecikme düzeneği | KAB-03 |
| NFR-02 | MK-04 | WavEncoder, ClipPlayer | Oynatma kayması ölçümü | KAB-06 |
| NFR-03 | MK-02 | React Aria bileşenleri | axe-core, ekran okuyucu | KAB-21 |
| NFR-04 | MK-02, MK-13 | Tek sayfa uygulama | Beş profil, Playwright | KAB-22 |
| NFR-05 | MK-02 | İnceleme ekranı | Katılımcı görevleri | KAB-23 |
| KST-01 | MK-07 | PostgreSQL 18, 18 tablo | Alembic, örnek sorgu | KAB-24 |
| KST-02 | MK-12, MK-13, MK-14 | Caddy, VPS, alan adı | Uptime Kuma, duman testi | KAB-25 |
| KST-03 | MK-18 | Depo ve teslim kaydı | Bu rapor, teslim makbuzları | KAB-26 |

Tablo 9'da her gereksinimin en az bir kararı ve bir kabulü vardır. Bazı kararlar birçok satırda geçer. MK-09 altı satırda, MK-16 üç satırda yer alır. Bu iki karar değiştiğinde etkilenen kabullerin tamamı yeniden çalıştırılır. Bir gereksinimin kabulü kalırsa önce Tablo 9'daki bileşen ve araç sütunu incelenir, gerekiyorsa karar kaydı yeni bir kimlikle güncellenir.

## 14. Riskler, maliyet ve takvim

### 14.1 Riskler

Tablo 10, mimari ve araç seçimlerinden doğan riskleri erken belirtisi, önlemi ve sahibiyle verir. Sahipler iş planındaki rollerdir. Riskler her hafta GitHub Projects panosundaki risk görünümünde gözden geçirilir. Örneğin Hetzner fiyatları 2026'da iki kez arttı. Bu yüzden barındırma riski, maliyet kaleminin her ay kontrol edilmesiyle izlenir.

Tablo 10. Riskler

| Risk | Belirti | Önlem | Sahip |
| --- | --- | --- | --- |
| pgBackRest'in tek bakımcıya bağlı olması | Sürüm veya güvenlik düzeltmesi durur | WAL-G 3 yedek planı, aylık geri yükleme tatbikatı | Veri geliştiricisi |
| pitchy'nin bakımsız olması | Tarayıcı güncellemesinde hata | Kod depoya alınır, kendi arayüzü arkasında tutulur | Uygulama geliştiricisi |
| Demucs ağırlık lisansı | Ayırma varsayılan yola alınmak istenir | Yalnız değerlendirme adayı, RMVPE varsayılan | Ses ölçümü sorumlusu |
| Garage'da sürümleme ve nesne kilidi yok | Değişmez yedek ihtiyacı doğar | restic yedeği, gerekirse Hetzner Object Storage | Veri geliştiricisi |
| VPS tek arıza noktası | Dış izleyici kesinti bildirir | 4 saatlik dönüş hedefi, compose ile yeni makine | Yayın sorumlusu |
| Hetzner fiyat artışı veya stok sorunu | Aylık fatura yükselir | Taşınabilir compose, aylık bütçe kontrolü | Yayın sorumlusu |
| FastAPI küçük sürümünde kırıcı değişiklik | Yükseltme PR'inde sözleşme testi kırılır | Küçük sürüm sabit, ayrı PR, Schemathesis | Uygulama geliştiricisi |
| Tedarik zinciri saldırısı | Beklenmeyen aksiyon veya imaj değişikliği | SHA sabitleme, cosign, Trivy, Dependabot | Yayın sorumlusu |
| Paylaşımlı vCPU'da yavaşlama | En eski bekleyen işin yaşı artar | CCX23'e geçiş, eşzamanlı iş sınırı | Yayın sorumlusu |
| Perde yöntemi eşiği geçemez | Kapalı sette çalgılı oran %80'in altında | torchcrepe adayı, belirsizlik gösterimi | Ses ölçümü sorumlusu |
| Yurt dışına veri aktarımı | Gerçek kullanıcı kabulü yaklaşır | Aydınlatma metni, dayanağın danışmanla netleşmesi | Rapor sorumlusu |
| Disk şifrelemesi yok | Sağlayıcı tarafında disk erişimi | Yedekler şifreli, LUKS sonraki iyileştirme | Veri geliştiricisi |

### 14.2 Aylık maliyet

Tablo 11, üretim ve staging'in birlikte çalıştığı tek makinenin aylık giderini verir. Fiyatlar KDV hariçtir ve 28 Kasım 2026 tarihli sağlayıcı sayfalarından alınmıştır. Dış açıklama kalemi bir tahmindir. Örnek hesap şudur: ayda 1000 açıklama, açıklama başına yaklaşık 400 girdi ve 120 çıktı belirteci. Opus 5.5'in fiyatı milyon girdi belirteci için 4 ABD doları, milyon çıktı belirteci için 20 ABD dolarıdır. Girdi 1000 × 400 = 400.000 belirteç × $4 / 1.000.000 = $1,60 eder. Çıktı 1000 × 120 = 120.000 belirteç × $20 / 1.000.000 = $2,40 eder. Toplam yaklaşık $4'tır. Düşük effort'ta da modelin düşünme belirteçleri çıktı olarak faturalanır. Gerçek çıktı miktarı pilotta yanıtın `usage` alanından ölçülür ve tablo güncellenir. Dış açıklama varsayılan olarak kapalı olduğu için bu kalem açılana kadar sıfırdır.

Tablo 11. Aylık maliyet tahmini

| Kalem | Hizmet | Tutar |
| --- | --- | --- |
| Sunucu | Hetzner Cloud CPX42, Finlandiya | €59,49 |
| Uzak yedek | Hetzner Storage Box BX11, 1 TB | €3,20 |
| Alan adı | `.app`, yıllık yaklaşık $15 | ≈ $1,25 |
| Dış açıklama | Anthropic API, `claude-opus-5-5`, 1000 açıklama | ≈ $4 |
| Kod, CI ve imaj | GitHub, Actions ve GHCR ücretsiz katmanı | $0 (kota doğrulanmadı) |
| Dış izleyici | Uptime Kuma veya barındırılan ücretsiz izleyici | €0 |
| Toplam | KDV hariç, 28 Kasım 2026 fiyatları | ≈ €62,69 + $5,25 |

Tablo 11'deki sunucu kalemi, birincil IPv4 adresinin ayrı ücretini içermeyebilir. Bu ücret sağlayıcı sayfasından doğrulanamadı ve satın alma anında eklenir. Adanmış CCX23'e geçiş gerekirse sunucu kalemi €73,49 olur. CPX42 ile aylık toplam 70 avronun altındadır; CCX23'e geçilirse yaklaşık 77 avro + kullanım.

### 14.3 Takvim

Şekil 16, uygulama takvimini U0'dan U30'a kadar bir Gantt çizelgesi olarak gösterir. Üst satır, kodlamanın ön koşulu olan IS-00 teslim kaydıdır. Ardından U0'da alan adında çalışan yürüyen iskelet gelir. IS-01 U1–U4, IS-02 U5–U9, IS-03 U10–U14 ve IS-04 U15–U19 günlerinde sırayla ilerler. IS-06 U20–U23 ve IS-05 U20–U24 günlerinde paraleldir, çünkü ikisi de IS-04'ün ortak ölçüm zincirine dayanır. IS-07 U25–U29, IS-08 U30'dadır. Oklar iş planındaki bağımlılıkları, çubuk renkleri rolleri gösterir. U24'teki işaret geri yükleme tatbikatıdır. Şeklin notu, KAB-17'nin yedek temizleme kaydının silmeden yaklaşık 28 gün sonra oluşacağını ve o güne kadar kabulün açık kalacağını hatırlatır.

![U0 yürüyen iskeletten U30 canlı yayına IS-01–IS-08 işlerinin sırası, paralel yürüyen IS-05 ve IS-06 ve U24 geri yükleme tatbikatı](mimari/sekiller/A16.svg)

Şekil 16. Uygulama takvimi: U0–U30

İşler GitHub Projects'te izlenir. Her IS kalemi bir ana iş kaydıdır ve alt kayıtlara bölünür. Kayıtların IS kimliği, KAB kimliği, hedef U günü ve sahip alanları vardır. Pano dört sütundan oluşur: Yapılacak, Sürüyor, İncelemede, Bitti. Bir PR, kaydın kimliğini dal adında (`feat/IS-02-live-trace`) ve açıklamasında taşır, birleşince kayıt kendiliğinden kapanır. Bir KAB senaryosu ancak kanıtı iş planındaki biçimde kaydedildiğinde “Bitti” sütununa geçer. Örneğin IS-02'nin kartı, KAB-03 p95 tablosu, KAB-12 ve KAB-13 raporları eklenmeden kapanmaz.

## 15. Kodlama başlangıç kapısı

Ders yönergesi, üç raporun kodlamadan önce teslim edilmesini ister (KST-03). Bu nedenle ilk uygulama kodu kaydı, Sistem Gereksinimleri Raporu, Sistem Tasarım Raporu ve bu raporun resmî teslim kaydından sonra yapılır. KAB-26 bu sırayı teslim makbuzlarının tarihleriyle ilk uygulama kodu kaydının tarihini karşılaştırarak doğrular. Bu rapora kadar depoya yalnız belgeler, sözleşmeler ve belge üretim araçları girmiştir.

Teslimden sonraki ilk iş U0'daki yürüyen iskelettir. U0, 02 planındaki U1'den önceki iskelet günüdür. İskelet, bütün katmanlardan geçen en ince akıştır ve daha ilk günden canlı alan adında, tam CI/CD hattıyla yayımlanır. Akış şudur. Kullanıcı giriş yapar, 2 saniyelik bir kayıt alır ve kaydeder. Kaydı geçmiş listesinde görür ve kesitini oynatır. Bu akış tarayıcı ses boru hattını, işlem anahtarını, API'yi, PostgreSQL'i, Garage'ı, Caddy'yi, staging ve üretim dağıtımını aynı anda sınar. Canlı iz, analiz ve dış açıklama iskelette yoktur. İskelet çalıştığında sonraki her iş zaten çalışan bir hattın üzerine eklenir. Böylece KST-02'nin canlı teslim riski U30'a bırakılmaz.

İlk haftanın kontrol listesi şöyledir.

1. Üç raporun teslim makbuzunu `docs/` altında kaydet ve KAB-26 kanıtını başlat.
2. Alan adını satın al, A, AAAA ve CAA kayıtlarını yaz.
3. CPX42 makinesini kur. SSH anahtarını, UFW'yi, fail2ban'ı, unattended-upgrades'i ve Hetzner güvenlik duvarını ayarla.
4. Depoda Şekil 12'deki klasörleri, `uv.lock`, `pnpm-lock.yaml` ve `.devcontainer/` tanımını oluştur. Sözleşmeleri `contracts/` altına taşı.
5. Alembic taban göçünü `veri-modeli.sql` dosyasından üret, üç veritabanı rolünü tanımla.
6. Yedi PR denetimini, staging dağıtımını ve onaylı üretim ortamını GitHub Actions'ta kur. Bütün aksiyonları SHA ile sabitle.
7. SOPS ve age anahtarlarını üret, iki ekip üyesinin parola yöneticisine kaydet.
8. pgBackRest, restic ve silme defteri işini kur, ilk yedeği al ve ilk geri yükleme denemesini yap.
9. Yürüyen iskeleti uygula, bağımsız bir tarayıcı oturumunda alan adından dene, KAB-25'in ilk kanıtını kaydet.
10. GitHub Projects panosunda IS-01–IS-08 kayıtlarını aç.

Açık kararlar ve kapanış yolları aşağıdadır. Her biri kapandığında karar kaydına yeni bir paragraf eklenir.

- **Perde yönteminin kesinleşmesi.** Kendi ses için pYIN, referans için RMVPE varsayılandır. İlk pilot geliştirme setinde eşiklere yakın değilse torchcrepe denenir. Karar, kapalı set açılmadan önce IS-02 ve IS-03 sonunda kaydedilir.
- **Kaynak ayırma.** htdemucs yalnız değerlendirmede denenir. Ağırlık lisansı netleşmeden ve KAB-13 negatif gruplarında fayda göstermeden üretim yoluna girmez.
- **Alan adı.** `vocalscope.app` örnek addır. Satın alma anında uygunluk ve fiyat kaydedilir.
- **Sunucu türü.** CPX42 ile başlanır. İlk iki haftanın kuyruk yaşı ölçümleri CCX23 gereğini belirler.
- **Dış açıklama.** Üretimde bayrak `local` başlar. `anthropic` değerine ancak KAB-19 ve KAB-20 staging'de geçtikten ve aydınlatma metni güncellendikten sonra geçilir.
- **Yurt dışına aktarım dayanağı.** Gerçek kullanıcı kabul edilmeden önce danışmanla netleşir. Bu tarihe kadar yalnız ekip ve izinli test katılımcıları kullanılır.
- **Disk şifrelemesi.** LUKS ilk sürümün dışındadır. Ders sonrası bir sürümde yeniden değerlendirilir.
- **Kayıt süresi sınırı.** 10 dakikalık sınır ilk kullanıcı oturumlarından sonra gözden geçirilir.

Bu rapor kabul edildiğinde TK-10'un ertelediği bütün seçimler karara bağlanmış olur. Sonraki kanıtlar ölçülmüş sonuçlardır: gecikme, isabet, doğruluk, geri yükleme ve canlı alan adı. Bunlar uygulama sırasında ilgili KAB kimliklerine işlenir.
