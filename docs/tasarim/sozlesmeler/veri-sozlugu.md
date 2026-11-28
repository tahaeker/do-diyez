# VocalScope veri modeli ve servis kuralları

**Sistem Tasarım Raporu eki · Aşama 3**

[PostgreSQL veri modeli](veri-modeli.sql) 18 ilişkisel tabloyu tanımlar ve PostgreSQL 15 veya üstüne göre yazılmıştır. [OpenAPI sözleşmesi](openapi.yaml) bu ilişkileri kullanan web işlemlerinin girdi ve çıktılarını gösterir. Bu ekteki örnek kimlikler ve ölçüler tasarım örneğidir. Kabul kanıtının çalışan üründe nasıl alınacağı [Sistem Gereksinimleri Raporu](../../02-sistem-gereksinimleri.md) ve [Doğrulama ve İş Planı](../../02-dogrulama-ve-is-plani.md) belgelerinde tanımlanır.

## Tablolar ve ilişkiler

Tablo 1'de PK birincil anahtarı, FK yabancı anahtarı gösterir. Kaynak kimlikleri UUID, zaman aralıkları tam sayı milisaniye, kaydetme ve silme zamanları saat dilimli zaman damgasıdır. Kimlikleri ve nesne anahtarlarını ürün üretir. Rapor ve kabul kanıtı yalnız maskelenmiş kimlikler kullanır.

Tablo 1. Fiziksel tablolar, anahtarlar ve çokluklar

