# Değişiklik Günlüğü

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/) biçimini izler.
Sürüm politikası: [`dokuman/SURUM_POLITIKASI.md`](dokuman/SURUM_POLITIKASI.md)

## [1.0.8] - 2027-01-02

### Eklenen

- `bölüm_kalan(sayı, bölen)`, Python `divmod` ile aynı bölüm ve kalan demetini döndürür.
- `ön_eki_kaldır` ve `son_eki_kaldır` çağrıları, Python `removeprefix` ve
  `removesuffix` işlemlerine erişir. Nesnenin kendi Türkçe metodu varsa o çağrılır.
- Etkileşimli konsol, dosya çalıştırma yoluyla aynı Türkçe metot köprüsünü kullanır.
- Sürüm denetimi, çekirdek ve VS Code uzantısıyla birlikte otopilot kayıtlarını da doğrular.

### Değişen

- Astro ana sayfası, dil kaynaklarına ve son sürümlere doğrudan erişim sunan yeni düzene geçti.

## [1.0.7] - 2026-12-25

> **Sürüm türü:** Uyumluluk doğrulama ve test sürümü; yeni dil özelliği
> eklenmedi. `pars/__init__.py` sürümü **1.0.7**'dir. Ayrıntılı sürüm notu:
> [`dokuman/CHANGELOG_1.0.7.md`](dokuman/CHANGELOG_1.0.7.md).

### Eklenen

- `testler/test_python_uyumluluk.py`: Python 3.10–3.15 uyumluluk test seti —
  sürüm aralığı ve `requires-python` denetimi; PEP 654 (`hariç*` → `except*`,
  çalışma zamanı 3.11+), PEP 695 (`fonksiyon f[T]`, `tip Sayi = int` AST ve
  çalışma zamanı 3.12+), PEP 750 (`ş"..."` → `t"..."`, çalışma zamanı 3.14+,
  öncesi derleme `SyntaxError`), PEP 758 (`hariç A, B:` → `except A, B:`;
  parantezli biçim her sürümde, parantezsiz çalışma zamanı 3.14+) ve PEP 810
  (`tembel içe_aktar` → `lazy import`, çalışma zamanı 3.15+) testleri; Türkçe
  harf dönüşümleri, 58 harflik alfabe, NFC/NFD normalizasyonu, kimlik
  doğrulama, anahtar kelime çevirisi, Türkçe dosya adı/yorum denetimi, Türkçe
  hata mesajı ve satır sonu determinizmi testleri. Çeviri/AST testleri her
  Python sürümünde, çalışma zamanı testleri yalnızca ilgili sürümde koşar;
  önceki sürümlerde `pytest.skip` ile atlanır.
- `dokuman/PARS_1.0.7_UYARLAMA_PLANI.md`: Python 3.10–3.15 çalışma zamanı
  hedefi, doğru PEP 654/695/750/758/810 tanımları, sürüm tablosu, test ve
  doğrulama stratejisi ile risk planı.
- Ayrı sürüm notu dosyaları: `dokuman/CHANGELOG_1.0.0.md` …
  `dokuman/CHANGELOG_1.0.7.md`.

### Değişen

- `pars/__init__.py` `__version__` **1.0.7**'ye yükseltildi.
- `vscode-uzantisi/package.json` sürümü **1.0.7**'ye eşitlendi;
  `.autopilot/VERSION.json`, `STATE.json` ve `ROADMAP.json` sürüm alanları
  mevcut **1.0.7**, hedef/sonraki **1.0.8** (9-devri) olarak güncellendi.
- Sürüm notları tek kaynağı kök `CHANGELOG.md` olarak korundu; hatalı
  birleşik `dokuman/CHANGELOG_RELEASE.md` ve ikinci kopya
  `dokuman/CHANGELOG.md` kaldırıldı.
- Web sitesi sürüm etiketleri **1.0.7**'ye, standart kütüphane sayısı **35**
  modüle güncellendi; `hakkinda.md` sürüm geçmişine 1.0.0, 1.0.6 ve 1.0.7
  eklendi.

### Bilinen sınırlar

- 1.0.7'de yeni dil özelliği veya çalışma zamanı değişikliği yoktur; 1.0.6'da
  eklenen sürüme bağlı sözdiziminin (`hariç*`, `fonksiyon f[T]`, `ş"..."`,
  `hariç A, B:`, `tembel içe_aktar`) çalışma zamanı ilgili Python sürümüne
  bağlıdır; `tip Sayi = int` yalnız AST/`pars --denetle` katmanındadır.
