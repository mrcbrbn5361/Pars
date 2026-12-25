# PARS 1.0.6 Uyarlama Planı — Python 3.0'dan 3.15'e Kademeli Türkçeleştirme

> **Belge durumu:** Araştırma ve planlama belgesi; **1.0.6 kararlı sürüm
> hazırlığı tamamlandı** (bitirme tarihi **25 Aralık 2026**; `pars/__init__.py`,
> `vscode-uzantisi/package.json`, `.autopilot/VERSION.json` ve `STATE`/`ROADMAP`
> sürüm alanları **1.0.6**). `21.1` sürüm geçişi tamamlandı; `21.2`/`22.1`/
> `22.2` yayın adımı bekliyor. Bir sonraki hedef **1.0.7**'dir (9-devri). Bu
> belgede "planlandı" etiketli maddeler **hayata geçirilmemiş**, "kısmi"
> etiketli maddeler ise yalnızca belirtilen katmanda/sürümde geçerlidir.
>
> **Kaynaklar:** [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json)
> (16 CPython arşivi, 3.0.1–3.15.3; oluşturma 2026-12-24T17:39:33Z),
> [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json) (canlı tarama,
> Python 3.12.10 / Windows), [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json),
> [`tools/pars_autopilot/veriler/python_surumleri.json`](../tools/pars_autopilot/veriler/python_surumleri.json)
> (16 sürüm / **91** öne çıkan özellik), resmî CPython What's New sayfaları ve
> `pars/` kaynak kodu. Kaynak URL'leri [bölüm 4.3](#43-kaynaklar-ve-url-listesi)
> içindedir.
>
> İlgili belgeler: [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md),
> [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md),
> [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md),
> [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md),
> [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md),
> [`TURKCE_API.md`](TURKCE_API.md),
> [`PYTHON_SOZDIZIMI_KAPSAMI.md`](PYTHON_SOZDIZIMI_KAPSAMI.md).

## 1. 1.0.6'da tamamen Türkçe karakterli ve tamamen Türkçe anlaşılır özellikler

Bu bölüm, 1.0.6'da **tamamlanmış** Türkçe çekirdek özellikler ile 1.0.6
kapsamında hedeflenip **tamamlanma durumu** (tamamlandı / kısmi / yayın
adımı bekliyor) belirtilen maddeleri ayırır. Her maddede Python karşılığı,
resmî kaynak, PARS adı, durum ve geriye uyumluluk notu verilir.

### 1.1 Tamamlanan Türkçe çekirdek (çalışma ağacında mevcut)