| Tablo | Alanlar ve anahtarlar | İlişki ve kural |
| --- | --- | --- |
| `accounts` | PK `id`, `created_at` | Bir sahip sıfır veya daha çok deneme, özel referans, oturum ve özet oluşturabilir. |
| `sessions` | PK `token_sha256`, FK `owner_id`, `expires_at`, nullable `revoked_at` | Her oturum tek hesaba bağlıdır. İstek sırasında hem süre hem iptal okunur. Çerezdeki opak değer tabloda özetlenmiş biçimde bulunur. |
| `goals` | PK `code`, `label_tr` | Sabit ürün hedeflerinin kataloğu. Hedef her deneme ve her analiz için ayrı ayrı isteğe bağlıdır. Aynı kodu birden çok deneme ve analiz kullanabilir. |
| `reference_sources` | PK `id`, `kind`, nullable FK `owner_id`, `display_label`, `created_at`, nullable `deleted_at` | Hazır `catalog` kaynağı ortak katalogdadır ve sahip alanı boştur. `uploaded` kaynağın tek sahibi vardır. Bir kaynağın bir veya daha çok sürümü olabilir, ilk sürüm kaynakla aynı işlemde açılır. |
| `reference_versions` | PK `id`, FK `reference_id`, `version`, `state`, `object_key`, `media_type`, nullable `duration_ms`, `method_version`, `queued_at`, nullable `error_code`, `lease_token`, `lease_until`, `finished_at` | Kaynak başına sürüm numarası ve nesne anahtarı benzersizdir. Her sürümün özgün sesi ayrı nesnedir. Hazır ve ölçümü yetersiz sürümlerde çözümlenmiş süre bilinir. Kuyruk alanları referans hazırlama işini saklar. |
| `reference_track_segments` | PK (`reference_version_id`, `start_ms`), bileşik FK sürüm ve `duration_ms`, `end_ms`, nullable `reason` ve `frames` | Bir sürüm sıfır veya daha çok iz parçasına sahiptir. Geçerli karelerle neden etiketli boşluk ayrı satırlardadır. |
| `attempts` | PK `id`, FK `owner_id`, nullable FK `goal_code` ve `selected_reference_version_id`, `saved_at`, nullable `deleted_at` | Bir deneme tek sahibe aittir. Kayıt anında seçilen referans isteğe bağlıdır. Referans sonradan silinirse bu bağ proje kopyalarından temizlenir. |
| `attempt_audio` | PK `attempt_id`, bileşik FK deneme ve `owner_id`, `object_key`, `media_type`, `sha256`, `duration_ms` | Her denemenin tam bir özgün sesi vardır. Ertelenmiş ters FK aynı işlemde deneme ve sesi zorunlu kılar. Nesne anahtarı benzersizdir. Aynı ses baytları yeni bilinçli kayıt işleminde ayrı deneme olarak saklanabilir. |
| `analyses` | PK `id`, `owner_id`, `attempt_id`, `version`, nullable FK `goal_code`, nullable `passage_code`, `start_ms`, `end_ms`, `attempt_duration_ms`, `semitones`, `method_version`, `state`, `queued_at`, nullable `lease_token`, `lease_until`, `finished_at`, `error_code` | Bir denemenin sıfır veya daha çok analiz sürümü vardır. Sahip, deneme ve özgün sürenin bileşik FK'sı kaynağı sabitler. Sürüm, giriş ayarlarını ve kendi sesine dayanan işin durumunu tutar. |
| `analysis_reference_inputs` | PK `analysis_id`, `owner_id`, `attempt_id`, `attempt_duration_ms`, `reference_version_id`, `reference_duration_ms`, `attempt_anchor_ms`, `reference_anchor_ms`, `state`, nullable `lease_token`, `lease_until`, `finished_at`, `error_code` | Analiz başına sıfır veya bir referans dalı. Bileşik FK'lar hem deneme analizini hem referans sürümünün süresini sabitler. İki ankraj ayrı saatlerdedir. Dalın iş durumu ayrı izlenir. |
| `analysis_track_segments` | PK (`analysis_id`, `start_ms`), bileşik FK analiz, sahip, deneme ve analiz sınırları, `end_ms`, nullable `reason` ve `frames` | Bir sürümün kendi ses izini zaman sırasıyla saklar. Referans dalı kaldırıldığında kendi ses izi erişilebilir kalır. |
| `evidence_windows` | PK `id`, `owner_id`, `attempt_id`, `analysis_id`, `analysis_start_ms`, `analysis_end_ms`, `start_ms`, `end_ms`, nullable `reference_version_id`, `reference_duration_ms`, `reference_start_ms`, `reference_end_ms` | Analiz birden çok kanıt aralığına sahip olabilir. Deneme aralığı analiz girdisine sığar. Referans alanları dördü birlikte bulunur ya da dördü boştur. Referans varsa bileşik FK analizin sabitlenmiş referans dalına bağlar. |
| `measurements` | PK `id`, `owner_id`, `attempt_id`, `analysis_id`, `window_id`, `code`, `value`, `unit`, nullable `uncertainty_p95` | Bir pencere farklı türlerde birden çok ölçümü destekler. Pencere ve ölçüm türü birlikte benzersizdir. Bileşik FK başka sahibin, denemenin, analizin veya pencerenin eklenmesini engeller. |
| `findings` | PK `id`, `owner_id`, `attempt_id`, `analysis_id`, `window_id`, `measurement_id`, `created_at` | Her bulgu tek ölçümün olgusal ifadesidir. Bir ölçüm sıfır veya bir bulguya dayanak olur. Ölçümün sahibi, denemesi, analiz sürümü ve penceresi hep birlikte eşleşir. Ürün metni yayımlarken ölçüden ve aralıktan üretir. |
| `history_summaries` | PK `id`, FK `owner_id`, `goal_code`, nullable FK `reference_version_id`, `passage_code`, `semitones`, `metric`, `method_version`, `uncertainty_profile_version`, `direction`, `calculated_at` | Sahibin bir karşılaştırma grubu için en çok bir güncel özet vardır. Özet bir yön ve en az üç ayrı denemeden erişilebilir dayanakla yayımlanır. |
| `summary_evidence` | PK (`summary_id`, `attempt_id`), `owner_id`, `finding_id`, `target_distance` | Özet ile bulgu arasındaki ilişki. Bileşik FK özeti ve bulguyu aynı sahibin aynı denemesine bağlar. PK aynı denemenin iki analizinden iki kanıt yazılmasını engeller. |
| `idempotency_records` | PK (`owner_id`, `operation`, `scope_id`, `key`), nullable `request_sha256`, `result_id`, `created_at`, nullable `retired_at` | Bir işlem anahtarının sonucu ve istek özeti. Kayıt ve referans yüklemede kapsam hesaptır, analiz isteğinde denemedir. Sonuç türünü işlem kodu belirler. İlgili kaynak silindiğinde özet boşaltılır, anahtar tekrarın yeni kayıt açmasını engellemek için işaretli kalır. |
| `deletion_tombstones` | PK (`resource_kind`, `resource_id`), FK `owner_id`, `requested_at`, `active_due_at`, `backup_due_at`, nullable `active_erased_at`, `backup_erased_at` | Kaynağın kalıcı silme kararıdır. Kaynağın fiziksel satırı silindikten sonra da tekrar, geç iş ve yedek dönüşü bu kararı kullanır. |

