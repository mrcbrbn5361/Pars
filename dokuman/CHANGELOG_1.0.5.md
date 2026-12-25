# PARS 1.0.5 Sürüm Notları

**Sürüm tarihi:** 2026-12-15

Kurulum: `pip install pars-turkce-dil==1.0.5`

## Eklenen

- `pars/cekirdek/sozdizimi/`: AST tabanlı gölge parser altyapısı. Mevcut
  tokenizer üzerine konumlu token katmanı (girinti/çıkıntı sentezi), kaynak
  konumlu AST düğümleri, Türkçe hatalı özyinelemeli iniş parser'ı ve
  `parse_ast()` arayüzü. Mevcut çevirici değişmedi.
- `dokuman/AST_MIMARISI.md`: AST katmanlarının, desteklenen sözdiziminin ve
  parser kullanımının belgesi.
- `pars/cekirdek/anlambilim/`: AST üzerinde bağımsız anlambilim katmanı.
  Kapsam ağacı (modül/fonksiyon; bloklar kapsam açmaz), sembol tablosu
  (değişken, fonksiyon, parametre, döngü değişkeni), ad çözümleme ve Türkçe
  konumlu hatalar. `analiz_et(parse_ast(kaynak))` ile kullanılır.
- AST veri yapıları: sözlük (`{}`, `{"a": 1}`), küme (`{1, 2, 3}`) ve demet
  (`()`, `(1,)`, `(1, 2)`) literalleri; anlambilim bunları özyinelemeli
  çözümler (anahtar ve değerler ayrı ayrı).
- `dokuman/ANLAMBILIM_MIMARISI.md`: anlambilim katmanının belgesi.
- `testler/diferansiyel_altyapisi.py` + `testler/test_ast_diferansiyel.py`:
  AST hattı (parser + anlambilim) ile mevcut çevirici/yürütücü arasında
  davranışsal differential test altyapısı (başlangıçta 105 senaryo; havuz
  sonradan 278 senaryoya genişledi, 7 sonuç sınıfı,
  deterministik JSON/Markdown rapor üretimi).
- `dokuman/AST_DIFERANSIYEL_TEST_MIMARISI.md`: karşılaştırma yöntemini ve
  bilinen farklılıkları belgeleyen kılavuz.
- AST modern ifadeler: koşullu ifade (`A eğer C değilse B`), `lambda`
  (0+ parametre, iç içe, kapsam yönetimi), zincirleme atama (`a = b = 1`),
  çoklu/çözümlemeli atama (`x, y = 1, 2`, `[a, b]`, iç içe) ve `yoksa` (elif)
  zinciri; f-dizeleri `FString`/`FStringIfadesi` düğümleriyle ayrıştırılıyor ve
  gömülü ifadeler anlambilim tarafından çözümleniyor.
- Differential havuzu 81 → 278 senaryo (234 MATCH, 1 AST_ONLY, 0 TRANSPILER_ONLY,
  13 RUNTIME_DIFFERENCE, 4 SEMANTIC_DIFFERENCE, 25 ERROR_DIFFERENCE,
  1 NOT_COMPARABLE).
- Aşama 1 tamamlama: AST dilimleme (`Slice`), `geç`/`iddia`/`sil`/`genel`/
  `yerel_değil` deyimleri, içe aktarma (`Import`/`ImportFrom`), zengin fonksiyon
  parametreleri (varsayılan değer, `*args`, `**kwargs`, `/`, `*`, tip
  açıklaması, dönüş tipi) ve f-dizesi hata ayıklama biçimi (`{x=}`);
  anlambilim `genel`/`yerel_değil` bağlarını ve içe aktarılan adları çözümler.
- Yıldız açma (`Starred`/`DoubleStarred`): çağrı argümanlarında `*a`/`**k`,
  liste/demet/küme öğelerinde `*a`; şablon dizesi (`TemplateString`):
  `ş"Merhaba {isim}"` parçaları f-dizesi gibi çözümlenir.
- Aşama 2 dil özellikleri (AST + anlambilim): sınıf tanımları (`ClassDefinition`;
  kalıtım, çoklu kalıtım, sınıf dekoratörü, iç içe sınıf), yapısal kalıp
  eşleştirme (`eşleş/kalıp`; tüm temel kalıplar, koruma, `olarak`, alternatif),
  async/await (`AwaitExpression`, `eşzamansız fonksiyon/for/with`),
  istisna yönetimi (`TryStatement`, `ExceptHandler`, `RaiseStatement`,
  `hariç*`), `genel`/`yerel_değil` bağları, `geç`/`iddia`/`sil`, içe aktarma,
  zengin parametreler, tip parametreleri (`TipParametresi`, `TypeAlias`),
  dilimleme ve f-dizesi `{x=}` biçimi.