| # | Python sürümü / özellik ve resmî kaynak | PARS karşılığı (Türkçe ad / anahtar kelime) | Durum | Geriye uyumluluk notu |
| --- | --- | --- | --- | --- |
| 1 | Python 3.0 — Unicode tanımlayıcılar, [PEP 3131](https://peps.python.org/pep-3131/), [What's New 3.0](https://docs.python.org/3/whatsnew/3.0.html) | 29 küçük + 29 büyük Türk harfi (`KUCUK_HARFLER`, `BUYUK_HARFLER`, `HARFLER` = 58 karakter); çekirdek kimlik kümesi: ASCII harf + 29 Türkçe harf + `_`, devamında ASCII rakamlar | **tamamlandı** (`pars/cekirdek/turkce.py`) | Yeni sabitler; mevcut ASCII tanımlayıcılar aynen geçerli. `q`, `w`, `x` Türk alfabesinde yoktur ama ASCII uyumluluk için tanımlayıcı kümesindedir. |
| 2 | Python 3.0 — `str.lower()`, `str.upper()`, `str.title()` davranışı; Türkçe `I/İ` kuralı | `küçük_harf` / `kucuk_harf` (`I→ı`, `İ→i`), `büyük_harf` / `buyuk_harf` (`i→İ`, `ı→I`), `başlık_harf` / `baslik_harf` (sözcük başı Türkçe büyük, kalanı Türkçe küçük); `türkçe` modülünde `kucuk_harf`, `buyuk_harf`, `baslik` / `başlık`, `lower`, `upper` | **tamamlandı** | Yeni adlar eklemelidir; mevcut `küçült`/`büyüt` metot eşlemeleri Python `lower()`/`upper()` olarak kalır. `"I".küçük_harf()` metin metodu Python `lower()` davranışı (`i`) verir; Türkçe kural için bağımsız `küçük_harf(...)` veya `türkçe.küçük_harf(...)` kullanılır. Modüldeki `lower = kucuk_harf` ve `upper = buyuk_harf` köprü takma adları sayesinde `türkçe.küçük_harf("İSTANBUL")` → `istanbul`, `türkçe.lower("İ")` → `i`, `türkçe.upper("i")` → `İ` çalışır. |
| 3 | Python 3.0 — PEP 3131 kimlik kuralı ve `str.isidentifier()` | `kimlik_dogrula` / `kimlik_doğrula` (PARS çekirdek standardı; anahtar kelime denetimi yapmaz), `python_kimlik_dogrula` / `python_kimlik_doğrula` (`str.isidentifier()`) | **tamamlandı** | PARS çekirdek kümesi Python XID kümesinden daha dardır; birleşik işaretli NFD yazım çekirdek doğrulamada reddedilir. |
| 4 | Unicode UAX #15 / PEP 3131 — NFC/NFD normalizasyonu | `nfc`, `nfd`, `nfc_olmayanlar`, `normalizasyon_cekismeleri` (`pars.cekirdek.turkce` ve `türkçe` modülünde; PARS yerleşiği **değildir**); tokenizer birleşik işaretleri tanımlayıcı devamında kabul eder (`U+0300–U+036F` ve ilgili bloklar) | **tamamlandı** | Kullanıcı adı otomatik dönüştürülmez; çakışma **tespit edilip raporlanır** (`nfc_olmayanlar`, `normalizasyon_cekismeleri`). Kaynakta NFC yazımı esastır. |
| 5 | PARS'a özgü (Python stdlib karşılığı yok) — 35. standart modül | `türkçe` / `turkce` modülü (`pars.standart.turkce`, `pars.standart.__all__` içinde `turkce`); `içe_aktar türkçe`, `içe_aktar turkce`, `den_aktar türkçe içe_aktar büyük_harf`; `lower`/`upper` köprü takma adları | **tamamlandı** (kayıt, dışa aktarım ve H3 köprü düzeltmesi) | 35. modül olarak eklenir; mevcut modüller etkilenmez. `pars.standart.turkce.__all__` içinde `nfc`/`nfd` yoktur (yalnız çekirdekte); `lower`/`upper` vardır. |
| 6 | PARS'a özgü — yeni Türkçe yerleşik ad çiftleri | `PARS_BUILTINS` içine 10 ad (5 çift): `küçük_harf`/`kucuk_harf`, `büyük_harf`/`buyuk_harf`, `başlık_harf`/`baslik_harf`, `kimlik_doğrula`/`kimlik_dogrula`, `python_kimlik_doğrula`/`python_kimlik_dogrula`; toplam **125** PARS yerleşiği | **tamamlandı** | Eklemelidir; mevcut 115 PARS yerleşiği korunur. `yaz` = `print`, `yazdır` = `repr` ayrımı değişmez. |
| 7 | PARS'a özgü — metot eşlemesi ve çeviri istisnaları | `METOT_ESLEME` 21 → **25** kayıt: `büyük_harf`→`upper`, `küçük_harf`→`lower`, `sil`→`remove`, `güncelle`→`update`; `ekle`, `sil`, `güncelle` için çevirici yerine çalışma zamanı köprüsü (`_KOPRU_ILE_COZULEN_METOTLAR`); `fonksiyon sil(...)` / `def sil(...)` tanımında `sil` adı korunur | **tamamlandı** (`pars/cekirdek/ceviri.py`, `esleme.py`, `metot_koprusu.py`) | `sil` deyimi hâlâ `del`'dir; noktadan sonra `liste.sil(x)` çalışma zamanı köprüsüyle `remove`'a gider. `güncelle` metodu `parskur güncelle` komutundan bağımsızdır. |
| 8 | PARS'a özgü — otopilot temeli ve 9-devri sürüm motoru | `tools/pars_autopilot/` (`versioning.py`, `state.py`, `inventory.py`, `cli.py`, `cpython_tarayici.py`, `veriler/`); `.autopilot/` 7 durum dosyası + `PYTHON_KATALOGU.json`; 23 aşama / 54 görev; `hedef_surum` + `surum_dagitimi`; günlük CLI; `.github/workflows/otopilot.yml` | **tamamlandı** (`18` görev `passed`: `0.1`, `0.2`, `1.1`–`1.9`, `2.1`–`2.6`, `21.1`) | Yeni araçlar mevcut PARS çalışma zamanını değiştirmez; otopilot yayın yapmaz, en fazla durum PR'ı açar. Ayrıntı: [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md). |
| 9 | CPython 3.0–3.15 kaynak kataloğu ve PyPI anlık görüntüsü | 16 arşiv (3.0.1–3.15.3; 367.950.866 bayt), **13.384** benzersiz kimlik, 3.15'te **10.975** mevcut, **2.409** kaldırılmış; 3.15 `builtins` **73** doğrulaması; PyPI 979.172 / 10.650.254 / 24.146.212 (depo geneli) | **tamamlandı** | Katalog bir envanterdir; PyPI sayıları 3.0–3.15 uyumlu paket sayısı değildir, Python özellik toplamına eklenemez. |
| 10 | Belgeler | Bu belge seti: Türkçe dil standardı, Türkçe API, standart kütüphane (35 modül), Python uyumluluk, sürüm politikası, otopilot, yol haritası, uyarlama planı ve değişiklik günlüğü | **tamamlandı** (bu güncelleme) | Eski modül/görev/özellik sayıları güncellendi; güncel sayılar envanter ve katalogdan doğrulandı. |

### 1.2 1.0.6 hedefleri — tamamlanma durumu

| # | Hedef | Durum / yapılan | Geriye uyumluluk notu |
| --- | --- | --- | --- |
| H1 | `1.7` alfabe ve kimlik regresyon testleri | **tamamlandı** (`passed`): `test_turkce_dil.py` 29+29 harf, harf dönüşümleri, `kimlik_dogrula`, NFC/NFD, tokenizer birleşik işaret ve `türkçe` modülü testleri | Test eklemelidir; çalışma zamanı davranışını değiştirmez. |
| H2 | `2.6` standart modül ve köprü dokümantasyonu + testleri | **tamamlandı** (`passed`): dokümanlar + `test_standart_duman.py` (35 modül) | — |
| H3 | `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` modül çağrısı çakışması | **tamamlandı** (commit `ed7f87c`): `pars/standart/turkce.py` içine `lower = kucuk_harf`, `upper = buyuk_harf` köprü takma adları eklendi; `türkçe.küçük_harf("İSTANBUL")` → `istanbul`, `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`, `türkçe.upper("i")` → `İ`; `"I".küçük_harf()` → `i` korunur | Çalışan `küçük_harf(...)` yerleşiği ve metin metodu eşlemeleri bozulmadı; regresyon testleri `test_turkce_dil.py` içinde. |
| H4 | `hariç*` (PEP 654, Python 3.11+) | **tamamlandı**: çeviri + AST + `test_turkce_dil.py` sürüme duyarlı çalışma zamanı testi; `python_surumleri` durumu `destekleniyor` | Python 3.11+ çalışma zamanı; altında Python `SyntaxError` verir. |
| H5 | PEP 695 (Python 3.12+): `fonksiyon f[T](x: T) -> T:` ve `tip Sayi = int` | **kısmi**: `fonksiyon f[T]` çeviri + AST + sürüme duyarlı test ile `destekleniyor`; `tip Sayi = int` yalnız AST/denetim katmanında (`TypeAlias`), çalışma zamanı çevirisi yok → `kismi` | `tip` bir yerleşik ad (`type`) olarak kullanılabildiği için çalışma zamanı eşlemesi bilinçli olarak yapılmaz; `fonksiyon f[T]` 3.12+ gerektirir. |
| H6 | PEP 750 şablon dizeleri (Python 3.14+): `ş"..."` / `Ş"..."` → `t"..."` | **tamamlandı (çeviri/AST/test)**: `test_turkce_dil.py` sürüme duyarlı test; `python_surumleri`: `destekleniyor`; Python 3.12'de çalışma zamanı testi skip | 3.14 öncesi çalışma zamanında `SyntaxError`; mevcut `f"..."` davranışı değişmez. `parse_ast` `ş"..."` önekini ayrıştırır, Python `t"..."` biçimini henüz ayrıştırmaz. |
| H7 | PEP 810 açık tembel içe aktarma (Python 3.15+): `tembel içe_aktar ...` | **kısmi**: çeviri (`tembel` yumuşak anahtar kelimesi, `tembel = 10` korunur) + sürüme duyarlı test var; `python_surumleri`: `kismi`; Python 3.12'de çalışma zamanı testi skip; `parse_ast` bu biçimi henüz ayrıştırmıyor | 3.15 öncesi çalışma zamanında `SyntaxError`. |
| H8 | PEP 758 parantezsiz `except` (Python 3.14+): `hariç A, B:` | **kısmi**: `hariç A, B:` → `except A, B:` çevirisi + sürüme duyarlı test var; `python_surumleri`: `kismi`; Python 3.12'de çalışma zamanı testi skip; `parse_ast` parantezsiz çoklu `hariç` biçimini henüz ayrıştırmıyor | 3.14 öncesi çalışma zamanında `SyntaxError`; parantezli `hariç (A, B):` her sürümde geçerli kalır. |
| H9 | Otopilot kayıt doğrulaması: `0.1`, `0.2` | **tamamlandı**: `0.1` ve `0.2` `passed`; `state.py` ASAMA-0 sentinel ve bozuk kilit zamanı devralma düzeltmeleri; `test_pars_autopilot.py` **91 → 97 test** (bozuk/eksik/`None` kilit zamanı devralma, taze kilit reddi, ASAMA-0 `in_progress` `aktif_asama` korunması) | Yalnız durum/araç kaydı; çalışma zamanı davranışı değişmez. |
| H10 | Test, CI, sürüm ve yayın kapısı | **tamamlandı (hazırlık)**: `pars/__init__.py`, `vscode-uzantisi/package.json`, `.autopilot/VERSION.json` ve `STATE`/`ROADMAP` **1.0.6** (sonraki hedef 1.0.7); `test_surum.py` ve `test_guncelleme.py` geçti; nihai tam koşu **2115 passed, 3 skipped, 3 warnings (2118 toplam), 189.36 sn (3 dk 09 sn)**; `PROGRESS.json` **`2026-12-24-02`** kaydı (2 kayıt: `2026-12-24-01`, `2026-12-24-02`); `21.1` sürüm geçişi `passed`, `21.2`/`22.1`/`22.2` **yayın adımı bekliyor** | Yayın (`v1.0.6` etiketi, PyPI, GitHub Release, GitHub Pages) kullanıcının açık yayın yetkisiyle prosedüre göre yürütülür; otopilot kendi başına yayın yapmaz. |

> **1.0.6'da YOK — planlandı:** `frozendict` ve `sentinel` için Türkçe
> yerleşik adlar (öneri: `dondurulmuş_sözlük` / `nöbetçi`; henüz
> uygulanmadı, 1.0.8 hedefi), `değişken` / `işlev` / `döngü` anahtar
> kelimeleri (aşağıda [1.3](#13-değişken--işlev--döngü-çatışma-analizi-ve-öneri)),
> 3.0–3.15 standart kütüphane API'lerinin toplu Türkçeleştirilmesi
> ([bölüm 3](#3-katalog-sayılarının-pars-sürümlerine-kademeli-dağıtımı)),
> `tip` tür takma adının çalışma zamanı desteği (yalnız AST/denetim;
> `kismi`) ve katalogdaki kaldırılmış 2.409 kimliğin Türkçe adı.

### 1.3 `değişken` / `işlev` / `döngü` çatışma analizi ve öneri

**Açık hüküm: Bu üç kelime 1.0.6'da anahtar kelime DEĞİLDİR ve bu planda
1.0.6 kapsamına alınmamıştır.** Mevcut PARS sözdizimi şöyledir: atama
`isim = değer`; fonksiyon `fonksiyon ad(...):`; döngü `için ... içinde ...:`
veya `iken ...:`. Çıktı için `yaz(...)` (`print`), gösterim için
`yazdır(...)` (`repr`) kullanılır.

| Aday | Amaçlanan rol | Çakışma yüzeyi | Kırılma örneği | Değerlendirme ve öneri |
| --- | --- | --- | --- | --- |
| `değişken` | Değişken tanımlama anahtar kelimesi | Mevcut `KELIME_ESLEME` içinde yok; ancak Türkçe öğretim kodunda ve mevcut kullanıcı kodunda sık kullanılan bir değişken adıdır. `yaz`/`yazdır` birer **yerleşik işlev adıdır** (anahtar kelime değil); `değişken` adı arttırılmadığı sürece `yaz(değişken)` bir çağrı argümanıdır ve etkilenmez. Sert anahtar kelime yapılırsa `değişken = 5`, `yaz(değişken)` gibi mevcut kodlar `SyntaxError` verir | `değişken = 5`<br>`yaz(değişken)` → sert anahtar kelimede `SyntaxError` | **1.0.6'da yok.** Sert anahtar kelime önerilmez (kırıcı). Zorunlu ihtiyaç doğarsa yalnızca `değişken ad = değer` biçiminde iki ardışık token bağlamına bakan **yumuşak anahtar kelime** tasarımı değerlendirilmeli; bu da kırıcı değişiklik riski taşıdığından MAJOR (2.0.0) kararı ve geriye uyumluluk analizi gerektirir. |
| `işlev` | `fonksiyon` (`def`) için eş anlamlı | `fonksiyon` zaten yerleşik ve testli anahtar kelimedir; iki anahtar kelimenin aynı işi yapması dil yüzeyini çoğaltır. Ayrıca `işlev` bir değişken/parametre adı olarak kullanılabilir (`işlev = lambda x: x`) | `işlev = lambda x: x`<br>`fonksiyon topla(a, b):` (mevcut, korunur) | **1.0.6'da yok.** Tek kanonik kelime `fonksiyon` olarak korunmalı. Eş anlamlı isteniyorsa yalnızca tanım başında `işlev ad(...):` bağlamıyla sınırlı yumuşak anahtar kelime ileriki MINOR sürümde değerlendirilebilir; `işlev(x)` çağrısı ile karışmaması için ardışık `ISIM` + `(` + sonunda `:` koşulu gerekir. Sert anahtar kelime = 2.0.0 kırıcı kararı. |
| `döngü` | Genel döngü anahtar kelimesi (`for` ve/veya `while`) | PARS'ta iki ayrı kavram ve kelime vardır: `için ... içinde ...:` (`for`) ve `iken ...:` (`while`). `döngü` hangi döngü türünü karşılayacağını belirsiz bırakır; ayrıca yaygın bir sayaç/değişken adıdır (`döngü = 0`) | `döngü = 0`<br>`iken döngü < 10:` | **1.0.6'da yok.** `için` ve `iken` korunmalı; `döngü` sert anahtar kelime yapılmamalı. Eş anlamlı gerekmiyor. |

**`yaz` / `yazdır` ayrımı:** `yazdır` adı "yazdır" fiilini andırsa da Python
`repr` karşılığıdır; ekrana çıktı **yazmaz**, değerin tırnaklı/kaçışlı
gösterimini üretir. Bu ayrım geriye uyumluluk için korunur; `yazdır`'ı
`print`'e çevirmek kırıcıdır ve yapılmayacaktır. Yeni anahtar kelime
tartışmalarında `yaz`, `yazdır`, `fonksiyon`, `için`, `eğer` mevcut sözleşme
olarak sabit kabul edilmelidir.

## 2. 3.0'dan 3.15'e dal dal araştırma tablosu

### 2.1 Özet tablo

Sütunlar: dalın resmî What's New sayfası; katalogdaki o dalda **yeni
eklenen** kimlik sayısı (`yeni_eklenenler_surume_gore`); öne çıkan dil
özellikleri; PARS'taki **gerçek** durum (`uyumluluk`, `destekleniyor`,
`kismi`, `planlandi` — kaynak kod ve `PYTHON_SOZDIZIMI_KAPSAMI.md` kontrolü);
Türkçeleştirme hedefi; önerilen PARS sürümü.

> `uyumluluk`: Python çalışma zamanında mevcut ve PARS'tan erişilebilir;
> PARS'a özel Türkçe sözdizimi/yardımcı eklenmemiş. `destekleniyor`: PARS
> çevirici/yerleşik/modül katmanında doğrudan karşılığı var ve testli.
> `kismi`: çeviri/AST/test kısmen var veya yalnız belirli Python sürümünde
> çalışır. `planlandi`: henüz hayata geçirilmedi.

| Dal | What's New (resmî) | Yeni katalog kimliği | Öne çıkan dil özellikleri (katalog + resmî sayfa) | PARS'ta gerçek durum | Türkçeleştirme hedefi | Önerilen PARS sürümü |
| --- | --- | --- | --- | --- | --- | --- |
| **3.0** | [3.0.html](https://docs.python.org/3/whatsnew/3.0.html) | başlangıç dalı (toplam 7.329 katalog kimliği) | `print()` fonksiyonu, `bytes`/`bytearray`, `nonlocal`, PEP 3101 `str.format`, görünüm/yineleyiciler, istisna zincirleme, PEP 3131 Unicode tanımlayıcılar, anahtar sözcük-only argümanlar, sözlük kavraması/küme literali | `destekleniyor`: `yaz()`→print, `yerel_değil`→nonlocal, `bayt`/`bayt_dizisi`, görünümler; `kismi`: istisna zincirleme (çeviri `yükselt ... from` bağlamı test edilmeli), Unicode kimlik PARS'ta 29 Türkçe + ASCII harfle daraltıldı; `uyumluluk`: PEP 3101 | Unicode kimlik/harf dönüşümleri (1.0.6 tamamlandı); istisna zincirleme doğrulaması ve Türkçe istisna adları genişletmesi | Türkçe çekirdek **1.0.6**; istisna zincirleme doğrulaması **1.0.9** |
| **3.1** | [3.1.html](https://docs.python.org/3/whatsnew/3.1.html) | 384 | PEP 372 `collections.OrderedDict`, PEP 378 binlik ayırıcı biçimlendirme, `unittest.assertRaises` bağlam yöneticisi, `math.factorial` ve sayısal iyileştirmeler, dizin taraması düzeltmeleri | `uyumluluk` (standart kütüphane/runtime erişimi; PARS'ta özel Türkçe ad yok) | `koleksiyonlar`, `matematik` sarmalayıcılarında Türkçe üye adları (standart kütüphane dalgası) | **1.1.1** (standart kütüphane dalgası) |
| **3.2** | [3.2.html](https://docs.python.org/3/whatsnew/3.2.html) | 564 | PEP 384 kararlı ABI, PEP 389 `argparse`, PEP 3148 `concurrent.futures`, PEP 391 sözlük tabanlı günlük yapılandırması, `functools.lru_cache` | `uyumluluk`; `arguman` ve `gunluk` PARS sarmalayıcı modülleri mevcut (üye adları sınırlı) | `arguman`, `gunluk`, `eşzamanlı` erişim adları; `lru_cache` için Türkçe sarmalayıcı adı önerisi (`sonuc_önbelleği` — uygulanmadı) | **1.1.1** |
| **3.3** | [3.3.html](https://docs.python.org/3/whatsnew/3.3.html) | 656 | PEP 405 `venv`, PEP 420 örtük ad alanı paketleri, PEP 393 esnek dize gösterimi, PEP 380 `yield from`, PEP 3151 işletim sistemi istisna hiyerarşisi, `ipaddress`/`faulthandler` | `destekleniyor`: `verden` → `yield from` (`test_ceviri.py` doğrulandı); `uyumluluk`: diğerleri; istisna adları kısmi (`PARS_ISTISNALAR` 32 benzersiz sınıf) | `verden` korunur; işletim sistemi istisnalarının Türkçe adları `PARS_ISTISNALAR` genişletmesi | **1.0.9** (istisna hiyerarşisi); kalanı 1.1.1 |
| **3.4** | [3.4.html](https://docs.python.org/3/whatsnew/3.4.html) | 564 | PEP 453 `ensurepip`, `asyncio`, `pathlib`, `enum`, `statistics`, `tracemalloc` | `uyumluluk` (runtime); PARS `yol`, `istatistik` sarmalayıcıları mevcut | `asyncio` için `eşzamansız` erişim adları; `yol`/`istatistik` genişletmesi | **1.1.0** (eşzamansızlık) ve **1.1.1** |
| **3.5** | [3.5.html](https://docs.python.org/3/whatsnew/3.5.html) | 327 | PEP 492 `async`/`await`, PEP 484 tip ipuçları, PEP 465 `@` matris çarpımı, PEP 448 ek açma genellemeleri, `typing` ve `zipapp` | `destekleniyor`: `eşzamansız`/`bekle` (testli); `kismi`: tip ipuçları (`:`/`->`), PEP 448; `uyumluluk`: `@` | `eşzamansız`/`bekle` korunur; tip ipuçlarının Türkçe belge ve denetim kapsamı; `yazı_tipi` benzeri ad önerileri değerlendirilecek | **1.0.9** ve **1.1.0** (typing) |
| **3.6** | [3.6.html](https://docs.python.org/3/whatsnew/3.6.html) | 170 | PEP 498 f-string, PEP 526 değişken açıklaması, PEP 515 sayıda `_` ayıracı, PEP 525/530 eşzamansız üreteç ve kavramalar, PEP 528/529 Windows UTF-8 konsol/dosya sistemi, `secrets` | `kismi`: f-string, değişken açıklaması, eşzamansız üreteç/kavrama; `destekleniyor`: `_` ayıracı, UTF-8 temeli; `uyumluluk`: `secrets`/`sifreleme` | f-string hata ve biçimlendirme iletilerinin Türkçeleştirilmesi; `sifreleme` sarmalayıcısı | **1.0.7** (tokenizer/parser) ve **1.1.0** |
| **3.7** | [3.7.html](https://docs.python.org/3/whatsnew/3.7.html) | 391 | PEP 563 ertelenmiş açıklamalar, PEP 553 `breakpoint()`, PEP 540 zorunlu UTF-8 çalışma kipi, `dataclasses`, `contextvars` | `kismi`: ertelenmiş açıklamalar; `uyumluluk`: `breakpoint`, `contextvars`; PARS `veri_siniflari` sarmalayıcısı mevcut | `veri_siniflari` ve `bağlam_değişkenleri` adlandırması; `breakpoint` için Türkçe ad önerisi (`kesme_noktası`) | **1.1.0** (typing) ve **1.1.1** |
| **3.8** | [3.8.html](https://docs.python.org/3/whatsnew/3.8.html) | 273 | PEP 572 walrus (`:=`), PEP 570 yalnızca konumsal parametre (`/`), f-string `=` kendini belgeleyen ifadeler, PEP 578 çalışma zamanı denetim kancaları, pickle protokol 5 | `kismi`: walrus (AST testleri var), `/`, f-string `=`; `planlandi`: PEP 578 denetim kancaları (katalog); `uyumluluk`: pickle 5 | `:=` ve `/` sözdizimi Türkçe kaynakta aynen kalır; hata iletileri Türkçe; walrus AST/çeviri tutarlılığı | **1.0.7** (tokenizer/parser, çeviri) |
| **3.9** | [3.9.html](https://docs.python.org/3/whatsnew/3.9.html) | 410 | PEP 584 sözlük birleştirme (`\|` ve `\|=`), `str.removeprefix`/`removesuffix`, PEP 585 yerleşik genel türler, PEG ayrıştırıcı, `zoneinfo` ve `graphlib` | `kismi`: sözlük birleştirme, PEP 585 tür yazımı; `uyumluluk`: `removeprefix`/`removesuffix`, `zoneinfo`, `graphlib`; `planlandi`: PEG ayrıştırıcı (CPython içyapısı; PARS kendi ayrıştırıcısını kullanır) | Türkçe metot adı önerileri `ön_eki_kaldır`/`son_eki_kaldır` (henüz yok; `METOT_ESLEME` genişletmesi); sözlük birleştirme operatörü sembol kalır | **1.0.7** / **1.0.8** (metotlar) |
| **3.10** | [3.10.html](https://docs.python.org/3/whatsnew/3.10.html) | 236 | PEP 634 yapısal kalıp eşleştirme (`match`/`case`), PEP 604 birleşim tipi (`X \| Y`), parantezli bağlam yöneticileri, PEP 626 kesin satır numaraları, PEP 613 `TypeAlias` ve PEP 647 `TypeGuard` | `destekleniyor`: `eşleş`/`kalıp` (çok sayıda test); `kismi`: PEP 604, parantezli `ile`, `tip` takma adı (yalnız AST/denetim; çalışma zamanı yok); `uyumluluk`: satır numaraları; `planlandi`: `TypeGuard` (katalog) | `eşleş`/`kalıp` korunur; `tür_koruyucu` (TypeGuard) adayı; `eşleş` hata iletileri | **1.1.0** (typing); `tip` kısmi olarak 1.0.6'da belgelendi |
| **3.11** | [3.11.html](https://docs.python.org/3/whatsnew/3.11.html) | 297 | PEP 657 ince ayrıntılı hata konumu, PEP 654 istisna grupları ve `except*`, PEP 678 `add_note()`, PEP 673 `Self` ve PEP 646 `TypeVarTuple`, `tomllib`, `asyncio.TaskGroup` | `destekleniyor`: `hariç*` (çeviri + AST + 3.11+ sürüme duyarlı test); `uyumluluk`: hata konumu, `add_note`, `tomllib`, `TaskGroup`; statik tip katmanı `Self`/`TypeVarTuple`/`ParamSpec` destekli (1.0.5 changelog) | `hariç*` doğrulandı; `istisna_grubu` ad önerisi; `tomllib` için Türkçe sarmalayıcı adı (`toml_oku` önerisi) | **1.0.6'da tamamlandı (H4)**; typing **1.1.0** |
| **3.12** | [3.12.html](https://docs.python.org/3/whatsnew/3.12.html) | 249 | PEP 695 tür parametresi sözdizimi ve `type` takma adı, PEP 701 f-string biçimselleştirmesi, PEP 684 yorumlayıcı başına GIL, PEP 709 kavrama iç satırına alma, PEP 698 `@override` | `destekleniyor`: PEP 695 `fonksiyon f[T]` (çeviri + AST + 3.12+ test); `kismi`: PEP 695 `type` (`tip Sayi = int`, yalnız AST/denetim), PEP 701 (AST f-string desteği kısmi); `uyumluluk`: PEP 709; `planlandi`: PEP 684, PEP 698 (katalog) | `fonksiyon f[T]` korunur; `tip X = ...` çalışma zamanı yok (bilinçli sınır); `@override` için `@geçersiz_kılar` benzeri ad önerisi (uygulanmadı) | **1.0.6'da tamamlandı/kısmi (H5)**; kalanı **1.1.0** |
| **3.13** | [3.13.html](https://docs.python.org/3/whatsnew/3.13.html) | 980 (belge düzenlemesi etkisi; gerçek dil yeniliği değil) | Geliştirilmiş etkileşimli yorumlayıcı (REPL), PEP 703 deneysel serbest iş parçacıklı CPython, PEP 744 deneysel JIT, PEP 667 `locals()` değişim semantiği, `copy.replace()`, PEP 594 kaldırılan modüller, `dbm.sqlite3`; tip tarafında PEP 696/702/705/742 | `uyumluluk`: REPL, `locals()` semantiği, `copy.replace`, `dbm.sqlite3`; `planlandi`: PEP 703, PEP 744 (runtime yapılandırması); PEP 594 kaldırmaları için uyumluluk uyarıları henüz yok (Aşama 14.2) | Kaldırılan modüller (PEP 594) için Türkçe uyumluluk uyarısı; tip adları (`@geçersiz`, `SaltOkunur` önerileri) 1.1.0 typing | **1.1.0** / **1.1.1**; uyarılar **1.1.1** (Aşama 14.2) |
| **3.14** | [3.14.html](https://docs.python.org/3/whatsnew/3.14.html) | 317 | PEP 649 ve PEP 749 ertelenmiş açıklama değerlendirmesi, PEP 734 `concurrent.interpreters`, PEP 750 şablon dizeleri (`t"..."`), PEP 758 parantezsiz `except`/`except*`, PEP 765 `finally` içinde akış denetimi, PEP 784 `compression.zstd`, PEP 768 güvenli harici hata ayıklayıcı arayüzü, serbest iş parçacıklı mod resmen destekli | `destekleniyor`: PEP 750 `ş"..."`/`Ş"..."` → `t"..."` (çeviri + AST + 3.14+ sürüme duyarlı test; 3.12'de skip); `kismi`: PEP 758 `hariç A, B:` (çeviri + 3.14+ test; 3.12'de skip; `parse_ast` henüz ayrıştırmıyor); `planlandi`: PEP 649/749, 734, 765, 768 (katalog); `uyumluluk`: PEP 784 | `ş"..."`/`Ş"..."` korunur; `hariç A, B:`; `sıkıştırma.zstd` sarmalayıcı adı; ertelenmiş açıklamalar | **1.0.6'da tamamlandı/kısmi (H6, H8)**; PEP 649/734 **1.1.0** |
| **3.15** | [3.15.html](https://docs.python.org/3/whatsnew/3.15.html) | 237 | PEP 810 açık tembel içe aktarma, PEP 814 `frozendict`, PEP 661 `sentinel`, PEP 798 kavramalarda açma, PEP 799 profilleme paketi ve Tachyon, PEP 686 UTF-8 varsayılan kodlama, PEP 829 paket başlangıç yapılandırması, PEP 803 serbest iş parçacıklı derlemeler için kararlı ABI, PEP 831 çerçeve işaretçileri; tip tarafında PEP 728/747/800; yeni modül `math.integer` | `kismi`: PEP 810 `tembel içe_aktar` → `lazy import` (çeviri + 3.15+ sürüme duyarlı test; 3.12'de skip; `parse_ast` henüz ayrıştırmıyor), UTF-8 varsayılanı (PARS zaten UTF-8), PEP 798 (çeviri runtime'a bağlı, test yok); `planlandi`: `frozendict`, `sentinel` (katalog); `uyumluluk`: `math.integer`, `profiling` dinamik köprüyle | `tembel içe_aktar` korunur; `frozendict` → `dondurulmuş_sözlük`, `sentinel` → `nöbetçi` önerileri (1.0.8 builtins dalgası); `math.integer` için `matematik.tamsayi` adayı | **1.0.6'da kısmi (H7)**; `frozendict`/`sentinel` **1.0.8** |

### 2.2 Tablo notları

- **Yeni katalog kimliği sayıları** `PYTHON_KATALOGU.json` →
  `yeni_eklenenler_surume_gore` alanından alınmıştır. 3.0 başlangıç dalı
  olduğu için bu alanda kaydı yoktur; 3.0'daki katalog kimliği toplamı
  7.329'dur. 3.13'teki 980 artış büyük ölçüde belge yönergesi adı
  değişikliklerinden kaynaklanır (ör. `curses.panel.Panel.above` →
  `curses.panel.panel.above`), dil özelliği sayısı değildir.
- **PARS durumları** `python_surumleri.json` (16 sürüm / **91** özellik:
  13 `destekleniyor`, 20 `kismi`, 41 `uyumluluk`, 17 `planlandi`) ile
  `pars/cekirdek/` kaynak kodu ve `testler/test_turkce_dil.py` üzerinden
  kontrol edilmiştir. Çeviri/AST ve sürüme duyarlı testi bulunan biçimler
  `destekleniyor`; yalnız AST/denetim katmanında kalan (`tip Sayi = int`)
  veya çalışma zamanı sürümüne bağlı olup `parse_ast` desteği henüz olmayan
  biçimler `kismi` sayılmıştır.
- **Sürüm eşlemesi** `.autopilot/ROADMAP.json` → `surum_dagitimi` ile
  uyumludur: 1.0.6 → 0,1,2,21,22; 1.0.7 → 3,4; 1.0.8 → 5,6; 1.0.9 → 7–10;
  1.1.0 → 11–13; 1.1.1 → 14–16; 1.1.2 → 17–18; 1.1.3 → 19–20. 1.2.0–2.0.0
  satırları planda öneri olarak kalır; ROADMAP'te henüz karşılıkları yoktur.
- **Doğrulanamayanlar:** 3.13–3.15'teki bazı run-time/C API ayrıntıları
  (ör. serbest iş parçacıklı derleme davranışı, Tachyon ölçümleri) PARS
  kaynak koduyla doğrulanamaz; yalnız resmî What's New sayfasına dayanır.
  Bu belgede tarih/özellik uydurulmamıştır.

## 3. Katalog sayılarının PARS sürümlerine kademeli dağıtımı

### 3.1 Katalogun gerçek sayıları

Kaynak: `.autopilot/PYTHON_KATALOGU.json` → `hesaplanan_toplamlar`
(oluşturma 2026-12-24T17:39:33Z). 16 final CPython arşivi (3.0.1 … 3.15.3)
taranmıştır; 16 arşivin toplam boyutu 367.950.866 bayttır (~350,9 MiB;
`D:\tmp\cpython-kaynak` altında, depoda değil).

| Kategori | Benzersiz (tarihsel birleşim) | 3.15'te mevcut | Kaldırılmış | Mevcut payı (10.975 içinde) |
| --- | ---: | ---: | ---: | ---: |
| `syntax:keyword` | 41 | 40 | 1 | %0,36 |
| `syntax:operator` | 37 | 36 | 1 | %0,33 |
| `syntax:grammar_rule` | 324 | 258 | 66 | %2,35 |
| `ast:node` | 139 | 125 | 14 | %1,14 |
| `builtins:constant` | 10 | 10 | 0 | %0,09 |
| `builtins:exception` | 73 | 72 | 1 | %0,66 |
| `builtins:function` | 70 | 49 | 21 | %0,45 |
| `builtins:type` | 21 | 21 | 0 | %0,19 |
| `module:class` | 1.798 | 1.547 | 251 | %14,10 |
| `module:class.method` | 6.517 | 5.051 | 1.466 | %46,02 |
| `module:data` | 1.415 | 1.257 | 158 | %11,45 |
| `module:function` | 2.939 | 2.509 | 430 | %22,86 |
| **Toplam** | **13.384** | **10.975** | **2.409** | **%100,00** |

Ara toplamlar: `syntax:*` 402 benzersiz / 334 mevcut / 68 kaldırılmış;
`builtins:*` 174 / 152 / 22; `module:*` 12.669 / 10.364 / 2.305; `ast:node`
139 / 125 / 14.

### 3.2 Kapsam nasıl ölçülür? (dürüst çerçeve)

PARS, CPython çalışma zamanı üzerine kurulu bir **transpiler** olduğundan üç
farklı şeyi karıştırmamak gerekir:

1. **Çalışma zamanında erişilebilirlik:** Python'un kendi API'si zaten
   çalışma zamanında vardır; PARS bunu devralır. Bu, "Türkçe ad" değildir.
2. **Türkçe ad/anahtar kelime yüzeyi:** `PARS_BUILTINS`, `METOT_ESLEME`,
   `PARS_ISTISNALAR`, elle yazılmış 35 standart modül ve dinamik köprünün
   50 ad eşlemesi. Kullanıcının Türkçe yazarken gördüğü yüzey budur.
3. **Katalog triyajı:** 13.384 kimliğin her birinin "Türkçe adı var",
   "İngilizce adla erişilir (uyumluluk)", "iç/diagnostik (Türkçe ad
   gerekmez)" veya "kaldırılmış (uyumluluk uyarısı)" olarak sınıflanması.

Bu nedenle aşağıdaki dağıtım **Türkçe ad/erişim hedefi** üzerindendir ve
abartılı bir "tamamı Türkçeleştirildi" iddiası taşımaz:

- **Aktif evren:** 3.15'te mevcut **10.975** kimlik. Kaldırılan **2.409**
  kimlik yeni Türkçe API olarak eklenmez; yalnızca uyumluluk/uyarı konusu
  olur (PEP 594 kaldırılan modülleri dâhil).
- **İç/diagnostik kategoriler:** `syntax:operator` 36 (işleç sembolleri
  çevrilmez), `syntax:grammar_rule` 258 (CPython gramer kuralı adları),
  `ast:node` 125 (AST düğüm adları). Toplam **419** (%3,82) kullanıcıya
  dönük Türkçe ad hedefi **değildir**; bunlar için hedef Türkçe hata
  iletisi/tanı katmanıdır (Aşama 17.2).
- **Kullanıcıya dönük aday evren:** 10.975 − 419 = **10.556** kimlik
  (`syntax:keyword` 40 + `builtins:*` 152 + `module:*` 10.364).
- **Katalog dışı yüzey:** 14 yerleşik tipin **227** metodu (`str` 47, `list`
  11, `dict` 11 vb.) katalogda `module:class.method` olarak yer almaz;
  ayrı envanterdir (`INVENTORY.json` → `python_metotlari`). PARS'ın 35
  standart modülü de CPython katalog kategorileriyle birebir örtüşmez.

**Mevcut kapsam (1.0.6 tabanı, `INVENTORY.json`, Python 3.12.10 / Windows):**

| Gösterge | Gerçek değer | Oran |
| --- | ---: | ---: |
| Python yerleşikleri (`builtins` canlı tarama) | 150 içinden **68** eşlenen | **%45,33** |
| PARS yerleşikleri (`PARS_BUILTINS`) | 125 içinden 112 eşlenen | %89,60 |
| 14 yerleşik tipin metotları | 227 metottan **23** eşlenen; tip başına ortalama | **%22,91** |
| İstisna adları | 66 Türkçe kayıt / 32 benzersiz Python sınıfı | — |
| Anahtar kelime eşlemesi | 62 kayıt / 39 benzersiz Python anahtar kelimesi | — |
| Dinamik köprü ad eşlemesi | 50 | — |
| Elle yazılmış PARS standart modülü | **35** | — |
| PyPI başlangıç kataloğu (PARS'ın kendi listesi) | 15 kategori / 75 paket | — |

Uyarı: 68/150 oranı canlı Python 3.12.10 `builtins` taramasının oranıdır;
katalogdaki 3.15 `builtins:*` toplamı 152'dir. İki sayı farklı evren ve
farklı tarihlerdir; doğrudan birbirine bölünmemelidir. Ayrıca PyPI'ın canlı
depo sayıları (979.172 proje / 10.650.254 release / 24.146.212 dosya,
2026-12-24T17:37:30Z) depo genelidir; 3.0–3.15 uyumlu paket sayısı
değildir ve bu tabloya eklenmez.

### 3.3 Sürüm başına kademeli dağıtım (öneri)

Aşağıdaki tablo, 10.975 aktif katalog kimliği içinden **kullanıcıya dönük
Türkçe ad/erişim hedefi** olan kümülatif sayıyı gösterir. Yüzdeler hem
10.975'e hem 10.556'lık kullanıcıya dönük evrene göre verilmiştir.
**1.0.6–1.1.3** arası satırlar `ROADMAP.json` → `surum_dagitimi` ile
uyumludur; 1.2.0–2.0.0 dalgaları ek öneridir. Hiçbir satır "katalogun
tamamı Türkçeleştirildi" anlamına gelmez.

| Sürüm | ROADMAP aşamaları | Odak | Kümülatif katalog içi Türkçe hedef | 10.975'e oran | 10.556'ya oran | 14 tip metot hedefi |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **1.0.6** | 0–2, 21–22 | Türkçe çekirdek (29 harf, harf dönüşümleri, kimlik/NFD, `türkçe` modülü), otopilot, 3.0–3.15 kataloğu, belge/doğrulama ve aday/kararlı sürüm | **0** yeni katalog kimliği (taban: 68/150 yerleşik, 23/227 metot, 35 modül, 50 köprü adı korunur) | %0,00 | %0,00 | 23/227 (mevcut, %22,91 ortalama) |
| **1.0.7** | 3–4 | Tokenizer/parser sağlamlaştırma, anahtar kelime kapsamı ve bağlam testleri | 40 (`syntax:keyword` 40/40) | %0,36 | %0,38 | 23/227 |
| **1.0.8** | 5–6 | Yerleşik fonksiyonlar + 14 temel tip metotları | 120 (+`builtins:constant` 10, `builtins:type` 21, `builtins:function` 49) | %1,09 | %1,14 | **114/227 (%50)** |
| **1.0.9** | 7–10 | İstisna hiyerarşisi, sınıf/nesne modeli, fonksiyon/dekoratör, üreteçler | 192 (+`builtins:exception` 72 → tüm `builtins:*` 152/152) | %1,75 | %1,82 | **159/227 (%70)** |
| **1.1.0** | 11–13 | Eşzamansızlık, kalıp eşleştirme, tip açıklamaları ve `typing` | 292 (+`typing` 100: `module:function` 50, `module:class` 30, `module:data` 20) | %2,66 | %2,77 | **204/227 (%90)** |
| **1.1.1** | 14–16 | Standart kütüphane derinliği, harici Python paketleri, yerel PARS paketleri | 1.292 (+1.000: çekirdek stdlib modülleri — `os`, `sys`, `pathlib`, `json`, `re`, `math`, `datetime`, `collections`, `itertools`, `functools`, `asyncio` vb.) | %11,77 | %12,24 | **227/227 (%100)** |
| **1.1.2** | 17–18 | AST/derleyici katmanı, performans/bellek; iç/diagnostik 419 kimliğin triyajı | 1.692 (+400 AST/derleyici ve performans ile ilgili kamu API'si) | %15,42 | %16,03 | 227/227 |
| **1.1.3** | 19–20 | Geliştirici araçları, regresyon ve uyumluluk taraması; kararlılık dalgası | 1.992 (+300 uyumluluk/geriye dönük köprü) | %18,15 | %18,87 | 227/227 |
| **1.2.0** | (yeni standart kütüphane dalgası 2) | Çekirdek veri/dosya/metin modülleri | 2.692 (+700) | %24,53 | %25,50 | 227/227 |
| **1.3.0** | (dalga 3) | Eşzamansızlık, ağ, HTTP, günlük, test, e-posta/soket/SSL | 3.492 (+800) | %31,82 | %33,08 | 227/227 |
| **1.4.0** | (dalga 4) | XML/HTML, veritabanı, arşiv, yapılandırma, argüman ayrıştırma | 4.292 (+800) | %39,11 | %40,66 | 227/227 |
| **1.5.0** | (dalga 5) | Veri tipleri, ondalık/kesir/istatistik, dizi/struct, enum/dataclasses | 4.992 (+700) | %45,49 | %47,29 | 227/227 |
| **1.6.0** | (dalga 6) | Süreç/iş parçacığı, inceleme, içe aktarma, AST, profilleme | 5.592 (+600) | %50,95 | %52,97 | 227/227 |
| **1.7.0** | (dalga 7) | Kalan öncelikli modüller (platforma özgü/GUI dâhil seçili) | 5.992 (+400) | %54,60 | %56,76 | 227/227 |
| **1.8.0** | (dalga 8) | Kullanıcıya dönük evrenin en az %60'ına ulaşma kapısı | **6.334** (+342) | **%57,71** | **%60,00** | 227/227 |
| **1.9.0** | kararlılık ve triyaj | Kalan modüllerin "Türkçe ad / İngilizce adla erişilir / iç" sınıflandırması; kırıcı değişiklik hazırlığı | 6.334 (sabit) | %57,71 | %60,00 | 227/227 |
| **2.0.0** | MAJOR kapı | Tüm 10.975 aktif kimliğin triyajı tamam; en az 6.334 kullanıcıya dönük kimliğe Türkçe ad/erişim; kalan ~4.222 kimlik gerekçeli "İngilizce adla" veya "iç/diagnostik"; 2.409 kaldırılmış kimlik uyumluluk uyarısı olarak belgelenir | **6.334** (+0; triyaj %100) | %57,71 | %60,00 | 227/227 |

**Tablo nasıl okunur?**

- 1.0.6'da katalog içi yeni Türkçe API hedefi **yoktur**; 1.0.6'da eklenen
  Türkçe çekirdek (harf dönüşümleri, kimlik doğrulama, NFC/NFD, `türkçe`
  modülü) CPython kataloğunun kategorilerinde yer almayan PARS'a özgü
  katmanlardır. Bu bilinçli bir dürüstlüktür: 1.0.6 "tüm Python API'sini
  Türkçeleştirdi" iddiasında değildir.
- Aşama dağılımı (`ROADMAP.json` → `surum_dagitimi`): 3–4 → 1.0.7;
  5–6 → 1.0.8; 7–10 → 1.0.9; 11–13 → 1.1.0; 14–16 → 1.1.1; 17–18 → 1.1.2;
  19–20 → 1.1.3. 14 tip metodunun 227'si 1.1.1'de tamamlanır.
- `module:class.method` kategorisi tek başına 5.051 mevcut kimliktir (%46,02)
  ve ilk sırada `tkinter` (681), `xml` (407), `email` (203), `asyncio` (193),
  `multiprocessing` (158) gelir. Bu dağılım, 1.1.1 sonrası dalgaların neden
  çok sayıda sürüme yayıldığını ve bazı modüllerin (GUI/grafik) "İngilizce
  adla erişilir" olarak sınıflandırılabileceğini gösterir.
- 2.0.0 hedefi **%100 Türkçe ad** değildir; %100 **triyaj** ve kullanıcıya
  dönük evrenin en az %60'ına Türkçe ad/erişim hedefidir. Bu hedef bir
  taahhüt değil, sürüm planı güncellemeleriyle revize edilebilir bir
  plandır.

### 3.4 İlk hedeflerin kategori kırılımı

| Hedef sürüm | `syntax:keyword` | `builtins:constant` | `builtins:type` | `builtins:function` | `builtins:exception` | `module:*` (kümülatif) | 14 tip metodu | Kümülatif kullanıcıya dönük |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.0.6 | 0 | 0 | 0 | 0 | 0 | 0 | 23/227 | 0 |
| 1.0.7 | 40/40 | 0 | 0 | 0 | 0 | 0 | 23/227 | 40 |
| 1.0.8 | 40/40 | 10/10 | 21/21 | 49/49 | 0/72 | 0 | 114/227 | 120 |
| 1.0.9 | 40/40 | 10/10 | 21/21 | 49/49 | 72/72 | 0 | 159/227 | 192 |
| 1.1.0 | 40/40 | 10/10 | 21/21 | 49/49 | 72/72 | 100 (`typing`) | 204/227 | 292 |
| 1.1.1 | 40/40 | 10/10 | 21/21 | 49/49 | 72/72 | 1.100 | 227/227 | 1.292 |

Not: 14 tip metodunun PARS'taki mevcut eşlemeleri `METOT_ESLEME` (25 kayıt,
23 eşlenen Python metodu) üzerindendir; `büyük_harf`/`küçük_harf` yeni
adları `upper`/`lower` ile aynı hedefe gider ve `sil`/`güncelle` çalışma
zamanı köprüsüyle çözülür.

## 4. Uygulanabilir aşama listesi

### 4.1 1.0.6 için somut kabul kriterleri

**A. Türkçe çekirdek doğrulaması (mevcut çalışma ağacı)**

- [x] `pars/cekirdek/turkce.py`: 29 küçük + 29 büyük harf; `kucuk_harf`/
      `küçük_harf`, `buyuk_harf`/`büyük_harf`, `baslik_harf`/`başlık_harf`;
      `kimlik_dogrula`, `python_kimlik_dogrula`; `nfc`, `nfd`,
      `nfc_olmayanlar`, `normalizasyon_cekismeleri`.
- [x] `pars/standart/turkce.py`: 35. standart modül; `pars.standart.__all__`
      içinde `turkce`; `STANDART_MODULLER` içinde `türkçe`/`turkce`.
- [x] `PARS_BUILTINS` 10 yeni ad (5 çift), toplam 125; `METOT_ESLEME` 25;
      `ekle`/`sil`/`güncelle` çalışma zamanı köprüsü; `fonksiyon sil` adı
      korunur.
- [x] Tokenizer birleşik işaretleri tanımlayıcı devamında kabul eder;
      `kimlik_dogrula` bunları reddeder.
- [x] Otopilot kod tabanı, `.autopilot/` dosyaları, CPython 3.0–3.15
      kataloğu (13.384 / 10.975 / 2.409) ve PyPI anlık görüntüsü.

**B. 1.0.6 kapanış kapıları (tamamlanma durumu)**

- [x] **H3 düzeltmesi:** `pars/standart/turkce.py` içine
      `lower = kucuk_harf`, `upper = buyuk_harf` köprü takma adları eklendi
      (commit `ed7f87c`); `türkçe.küçük_harf("İSTANBUL")` → `istanbul`,
      `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`,
      `türkçe.upper("i")` → `İ`; `"I".küçük_harf()` → `i` korunur.
      Regresyon testleri `test_turkce_dil.py` içindedir.
- [x] **H1 (`1.7`):** alfabe, harf dönüşümleri, kimlik doğrulama, NFC/NFD,
      tokenizer birleşik işaret, `türkçe` modülü ve 10 yeni yerleşik için
      regresyon testleri (`test_turkce_dil.py`); `1.7` `passed`.
- [x] **H2 (`2.6`):** standart modül/köprü dokümantasyonu + `test_standart_duman.py`
      (35 modül); `2.6` `passed`.
- [x] **H4–H8:** `hariç*` (PEP 654, 3.11+), `fonksiyon f[T]` (PEP 695, 3.12+),
      `ş"..."`/`Ş"..."` (PEP 750, 3.14+), `tembel içe_aktar` (PEP 810, 3.15+)
      ve `hariç A, B:` (PEP 758, 3.14+) için çeviri + AST/analiz + sürüme
      duyarlı testler eklendi (`test_turkce_dil.py`). `tip Sayi = int` yalnız
      AST/denetim katmanında kaldı (`kismi`). `parse_ast` PEP 758 parantezsiz
      çoklu `hariç` ve PEP 810 `tembel içe_aktar` biçimlerini henüz
      ayrıştırmıyor; `ş"..."` destekli, `t"..."` henüz değil.
- [x] **H9:** `0.1` ve `0.2` `passed`; `state.py` ASAMA-0 sentinel ve bozuk
      kilit zamanı devralma düzeltmeleri yapıldı; `test_pars_autopilot.py`
      **91 → 97 test** (bozuk/eksik/`None` kilit zamanı devralma, taze kilit
      reddi, ASAMA-0 `in_progress` `aktif_asama` korunması); `kontrol`/testler
      eklendi.
- [x] **Test ve CI (nihai koşu):** nihai tam koşu (25 Aralık 2026) **2115
      passed, 3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**
      (Python 3.12'de atlanan sürüme duyarlı PEP 750 `ş"..."`, PEP 758
      `hariç A, B:`, PEP 810 `tembel içe_aktar` çalışma zamanı testleri; 0
      başarısız; `flake8`, `mypy`, `pars --denetle` temiz). Nihai kayıt
      `.autopilot/PROGRESS.json` `2026-12-24-02` (2 kayıt); CI matrisi sistem
      Python 3.10–3.15 ve `%84` kapsam eşiğini çalıştırır.
- [x] **Sürüm geçişi (21.1):** `pars/__init__.py` `__version__` = `1.0.6`;
      `vscode-uzantisi/package.json` = `1.0.6`; `.autopilot/VERSION.json`
      mevcut `1.0.6` / sonraki `1.0.7` / hedef `1.0.7`; `STATE`/`ROADMAP`
      `mevcut_surum: 1.0.6`, `hedef_surum: 1.0.7`; `21.1` `passed`;
      `test_surum.py` geçti; `python -m tools.pars_autopilot surum` → mevcut
      `1.0.6`, sonraki `1.0.7`.
- [x] **Belge ve değişiklik günlüğü:** bu belgeler; kök `CHANGELOG.md`
      1.0.6 girişi `[1.0.6] - 2026-12-25` olarak yayın gövdesine hazır.
- [ ] **Yayın adımı:** `v1.0.6` etiketi; `yayin.yml` ile PyPI
      (`pars-turkce-dil`) + GitHub Release; `web.yml` ile GitHub Pages;
      `21.2`, `22.1`, `22.2` **yayın adımı bekliyor**. Bu adım kullanıcının
      açık yayın yetkisiyle prosedüre göre yürütülür; otopilot kendi başına
      yayın yapmaz.

### 4.2 1.0.6'da yapılmayacaklar

- `değişken`, `işlev`, `döngü` anahtar kelimeleri eklenmeyecek (bkz. 1.3).
- `yaz` (`print`) ve `yazdır` (`repr`) davranışları değiştirilmeyecek;
  `yazdır` `print`'e çevrilmeyecek.
- `frozendict` ve `sentinel` için Türkçe yerleşik adlar eklenmeyecek
  (1.0.8 builtins dalgasına planlandı).
- 3.0–3.15 standart kütüphane API'lerinin toplu Türkçeleştirmesi
  yapılmayacak (1.1.x dalgaları; bkz. bölüm 3).
- Kaldırılmış 2.409 kimlik için Türkçe ad üretilmeyecek; yalnızca
  uyumluluk/uyarı değerlendirmesi yapılacak.
- `python_surumleri.json` içindeki 91 özellikten `planlandi` (17) veya
  `kismi` (20) olanların tamamı 1.0.6'da tamamlanmış sayılmayacak; H4–H8
  biçimleri sürüme duyarlı testlerle doğrulandı, `tip Sayi = int` bilinçli
  olarak yalnız AST/denetim katmanında (`kismi`) bırakıldı.
- Otopilot kendi başına `main` push, etiket, Release veya PyPI yayını
  yapmayacak; `.github/workflows/otopilot.yml` en fazla durum PR'ı açar.
- Bu belge güncellemesi `.autopilot/ROADMAP.json` dosyasını değiştirmez;
  1.1.3 sonrası 1.2.0–2.0.0 dalgaları planda ek öneri olarak kalır.

### 4.3 Kaynaklar ve URL listesi

Aşağıdaki URL'ler 2026-12-24 tarihinde HTTP 200 ile doğrulanmıştır.

**CPython What's New (16 dal + dizin):**

- https://docs.python.org/3/whatsnew/index.html
- https://docs.python.org/3/whatsnew/3.0.html
- https://docs.python.org/3/whatsnew/3.1.html
- https://docs.python.org/3/whatsnew/3.2.html
- https://docs.python.org/3/whatsnew/3.3.html
- https://docs.python.org/3/whatsnew/3.4.html
- https://docs.python.org/3/whatsnew/3.5.html
- https://docs.python.org/3/whatsnew/3.6.html
- https://docs.python.org/3/whatsnew/3.7.html
- https://docs.python.org/3/whatsnew/3.8.html
- https://docs.python.org/3/whatsnew/3.9.html
- https://docs.python.org/3/whatsnew/3.10.html
- https://docs.python.org/3/whatsnew/3.11.html
- https://docs.python.org/3/whatsnew/3.12.html
- https://docs.python.org/3/whatsnew/3.13.html
- https://docs.python.org/3/whatsnew/3.14.html
- https://docs.python.org/3/whatsnew/3.15.html

**Sürüm ve zaman çizelgesi kaynakları:**

- https://devguide.python.org/versions/ — 3.15 ilk sürüm 2026-10-09;
  3.0–3.15 dal tarihleri; destek durumları.
- https://www.python.org/downloads/release/python-3150/ — Python 3.15.0.
- https://www.python.org/downloads/release/python-3153/ — Python 3.15.3
  (8 Aralık 2026); kaynak arşivi `Python-3.15.3.tgz`, SHA-256
  `c2ff884704a084b8c9ef7b63f4ab2f1c533901fad36be52cfac6835be8e6baf6`
  (katalogdaki `kaynaklar` kaydıyla aynı).
- https://www.python.org/ftp/python/ — CPython resmi kaynak arşivleri
  (katalogdaki 16 arşivin indirme kökü).
- https://pypi.org/ — PyPI anlık görüntüsü (2026-12-24T17:37:30Z; depo
  geneli 979.172 proje / 10.650.254 release / 24.146.212 dosya).

**PEP'ler (bu belgede atıf yapılanlar):**

- https://peps.python.org/pep-3131/ (Unicode tanımlayıcılar, Python 3.0)
- https://peps.python.org/pep-0572/ (walrus, Python 3.8)
- https://peps.python.org/pep-0584/ (sözlük birleştirme, Python 3.9)
- https://peps.python.org/pep-0634/ (yapısal kalıp eşleştirme, Python 3.10)
- https://peps.python.org/pep-0654/ (istisna grupları, Python 3.11)
- https://peps.python.org/pep-0695/ (tür parametreleri, Python 3.12)
- https://peps.python.org/pep-0750/ (şablon dizeleri, Python 3.14)
- https://peps.python.org/pep-0810/ (açık tembel içe aktarma, Python 3.15)
- https://peps.python.org/pep-0814/ (`frozendict`, Python 3.15)
- https://peps.python.org/pep-0661/ (`sentinel`, Python 3.15)

**Depo içi kaynaklar:**

- [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json)
- [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json)
- [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json)
- [`tools/pars_autopilot/veriler/python_surumleri.json`](../tools/pars_autopilot/veriler/python_surumleri.json)
- [`pars/cekirdek/turkce.py`](../pars/cekirdek/turkce.py),
  [`pars/standart/turkce.py`](../pars/standart/turkce.py)
- [`pars/cekirdek/ceviri.py`](../pars/cekirdek/ceviri.py),
  [`pars/cekirdek/esleme.py`](../pars/cekirdek/esleme.py),
  [`pars/cekirdek/metot_koprusu.py`](../pars/cekirdek/metot_koprusu.py)
- [`testler/test_turkce_dil.py`](../testler/test_turkce_dil.py),
  [`testler/test_pars_autopilot.py`](../testler/test_pars_autopilot.py),
  [`testler/test_cpython_tarayici.py`](../testler/test_cpython_tarayici.py)
- [`.github/workflows/otopilot.yml`](../.github/workflows/otopilot.yml)
- [`dokuman/PYTHON_SOZDIZIMI_KAPSAMI.md`](PYTHON_SOZDIZIMI_KAPSAMI.md)

**Doğrulanamayan / sınırlı kaynaklar:**

- 3.0–3.15 arası her PEP'in tek tek resmî sayfası bu belge için ayrıca
  çekilmemiştir; özellik listeleri `python_surumleri.json` (What's New
  derlemesi) ve yukarıdaki dal What's New sayfalarına dayanır. Bir PEP
  numarası yalnızca bu ikisinden en az biriyle doğrulandığında yazılmıştır.
- PyPI canlı sayıları anlık görüntüdür; sayfa her sorguda değişir. Depodaki
  `pypi_durumu` kaydı 2026-12-24T17:37:30Z anına aittir.
- 3.14/3.15 kaynaklarının `Lib/*.py` AST taraması Python 3.12 yorumlayıcısıyla
  yapıldığı için yeni sözdizimi içeren dosyalarda regex yedeği kullanılmıştır;
  3.15 için 19 dosya `regex_yedek_dosyalar` içinde listelenmiştir. 3.14 için
  aynı ayrıntı katalogda ayrı bir istatistik alanı olarak **yer almaz**
  (doğrulanamadı).