## Zaman ve kanıt bütünlüğü

- Aynı dosyanın aralığı kendi ilk çözümlenmiş örneğinden sayılır. `0 ≤ başlangıç < bitiş ≤ süre`. Bir aralıkta bitiş örneği hariçtir. Kodlayıcı başlangıç dolgusu çözme sırasında düzeltilir. Kesit örnek sınırları tamsayı milisaniye sınırlarıyla tutarlı yuvarlanır. Yarı açık aralık denetimi yeniden ses açılırken de yapılır. `416` HTTP bayt aralığı hatasıdır, geçersiz zaman aralığı `422` alır.
- Deneme ankrajı ve referans ankrajı kendi kaynaklarında bulunan bağımsız pasaj işaretleridir. İlk sürüm yerel pasajı aynı hızda eşler. Örnek ankrajlar 23.900 ve 39.900 ms ise ilk eşleme `t_ref = 39900 + (t_deneme − 23900)` ile aday bölgeyi bulur. Tempo kaymışsa yeni bir bağımsız işaret gerekir veya eşleme yetersiz kalır. Eşleme yerel olayları çakıştıracak şekilde yeniden ayarlanmaz. Referansta 40.000 ms ve denemede 24.220 ms'de gerçekleşen bir geçişin yerel farkı `(24220 − 23900) − (40000 − 39900) = +220 ms` olur. Kendi kesiti `[24000,24800)`, referans kesiti `[40000,40800)` olarak ayrı oynar. Kullanıcı önceki notayı da duymak için analiz aralığındaki seçimin başını 100 ms geriye alabilir. `-2` yarım ses hedef frekansını `2^(−2/12)` ile çarpar. Oynatma özgün kaynak sesini verir.
- `frames` alanı zaman sıralı `{timeMs, hz, unit}` kareleri taşır. Yayım öncesi ürün her karenin parçada bulunduğunu, Hz değerinin pozitif ve sonlu olduğunu, birimin `Hz` olduğunu ve aynı izde parçaların kesişmediğini doğrular. Boşluk kodları `silent` (sessizlik), `instrumental` (yalnız çalgı), `vocal_uncertain` (vokal ayırt edilemiyor) ve eşleme sonucunda `unaligned` (eşlenemedi) olarak gösterilir. Kayıt sürerken canlı iz tarayıcıda çalışır, referans hazırsa önceden alınan hedef eğrisi eşlenebildiği kadar çizilir. Sonradan iki ayrı dinleme denetimi kaynakları ayrı açar.
- Bir ölçümün kodu ve birimi birlikte denetlenir. `pitch_hz` Hz, `pitch_deviation` cent, `transition_delay` ve `pause_duration` ms, `speech_rate` `syllables/s` kullanır. Hedefe göre perde ve zaman farkının işareti korunur. Mesafe hesabında, tanımlı sayısal hedef için mutlak uzaklık kullanılır. Referans gerektiren perde veya geçiş farkı yalnız referans penceresine yazılır. Bu doğrulama ve `ready` durumuna geçiş aynı işlemde gerçekleşir. Kaynağı veya ölçüsü eksik bulgu yayımlanmaz.
- Özet ve A/B için `passage_code` aynı çalışma bölümünü tanımlar. Ürün bu kodu doğrulanmış bölüm seçimine bağlar. Sadece kodların eşitliği seslerin bölümünün eşlendiğini kanıtlamaz. Özet yazım işlemi tüm dayanakların hedef, bölüm, ton, referans sürümü, ölçü türü, yöntem ve belirsizlik profiline uyduğunu yeniden doğrular. Sayısal hedefi olmayan ölçüler tekil incelemede gösterilebilir. Sonuç için doğrulanmış sayısal hedef gerekir. Bir deneme için aynı gruptaki en yeni geçerli analiz sürümünden tek dayanak seçilir. Deneme `saved_at`, eşitlikte `id` sırasıyla dizilir. Komşu iki mesafe arasındaki değişim, ilgili iki `uncertainty_p95` değerinin toplamı içinde kalırsa durağandır. Bu bandı geçen değişimler hedefe yaklaşma (`toward`) veya uzaklaşma (`away`) yönü verir. İki yönde anlamlı değişim varsa `mixed`, hiçbiri yoksa `stable`. Üç ayrı dayanak ve doğrulanmış belirsizlik profili yoksa tekil kanıtlar erişilebilir ve `direction` boş döner.