- Uyumluluk testleri PARS çeviricisinin her PEP biçimini tüm Python
  sürümlerinde çalıştırdığını garanti etmez; CI matrisi sistem Python
  3.10–3.15 üzerinde koşar, Python 3.0–3.9 ortamları ayrıca doğrulanmalıdır.

## [1.0.6] - 2026-12-25

> **Sürüm durumu:** 1.0.6 kararlı sürüm hazırlığı tamamlandı;
> `pars/__init__.py`, `vscode-uzantisi/package.json`, `.autopilot/VERSION.json`
> ve `STATE`/`ROADMAP` sürüm alanları **1.0.6**'yı gösterir; bir sonraki hedef
> sürüm **1.0.7**'dir (9-devri). `21.1` sürüm geçişi tamamlandı; `21.2`,
> `22.1`, `22.2` yayın adımı bekliyor. Etiket/yayın adımı (`v1.0.6` etiketi,
> PyPI, GitHub Release ve GitHub Pages) kullanıcının açık yayın yetkisiyle
> `dokuman/PARS_SURUM_POLITIKASI.md` prosedürüne göre yürütülür. Ayrıntılı
> durum: [`dokuman/PARS_MEVCUT_DURUM.md`](dokuman/PARS_MEVCUT_DURUM.md);
> uyarlama planı:
> [`dokuman/PARS_1.0.6_UYARLAMA_PLANI.md`](dokuman/PARS_1.0.6_UYARLAMA_PLANI.md).

### Eklenen

- `pars/cekirdek/turkce.py`: Türkçe alfabe ve Unicode yardımcıları —
  29 küçük + 29 büyük Türk harfi (`KUCUK_HARFLER`, `BUYUK_HARFLER`,
  `HARFLER` = 58 karakter), `kucuk_harf`/`küçük_harf` (`I→ı`, `İ→i`),
  `buyuk_harf`/`büyük_harf` (`i→İ`, `ı→I`), `baslik_harf`/`başlık_harf`,
  `kimlik_dogrula`, `python_kimlik_dogrula`, `nfc`, `nfd`,
  `nfc_olmayanlar`, `normalizasyon_cekismeleri`.
- `pars/standart/turkce.py`: **35. standart modül** `türkçe` / `turkce`
  (`pars.standart.__all__` içinde `turkce`, `STANDART_MODULLER` içinde
  `türkçe`); `pars/standart/__init__.py` ve `pars/cekirdek/yurutucu.py`
  kayıtları. Modülde noktalı çağrılar için köprü takma adları:
  `lower = kucuk_harf`, `upper = buyuk_harf`; böylece
  `türkçe.küçük_harf("İSTANBUL")` → `istanbul`,
  `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`,
  `türkçe.upper("i")` → `İ` çalışır.
- `pars/cekirdek/tokenizer.py`: birleşik işaret blokları (`U+0300–U+036F`,
  `U+1AB0–U+1AFF`, `U+1DC0–U+1DFF`, `U+20D0–U+20FF`, `U+FE20–U+FE2F`)
  tanımlayıcı devamı olarak kabul edilir; çekirdek `kimlik_dogrula` bunları
  reddeder.
- `pars/cekirdek/esleme.py`: `PARS_BUILTINS` içine 10 yeni Türkçe/Unicode ad
  (5 çift) eklendi (toplam **125**): `küçük_harf`/`kucuk_harf`,
  `büyük_harf`/`buyuk_harf`, `başlık_harf`/`baslik_harf`,
  `kimlik_doğrula`/`kimlik_dogrula`,
  `python_kimlik_doğrula`/`python_kimlik_dogrula`. `METOT_ESLEME`
  21 → **25** kayıt: `büyük_harf`→`upper`, `küçük_harf`→`lower`,
  `sil`→`remove`, `güncelle`→`update`.
- `pars/cekirdek/ceviri.py`: `ekle`, `sil`, `güncelle` metot çağrıları için
  çalışma zamanı köprüsü istisnası (`_KOPRU_ILE_COZULEN_METOTLAR`);
  `fonksiyon sil(...)` / `def sil(...)` tanımlarında `sil` adının korunması;
  ayrıca `tembel içe_aktar` → `lazy import`, `ş"..."`/`Ş"..."` → `t"..."`,
  `verden` → `yield from`, `hariç*` → `except*` ve `hariç A, B:` →
  `except A, B:` çevirileri.