- `pars/cekirdek/tipler/`: kademeli tip denetimi altyapısı. Tür modeli
  (`Bilinmeyen`/`Herhangi` ayrımı, temel/koleksiyon/fonksiyon/sınıf/birlik/
  generic/sabit türleri), `uyumlu_mu`/`birlestir`, AST üzerinde tür çıkarımı,
  anotasyon denetimi, fonksiyon/dönüş/argüman denetimi, dallanma birleştirme
  ve Türkçe konumlu tip hataları. Kamu API'si: `tip_analiz_et(kaynak)`.
- Aşama 4: akış duyarlı tip daraltma (`yok`/`türünden_mi`/mantıksal ifadeler/
  erken dönüş/`eşleş` sınıf kalıbı), C3 MRO tabanlı kalıtım uyumluluğu ve
  nitelik çözümlemesi (`InvalidAttribute`), fonksiyon çağrılarında parametre
  adı/arite/`*args`/`**kwargs` denetimi, anotasyonsuz fonksiyonlarda dönüş türü
  çıkarımı, `Literal`/`Self`/`Final`/`ClassVar` anotasyonları.
- Aşama 5: generic örnekleme (fonksiyon ve sınıf çağrılarında TypeVar çıkarımı,
  `NesneTur` tip argümanları, yerine koyma), yapısal `Protocol` uyumluluğu,
  `TypedDict` (`Required`/`NotRequired`, anahtar zorunluluğu ve tür denetimi),
  `@overload` imza seçimi ve `InvalidGenericArgument` kategorisi.
- CLI: `pars --denetle <dosya.pars>` denetim modu (AST + anlambilim + tip
  denetimi; kodu çalıştırmaz, konumlu hata/uyarı raporu ve 0/1 çıkış kodu).
- TypedDict kalıtımı: alanlar temellerden MRO sırasıyla devralınır.
- Aşama 7.1: `GenelTur` sınır/kısıt/varsayılan taşır; tip parametresi tanımları
  AST'den aktarılır, çağrılarda sınır/kısıt ihlali `InvalidGenericArgument`
  olarak raporlanır, bağlanmayan parametrelerde varsayılan uygulanır; generic
  temel sınıf ifadeleri geçici tip kapsamında çözülür (kapsam izolasyonu).
- Aşama 7.2: varyans (`[+T]`/`[-T]`/`[T]`, `Varyans` modeli, generic örnek
  uyumluluğunda yön), generic Protocol (tip argümanlarının üyelere
  yerleştirilmesi, parametre kontravaryansı, dönüş kovaryansı), TypedDict
  `total=False`, `ReadOnly` ve generic TypedDict.
- Aşama 7.3: ParamSpec (`ParamSpecTur`, `Callable[P, R]`, `P.args`/`P.kwargs`),
  TypeVarTuple (`TypeVarTupleTur`, `tuple[*Ts]`/`Unpack[Ts]` variadic yayılım)
  ve gelişmiş generic overload aday çözümleme (bağımsız aday durumu, eşleşme
  puanı, belirsizlik uyarısı).
- Variadic parametreler: `*degerler: *Ts` ve `**kwargs: P.kwargs` anotasyonları;
  boş/tek/çok elemanlı demetlerde TypeVarTuple yayılımı
  (`paketle(1, "a", doğru)` → `demet[tam sayı, metin, mantıksal]`);
  `Generic[*Ts]` başlığında TypeVarTuple/ParamSpec üretimi.
- Differential tip analizi aşaması (`TYPE_MATCH`, `TYPE_DIFFERENCE`,
  `TYPE_ERROR_DIFFERENCE`, `TYPE_NOT_COMPARABLE`; 21 senaryo) ve CI'da
  `pars --denetle` kalite kapısı (temiz örnek başarı, hatalı örnek başarısızlık).
- Anotasyonlu atama (`x: tam_sayı = 1`) AST'de destekleniyor.
- `dokuman/TIP_SISTEMI_MIMARISI.md`, `dokuman/TIP_CIKARIMI.md`,
  `dokuman/TIP_HATALARI.md`: tip sistemi belgeleri.