## Yetkili okuma ve değişmez girişler

API önce oturumu doğrular, sahibi oturumdan alır. Özel kaynak okuması `owner_id` ve silme denetimiyle başlar. FK'lar sahipliği ya da yaşam durumunu tek başına belirlemeyen alanlarda ürün işlemi de sınar. `attempts.selected_reference_version_id`, `analysis_reference_inputs.reference_version_id` ve `history_summaries.reference_version_id` yazılırken sürümün bağlı olduğu kaynak kilit altında okunur. Kaynak hazır katalog örneği veya işlemin sahibine ait etkin yükleme olmalıdır. Analiz referans dalı başlatılırken sürüm hazır olmalıdır. Kaynak-sürüm çifti melodi okumasında beraber doğrulanır. Silinmiş referansa ait anlık görüntü ve sonuçlar aktif okumalardan filtrelenir. Bağımsız kendi ses yolu aynı denemenin sahiplik ve silme durumuyla denetlenir.

Analiz ilk kayıtta çözülen hedefi, deneme aralığını, pasajı, ton farkını, yöntem sürümünü ve varsa referans sürümünü ve ankrajları saklar. Bunlar açık yeni analiz isteğinde yeni satıra yazılır. Tamamlanan ölçüm ve bulgular kendi sürümünde kalır. `GET` çağrıları iş eklemez. Analiz durumu, bulgular ve grafik aralığı aynı analiz kimliğinden okunur. Bir bitmiş dalın durumu ve sonuçları aynı işlemde yayımlanır.

Kayıt sahibi her tarayıcı oynatmasında yeniden doğrulanır. JSON içindeki ses URL'leri API yoludur ve oturum gerektirir. Depo konumu ve imzalı doğrudan URL istemciye verilmez. Özel yanıtlar `Cache-Control: no-store` ile gelir. Oturum kapandığında veya silme kabul edildiğinde ilgili etkin akışlar durdurulur. Medya katmanı her yeni aktarım parçasında yetkiyi ve kaynak yaşam durumunu yeniden denetler. `404` gövdesi kaynak yokken, başka sahibinkini açarken ve silinmiş kaynak için aynıdır.

## Tekrar, kuyruk ve silme