- Python 3.11+ `hariç*` (PEP 654), Python 3.12+ `fonksiyon f[T]` (PEP 695),
  Python 3.14+ `ş"..."`/`Ş"..."` (PEP 750) ve `hariç A, B:` (PEP 758),
  Python 3.15+ `tembel içe_aktar` (PEP 810) için çeviri + AST/analiz
  desteği ve sürüme duyarlı testler; `tip Sayi = int` (PEP 695 type) yalnız
  AST/`pars --denetle` katmanında desteklenir (çalışma zamanı çevirisi
  yoktur).
- Otopilot altyapısı (`tools/pars_autopilot/`): `versioning.py` (9-devri
  sürüm motoru), `state.py` (atomik JSON yazımı, kilit, görev durumları,
  ilerleme kaydı), `inventory.py` (canlı çalışma zamanı envanteri),
  `cpython_tarayici.py` (CPython 3.0–3.15 kaynak tarayıcısı), `cli.py`
  (`durum`, `sonraki`, `gorev`, `envanter`, `katalog`, `surum`, `ilerleme`,
  `kontrol`, `kilidi-ac` komutları), `veriler/python_surumleri.json`
  (16 sürüm / **91** öne çıkan özellik) ve `veriler/pypi_kategorileri.json`
  (15 kategori / 75 paket).
- `.autopilot/` kalıcı durum deposu: `STATE.json`, `ROADMAP.json`
  (23 aşama / 54 görev; her aşamada `hedef_surum` ve üst düzeyde
  `surum_dagitimi`), `INVENTORY.json`, `PROGRESS.json`,
  `FAILURES.json`, `VERSION.json`, `LOCK.json`, `PYTHON_KATALOGU.json`.
  `surum_dagitimi`: 1.0.6 → Aşama 0,1,2,21,22; 1.0.7 → 3,4; 1.0.8 → 5,6;
  1.0.9 → 7,8,9,10; 1.1.0 → 11,12,13; 1.1.1 → 14,15,16; 1.1.2 → 17,18;
  1.1.3 → 19,20.
- CPython 3.0–3.15 kaynak tabanlı API kataloğu: 16 final arşiv
  (3.0.1 … 3.15.3; toplam 367.950.866 bayt), **13.384** benzersiz kimlik,
  3.15'te **10.975** mevcut, **2.409** kaldırılmış; kategori bazlı sayımlar,
  sürüm maskeleri, `yeni_eklenenler_surume_gore`, 37 taranamayan kayıt,
  5 hariç modül (`__future__`, `__main__`, `_dummy_thread`, `_thread`,
  `_tkinter`) ve 3.15 `builtins` **73** doğrulaması (yalnız
  `Doc/builtins/functions.rst` özet tablosu tanımıyla eşleşir).
- PyPI canlı depo sayıları anlık görüntüsü (2026-12-24T17:37:30Z):
  979.172 proje / 10.650.254 release / 24.146.212 dosya. Bu sayılar depo
  genelidir; 3.0–3.15 uyumlu paket sayısı değildir ve Python özellik
  toplamına eklenemez.
- `python_surumleri.json` 16 sürüm / **91** özellik (PEP 695 `type` ayrı
  `kismi` girdi): `destekleniyor` **13**, `kismi` **20**, `uyumluluk`
  **41**, `planlandi` **17**. Güncellenen durumlar: PEP 654 `destekleniyor`,
  PEP 695 tür parametreleri `destekleniyor`, PEP 695 `type` `kismi`,
  PEP 750 `destekleniyor`, PEP 758 `kismi`, PEP 810 `kismi`.
- 1.0.6 uyarlama planı ve belge seti: `dokuman/PARS_1.0.6_UYARLAMA_PLANI.md`,
  `dokuman/PARS_OTOPILOT.md`, `dokuman/PARS_YOL_HARITASI.md`,
  `dokuman/PARS_MEVCUT_DURUM.md`, `dokuman/PYTHON_UYUMLULUK.md`,
  `dokuman/PARS_SURUM_POLITIKASI.md`, `dokuman/TURKCE_DIL_STANDARDI.md`,
  `dokuman/TURKCE_API.md`, `dokuman/PARS_STANDART_KUTUPHANE.md`,
  `dokuman/PARS_SOZDIZIMI.md`, `dokuman/PARS_PAKET_YONETICISI.md`,
  `dokuman/PYTHON_SOZDIZIMI_KAPSAMI.md`, `dokuman/README.md`,
  `dokuman/DEGISIKLIK_GUNLUGU.md` ve güncellenen
  `dokuman/BUILTIN_FONKSIYONLAR.md`, `dokuman/SOZDIZIMI_REHBERI.md`,
  `dokuman/STANDART_KUTUPHANE.md` ile bu dosya.
