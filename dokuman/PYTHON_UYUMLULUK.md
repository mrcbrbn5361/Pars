# Python Uyumluluk Modeli

> Sayılar ve durum etiketleri
> [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json),
> [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json) ve
> [`tools/pars_autopilot/veriler/python_surumleri.json`](../tools/pars_autopilot/veriler/python_surumleri.json)
> içindeki gerçek verilerden alınmıştır. "Planlandı" etiketli maddeler
> **hayata geçirilmemiştir**.

PARS, Python'u yeniden uygulamaz; **Python çalışma zamanı üzerine kurulu bir
transpiler** olduğu için iki ayrı envanter vardır:

1. **Öne çıkan özellik özeti (`python_surumleri.json`):** 16 sürüm / **91**
   seçilmiş What's New özelliği ve PARS durum etiketi.
2. **Kaynak tabanlı otoriter API kataloğu (`PYTHON_KATALOGU.json`):**
   CPython 3.0–3.15 kaynaklarından çıkarılan **13.384 benzersiz API
   kimliği**, sürüm maskeleri ve kaldırılanlar.

Bu iki envanter birbirinin yerine kullanılmaz; ikisi de Python özellik
toplamına eklenmez.

## 1. CPython 3.0–3.15 kaynak tabanlı API kataloğu (otoriter katalog)

### 1.1 Kaynak arşivleri

Her 3.x dalının son final sürümü olan **16 CPython arşivi** indirilip
çıkarılmış ve taranmıştır (`D:\tmp\cpython-kaynak` altında; depoda değil).
Toplam boyut **367.950.866 bayt** (~350,9 MiB). Katalog oluşturma zamanı:
2026-12-24T17:39:33Z (`sema_surumu: 1`).

| Dal | Taranan sürüm | Dal | Taranan sürüm |
| --- | --- | --- | --- |
| 3.0 | 3.0.1 | 3.8 | 3.8.20 |
| 3.1 | 3.1.5 | 3.9 | 3.9.25 |
| 3.2 | 3.2.6 | 3.10 | 3.10.22 |
| 3.3 | 3.3.7 | 3.11 | 3.11.18 |
| 3.4 | 3.4.10 | 3.12 | 3.12.16 |
| 3.5 | 3.5.10 | 3.13 | 3.13.18 |
| 3.6 | 3.6.15 | 3.14 | 3.14.11 |
| 3.7 | 3.7.17 | 3.15 | 3.15.3 |

Kaynaklar `https://www.python.org/ftp/python/<sürüm>/Python-<sürüm>.tgz`
biçimindedir; her arşivin boyutu ve SHA-256 özeti katalogdaki `kaynaklar`
listesinde kayıtlıdır. Örnek: 3.15.3 arşivinin SHA-256 özeti
`c2ff884704a084b8c9ef7b63f4ab2f1c533901fad36be52cfac6835be8e6baf6`'dır
(tam kayıt: [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json)).

### 1.2 Toplamlar ve kategori tablosu

`hesaplanan_toplamlar`:

| Gösterge | Sayı |
| --- | ---: |
| Benzersiz API kimliği (tarihsel birleşim, 3.0–3.15) | **13.384** |
| 3.15'te hâlâ mevcut | **10.975** |
| Bu aralıkta kaldırılmış | **2.409** |

| Kategori | Benzersiz | 3.15 mevcut | Kaldırılan |
| --- | ---: | ---: | ---: |
| `ast:node` | 139 | 125 | 14 |
| `builtins:constant` | 10 | 10 | 0 |
| `builtins:exception` | 73 | 72 | 1 |
| `builtins:function` | 70 | 49 | 21 |
| `builtins:type` | 21 | 21 | 0 |
| `module:class` | 1.798 | 1.547 | 251 |
| `module:class.method` | 6.517 | 5.051 | 1.466 |
| `module:data` | 1.415 | 1.257 | 158 |
| `module:function` | 2.939 | 2.509 | 430 |
| `syntax:grammar_rule` | 324 | 258 | 66 |
| `syntax:keyword` | 41 | 40 | 1 |
| `syntax:operator` | 37 | 36 | 1 |
| **Toplam** | **13.384** | **10.975** | **2.409** |