1. **Tekrar anahtarı.** Ses yüklemesinde ürün alınan özgün ses baytlarının SHA-256 özetini ve normalleştirilmiş anlamlı alanları özetler. Multipart sınırı ve dosya adı özetin parçası değildir. Analizde, JSON anahtar sırasından bağımsız doğrulanmış istek alanları özetlenir. Açık `null` hedef ile denemenin hedefini devralan eksik alan farklı anlam taşır. Varsayılan aralık, hedef ve yöntem ilk anahtarın işinde çözülür. Aynı kapsam ve anahtarı alan işlem önce mevcut kaydı kilit altında bulur. Aynı özet ilk kaynak kimliğini ve güncel durumunu verir, farklı özet `409` alır. Silinmiş önceki sonuç `404` alır ve tekrar kaynak yaratmaz.
2. **Yükleme ve işlem sınırı.** Sunucu gelen dosyayı özel geçici alana alır. Denemede biçim, çözme ve süre doğrulamasından sonra dosya benzersiz anahtarlı kalıcı özel depoya yazılır. Deneme, özgün ses satırı ve tekrar kaydı tek veritabanı işleminde kesinleşir. Özel referans yüklemesinde kalıcı ses, kaynak, ilk sürüm, bekleyen iş ve tekrar sonucu aynı görünürlük sınırından geçer. Ses yazıldıktan sonra veritabanı işlemi kesilirse kalıcı bağlantısı bulunmayan nesne geçici anahtar kayıtlarından temizlenir. Temizleme çalışan yükleme tahsisini ve kesinleşmiş nesne bağlantısını kilit altında kontrol eder. Yükleme tamamlandı yanıtı böylece kesik veya yarım bir denemeye işaret etmez.
3. **Sıra ve iş sahipliği.** Kısa yazma işlemleri ilgili sahibi, ardından ilgili deneme ve referans kaynak satırlarını tutarlı kimlik sırasıyla kilitler. Yeni analiz sürümünü bu kilit altında bir artırır. Bekleyen iş satırını çalışan kısa işlemle kiralar. `pending` beklemede, `processing` işleniyor, `ready` hazır, `insufficient` ölçüm yetersiz, `failed` başarısız. Kira bitmişse aynı iş satırı yeni yürütme belirteciyle yeniden alınabilir. Sonuç işlemi kirayı, işlem belirtecini ve canlı kaynaklarını yeniden kontrol eder. Bir işlem süresi dolduğunda veya iş iptal edildiğinde elindeki geç sonucu yayımlayamaz. Zaman aşımı üst sınırı tüketildiğinde son durum `failed` olur. Bağımsız analiz dalı için silinen referansa ihtiyaç duyulmaz.
4. **Anında erişim iptali.** Sahip onayı ve kaynak kilidiyle silme kararı yazılır, kaynak `deleted_at` ile işaretlenir ve etkilenen özet başlıkları aynı işlemde kaldırılır. Silinen kaynağı üreten tekrar kayıtlarında ve silinen denemenin analiz tekrar kayıtlarında `retired_at` işaretlenir, içerik özeti boşaltılır. Bir denemenin silinmesi bütün sonuç ve medya yollarını kapatır. Özel referansın silinmesi kişisel listeden o kaynağı kaldırır, denemenin seçim alanını görünürde boşaltır, referans dalı ve ona dayanan pencereleri yayından çeker. Devam eden kaynak akışları iptal edilir. Bir referans sonucunu yayımlamak veya bir bulguyu açmak için kaynak silinmemiş olmalıdır. Aynı sahibin tekrar silmesi `204` verir. İkinci kullanıcı `404` alır.
5. **Temizleme ve yedek dönüşü.** Silme kararı ve son tarihleri kalıcı tutulur. Ayrı geri yükleme sınırında korunan güncel silme günlüğü kesinleşmiş kararlarla eşzamanlı dayanıklı tutulur. Aktif nesne, geçici çıktı, replikalar ve veritabanı satırları en geç 24 saatte temizlenir. Yedek ve sürümlü kopyalar en geç 30 günde temizlenir. Deneme fiziksel temizliğinde ses ve bağımlıları, referans temizliğinde kaynak sürümleri, referans dalları, karşılaştırma pencereleri ve dayanakları FK'larla kaldırılır. Denemenin özgün sesi, ölçümü ve kendi sesiyle ilgili izler durur. Aktif ve yedek tamamlanma saatleri ayrı kaydedilir. Yedek dönüşü sırasında dış erişim, güncel ve tam karar günlüğü doğrulanıp silmeler ve özet geçersizleştirmeleri yeniden uygulanana kadar kapalı kalır. Sonradan çalışan iş de bu kararları yeniden okur.
6. **Özet yeniden hesaplama.** Silme ve yeni geçerli bulgu yayımı etkilenen grupların önceden hesaplanmış başlığını geçersizleştirir. Geçerli kaynaklar yeni okumada tek sorgu anlık görüntüsünden alınır. Üç karşılaştırılabilir kayıt varsa yön yeniden hesaplanır. Sayı üçten azsa eğilim dönmez, erişilebilir tekil kaynaklar döner. Yazılan önbellek dayanakları yayımlanmadan önce aynı sahip ve kaynak kilidi altında yeniden doğrulanır.

