# PARS 1.0.6 Uyarlama Planı — Python 3.0'dan 3.15'e Kademeli Türkçeleştirme

> **Belge durumu:** Araştırma ve planlama belgesi. Bu belgedeki "1.0.6
> hedefi" ve "planlandı" maddeleri **hayata geçirilmiş sayılmaz**;
> yalnızca "tamamlandı" etiketli maddeler çalışma ağacında mevcuttur.
> Sürüm hâlâ `1.0.5`'tir; 1.0.6 yayımlanmamıştır.
>
> **Kaynaklar:** [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json)
> (16 CPython arşivi, 3.0.1–3.15.3; oluşturma 2026-12-24T17:39:33Z),
> [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json) (canlı tarama,
> Python 3.12.10 / Windows), [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json),
> [`tools/pars_autopilot/veriler/python_surumleri.json`](../tools/pars_autopilot/veriler/python_surumleri.json)
> (16 sürüm / 90 öne çıkan özellik), resmî CPython What's New sayfaları ve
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

Bu bölüm, 1.0.6'da **çalışma ağacında hâlihazırda tamamlanmış** olan Türkçe
çekirdek özellikler ile 1.0.6 kapsamında **hedeflenen** (henüz tamamlanmamış)
maddeleri ayırır. Her maddede Python karşılığı, resmî kaynak, PARS adı,
durum ve geriye uyumluluk notu verilir.

### 1.1 Tamamlanan Türkçe çekirdek (çalışma ağacında mevcut)