- Testler: `testler/test_turkce_dil.py`, `testler/test_pars_autopilot.py`
  (**91 → 97 test**; state regresyon testleri: bozuk/eksik/`None` kilit
  zamanı devralma, taze kilit reddi, ASAMA-0 `in_progress` `aktif_asama`
  korunması), `testler/test_cpython_tarayici.py`,
  `testler/test_standart_duman.py` (35 standart modül duman testi);
  `testler/test_surum.py` 1.0.6 sürüm eşlemesini doğruladı geçti.
  `.github/workflows/otopilot.yml` eklendi (kontrol + yalnızca durum PR'ı;
  etiket/Release/PyPI yok).
- Nihai tam koşu (1.0.6, 25 Aralık 2026 ~09:30 UTC): **2115 passed,
  3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**, 0 başarısız;
  `flake8`, `mypy` ve `pars --denetle` temiz. Atlanan 3 test Python 3.12'de
  sürüme duyarlı PEP 750 `ş"..."`, PEP 758 `hariç A, B:` ve PEP 810
  `tembel içe_aktar` çalışma zamanı testleridir. Nihai ilerleme kaydı
  `.autopilot/PROGRESS.json` içindeki **`2026-12-24-02`** kaydıdır
  (`toplam: 2118`, `basarili: 2115`, `basarisiz: 0`, `lint: temiz`,
  `mypy: temiz`); `PROGRESS.json` kayıtları `2026-12-24-01` ve
  `2026-12-24-02` olmak üzere **2 kayıttır**. CI matrisi sistem Python
  3.10–3.15 üzerinde çalışır (`.github/workflows/test.yml`).

### Düzeltilen / Değişen

- `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` noktalı modül çağrıları
  düzeltildi (commit `ed7f87c`): `pars/standart/turkce.py` içine
  `lower = kucuk_harf` ve `upper = buyuk_harf` köprü takma adları eklendi;
  çevirici `türkçe.küçük_harf(...)` çağrısını `türkçe.lower(...)` olarak
  çevirse de doğru Türkçe sonucu döner. Metin metotlarında
  `"I".küçük_harf()` → `i` (Python `lower()` davranışı) korunur.