## Kesit ve açıklama sınırı

`GET /attempts/{attemptId}/clip` ya yetkili analiz sürümünün `findingId` değerini ya da `startMs` ve `endMs` ile kullanıcının seçimini alır. Kendi ses aralığı her durumda özgün kayıt süresinde denetlenir. Kullanıcının seçiminde `analysisId` yoksa kendi sesi tek başına açılır. Analiz seçiliyse ve pencere eşlemesi tam aralığı kapsıyorsa eşlenen ikinci kaynak da açılabilir. Sadece kısmen örtüşen bir bulgunun sayısal sonucu bütün seçime taşınmaz. Bir değerin bu seçimde yayımlanması için ölçüm aynı aralıkta bulunmalı, ya da ürün o aralık için saklı karelerden doğrulanabilir bir ölçü hesaplayabilmelidir. Kalıcı bir bulguya bağlanamayan türetme, kalıcı bir ölçüm kimliğiyle sunulmaz ve özet dayanağı olmaz. Eşleme yoksa kendi kesiti yerinde kalır, referans oynatma adresi ve hedef farkı dönmez. `GET /comparisons` sahibin iki farklı denemesinden kendi kesitlerini A ve B sırasıyla verir. Hedefler boş veya uyumsuz olsa da iki kesit dinlenebilir.

Dış açıklama sağlayıcısı etkinse ürün her açıklama türünün izin verilen alanlarından yeni yük kurar. Örneğin nota geçişi için `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}` gönderilebilir. `goalCode`, ölçü alanının adı ve `unit` sabit ürün kataloglarından gelir. Her açıklama türünün gerekli ölçü listesi ayrıdır. Ses, referans içeriği, döküm, kullanıcı girdisi olan metin, dosya adı, zaman aralığı, kişiye veya kayda ait kimlik ya da bağlantı gönderilmez. Dış yanıt, izinli ölçü türü, sayısal değer, birim ve yönle eşleşen yapılandırılmış ifade olarak doğrulanır. Kullanıcıya gösterilen kesit bağlantısını ürün kendisi oluşturur. Hizmet kapalıysa dış istek çıkmaz. Yanıt gecikir, kesilir veya doğrulamadan geçemezse ürün doğrulanmış yerel ölçümle seçili aralıkta olgusal açıklama gösterir. Dayanak yoksa ölçüm yetersiz durumu görünür. Dış çağrı kayıt, oynatma, grafik ve hazır ölçüm yollarından bağımsızdır. Açıklamayı tekrar açmak yeni deneme yaratmaz.