| # | Python sürümü / özellik ve resmî kaynak | PARS karşılığı (Türkçe ad / anahtar kelime) | Durum | Geriye uyumluluk notu |
| --- | --- | --- | --- | --- |
| 1 | Python 3.0 — Unicode tanımlayıcılar, [PEP 3131](https://peps.python.org/pep-3131/), [What's New 3.0](https://docs.python.org/3/whatsnew/3.0.html) | 29 küçük + 29 büyük Türk harfi (`KUCUK_HARFLER`, `BUYUK_HARFLER`, `HARFLER` = 58 karakter); çekirdek kimlik kümesi: ASCII harf + 29 Türkçe harf + `_`, devamında ASCII rakamlar | **tamamlandı** (`pars/cekirdek/turkce.py`) | Yeni sabitler; mevcut ASCII tanımlayıcılar aynen geçerli. `q`, `w`, `x` Türk alfabesinde yoktur ama ASCII uyumluluk için tanımlayıcı kümesindedir. |
| 2 | Python 3.0 — `str.lower()`, `str.upper()`, `str.title()` davranışı; Türkçe `I/İ` kuralı | `küçük_harf` / `kucuk_harf` (`I→ı`, `İ→i`), `büyük_harf` / `buyuk_harf` (`i→İ`, `ı→I`), `başlık_harf` / `baslik_harf` (sözcük başı Türkçe büyük, kalanı Türkçe küçük); `türkçe` modülünde `kucuk_harf`, `buyuk_harf`, `baslik` / `başlık` | **tamamlandı** | Yeni adlar eklemelidir; mevcut `küçült`/`büyüt` metot eşlemeleri Python `lower()`/`upper()` olarak kalır. `.küçük_harf()` metodu Türkçe değil Python `lower()` davranışı verir; Türkçe kural için bağımsız `küçük_harf(...)` kullanılır. |
| 3 | Python 3.0 — PEP 3131 kimlik kuralı ve `str.isidentifier()` | `kimlik_dogrula` / `kimlik_doğrula` (PARS çekirdek standardı; anahtar kelime denetimi yapmaz), `python_kimlik_dogrula` / `python_kimlik_doğrula` (`str.isidentifier()`) | **tamamlandı** | PARS çekirdek kümesi Python XID kümesinden daha dardır; birleşik işaretli NFD yazım çekirdek doğrulamada reddedilir. |
| 4 | Unicode UAX #15 / PEP 3131 — NFC/NFD normalizasyonu | `nfc`, `nfd`, `nfc_olmayanlar`, `normalizasyon_cekismeleri` (`pars.cekirdek.turkce` ve `türkçe` modülünde; PARS yerleşiği **değildir**); tokenizer birleşik işaretleri tanımlayıcı devamında kabul eder (`U+0300–U+036F` ve ilgili bloklar) | **tamamlandı** | Kullanıcı adı otomatik dönüştürülmez; çakışma **tespit edilip raporlanır** (`nfc_olmayanlar`, `normalizasyon_cekismeleri`). Kaynakta NFC yazımı esastır. |
| 5 | PARS'a özgü (Python stdlib karşılığı yok) — 35. standart modül | `türkçe` / `turkce` modülü (`pars.standart.turkce`, `pars.standart.__all__` içinde `turkce`); `içe_aktar türkçe`, `içe_aktar turkce`, `den_aktar türkçe içe_aktar büyük_harf` | **tamamlandı** (kayıt ve dışa aktarım); **1.0.6 hedefi**: aşağıdaki modül üyesi çağrı çakışmasının giderilmesi | 35. modül olarak eklenir; mevcut 34 modül etkilenmez. `pars.standart.turkce.__all__` içinde `nfc`/`nfd` yoktur (yalnız çekirdekte). |
| 6 | PARS'a özgü — yeni Türkçe yerleşik ad çiftleri | `PARS_BUILTINS` içine 10 ad (5 çift): `küçük_harf`/`kucuk_harf`, `büyük_harf`/`buyuk_harf`, `başlık_harf`/`baslik_harf`, `kimlik_doğrula`/`kimlik_dogrula`, `python_kimlik_doğrula`/`python_kimlik_dogrula`; toplam **125** PARS yerleşiği | **tamamlandı** | Eklemelidir; mevcut 115 PARS yerleşiği korunur. `yaz` = `print`, `yazdır` = `repr` ayrımı değişmez. |
| 7 | PARS'a özgü — metot eşlemesi ve çeviri istisnaları | `METOT_ESLEME` 21 → **25** kayıt: `büyük_harf`→`upper`, `küçük_harf`→`lower`, `sil`→`remove`, `güncelle`→`update`; `ekle`, `sil`, `güncelle` için çevirici yerine çalışma zamanı köprüsü (`_KOPRU_ILE_COZULEN_METOTLAR`); `fonksiyon sil(...)` / `def sil(...)` tanımında `sil` adı korunur | **tamamlandı** (`pars/cekirdek/ceviri.py`, `esleme.py`, `metot_koprusu.py`) | `sil` deyimi hâlâ `del`'dir; noktadan sonra `liste.sil(x)` çalışma zamanı köprüsüyle `remove`'a gider. `güncelle` metodu `parskur güncelle` komutundan bağımsızdır. |
| 8 | PARS'a özgü — otopilot temeli ve 9-devri sürüm motoru | `tools/pars_autopilot/` (`versioning.py`, `state.py`, `inventory.py`, `cli.py`, `cpython_tarayici.py`, `veriler/`); `.autopilot/` 7 durum dosyası + `PYTHON_KATALOGU.json`; 23 aşama / 54 görev; günlük CLI | **tamamlandı (kod)**; ROADMAP'te `0.1` ve `0.2` hâlâ `pending` | Yeni araçlar mevcut PARS çalışma zamanını değiştirmez; otopilot yayın yapmaz. Ayrıntı: [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md). |
| 9 | CPython 3.0–3.15 kaynak kataloğu ve PyPI anlık görüntüsü | 16 arşiv (3.0.1–3.15.3; 367.950.866 bayt), **13.384** benzersiz kimlik, 3.15'te **10.975** mevcut, **2.409** kaldırılmış; 3.15 `builtins` **73** doğrulaması; PyPI 979.172 / 10.650.254 / 24.146.212 (depo geneli) | **tamamlandı** | Katalog bir envanterdir; PyPI sayıları 3.0–3.15 uyumlu paket sayısı değildir, Python özellik toplamına eklenemez. |
| 10 | Belgeler | Bu belge seti: Türkçe dil standardı, Türkçe API, standart kütüphane (35 modül), Python uyumluluk, sürüm politikası, otopilot, yol haritası, uyarlama planı ve değişiklik günlüğü | **tamamlandı** (bu güncelleme) | Eski modül/görev/özellik sayıları güncellendi; güncel sayılar envanter ve katalogdan doğrulandı. |

### 1.2 1.0.6 hedefi (henüz tamamlanmadı)

| # | Hedef | Neden / mevcut durum | Durum | Geriye uyumluluk notu |
| --- | --- | --- | --- | --- |
| H1 | `1.7` alfabe ve kimlik regresyon testleri | ROADMAP görevi `pending`; Kalite departmanı görevi. 29+29 harf, `küçük_harf`/`büyük_harf`/`başlık_harf`, `kimlik_dogrula`, NFC/NFD, tokenizer birleşik işaret ve `türkçe` modülü için testler gerekli | **1.0.6 hedefi** | Test eklemelidir; çalışma zamanı davranışını değiştirmez. |
| H2 | `2.6` standart modül ve köprü dokümantasyonu + testleri | Dokümantasyon bu güncellemeyle büyük ölçüde tamamlandı; testler `pending` | **1.0.6 hedefi** | — |
| H3 | `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` modül üyesi çağrısındaki çakışmayı gidermek | Çevirici, noktadan sonra gelen `küçük_harf`/`büyük_harf` çağrılarını `METOT_ESLEME` üzerinden `lower`/`upper`'a çevirir; `türkçe.küçük_harf("IŞIK")` çalışma zamanında `module 'pars.standart.turkce' has no attribute 'lower'` hatası verir (bu belge hazırlanırken doğrulandı). ASCII `türkçe.kucuk_harf` ve `den_aktar` çalışır | **1.0.6 hedefi** (kritik) | Düzeltme ya modül niteliklerinde çeviri istisnası ya da `METOT_ESLEME`/köprü kapsamının ayrıştırılmasıyla yapılmalı; çalışan `küçük_harf(...)` yerleşiği ve metot eşlemeleri bozulmamalı. |
| H4 | `hariç*` (PEP 654, Python 3.11) uçtan uca doğrulama | `ceviri.py` `hariç*` → `except*` çevirisi ve `test_ceviri.py` testi var; AST'de `yildizli` alanı ve anlambilim kuralları var; uçtan uca çalışma zamanı testi yok. Katalogda ilgili özellik hâlâ `planlandi` | **1.0.6 hedefi** | Yalnız Python 3.11+ çalışma zamanında geçerli; eski sürümlerde Python `SyntaxError` verir. Katalog durumu sahibi tarafından güncellenmeli. |
| H5 | PEP 695 tür parametreleri (Python 3.12): `fonksiyon f[T](x: T) -> T:` | `ceviri.py` çıktısı `def f[T](x: T) -> T:` olur (doğrulandı); AST'de `TipParametresi`/`TypeAlias` var. Çalışma zamanı 3.12+ gerektirir; CI 3.10–3.15 matrisli olduğundan sürüme duyarlı test gerekir. `tip Sayi = int` tür takma adı yalnız AST/denetim katmanında çalışır; çalışma zamanı çeviricisinde `tip` → `type` eşlemesi yoktur | **1.0.6 hedefi** | `tip` bir yerleşik ad (`type`) olarak da kullanıldığı için çalışma zamanı eşlemesi bağlam duyarlı olmalı; kırıcı olmamalı. |
| H6 | PEP 750 şablon dizeleri (Python 3.14): `ş"..."` / `Ş"..."` → `t"..."` | `ceviri.py` öneki `t`'ye çevirir; parser/anlambilim/tip testlerinde `ş"Merhaba {isim}"` geçer; çalışma zamanı 3.14+; uçtan uca test yok. Katalogda `planlandi` | **1.0.6 hedefi** | 3.14 öncesi çalışma zamanında `SyntaxError`; mevcut `f"..."` davranışı değişmez. |
| H7 | PEP 810 açık tembel içe aktarma (Python 3.15): `tembel içe_aktar modül`, `den_aktar modül tembel içe_aktar öge` | `ceviri.py` `tembel` kelimesini yalnız `içe_aktar` önünde `lazy`'ye çevirir; `test_ceviri.py` testleri var (`tembel = 10` değişkeni korunur). Çalışma zamanı 3.15+; uçtan uca test yok. Katalogda `planlandi` | **1.0.6 hedefi** | Yumuşak anahtar kelimedir; `tembel` adlı değişken kullanımı korunur. 3.15 öncesi çalışma zamanında `SyntaxError`. |
| H8 | PEP 758 parantezsiz `except` (Python 3.14): `hariç A, B:` | `ceviri.py` `hariç A, B:` → `except A, B:` üretir (doğrulandı); çalışma zamanı 3.14+; test bulunamadı | **1.0.6 hedefi** | 3.14 öncesi çalışma zamanında `SyntaxError`; parantezli `hariç (A, B):` her sürümde geçerli kalır. |
| H9 | Otopilot kayıt doğrulaması: `0.1` ve `0.2` | Kod mevcut; ROADMAP'te `pending`. Kalite onayı sonrası `gorev 0.1 implemented` / `gorev 0.2 implemented` ve `kontrol` temizliği | **1.0.6 hedefi** | Yalnız durum kaydı; çalışma zamanı davranışı değişmez. |
| H10 | Test, CI ve sürüm kapısı | Tam test koşusu, CI (Ubuntu/Windows, Python 3.10–3.15, `flake8`, `mypy`, `pars --denetle`, `%84` kapsam), `pars/__init__.py` → `1.0.6`, `VERSION.json` eşlemesi, `v1.0.6` etiketi ve onaylı yayın | **1.0.6 hedefi** | Sürüm yükseltmesi bu belge güncellemesinin kapsamı dışındadır; tüm kapılar geçmeden yayın yapılmaz. |

> **1.0.6'da YOK — planlandı:** `frozendict` ve `sentinel` için Türkçe
> yerleşik adlar (öneri: `dondurulmuş_sözlük` / `nöbetçi`; henüz
> uygulanmadı, 1.0.8 hedefi), `değişken` / `işlev` / `döngü` anahtar
> kelimeleri (aşağıda [1.3](#13-değişken--işlev--döngü-çatışma-analizi-ve-öneri)),
> 3.0–3.15 standart kütüphane API'lerinin toplu Türkçeleştirilmesi
> ([bölüm 3](#3-katalog-sayılarının-pars-sürümlerine-kademeli-dağıtımı)),
> `tip` tür takma adının çalışma zamanı desteği (H5 kapsamında hedeflenir,
> garanti değildir) ve katalogdaki kaldırılmış 2.409 kimliğin Türkçe adı.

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
| **3.10** | [3.10.html](https://docs.python.org/3/whatsnew/3.10.html) | 236 | PEP 634 yapısal kalıp eşleştirme (`match`/`case`), PEP 604 birleşim tipi (`X \| Y`), parantezli bağlam yöneticileri, PEP 626 kesin satır numaraları, PEP 613 `TypeAlias` ve PEP 647 `TypeGuard` | `destekleniyor`: `eşleş`/`kalıp` (çok sayıda test); `kismi`: PEP 604, parantezli `ile`; `uyumluluk`: satır numaraları; `planlandi`: `TypeAlias`/`TypeGuard` (AST'de `TypeAlias` var; çalışma zamanı `tip` eşlemesi yok) | `eşleş`/`kalıp` korunur; `tip` takma adı ve `tür_koruyucu` (TypeGuard) adayları; `eşleş` hata iletileri | **1.1.0** (typing); `tip` çalışma zamanı **1.0.6 hedefi (H5)** |
| **3.11** | [3.11.html](https://docs.python.org/3/whatsnew/3.11.html) | 297 | PEP 657 ince ayrıntılı hata konumu, PEP 654 istisna grupları ve `except*`, PEP 678 `add_note()`, PEP 673 `Self` ve PEP 646 `TypeVarTuple`, `tomllib`, `asyncio.TaskGroup` | `kismi`/`planlandi`: `hariç*` çevirisi ve AST desteği var, uçtan uca test yok, katalog `planlandi`; `uyumluluk`: hata konumu, `add_note`, `tomllib`, `TaskGroup`; statik tip katmanı `Self`/`TypeVarTuple`/`ParamSpec` destekli (1.0.5 changelog) | `hariç*` doğrulaması ve `istisna_grubu` ad önerisi; `tomllib` için Türkçe sarmalayıcı adı (`toml_oku` önerisi) | **1.0.6 hedefi (H4)**; typing **1.1.0** |
| **3.12** | [3.12.html](https://docs.python.org/3/whatsnew/3.12.html) | 249 | PEP 695 tür parametresi sözdizimi ve `type` takma adı, PEP 701 f-string biçimselleştirmesi, PEP 684 yorumlayıcı başına GIL, PEP 709 kavrama iç satırına alma, PEP 698 `@override` | `kismi`: PEP 695 (`fonksiyon f[T]` çevirisi var; `tip` takma adı yalnız AST/denetim), PEP 701 (AST f-string desteği kısmi); `uyumluluk`: PEP 709; `planlandi`: PEP 684, PEP 698 (katalog) | `fonksiyon f[T]` korunur; `tip X = ...` çalışma zamanı hedefi; `@override` için `@geçersiz_kılar` benzeri ad önerisi (uygulanmadı) | **1.0.6 hedefi (H5)**; kalanı **1.1.0** |
| **3.13** | [3.13.html](https://docs.python.org/3/whatsnew/3.13.html) | 980 (belge düzenlemesi etkisi; gerçek dil yeniliği değil) | Geliştirilmiş etkileşimli yorumlayıcı (REPL), PEP 703 deneysel serbest iş parçacıklı CPython, PEP 744 deneysel JIT, PEP 667 `locals()` değişim semantiği, `copy.replace()`, PEP 594 kaldırılan modüller, `dbm.sqlite3`; tip tarafında PEP 696/702/705/742 | `uyumluluk`: REPL, `locals()` semantiği, `copy.replace`, `dbm.sqlite3`; `planlandi`: PEP 703, PEP 744 (runtime yapılandırması); PEP 594 kaldırmaları için uyumluluk uyarıları henüz yok (Aşama 14.2) | Kaldırılan modüller (PEP 594) için Türkçe uyumluluk uyarısı; tip adları (`@geçersiz`, `SaltOkunur` önerileri) 1.1.0 typing | **1.1.0** / **1.1.1**; uyarılar **1.1.1** (Aşama 14.2) |
| **3.14** | [3.14.html](https://docs.python.org/3/whatsnew/3.14.html) | 317 | PEP 649 ve PEP 749 ertelenmiş açıklama değerlendirmesi, PEP 734 `concurrent.interpreters`, PEP 750 şablon dizeleri (`t"..."`), PEP 758 parantezsiz `except`/`except*`, PEP 765 `finally` içinde akış denetimi, PEP 784 `compression.zstd`, PEP 768 güvenli harici hata ayıklayıcı arayüzü, serbest iş parçacıklı mod resmen destekli | `kismi`: `ş"..."` → `t"..."` çevirisi ve AST testleri var, runtime 3.14+, uçtan uca test yok; `hariç A, B:` çevirisi var, test yok; `planlandi`: PEP 649/749, 734, 765, 768 (katalog); `uyumluluk`: PEP 784 | `ş"..."`/`Ş"..."` korunur; `hariç A, B:`; `sıkıştırma.zstd` sarmalayıcı adı; ertelenmiş açıklamalar | **1.0.6 hedefi (H6, H8)**; PEP 649/734 **1.1.0** |
| **3.15** | [3.15.html](https://docs.python.org/3/whatsnew/3.15.html) | 237 | PEP 810 açık tembel içe aktarma, PEP 814 `frozendict`, PEP 661 `sentinel`, PEP 798 kavramalarda açma, PEP 799 profilleme paketi ve Tachyon, PEP 686 UTF-8 varsayılan kodlama, PEP 829 paket başlangıç yapılandırması, PEP 803 serbest iş parçacıklı derlemeler için kararlı ABI, PEP 831 çerçeve işaretçileri; tip tarafında PEP 728/747/800; yeni modül `math.integer` | `destekleniyor` (çeviri): `tembel içe_aktar` → `lazy import` (`test_ceviri.py`); `kismi`: UTF-8 varsayılanı (PARS zaten UTF-8), PEP 798 (çeviri runtime'a bağlı, test yok); `planlandi`: `frozendict`, `sentinel` (katalog); `uyumluluk`: `math.integer`, `profiling` dinamik köprüyle | `tembel içe_aktar` korunur; `frozendict` → `dondurulmuş_sözlük`, `sentinel` → `nöbetçi` önerileri (1.0.8 builtins dalgası); `math.integer` için `matematik.tamsayi` adayı | **1.0.6 hedefi (H7)**; `frozendict`/`sentinel` **1.0.8** |

### 2.2 Tablo notları

- **Yeni katalog kimliği sayıları** `PYTHON_KATALOGU.json` →
  `yeni_eklenenler_surume_gore` alanından alınmıştır. 3.0 başlangıç dalı
  olduğu için bu alanda kaydı yoktur; 3.0'daki katalog kimliği toplamı
  7.329'dur. 3.13'teki 980 artış büyük ölçüde belge yönergesi adı
  değişikliklerinden kaynaklanır (ör. `curses.panel.Panel.above` →
  `curses.panel.panel.above`), dil özelliği sayısı değildir.
- **PARS durumları** `python_surumleri.json` (90 öne çıkan özellik) ile
  `pars/cekirdek/` kaynak kodu ve `testler/` üzerinden kontrol edilmiştir.
  Çeviri/AST desteği bulunup uçtan uca çalışma zamanı testi bulunmayan
  biçimler `kismi` sayılmıştır; katalogun "planlandi" kaydı ile kod
  gerçeği arasında fark varsa bu tabloda ayrıca belirtilmiştir.
- **Sürüm eşlemesi** bu belgede önerilen kademeli dağıtımdır
  ([bölüm 3](#3-katalog-sayılarının-pars-sürümlerine-kademeli-dağıtımı)).
  Mevcut `.autopilot/ROADMAP.json` aşamaları 1.0.6 hedefi altında
  tutmaktadır; bu tablodaki 1.0.7+ sürümleri birer **öneridir** ve
  ROADMAP güncellenmeden bağlayıcı değildir.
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

**Mevcut kapsam (1.0.5/1.0.6 başlangıç tabanı, `INVENTORY.json`,
Python 3.12.10 / Windows):**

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
Hiçbir satır tamamlanmış değildir; 1.0.6 dışındaki sürümler öneridir.

| Sürüm | ROADMAP aşamaları (öneri) | Odak | Kümülatif katalog içi Türkçe hedef | 10.975'e oran | 10.556'ya oran | 14 tip metot hedefi |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **1.0.6** | 0–2 (+ belge) | Türkçe çekirdek (29 harf, harf dönüşümleri, kimlik/NFD), 35. modül `türkçe`, otopilot, 3.0–3.15 kataloğu, belge ve doğrulama | **0** yeni katalog kimliği (taban: 68/150 yerleşik, 23/227 metot, 35 modül, 50 köprü adı korunur) | %0,00 | %0,00 | 23/227 (mevcut, %22,91 ortalama) |
| **1.0.7** | 3–4 | Tokenizer/parser sağlamlaştırma, anahtar kelime kapsamı ve bağlam testleri | 40 (`syntax:keyword` 40/40) | %0,36 | %0,38 | 23/227 |
| **1.0.8** | 5–6 | Yerleşik fonksiyonlar + 14 temel tip metotları | 120 (+`builtins:constant` 10, `builtins:type` 21, `builtins:function` 49) | %1,09 | %1,14 | **114/227 (%50)** |
| **1.0.9** | 7–10 | İstisna hiyerarşisi, sınıf/nesne modeli, fonksiyon/dekoratör, üreteçler | 192 (+`builtins:exception` 72 → tüm `builtins:*` 152/152) | %1,75 | %1,82 | **159/227 (%70)** |
| **1.1.0** | 11–13 | Eşzamansızlık, kalıp eşleştirme, tip açıklamaları ve `typing` | 292 (+`typing` 100: `module:function` 50, `module:class` 30, `module:data` 20) | %2,66 | %2,77 | **204/227 (%90)** |
| **1.1.1** | 14–16 | Standart kütüphane derinliği, harici Python paketleri, yerel PARS paketleri | 1.292 (+1.000: çekirdek stdlib modülleri — `os`, `sys`, `pathlib`, `json`, `re`, `math`, `datetime`, `collections`, `itertools`, `functools`, `asyncio` vb.) | %11,77 | %12,24 | **227/227 (%100)** |
| **1.1.2** | 17–19 | AST/derleyici katmanı, performans/bellek, geliştirici araçları; iç/diagnostik 419 kimliğin triyajı | 1.692 (+400 geliştirici aracı/derleyici ile ilgili kamu API'si) | %15,42 | %16,03 | 227/227 |
| **1.1.3** | 20 | Regresyon ve uyumluluk taraması; kararlılık dalgası | 1.992 (+300 uyumluluk/geriye dönük köprü) | %18,15 | %18,87 | 227/227 |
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
- 5. ve 6. aşamalar (yerleşikler ve metotlar) 1.0.8'de; 7–17. aşamalar
  1.0.9–1.1.2 arasında ele alınır. 14 tip metodunun 227'si 1.1.1'de
  tamamlanır.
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

**B. 1.0.6 kapanış kapıları (tamamlanmamış — yapılacaklar)**

- [ ] **H3 düzeltmesi:** `türkçe.küçük_harf(...)` ve `türkçe.büyük_harf(...)`
      çağrılarının çalışma zamanında `lower`/`upper`'a yanlış çevrilmesini
      önle; `küçük_harf(...)` yerleşiği, `türkçe.kucuk_harf(...)` ve
      metot eşlemeleri çalışmaya devam etsin. Regresyon testi ekle.
- [ ] **H1 (`1.7`):** alfabe, harf dönüşümleri, kimlik doğrulama, NFC/NFD,
      tokenizer birleşik işaret, `türkçe` modülü ve 10 yeni yerleşik için
      Kalite departmanı regresyon testleri; `gorev 1.7 implemented` →
      doğrulama sonrası `passed`.
- [ ] **H2 (`2.6`):** standart modül/köprü dokümantasyonu (bu belge seti
      kapsamında büyük ölçüde tamam) + testler; `gorev 2.6 implemented` →
      `passed`.
- [ ] **H4–H8:** `hariç*`, PEP 695 (`fonksiyon f[T]`), şablon dizesi
      (`ş"..."`), `tembel içe_aktar` ve `hariç A, B:` için Python sürümüne
      duyarlı uçtan uca testler; `tip` takma adı ya çalışma zamanında
      desteklenir ya da sınır açıkça belgelenir. Katalogdaki ilgili
      `planlandi` kayıtlarının sahibi (Çekirdek/Kalite) tarafından
      güncellenmesi için öneri ilet.
- [ ] **H9:** `0.1` ve `0.2` görevlerinin Kalite onayıyla `implemented`/
      `passed` yapılması; `python -m tools.pars_autopilot kontrol` → temiz.
- [ ] **Test ve CI:** yerel tam `pytest` + CI matrisi (Ubuntu/Windows,
      Python 3.10–3.15), `flake8`, `mypy`, `pars --denetle` temiz/hatalı
      örnekleri ve `%84` kapsam eşiği geçmeli. **Başlangıç tabanı: 1826
      passed (5 dk 25 sn); `parsc`/native hariç 1768 passed.** Bu sayılar
      1.0.6 değişiklikleri sonrası final sayı değildir.
- [ ] **Belge ve değişiklik günlüğü:** bu güncellemedeki belgeler; kök
      `CHANGELOG.md` 1.0.6 girişi "yayımlanmadı" notundan çıkarılıp
      tamamlanınca yayınlanabilir hâle getirilir.
- [ ] **Sürüm kapısı:** `pars/__init__.py` `__version__` = `1.0.6`;
      `python -m tools.pars_autopilot surum --yaz` ve `kontrol`; `v1.0.6`
      etiketi; `yayin.yml` ile PyPI (`pars-turkce-dil`) + GitHub Release;
      `web.yml` ile GitHub Pages. Bu adım yalnızca tüm önceki kapılar geçince
      ve kullanıcıdan alınan açık yayın yetkisiyle yapılır.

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
- `python_surumleri.json` içindeki 90 özellikten `planlandi` (21) veya
  `kismi` (18) olanların tamamı 1.0.6'da tamamlanmış sayılmayacak; yalnızca
  H4–H8'de belirtilen biçimler uçtan uca doğrulanacak.
- Otopilot kendi başına `main` push, etiket, Release veya PyPI yayını
  yapmayacak.
- `.autopilot/ROADMAP.json` üzerinde bu belge güncellemesi kapsamında
  değişiklik yapılmayacak; çok sürümlü dağıtım önerisinin uygulanması
  ROADMAP güncellemesi gerektirir.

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