Kaldırılan 2.409 kimlik `kaldirilanlar` listesindedir; her API kaydı
`ilk`, `son`, `kaldirildi` ve `maske` alanlarını taşır. `maske` açıklaması:
`sürüm_sırası` dizisindeki her sürüm için bir bit (`1 << i`); ilk/son,
kimliğin bulunduğu ilk ve son taranan daldır.

### 1.3 Dal başına yeni eklenen kimlikler

`yeni_eklenenler_surume_gore` (önceki dala göre yeni görünen kimlikler;
silinenler bu sayıya dâhil değildir):

| Dal | Yeni | Dal | Yeni |
| --- | ---: | --- | ---: |
| 3.1 | 384 | 3.9 | 410 |
| 3.2 | 564 | 3.10 | 236 |
| 3.3 | 656 | 3.11 | 297 |
| 3.4 | 564 | 3.12 | 249 |
| 3.5 | 327 | 3.13 | **980** |
| 3.6 | 170 | 3.14 | 317 |
| 3.7 | 391 | 3.15 | 237 |
| 3.8 | 273 | 3.0 | başlangıç dalı (7.329 toplam) |

3.13'teki 980 artış büyük ölçüde **belge düzenlemesi etkisidir**: belge
yönergelerindeki nitelikli adlar değiştiğinde (ör.
`curses.panel.Panel.above` → `curses.panel.panel.above`) eski ad
"kaldırılan", yeni ad "yeni eklenen" olarak görünür; bu bir dil özelliği
artışı değildir.

### 1.4 3.15 builtins 73 doğrulaması

Katalogdaki `builtins_73_karsilastirmasi` alanı 3.15.3 kaynak ağacında 73
sayısının hangi tanımla tuttuğunu kaydeder:

| Tanım | Sayı | 73'e eşit mi? |
| --- | ---: | :---: |
| `Doc/builtins/functions.rst` özet tablosu (`:func:` rolleri + yerel `func-X` hedefleri) | **73** | **evet** |
| `functions.rst` `.. function::` benzersiz adları | 49 | hayır |
| `functions.rst` `.. function::` + `.. class::` benzersiz adları | 70 | hayır |
| `functions.rst` + `stdtypes.rst` `.. function::`/`.. class::` | 70 | hayır |
| Katalog `builtins:function` (3.15) | 49 | hayır |
| Katalog `builtins:type` (3.15) | 21 | hayır |
| Katalog `builtins:function` + `builtins:type` (3.15) | 70 | hayır |
| Katalog `builtins:function` + `builtins:type` + `builtins:exception` (3.15) | 142 | hayır |
| Katalog tüm `builtins:*` (function + type + exception + constant, 3.15) | 152 | hayır |
| `Python/bltinmodule.c` + clinic sabit metot adları | 42 | hayır |
| `Doc/library/builtins.rst` API yönergeleri (`.. module::` dışı) | 0 | hayır |

**Yöntem:** 3.15'te `Doc/library/builtins.rst` yerine `Doc/builtins/*.rst`
bulunur; `builtins.rst` yalnızca `.. module:: builtins` içerir. Özet
tablodaki `:func:` rolleri ve `|func-X|` hedefleri sayılarak 73 bulunur
(ör. `bytearray`, `bytes`, `dict`, `frozendict`, `frozenset`, `list`,
`memoryview`, `range`, `sentinel`, `set`, `str`, `tuple` gibi satırlar
hedefleriyle sayılır). Katalog `builtins:function` yalnızca `.. function::`
yönergelerinden, `builtins:type` yalnızca `.. class::` yönergelerinden
gelir; `builtins:exception` ve `builtins:constant` ayrı kategorilerdir.
Özet tablodaki 73 ad ile katalog yönergeleri (49 + 21 = 70) farklıdır;
**sayı 73'e zorlanmamıştır**, sonuç alanında hangi tanımın eşleştiği
açıkça yazılıdır.

## 2. Öne çıkan 91 özellik (What's New özeti)