## İndeksler ve dayanak sorgusu

- `attempts_owner_history`, silinmemiş geçmişi sahip ve tarih sırasından alır. `reference_sources_owner_catalog` katalog ve sahip listelerini destekler. `reference_versions` benzersizlik indeksi kaynağın sürümlerini, `analysis_track_segments` ve `reference_track_segments` birincil anahtarları ilgili eksenin zaman sırasını sağlar.
- `evidence_windows_analysis_range` analiz içi aralığı, `findings_analysis` sürümün bulgu listesini arar. `summary_evidence_attempt`, `summaries_reference`, `analysis_references_source` ve `attempts_selected_reference` silme sırasında ilgili özet, referans dalı ve seçili kaydın izini kısa tutar.
- Kuyruk indeksleri bekleyen ve kira süresi dolan kayıtları, silme son tarihi indeksleri tamamlanmamış aktif ve yedek temizliğini bulur. Tekrar kaydının bileşik anahtarı eşzamanlı iki yazının aynı kimliği çoğaltmasını engeller.

KAB-24 için ürün üzerinden kaydedilmiş gerçek bir denemede aşağıdaki sorgu, seçilen bulguyu sahibine ve özgün sesinin aralığına kadar takip eder. Parametre 1 oturumdan çözülen sahip, parametre 2 bulgu kimliğidir. Çıktı ses nesne konumunu içermez. Örnek denemede referans dalı erişilebilirse `220 ms`, 24.000–24.800 ms ve 40.000–40.800 ms beklenir. Silme sonrasında aynı referanslı bulgu satırı dönmez. Kanıt kaydında kimlikler maskelenir.

```sql
SELECT a.owner_id, a.id AS attempt_id, audio.duration_ms,
       n.id AS analysis_id, n.version, n.goal_code, n.semitones,
       f.id AS finding_id, m.code, m.value, m.unit,
       w.start_ms, w.end_ms, w.reference_version_id,
       w.reference_start_ms, w.reference_end_ms
FROM findings f
JOIN measurements m ON (m.id, m.owner_id, m.attempt_id, m.analysis_id, m.window_id)
                     = (f.measurement_id, f.owner_id, f.attempt_id, f.analysis_id, f.window_id)
JOIN evidence_windows w ON (w.id, w.owner_id, w.attempt_id, w.analysis_id)
                         = (m.window_id, m.owner_id, m.attempt_id, m.analysis_id)
JOIN analyses n ON (n.id, n.owner_id, n.attempt_id) = (w.analysis_id, w.owner_id, w.attempt_id)
JOIN attempt_audio audio ON (audio.attempt_id, audio.owner_id) = (n.attempt_id, n.owner_id)
JOIN attempts a ON (a.id, a.owner_id) = (audio.attempt_id, audio.owner_id)
JOIN accounts own ON own.id = a.owner_id
LEFT JOIN analysis_reference_inputs ri ON (ri.analysis_id, ri.reference_version_id)
                                         = (w.analysis_id, w.reference_version_id)
LEFT JOIN reference_versions rv ON rv.id = ri.reference_version_id
LEFT JOIN reference_sources rs ON rs.id = rv.reference_id
WHERE own.id = $1 AND f.id = $2 AND a.deleted_at IS NULL
  AND NOT EXISTS (
      SELECT 1 FROM deletion_tombstones t
      WHERE t.resource_kind = 'attempt' AND t.resource_id = a.id
  )
  AND (
      (w.reference_version_id IS NULL AND n.state = 'ready')
      OR (ri.state = 'ready' AND rs.deleted_at IS NULL
          AND (rs.kind = 'catalog' OR rs.owner_id = own.id)
          AND NOT EXISTS (
              SELECT 1 FROM deletion_tombstones t
              WHERE t.resource_kind = 'reference' AND t.resource_id = rs.id
          ))
  );
```