- AST dekoratör desteği (`Decorator`, `FunctionDefinition.dekoratorler`) ve
  anahtar sözcüklü çağrı argümanları (`KeywordArgument`): çoklu dekoratör
  kaynak sırasıyla korunur, dekoratör ifadeleri dış kapsamda çözümlenir;
  çalışma zamanı dekoratör uygulaması yapılmaz.
- AST üreteç ifadeleri (`YieldExpression`, `YieldFromExpression`):
  `ver [ifade]`, `ver içinden`, `verden`; Python gramerine uygun bağlam
  kuralları (deyim, atama sağ tarafı, parantez). Anlambilim `ver` içeren
  fonksiyonu `uretec` olarak sınıflandırır; iç içe fonksiyonlar ayrı
  değerlendirilir ve üreteç değeri normal ad çözümlemesinden geçer. Üreteç
  çalışma zamanı davranışı bu dilimde uygulanmaz.
- AST `ile` (with) bağlam yöneticisi (`WithStatement`/`WithItem`): tek/çoklu
  bağlam yöneticisi, `olarak` hedefi (değişken, demet, liste), parantezli
  liste, iç içe bloklar ve çok satırlı kullanım; hedef anlambilimde tanımlanır.
- AST walrus operatörü (`NamedExpression`): bağlama duyarlı kullanım
  (`(x := 1)`, `eğer x := f():`, çağrı argümanı, liste/sözlük/küme öğesi,
  indeks, lambda gövdesi ve f-dizesi); üst düzey ifade deyiminde ve atamanın
  sağ tarafında parantez zorunlu. Hedef yalnızca değişken olabilir; anlambilim
  walrus hedefini bulunduğu kapsamda tanımlar.
- `parsc/`: sözlük (`{"a": 1}`, `{}`, anahtarla indeksleme, yineleme) ve küme
  (`{1, 2, 3}`, `.ekle`, yineleme) desteği; `uzunluk` her ikisinde çalışır.
- `testler/test_diferansiyel.py`: Python arka ucu ile parsc native motorunun
  aynı programda aynı çıktıyı/çıkış kodunu verdiğini denetleyen differential
  test altyapısı (13 ortak alt küme programı).
- `pars güncelle [--kontrol-et]`: PARS'ın kendisini PyPI (`pars-turkce-dil`)
  üzerinden güncelleme; yalnızca HTTPS kullanılır, editable kurulumda otomatik
  yükseltme atlanır. `parskur güncelle` (PARS paketleri) ile ayrımı yardım
  metninde açıklanır.
- `PARS_GUNCELLEME_KONTROLU=1` ortam değişkeni açıkken `pars --sürüm` çıktısına
  yeni sürüm bildirimi eklenir.
- `testler/test_guncelleme.py`: güncelleme komutu, sürüm karşılaştırma ve
  bildirim davranışı için 50 test.
- `pars/cekirdek/kodlama.py`: ortak UTF-8 kodlama yardımcısı
  (`ortami_utf8_yap()`; stdin strict, stdout/stderr replace) tüm giriş
  noktalarında devreye alınır.
- `testler/test_kodlama.py` ve `testler/test_surum.py`: UTF-8 davranışı ve sürüm
  tutarlılığı (1.0.5 eşitlemesi; VS Code `package.json` ile uyum) testleri.

## Düzeltilen

- `pars/cekirdek/ice_aktarma.py`: yerel bir `.pars` dosyası (ör. `metin.pars`),
  gerçek Python paketlerinin alt modüllerini (`pars.standart.metin`) ele
  geçirip programı ikinci kez yürütebiliyordu; alt modül araması artık yalnızca
  PARS paketleri içinde yapılıyor.
- `pars/cekirdek/yurutucu.py`: `STANDART_MODULLER` 28 → 34 giriş; eksik altı
  modül (`ikili_arama`, `islemci`, `karmasik`, `kesir`, `oncelikli_kuyruk`,
  `ondalik`) Türkçe ad alanına kaydedildi. `karmasik` artık hem `complex`
  dönüştürücüsü hem standart modül olarak erişilebilir.
- UTF-8 temeli: `aç()` metin modunda varsayılan olarak UTF-8 kullanır;
  `.gitattributes` satır sonlarını `lf` olarak sabitler.
- `parsc`: `uzunluk()` metin uzunluğunu kod noktası sayarak ölçer
  (`uzunluk("şğİı")` = 4); lexer geçersiz UTF-8 dizisini reddeder.