- `tools/pars_autopilot/state.py`: `_state_guncelle` içindeki `ASAMA-0`
  sentinel hatası düzeltildi (`aktif_asama` artık ilk `pending`/`in_progress`
  aşamayı doğru bulur; hiç yoksa `ASAMA-0`'a düşer). `kilit_al` bozuk/geçersiz
  zaman damgalı kilidi bayat kilit sayıp devralır.
- `testler/test_guncelleme.py`: ilk 1.0.6 koşusunda kırılan sabit
  `1.0.5→1.0.6` sürüm beklentileri sürümden bağımsız hâle getirildi
  (`GUNCEL_SURUM = pars.__version__`, `YENI_SURUM = major+1.0.0`).
- Sürüm geçişi: `pars/__init__.py` `__version__` **1.0.6**, VS Code
  `package.json` **1.0.6**, `.autopilot/VERSION.json` mevcut **1.0.6** /
  sonraki **1.0.7** / hedef **1.0.7**; `STATE`/`ROADMAP` `mevcut_surum`
  **1.0.6**, `hedef_surum` **1.0.7**; bir sonraki hedef 9-devri ile
  **1.0.7**.
- Görev kayıtları: `0.1`, `0.2`, `1.1`–`1.9`, `2.1`–`2.6` ve `21.1`
  **`passed`** (**18 görev**); **36 görev `pending`**; `siradaki_gorev`
  **`3.1`**; `21.2`/`22.1`/`22.2` yayın adımı bekliyor. `PROGRESS.json` özeti
  `tamamlanan_gorev: 18/54`, `gecen_gorev: 18` (18 passed / 36 pending).
- `ROADMAP.json` 23 aşamanın tamamına `hedef_surum` aldı ve üst düzey
  `surum_dagitimi` eklendi; Aşama 3–20 sırasıyla 1.0.7–1.1.3 sürümlerine
  dağıtıldı.
- Belge düzeltmeleri: `PARS_SOZDIZIMI.md` içindeki `ş`/`Ş` satırı şablon
  dizesi öneki (`ş"..."` → `t"..."`) olarak düzeltildi; NFC/NFD örnekleri
  `s\u0327`/`ş` gibi gerçekten NFD olan yazımlarla güncellendi; standart
  modül sayısı **35**, görev sayısı **54**, özellik sayısı **91**, CPython
  kataloğu **13.384 / 10.975 / 2.409** sayılarıyla belgelendi.

### Bilinen sınırlar

- `değişken`, `işlev`, `döngü` anahtar kelimeleri 1.0.6'da yoktur ve
  1.0.6 kapsamına alınmamıştır; `yaz` = `print`, `yazdır` = `repr` ayrımı
  değişmez.
- `hariç*` (3.11+), `fonksiyon f[T]` (3.12+), `ş"..."` (3.14+),
  `tembel içe_aktar` (3.15+) ve `hariç A, B:` (3.14+) çeviri/AST ve
  sürüme duyarlı testlerle desteklenir; çalışma zamanı ilgili Python
  sürümüne bağlıdır (Python 3.12'de 3 test skip). `tip Sayi = int` yalnız
  AST/denetim katmanındadır; çalışma zamanı çevirisi yoktur.
- `parse_ast` sınırları: PEP 758 parantezsiz çoklu `hariç` biçimini ve
  PEP 810 `tembel içe_aktar` biçimini henüz ayrıştırmaz; `ş"..."` önekini
  ayrıştırır, Python `t"..."` biçimini henüz ayrıştırmaz. Parantezli
  `hariç (A, B):` her sürümde geçerlidir.
- `python_surumleri.json` içindeki 91 özellikten 17'si `planlandi`, 20'si
  `kismi` durumundadır; "planlandı" maddeleri hayata geçirilmiş sayılmaz.
- `frozendict` ve `sentinel` için Türkçe yerleşik adlar 1.0.8 builtins
  dalgasına; 3.0–3.15 standart kütüphane API'lerinin toplu Türkçeleştirmesi
  1.1.x sürüm dalgalarına planlandı
  ([`dokuman/PARS_1.0.6_UYARLAMA_PLANI.md`](dokuman/PARS_1.0.6_UYARLAMA_PLANI.md)).
- Yayın/CI: sistem Python 3.10–3.15 matrisi, `%84` kapsam eşiği; nihai tam
  koşu **2115 passed, 3 skipped, 3 warnings (2118 toplam), 189.36 sn** ve
  `PROGRESS.json` `2026-12-24-02` kaydıyla kayıtlıdır. `21.2`/`22.1`/`22.2`
  yayın adımı bekliyor; etiket/yayın (`v1.0.6`) kullanıcının açık yayın
  yetkisiyle prosedüre göre yapılır.

## [1.0.5] - 2026-12-15

### Eklenen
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

### Düzeltilen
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

## [1.0.4] - 2026-12-13

### Eklenen
- `parsc/`: Saf C11 bağımsız derleyici çekirdeği (lexer → parser/AST → codegen → CLI).
  - Fonksiyonlar (`fonksiyon`/`döndür`), metin ve liste değerleri, liste metotları (`.ekle`) ve `uzunluk`.
  - Döngüler (`iken`, `için ... içinde`, `aralık`), `kır`/`kes` ve `devam_et`/`devam`.
  - Mantıksal işleçler (`ve`, `veya`, `değil`), karşılaştırmalar ve Türkçe hata mesajları.
- `pars derle <dosya.pars> --native [-o çıktı]`: parsc ile C11 üretip yerel C derleyicisiyle
  (Windows'ta WSL `pars-ubuntu` içindeki `gcc`) ikili oluşturur.
- `dokuman/PARSC_C11_DERLEYICI.md`: parsc mimarisi, desteklenen sözdizimi ve native derleme kılavuzu.
- `ornekler/native_c11_ornek.pars`: parsc ile derlenip çalıştırılan örnek program.
- 718+ test, %83+ kapsam.

## [1.0.3] - 2026-12-10

### Düzeltilen
- `.pars` içe aktarma kancası CLI başlangıcında ve `pars` paketi yüklenirken otomatik kurulur; paket içindeki kardeş `.pars` modülleri bulunur.
- `pars yeni --kutuphane` iskeletinde `__init__.py`, `.pars` yükleyicisini devreye sokar.
- Windows `cp1254` konsolunda `UnicodeEncodeError` yerine güvenli UTF-8 çıktı (`errors="replace"`).


### Eklenen
- Python 3.15 `tembel içe_aktar` (lazy import) sözdizimi desteği ve CI 3.15 matrisi.
- Web sitesinde kullanıcı odaklı `/hizli-baslangic/` sayfası ve Diátaxis URL mimarisi (`/ogreticiler/`, `/nasil-yapilir/`, `/basvuru/`, `/aciklamalar/`).
- Paket indeksi için `onaylandi` etiketiyle tetiklenen otomatik manifest PR otomasyonu.
- 460 birim test ve %81 test kapsamı.
- Türkçe metot takma adları köprüsü (`.ekle`, `.böl`, `.kırp`, `.anahtarlar` vb.).

### Eklenen
- `pars yeni <ad> --kutuphane`: yayınlanabilir PARS kütüphanesi iskeleti
  (`__init__.pars`, `pyproject.toml`, test, README).
- `parskur ara` artık ayarlı paket indeksinde arıyor (indeks yoksa yüklü
  paketlere geri düşer).
- Türkçe `match/case`: `eşleş` ve `kalıp` anahtar kelimeleri
  (varsayılan dal için `kalıp _`).
- 28 standart modül için duman testleri.
- GitHub Issues ve Discussions kanalları; hata/özellik şablonları.
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`.
- Sürüm politikası: [`dokuman/SURUM_POLITIKASI.md`](dokuman/SURUM_POLITIKASI.md).

### Değişen
- Sürüm artık tek kaynaktan (`pars/__init__.py`) okunuyor.
- PyPI yayını Trusted Publishing (OIDC) kullanıyor; API token'ı gerekmiyor.
- REPL banner ve hızlı başvuru metinleri Türkçe karakterlerle yazıldı.
- CI'da kapsam eşiği (%55) ve Python 3.14 testleri.

### Düzeltilen
- REPL'de `icin`/`eger` gibi ASCII yazımların birincil görünmesi.

### Planlanan
- Kalan 1.0.3 maddeleri: [`dokuman/SURUM_1.0.3_PLANI.md`](dokuman/SURUM_1.0.3_PLANI.md)

## [1.0.2] - 2026-12-07

### Eklenen
- `pars goster <dosya.pars>` komutu (`-p` uyumlu).
- `parskur` için yerel indeks desteği: `--indeks`, `--ek-indeks`,
  `parskur indeks`, `parskur yayınla`.

### Değişen
- Türkçe-birincil komut yüzeyi: `--giris`, `--surum`, `--yardim`.
- Paketleme metadata'sı tek kaynağa taşındı; SPDX lisans ifadesi.

### Düzeltilen
- Windows'ta metin dosyalarında varsayılan kodlama artık UTF-8.
- flake8 hataları (W504/E741/E302) ve CI uyumsuzlukları.
- Depoda izlenen geçici `.txt` dosyası kaldırıldı; `.flake8` yapılandırması eklendi.

## [1.0.1] - 2026-12-07

### Eklenen
- `parskur`, `parspip`, `parspy`, `parskopru` komutları.
- `pars derle`, `pars köprü`, `.kolay` dosya desteği.
- `.pars` uzantısı (`.prs` uyumlu) ve `.pars` modül yükleme.
- Standart kütüphane 10 → 28 modül.
- `pars <dosya.kolay>`: Kolay PARS dosyalarını doğrudan çalıştırma.
- `pars köprü` (`<modül>`, `ara`, `dışa`, `doğrula`) ve ayrı giriş noktası `parskopru`:
  Python kütüphanelerini PARS sözdizimine uyarlar.
- Yerel `.pars`/`.prs` dosyaları `içe_aktar` ve `den_aktar` ile modül olarak
  yüklenebilir; paketler için `__init__.pars` desteklenir.
- Standart kütüphane yeni modülleri: `istatistik`, `koleksiyonlar`,
  `yinelenebilirler`, `fonksiyonel`, `yol`, `takvim`, `isletim`, `surec`, `iplik`,
  `gunluk`, `sifreleme`, `sikistirma`, `sayi`, `kopya`, `veri_siniflari`,
  `arguman`, `deneme`, `kopru`; `matematik`, `metin`, `liste` ve `zaman` genişletildi.
- Köprü sistemi: bir Python kütüphanesini sarmalar; öznitelikler hem özgün hem
  Türkçe adla erişilebilir (`yanit.status_code` / `yanit.durum_kodu`), anahtar
  sözcük argümanları çevrilir, Türkçe karakter normalizasyonu yapılır
  (`kullanıcı_adı` → `username`) ve çeviri sözlüğü `sozluk_ekle` ile genişletilebilir.
- `ornekler/` dizinine 21–30 arası 10 yeni örnek eklendi (o dönemde toplam 31 `.pars`).

### Düzeltilen
- Niteliklerin yanlış çevrilmesi (`dosya.sil`), `süper()`, `dir()` çakışması.
- f-string içindeki Türkçe ifadeler, sayı ve string token'ları.
- Noktadan sonraki nitelikler artık çevrilmiyor; `süper()` doğru şekilde
  `super()`'a çevriliyor (kalıtım hatası giderildi); `dir()` yerleşiği `is`
  anahtar kelimesiyle çakışmıyor; `...` sonrası anahtar kelimeler nitelik sanılmıyor.
- Sayı tokenları: hex, binary, octal, üs, alt çizgi ve karmaşık sayılar.
- String önekleri: `r`, `b`, `rb`, `br`, `f`, `fr` ve üçlü tırnaklar.
- Türkçe üçlü koşul: `A eğer koşul değilse B`.
- Dekoratör adları (`@sınıf_metot`, `@statik_metot`) çevriliyor.
- `girdial` artık dinamik `input()` çağırıyor (test/mock uyumlu).
- REPL standart kütüphaneyi hazır yükler; `.gecmis` ve `.sozdizimi` eklendi.
- `zaman.sleep`, `zaman.time`, `zaman.perf_counter` uyumluluk takma adları.
- `yaz(..., ayraç="-")` Türkçe parametre desteği.
- UTF-8 BOM içeren kaynak dosyalar otomatik olarak normalize edilir.
- Bozuk 10 örnek düzeltildi; `test_ornekler` artık başarısız örnekleri gizlemiyor;
  uzantı ve köprü sistemi için yeni testlerle toplam 332 test geçiyor.

## [1.0.0] - 2026-12-07

### Eklenen
- İlk sürüm: Türkçe sözdizimi, Türkçe hata mesajları, REPL ve örnekler.

### Dil Özellikleri
- Türkçe anahtar kelimeler (`eğer`, `değilse`, `yoksa`, `iken`, `için` vb.).
- Türkçe yerleşik fonksiyonlar (`yaz`, `girdial`, `uzunluk`, `tip` vb.).
- Türkçe veri yapıları (liste, sözlük, küme, demet).
- Türkçe mantıksal operatörler (`ve`, `veya`, `değil`).
- Türkçe değerler (`doğru`, `yanlış`, `yok`).
- `öz` parametresi (`self` yerine).
- Async/await desteği (`eşzamansız`/`bekle`).

### Motor
- Regex tabanlı tokenizer.
- Türkçe → Python çevirici (transpiler).
- Satır numarası koruması.
- String/yorum koruması.
- f-string desteği.

### Standart Kütüphane
- İlk 10 modül: `matematik`, `metin`, `liste`, `dosya`, `zaman`, `sistem`,
  `rastgele`, `veri`, `ag`, `veritabani`.

### CLI
- Dosya çalıştırma, etkileşimli mod (REPL), Python karşılığını gösterme,
  sözdizimi kontrolü, paket yönetimi ve proje iskeleti oluşturma.

### Hata Yönetimi
- Tüm Python istisna tipleri için Türkçe karşılıklar.
- Hatalı satır gösterimi, akıllı ipucu sistemi ve ANSI renkli terminal çıktısı.

### Testler
- Tokenizer, çevirici, yürütücü entegrasyonu, hata yönetimi ve standart
  kütüphane birim testleri; tüm örnek dosyaları çalıştırma testi.

### VS Code Eklentisi
- Sözdizimi renklendirme, otomatik parantez tamamlama ve girinti desteği.

### Dokümantasyon
- README.md (TR + EN), Sözdizimi Rehberi, Yerleşik Fonksiyonlar referansı ve
  MkDocs dokümantasyon sitesi.

### CI/CD
- GitHub Actions test iş akışı, PyPI otomatik yayını ve GitHub Pages dokümantasyonu.