`python_surumleri.json` **16 sürüm / 91 özellik** içerir (PEP 695 `type`
deyimi ayrı bir `kismi` girdi olarak eklenmiştir); kaynak
[Python What's New](https://docs.python.org/3/whatsnew/index.html) ve
[Python Developer's Guide — Versions](https://devguide.python.org/versions/)
sayfalarıdır. Resmî kaynaklara göre **Python 3.15 yayımlanmış bir sürümdür**:
3.15.0, 9 Ekim 2026'da yayımlandı; bakım sürümü 3.15.3, 8 Aralık 2026'da
yayımlandı (python.org sürüm sayfaları ve devguide ile doğrulandı). PARS CI
matrisi Python 3.10–3.15 üzerinde çalışır
([`.github/workflows/test.yml`](../.github/workflows/test.yml)).

| Sürüm | İlk sürüm yılı | Özellik | `destekleniyor` | `kismi` | `uyumluluk` | `planlandi` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3.0 | 2008 | 6 | 3 | 2 | 1 | 0 |
| 3.1 | 2009 | 5 | 0 | 0 | 5 | 0 |
| 3.2 | 2011 | 5 | 0 | 0 | 5 | 0 |
| 3.3 | 2012 | 6 | 2 | 0 | 4 | 0 |
| 3.4 | 2014 | 5 | 0 | 0 | 5 | 0 |
| 3.5 | 2015 | 5 | 1 | 3 | 1 | 0 |
| 3.6 | 2016 | 6 | 2 | 3 | 1 | 0 |
| 3.7 | 2018 | 5 | 1 | 1 | 3 | 0 |
| 3.8 | 2019 | 5 | 0 | 3 | 1 | 1 |
| 3.9 | 2020 | 5 | 0 | 2 | 2 | 1 |
| 3.10 | 2021 | 5 | 1 | 2 | 1 | 1 |
| 3.11 | 2022 | 6 | 1 | 0 | 4 | 1 |
| 3.12 | 2023 | 6 | 1 | 2 | 1 | 2 |
| 3.13 | 2024 | 7 | 0 | 0 | 5 | 2 |
| 3.14 | 2025 | 7 | 1 | 1 | 1 | 4 |
| 3.15 | 2026 | 7 | 0 | 1 | 1 | 5 |
| **Toplam** | | **91** | **13** | **20** | **41** | **17** |

Kategori dağılımı: `standart_kutuphane` 28, `sozdizimi` 22, `diger` 17,
`yerlesik` 13, `tip` 11.

Güncellenen özellik durumları (`python_surumleri.json`):
PEP 654 istisna grupları/`except*` **`destekleniyor`** (3.11+),
PEP 695 tür parametresi sözdizimi **`destekleniyor`** (3.12+),
PEP 695 `type` deyimi (`tip X = int`) **`kismi`** (yalnız AST/denetim;
çalışma zamanı çevirisi yok), PEP 750 şablon dizeleri **`destekleniyor`**
(çeviri + AST + sürüme duyarlı test; çalışma zamanı 3.14+),
PEP 758 parantezsiz `except`/`except*` **`kismi`** (`hariç A, B:` çevirisi
ve testi var; 3.14+; `parse_ast` henüz ayrıştırmıyor), PEP 810 açık tembel
içe aktarma **`kismi`** (`tembel içe_aktar` çevirisi testli; 3.15+;
`parse_ast` henüz ayrıştırmıyor).

### Durum etiketlerinin anlamı

| Etiket | Anlamı |
| --- | --- |
| `uyumluluk` | Özellik Python çalışma zamanında mevcuttur ve PARS'tan erişilebilir; PARS'ta özel Türkçe sözdizimi veya yardımcı eklenmemiştir (ör. `argparse`, `zoneinfo`, `tomllib` dinamik köprüyle). |
| `destekleniyor` | PARS çevirici, yerleşikler veya standart modüller katmanında doğrudan karşılığı vardır (ör. `eşleş`/`kalıp`, `eşzamansız`/`bekle`, `verden`, `_` sayı ayıracı). |
| `kismi` | Belirli biçimler veya kapsam desteklenir, bazı kenar durumlar sınırlıdır (ör. f-dizeleri, tip ipuçları, walrus `:=`, `except` biçimleri). |
| `planlandi` | Henüz **hayata geçirilmedi**; yalnızca yol haritası/katalog kaydıdır (ör. PEP 814 `frozendict`, PEP 661 `sentinel`, PEP 649/749 ertelenmiş açıklamalar, PEP 684 yorumlayıcı başına GIL). |

> "Python 3.15 uyumluluğu" ifadesi, PARS'ın o sürümdeki tüm PEP'leri yerel
> sözdizimle karşıladığı anlamına **gelmez**. 3.15 kataloğundaki 7 özelliğin
> 5'i `planlandi`, 1'i `kismi` (PEP 810 `tembel içe_aktar`), 1'i `uyumluluk`
> (`math.integer`) durumundadır. Sürüme bağlı çalışma zamanı biçimleri
> (PEP 654 3.11+, PEP 695 tür parametreleri 3.12+, PEP 750 3.14+,
> PEP 758 3.14+, PEP 810 3.15+) çeviri/AST ve sürüme duyarlı testlerle
> desteklenir; Python 3.12'de bu testlerden 3'ü atlanır. Ayrıntılar:
> [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) ve
> [`PYTHON_SOZDIZIMI_KAPSAMI.md`](PYTHON_SOZDIZIMI_KAPSAMI.md).

## 3. PyPI canlı depo sayıları ve anlam sınırı

Katalogdaki `pypi_durumu` kaydı:

| Alan | Değer |
| --- | ---: |
| Doğrulama zamanı | 2026-12-24T17:37:30Z |
| Projeler | **979.172** |
| Release kayıtları | **10.650.254** |
| Dosyalar | **24.146.212** |
| Kaynak | https://pypi.org/ |

**Anlam sınırı:** Bu sayılar PyPI **depo genelinin** canlı anlık
görüntüsüdür. 3.0–3.15 uyumlu paket sayısı **değildir**; Python özellik
toplamına (91'e) veya API kataloğuna (13.384'e) eklenemez ve "%X PyPI
uyumlu" gibi bir oran üretmek için kullanılamaz. Kullanıcının verdiği
**978.450 / 10.641.056 / 24.120.697** değerleri daha eski bir anlık
görüntüdür; bu belgede güncel kayıt esas alınır. PARS'ın paket yöneticisi
kataloğu ise ayrıdır: **15 kategori / 75 paket** (bkz. [bölüm 7](#7-pypi-başlangıç-kataloğu-pyi-ile-ilgisi-olmayan-paket-listesi)).

## 4. Kapsam oranları (Python 3.12.10 canlı tarama)

Envanter tarayıcısı `builtins`, `pars.cekirdek.esleme`,
`pars.cekirdek.yurutucu`, `pars.cekirdek.dinamik_kopru` ve `pars.standart`
üzerinden canlı nesne incelemesi yapar; sabit sayı içermez
(`tarayici`: `Python 3.12.10`, `Windows`).

| Katman | Gerçek değer | Oran |
| --- | --- | --- |
| Python yerleşikleri / eşlenen | 150 / **68** | **%45,33** |
| PARS yerleşikleri / eşlenen | 125 / **112** | %89,60 |
| İstisna adları | 66 kayıt / **32** benzersiz Python sınıfı | — |
| Anahtar kelime eşlemesi | 62 kayıt / 39 benzersiz Python anahtar kelimesi (41 ASCII, 21 Türkçe karakterli kayıt) | — |
| Metot eşlemesi (`METOT_ESLEME`) | 25 kayıt / 14 tip / 23 eşlenen Python metodu | ortalama **%22,91** |
| Dinamik köprü ad eşlemesi | 50 | — |
| Standart modül | **35** PARS modülü | — |

Tip bazlı metot kapsamı (`metot_kapsami`):

| Tip | Eşlenen / Python | Kapsam | Tip | Eşlenen / Python | Kapsam |
| --- | ---: | ---: | --- | ---: | ---: |
| `list` | 8/11 | %72,73 | `bytearray` | 15/50 | %30,00 |
| `dict` | 7/11 | %63,64 | `set` | 4/17 | %23,53 |
| `bytes` | 8/42 | %19,05 | `str` | 8/47 | %17,02 |
| `io.TextIOWrapper` | 2/17 | %11,76 | `bool` | 0/7 | %0,00 |
| `complex` | 0/1 | %0,00 | `float` | 0/5 | %0,00 |
| `frozenset` | 0/8 | %0,00 | `int` | 0/7 | %0,00 |
| `range` | 0/2 | %0,00 | `tuple` | 0/2 | %0,00 |

Uyarı: 150 Python yerleşiği canlı `builtins` taramasının evrenidir;
katalogdaki 3.15 `builtins:*` toplamı 152'dir (10 sabit + 72 istisna + 49
işlev + 21 tip). Farklı evrenlerdir; oranlar birebir karşılaştırılmaz.
14 tip metodu (`python_metotlari`, toplam 227) katalogdaki
`module:class.method` (3.15'te 5.051) kategorisinin parçası **değildir**.

## 5. Dinamik köprü ve yerleşik/istisna eşlemesi

- **Yerleşikler:** `PARS_BUILTINS` 125 ad sunar. `yaz` → `print`,
  `yazdır` → `repr`; `küçük_harf`/`kucuk_harf`, `büyük_harf`/`buyuk_harf`,
  `başlık_harf`/`baslik_harf`, `kimlik_doğrula`/`kimlik_dogrula`,
  `python_kimlik_doğrula`/`python_kimlik_dogrula` gibi Türkçe yardımcılar
  doğrudan Python yerleşiğine eşlenmez, `pars.cekirdek.turkce` işlevlerine
  bağlanır. 13 PARS yerleşiği doğrudan Python yerleşiğine eşlenmez (10
  Türkçe harf/kimlik adı + `paket_listele`/`paket_yükle`/`paket_yukle`).
  Ayrıntılar: [`BUILTIN_FONKSIYONLAR.md`](BUILTIN_FONKSIYONLAR.md),
  [`TURKCE_API.md`](TURKCE_API.md).
- **Metot köprüsü:** `pars/cekirdek/metot_koprusu.py`, `METOT_ESLEME`
  kayıtlarını AST düzeyinde `__pars_metot__` çağrısına dönüştürür; nesnenin
  kendinde Türkçe ad varsa o, yoksa Python karşılığı kullanılır. `ekle`,
  `sil`, `güncelle` çevirici tarafından statik olarak `append`/`remove`/
  `update`'e çevrilmez; her zaman çalışma zamanı köprüsüne bırakılır
  (`liste.sil(x)` → `remove`, `sözlük.güncelle(...)` → `update`).
  `küçük_harf`/`büyük_harf` ise çevirici tarafından `lower`/`upper`'a
  çevrilir. Bu nedenle `pars.standart.turkce` modülüne `lower = kucuk_harf`
  ve `upper = buyuk_harf` köprü takma adları eklendi (commit `ed7f87c`):
  `türkçe.küçük_harf("İSTANBUL")` → `istanbul`,
  `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`,
  `türkçe.upper("i")` → `İ`. Metin metotlarında `"I".küçük_harf()` →
  `i` (Python `lower()` davranışı) korunur.
- **İstisnalar:** `PARS_ISTISNALAR` 66 Türkçe adı 32 benzersiz Python
  istisna sınıfına bağlar (ör. `SıfıraBölmeHatası` → `ZeroDivisionError`,
  `DosyaBulunamadı` → `FileNotFoundError`). Katalogdaki 3.15 istisna
  sınıfı 72'dir; Türkçe ad kapsamı bu envanterle sınırlıdır, tamamı
  değildir.
- **Dinamik modül köprüsü:** `pars.cekirdek.dinamik_kopru`, genel Python
  standart modüllerine Türkçe vekil sunar; 50 Türkçe/İngilizce üye adı
  eşlemesi içerir (`oku`↔`read`, `yaz`↔`write`, `simdi`↔`now` vb.).
  Ayrıntılar: [`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md).

## 6. Yöntem ve sınırlar (katalogun dürüst sınırları)

Katalog `yontem` alanındaki araçlar: Doc RST yönergeleri (`.. module::`,
`.. currentmodule::`, `.. function::`, `.. async function::`, `.. class::`,
`.. exception::`, `.. method::`, `.. async method::`, `.. classmethod::`,
`.. staticmethod::`, `.. data::`); `Grammar/Grammar` +
`Grammar/python.gram` + `Lib/keyword.py`; `Parser/Python.asdl`; `Lib/*.py`
AST (Python 3.12 `ast`; `SyntaxError` durumunda regex yedeği);
`Doc/builtins/*.rst` (3.15 belge düzeni) + `Doc/library/*.rst`.

Bilinen sınırlar:

1. **Doc RST tüm C API'sini kapsamaz.** C eklenti modüllerinin yalnızca
   belgelenmiş kullanıcı API'leri alınır; CPython C-API'si, operator
   düzeyindeki tüm özel metotlar ve PyPI projeleri bu toplama **dâhil
   değildir**.
2. **Alt çizgiyle başlayan modüller dışarıda bırakılır.** Hariç tutulan 5
   modül: `__future__`, `__main__`, `_dummy_thread`, `_thread`, `_tkinter`.
3. **`Lib/*.py` AST taraması yalnızca RST belgelerinde adı geçen modüllerle
   sınırlıdır**; belgesiz iç modüller ve test paketleri taranmaz. Yalnızca
   üst düzey fonksiyon/sınıf/metot tanımları alınır; modül düzeyi atamalar
   (veriler) RST belgelerinden gelir.
4. **3.14/3.15 kaynaklarında regex yedeği:** Yorumlayıcı Python 3.12
   olduğundan 3.13–3.15 kaynaklarındaki yeni sözdizimi (t-string, lazy
   import vb.) veya eski sözdizimi `ast.parse` ile çözülemezse regex yedeği
   kullanılır. 3.15 için `ek_bilgiler.3.15.lib_ast_istatistik`: 320
   belgelenen modülden 187'si AST ile başarılı, 19'u regex yedeği
   (`annotationlib`, `argparse`, `contextlib`, `dataclasses`, `difflib`,
   `doctest`, `hashlib`, `http.cookies`, `http.server`, `inspect`,
   `pickletools`, `pkgutil`, `pprint`, `site`, `string.templatelib`,
   `tokenize`, `traceback`, `typing`, `webbrowser`), 206 dosya tarandı,
   296 belgesiz dosya atlandı, 1560 özel dosya atlandı. 3.14 için bu
   istatistik katalogda ayrı alan olarak **yoktur (doğrulanamadı)**; aynı
   yöntem gereği 3.14'te de regex yedeği kullanılmış olması beklenir.
5. **Belge düzenlemesi etkisi (3.13):** Kimlik anahtarları belge
   yönergelerindeki adlara birebir bağlıdır; belge düzenlemesiyle ad
   değişirse (ör. `curses.panel.Panel.above` → `curses.panel.panel.above`)
   eski ad kaldırılan, yeni ad yeni eklenen olarak görünür. 3.13'teki 980
   yeni eklenenin büyük kısmı bu nedenledir.
6. **Yerleşik tür/fonksiyon ayrımı belge yönergesine göredir:** 3.0
   belgeleri `str` için `.. function::` kullanırken sonraki sürümler
   `.. class::` kullanır; bu yüzden `builtins:function` tarihsel birleşimi
   bugün tür olan adları da içerir.
7. **Sınıf bağlamı olmayan çıplak metotlar:** 37 kayıt
   `taranamayan_kaynaklar` alanındadır (ör. `email.contentmanager.rst`
   içindeki `get_content`/`set_content`, `tkinter.messagebox.rst`
   `askquestion` vb.). Sınıf bağlamı olmadan noktalı belgelenen metotlar
   `modül.Ad.metot` biçiminde eklenir; sınıf içi `.. data::` yönergeleri
   `module:data` kategorisinde `modül.Sınıf.ad` olarak tutulur.
8. **Yumuşak anahtar kelimeler:** `syntax:keyword` hem sert anahtar
   kelimeleri (`kwlist` + tek tırnaklı gramer sabitleri) hem yumuşak anahtar
   kelimeleri (`softkwlist` + çift tırnaklı PEG sabitleri; 3.10+
   `match`/`case`/`type`, 3.15 `lazy`, `_`) içerir. 3.15 yumuşak kelimeleri:
   `_`, `case`, `lazy`, `match`, `type`.
9. **PyPI sayıları** depo geneli canlı anlık görüntüdür; sürüm uyumluluğu
   veya Python özellik toplamı değildir (bkz. bölüm 3).

## 7. PyPI başlangıç kataloğu (PyPI ile ilgisi olmayan paket listesi)

`tools/pars_autopilot/veriler/pypi_kategorileri.json` ve envanter:
**15 kategori / 75 paket** (kategori başına 5 paket). Kategoriler:
`veri_bilimi`, `web_ve_http`, `yapay_zeka`, `test_ve_dogrulama`,
`veritabani`, `masaustu_arayuz`, `ag_ve_esenkron`, `gorsellestirme`,
`dosya_ve_belge`, `guvenlik_ve_sifreleme`, `otomasyon_ve_cli`,
`veri_dogrulama`, `istatistik_ve_optimizasyon`, `kod_kalitesi`,
`oyun_ve_multimedya`.

> Bu katalog PARS'ın **başlangıç paket listesidir**; yukarıdaki PyPI depo
> geneli sayılarıyla (979.172 proje vb.) karıştırılmamalıdır. Paketler
> PARS'a gömülü değildir. Kurulum `parskur yükle <paket>` veya `modül_al` /
> `içe_aktar` ile yapılır. Ayrıntılar:
> [`PARS_PAKET_YONETICISI.md`](PARS_PAKET_YONETICISI.md),
> [`PYTHON_KUTUPHANELERI.md`](PYTHON_KUTUPHANELERI.md).

## 8. Sınırlar ve yol haritası ilişkisi

- Eşlenmemiş Python yerleşikleri (3.12.10 canlı taramasında 150 yerleşiğin
  68'i eşleniyordu. 1.0.8'de `divmod` için `bölüm_kalan` eklendi.
  Kalanlara örnek: `aiter`, `anext`, `hash`,
  `breakpoint`, istisna sınıflarının çoğu) Türkçe adla sunulmaz; Python
  adıyla veya dinamik köprüyle erişilebilir olabilir.
- 91 özellikten `planlandi` durumundaki 17 özellik ve CPython API
  kataloğundaki 13.384 kimliğin Türkçeleştirilmesi
  [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json) aşamalarına göre
  yürütülür; bkz. [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md) (23 aşama /
  54 görev; 17 `passed`, 37 `pending`; güncel sürüm 1.0.6, sonraki hedef
  1.0.7) ve çok sürümlü dağıtım
  [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).
- Genel durum özeti ve kalan riskler:
  [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md).

### Derleyici yönü ve sonraki kapsam

PARS'ın kendi ayrıştırıcıları var. `pars dosya.pars` çalışma zamanında CPython'dan
yararlanıyor. `pars derle dosya.pars --native` ise bağımsız `parsc` derleyicisiyle
C11 üretiyor ve bir C derleyicisiyle yerel ikili oluşturuyor. `parsc` şu anda
fonksiyonlar, temel koleksiyonlar ve kontrol akışı gibi bir alt kümeyi kapsıyor.

Önerilen sıra, Türkçe sözdizimi ve komutların davranışını önce dilin mevcut
çalıştırma yolunda test etmek, ardından uygun özellikleri C11 hedefine taşımak.
Sıradaki somut kapsam dildeki `lambda` gibi İngilizce kalan yapıları, eksik istisna
adlarını ve komut argümanlarını belirlemek. Yerel hedefte daha sonra sınıflar,
istisnalar ve eşzamansız yürütme için uyumluluk testleri gerekir. C11'i değiştirme
kararı bu özelliklerin maliyeti ve ölçülen taşınabilirlik ile performans üzerinden
verilebilir.
