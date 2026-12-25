# PARS Mevcut Durum Raporu

> **Durum:** **1.0.6** kararlı sürüm hazırlığı tamamlandı (bitirme tarihi
> **25 Aralık 2026**); `pars/__init__.py`, `vscode-uzantisi/package.json`,
> `.autopilot/VERSION.json` ve `STATE`/`ROADMAP` sürüm alanları **1.0.6**'dır
> (`21.1` sürüm geçişi tamamlandı). Bir sonraki hedef sürüm **1.0.7**'dir
> (9-devri). `21.2`/`22.1`/`22.2` yayın adımı bekliyor; etiket/yayın adımı
> (`v1.0.6` etiketi, PyPI, GitHub Release, GitHub Pages) kullanıcının açık
> yayın yetkisiyle `dokuman/PARS_SURUM_POLITIKASI.md` prosedürüne göre
> yürütülür.
>
> Bu belge, varsayımlar yerine çalışma zamanından üretilen
> [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json),
> [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json),
> [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json),
> [`.autopilot/PROGRESS.json`](../.autopilot/PROGRESS.json) ve depodaki
> gerçek kaynak dosyalar esas alınarak hazırlanmıştır (belge güncelleme
> tarihi: 2026-12-25).

## 1. Mimari

PARS, Türkçe kaynak kodu Python çalışma zamanına çeviren bir **transpiler**
dilidir. Ana yürütme hattı:

```text
.pars kaynağı
  → pars/cekirdek/tokenizer.py      (kayıpsız tokenizasyon)
  → pars/cekirdek/ceviri.py         (Türkçe → Python çeviri, satır koruması)
  → pars/cekirdek/yurutucu.py       (PARS_BUILTINS, STANDART_MODULLER, çalıştırma)
  → pars/cekirdek/metot_koprusu.py  (tür farkındalıklı Türkçe metot köprüsü)
  → pars/cekirdek/dinamik_kopru.py  (Python modüllerine Türkçe vekil köprüsü)
  → Python çalışma zamanı
```

Destekleyici katmanlar:

- **Gölge AST / statik denetim:** `pars/cekirdek/sozdizimi/`,
  `pars/cekirdek/anlambilim/`, `pars/cekirdek/tipler/`. `pars --denetle` bu
  katmanları kullanır; çevirici/yürütücü hâlâ ana hatta çalışır. Ayrıntılar:
  [`AST_MIMARISI.md`](AST_MIMARISI.md),
  [`ANLAMBILIM_MIMARISI.md`](ANLAMBILIM_MIMARISI.md),
  [`TIP_SISTEMI_MIMARISI.md`](TIP_SISTEMI_MIMARISI.md).
- **Türkçe / Unicode çekirdeği:** `pars/cekirdek/turkce.py` ve
  `pars/standart/turkce.py` (1.0.6'da eklendi; commit `f520eff` + köprü
  düzeltmesi `ed7f87c`). `türkçe` modülü `lower`/`upper` köprü takma adlarıyla
  noktalı `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` çağrılarını da
  doğru çalıştırır. Ayrıntılar:
  [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md),
  [`TURKCE_API.md`](TURKCE_API.md).
- **Otopilot:** `tools/pars_autopilot/` (sürüm motoru, atomik durum/kilit,
  canlı envanter, CPython kaynak tarayıcısı, CLI, veri dosyaları) ve
  `.autopilot/` (7 durum dosyası + `PYTHON_KATALOGU.json`). Ayrıntılar:
  [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md).
- **Bağımsız yerel derleyici:** `parsc/` (saf C11, lexer → parser/AST → C
  codegen). Ana Python transpiler hattından bağımsız, sınırlı bir dil alt
  kümesini kapsar. Ayrıntılar: [`PARSC_C11_DERLEYICI.md`](PARSC_C11_DERLEYICI.md).
- **Hata katmanı:** `PARS_ISTISNALAR` ile Python istisna adları Türkçe adlara
  eşlenir; satır gösterimi ve ipuçları üretilir.

## 2. Çalışan özellikler ve sınırlar

| Alan | Mevcut durum | Sınır / not |
| --- | --- | --- |
| Sözdizimi | `eğer`/`yoksa`/`değilse`, `iken`, `için ... içinde`, `fonksiyon`, `döndür`, `sınıf`, `dene`/`hariç`/`sonunda`, `içe_aktar`/`den_aktar`, `eşleş`/`kalıp`, `eşzamansız`/`bekle`, `ver`/`verden`, `ile`, f-dizeleri; bağlamsal `tembel içe_aktar`, `ş"..."`; `hariç*`; `fonksiyon f[T]`; `hariç A, B:` | `değişken`, `işlev`, `döngü` anahtar kelimeleri **1.0.6'da yok — planlandı**; sürüme bağlı biçimler ilgili Python sürümünü gerektirir (`hariç*` 3.11+, `f[T]` 3.12+, `ş"..."`/`hariç A, B:` 3.14+, `tembel` 3.15+); `tip Sayi = int` yalnız AST/denetimde; `parse_ast` PEP 758 parantezsiz çoklu `hariç` ve PEP 810 `tembel` biçimini henüz ayrıştırmaz. [`PARS_SOZDIZIMI.md`](PARS_SOZDIZIMI.md), [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) |
| Yerleşik adlar | 125 PARS yerleşiği; `yaz` → `print`, `yazdır` → `repr`; 10 yeni Türkçe/Unicode ad (5 çift) | `yazdır` yazdırma değil **repr**'dır; 13 PARS yerleşiği doğrudan Python yerleşiğine eşlenmez (10 Türkçe harf/kimlik adı + `paket_listele`/`paket_yükle`/`paket_yukle` grubu) |
| Metotlar | 25 `METOT_ESLEME` kaydı; `ekle`/`sil`/`güncelle` çalışma zamanı köprüsüyle çözülür; `türkçe` modülünde `lower`/`upper` köprü takma adları | Ortalama metot kapsamı %22,91; `.küçük_harf()` metin metotlarında Python `lower()`'a gider (`"I".küçük_harf()` → `i`), Türkçe `I/İ` duyarlılığı için bağımsız `küçük_harf(...)` veya `türkçe.küçük_harf(...)` gerekir. `fonksiyon sil(...)` tanımında `sil` adı korunur |
| Standart kütüphane | **35** Türkçe modül (`pars/standart/`, `pars.standart.__all__` 35 ad) + dinamik Python stdlib vekil köprüsü (50 ad eşleme) | 35. modül `türkçe`/`turkce` (`pars.standart.turkce`); `test_standart_duman.py` 35 modülü kapsar; [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json), [`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md) |
| Harici paketler | `parskur` (10 alt komut), `içe_aktar`, `köprü`/`parskopru`, PyPI başlangıç kataloğu (15 kategori / 75 paket) | Katalog paketleri gömülü değildir; [`PARS_PAKET_YONETICISI.md`](PARS_PAKET_YONETICISI.md) |
| Statik denetim | `pars --denetle` (AST + anlambilim + kademeli tip denetimi) | Çalışma zamanı çeviricisiyle tam eşdeğer değildir; diferansiyel havuz bilinen farkları belgeler |
| `parsc` (C11) | Fonksiyonlar, metin/liste, döngüler, mantıksal işleçler, sözlük/küme, `uzunluk` | Ana hatta göre çok dar alt küme; `--native` derleme platforma bağlıdır |
| Otopilot | 23 aşama / 54 görev; **18 `passed`**, 36 `pending`; Aşama 0–2 `passed`, Aşama 21 `in_progress` (21.1 `passed`); sıradaki görev `3.1`; 9-devri sürüm motoru; atomik durum ve kilit (1800 sn bayat); `hedef_surum` + `surum_dagitimi` | Kendi başına yayın yapmaz; `.github/workflows/otopilot.yml` yalnızca durum PR'ı açar; `21.2`/`22.1`/`22.2` yayın adımı bekliyor ([bölüm 7](#7-106-için-yapılanlar-ve-kalan-işler)) |

## 3. Test tabanı

1.0.6 test ve CI durumu:

| Koşu | Sonuç |
| --- | --- |
| Nihai tam koşu (1.0.6, 25 Aralık 2026 ~09:30 UTC) | **2115 passed, 3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**; 0 başarısız; `flake8`, `mypy`, `pars --denetle` temiz |
| Atlanan 3 test (Python 3.12) | Sürüme duyarlı çalışma zamanı testleri: PEP 750 `ş"..."`, PEP 758 `hariç A, B:`, PEP 810 `tembel içe_aktar` |
| Nihai ilerleme kaydı | [`.autopilot/PROGRESS.json`](../.autopilot/PROGRESS.json) `2026-12-24-02`: `toplam: 2118`, `basarili: 2115`, `basarisiz: 0`, `lint: temiz`, `mypy: temiz`; kayıtlar `2026-12-24-01` ve `2026-12-24-02` (2 kayıt) |

Yeni test dosyaları: `testler/test_turkce_dil.py`,
`testler/test_pars_autopilot.py` (**91 → 97 test**; state regresyon testleri:
bozuk/eksik/`None` kilit zamanı devralma, taze kilit reddi, ASAMA-0
`in_progress` `aktif_asama` korunması), `testler/test_cpython_tarayici.py`;
`testler/test_standart_duman.py` 35 standart modülü kapsar;
`testler/test_surum.py` 1.0.6 sürüm eşlemesini doğruladı;
`testler/test_guncelleme.py` sürüm beklentileri sürümden bağımsız hâle
getirildi (`GUNCEL_SURUM = pars.__version__`, `YENI_SURUM = major+1.0.0`).

CI (`.github/workflows/test.yml`) Ubuntu ve Windows üzerinde sistem Python
3.10–3.15 matrisinde `flake8`, `mypy`, `pars --denetle` (temiz ve hatalı
örnek), `pytest testler/ -v` ve Ubuntu + Python 3.11'de `%84` kapsam eşiğini
çalıştırır; PR'lerde tek sürüm macOS (Python 3.12) işi ve `parsc` C11 derleme
işi de yer alır. Otopilot için
[`.github/workflows/otopilot.yml`](../.github/workflows/otopilot.yml) eklendi:
`kontrol` işi test/lint/mypy/katalog denetimi yapar; `durum-pr` işi yalnızca
zamanlanmış/elle tetiklemede `.autopilot/` değişikliği varsa `otopilot/durum`
dalına commit atıp PR açar/günceller (main push, etiket, Release veya PyPI
yoktur).

## 4. PR #1 / #2 / #3 ve yetki durumu

- **PR #1 — açık, eskimiş/UNSTABLE, birleştirilmedi:** kaynak
  `mrcbrbn5361/Pars:main` → hedef `Omerfaruk-aydn/Pars:main`, 100 commit,
  baş `fd78483` (`fix(test): diferansiyel beklentilerini Python sürümüne
  duyarlı yap`). `main` dalı sonraki çalışmalarla bu geçmişin yerini aldığı
  için PR eskimiş ve UNSTABLE olarak değerlendirilir. Bu durum önceki
  oturum kaydından aktarılmıştır; güncel GitHub durumu bu ağaçtan
  doğrulanamaz.
- **PR #2 / #3:** fork'ta `pr/1.0.1` ve `pr/1.0.2` eski dalları mevcuttur
  (`git branch -a` ile görülür); upstream `main` (`b6bb333`, `v1.0.0`) ile
  birleştirilmiş değildir. Bu PR'ların güncel GitHub durumları bu çalışma
  ağacından doğrulanamaz; **birleştirilmedi** ve **birleştirme yetkisi
  yoktur**.
- **Yetki durumu:** Bu belge güncellemesi kapsamında commit, etiket, push,
  PR birleştirme veya yayın yapılmaz. 1.0.6 kararlı sürüm hazırlığı
  tamamlanmıştır; `21.1` sürüm geçişi `passed` durumundadır; `21.2`/`22.1`/
  `22.2` yayın adımı bekliyor. Kullanıcı **Release + PyPI + site yayınına
  açık yetki** vermiştir; etiket (`v1.0.6`) ve yayın adımı bu yetkiyle
  prosedüre göre yürütülür ve otopilotun kendi başına yayın yapacağı anlamına
  gelmez ([bölüm 8](#8-yayın-prosedürü--kalıcı-kural)).

## 5. Dürüst kapsam tablosu

Tüm sayılar `.autopilot/INVENTORY.json` → `uyumluluk_ozeti` bölümünden
alınmıştır (tarayıcı: `Python 3.12.10`, `Windows`, şema sürümü `1`;
envanter `.autopilot/` içinde kayıtlıdır):

| Gösterge | Gerçek değer | Yorum |
| --- | --- | --- |
| Python yerleşikleri | 150 | `builtins` üzerinden canlı tarama |
| Eşlenen Python yerleşiği | **68** | **%45,33** yerleşik kapsamı |
| PARS yerleşikleri (`PARS_BUILTINS`) | 125 | 112'si Python yerleşiğine/davranışına eşlenir; **%89,60** PARS tarafı |
| Eşlenmeyen PARS yerleşikleri | 13 | 10 Türkçe harf/kimlik yardımcısı + `paket_listele`/`paket_yükle`/`paket_yukle` |
| Benzersiz Python istisna sınıfı | 32 | `PARS_ISTISNALAR` toplam 66 Türkçe ad kaydı |
| Anahtar kelime eşlemesi | 62 | 39 benzersiz Python anahtar kelimesi, 41 ASCII kayıt, 21 Türkçe karakterli kayıt |
| Metot eşlemesi (`METOT_ESLEME`) | 25 | 14 tip, 23 eşlenen Python metodu |
| Ortalama metot kapsamı | **%22,91** | `str` 8/47 (%17,02), `list` 8/11 (%72,73), `dict` 7/11 (%63,64), `bytearray` 15/50 (%30,00) |
| Dinamik köprü ad eşlemesi | 50 | `pars.cekirdek.dinamik_kopru` |
| PARS standart modülü | **35** | `pars/standart/` + `pars.standart.__all__` (35 ad) |
| Python sürüm kataloğu (öne çıkan özellikler) | 16 sürüm / **91** özellik | 3.0–3.15; durum dağılımı: **13** `destekleniyor`, **20** `kismi`, **41** `uyumluluk`, **17** `planlandi` |
| **CPython API kataloğu (kaynak tabanlı)** | **13.384 benzersiz kimlik** | 3.15'te **10.975** mevcut, **2.409** kaldırılmış; 16 arşiv (3.0.1–3.15.3), 367.950.866 bayt; ayrıntı [bölüm 6](#6-cpython-30-315-kaynak-kataloğu-ve-315-builtins-73-doğrulaması) |
| PyPI canlı depo anlık görüntüsü | **979.172 proje / 10.650.254 release / 24.146.212 dosya** | 2026-12-24T17:37:30Z; **depo geneli** sayılardır, 3.0–3.15 uyumlu paket sayısı **değildir** ve Python özellik toplamına eklenemez |
| PyPI başlangıç kataloğu (PARS listesi) | 15 kategori / 75 paket | Yalnızca katalog; paketler gömülü değil |

Kullanıcının daha önce verdiği **978.450 proje / 10.641.056 release /
24.120.697 dosya** değerleri daha eski bir PyPI anlık görüntüsüdür; bu belgede
güncel kayıt 979.172 / 10.650.254 / 24.146.212 olarak esas alınmıştır.

Ayrıntılar için [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md) ve
[`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md) dosyalarına bakın.
Bu tablo bir **uyumluluk envanteridir**; "%45,33" PARS'ın Python'u tam
kapsadığı anlamına gelmez, eşlenen yerleşik ad oranını ifade eder.

## 6. CPython 3.0–3.15 kaynak kataloğu ve 3.15 builtins 73 doğrulaması

Kaynak: [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json)
(oluşturma 2026-12-24T17:39:33Z, şema 1).

### 6.1 Katalog sayıları

- **16 final CPython arşivi** (her 3.x dalının son final sürümü):
  3.0.1, 3.1.5, 3.2.6, 3.3.7, 3.4.10, 3.5.10, 3.6.15, 3.7.17, 3.8.20,
  3.9.25, 3.10.22, 3.11.18, 3.12.16, 3.13.18, 3.14.11, **3.15.3**.
  Toplam **367.950.866 bayt** (~350,9 MiB); `D:\tmp\cpython-kaynak` altında
  çıkarılmıştır, depoda değildir.
- **13.384 benzersiz API kimliği** (tarihsel birleşim); 3.15'te mevcut
  **10.975**; kaldırılmış **2.409**.
- Kategori bazında (benzersiz / 3.15 mevcut / kaldırılan):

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

- Dal başına yeni eklenen kimlik sayısı (`yeni_eklenenler_surume_gore`):
  3.1: 384, 3.2: 564, 3.3: 656, 3.4: 564, 3.5: 327, 3.6: 170, 3.7: 391,
  3.8: 273, 3.9: 410, 3.10: 236, 3.11: 297, 3.12: 249, **3.13: 980 (belge
  düzenlemesi etkisi)**, 3.14: 317, 3.15: 237.
- **Taranamayan kaynak: 37 kayıt** (sınıf bağlamı olmadan belgelenen çıplak
  metotlar; ör. `email.contentmanager.rst` içindeki `get_content`/
  `set_content`). **Hariç tutulan modüller (5):** `__future__`, `__main__`,
  `_dummy_thread`, `_thread`, `_tkinter`.
- **3.15 `Lib/*.py` AST istatistiği:** 320 belgelenen modülden 187'si AST ile
  başarılı, 19'u regex yedeğiyle tarandı (`annotationlib`, `argparse`,
  `contextlib`, `dataclasses`, `difflib`, `doctest`, `hashlib`,
  `http.cookies`, `http.server`, `inspect`, `pickletools`, `pkgutil`,
  `pprint`, `site`, `string.templatelib`, `tokenize`, `traceback`, `typing`,
  `webbrowser`); 3.14 için aynı ayrıntı katalogda ayrı istatistik olarak
  yoktur. Yöntem sınırları ayrıntısı:
  [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md).

### 6.2 3.15 builtins 73 doğrulaması

Katalogdaki `builtins_73_karsilastirmasi` alanına göre 3.15.3 kaynak ağacında
**73** sayısı yalnızca şu tanımla birebir doğrulanır:

- `Doc/builtins/functions.rst` özet tablosu: `:func:` rolleri + `|func-X|`
  yerel hedefleri → **73** benzersiz ad.

Aynı kaynakta diğer tanımlar 73 etmez: `.. function::` yönergesi **49**,
`.. function::` + `.. class::` **70**, katalog `builtins:function` (3.15)
**49**, `builtins:type` (3.15) **21**, `builtins:function` + `builtins:type`
**70**, tüm `builtins:*` (function + type + exception + constant, 3.15)
**152**, `Python/bltinmodule.c` + clinic sabit metot adları **42**,
`Doc/library/builtins.rst` API yönergeleri **0** (`builtins.rst` yalnızca
`.. module:: builtins` içerir; 3.15'te belge düzeni `Doc/builtins/*.rst`
olmuştur). Sayı 73'e zorlanmamıştır; katalog hangi tanımın 73 ettiğini
`tanimlar` listesinde tek tek kaydeder.

## 7. 1.0.6 için yapılanlar ve kalan işler

### Yapılanlar (çalışan ağaç)

- **Sürüm geçişi (commit `6df4bfc`; `21.1` `passed`):**
  `pars/__init__.py` `__version__` **1.0.6**, `vscode-uzantisi/package.json`
  **1.0.6**, `.autopilot/VERSION.json` mevcut **1.0.6** / sonraki **1.0.7** /
  hedef **1.0.7**; `STATE`/`ROADMAP` `mevcut_surum: 1.0.6`, `hedef_surum:
  1.0.7`; `test_surum.py` geçti. Bir sonraki hedef **1.0.7**'dir (9-devri).
- **Türkçe çekirdek (commit `f520eff` + `ed7f87c`):**
  - `pars/cekirdek/turkce.py`: 29 küçük + 29 büyük Türk harfi; `kucuk_harf`/
    `küçük_harf`, `buyuk_harf`/`büyük_harf`, `baslik_harf`/`başlık_harf`,
    `kimlik_dogrula`, `python_kimlik_dogrula`, `nfc`, `nfd`,
    `nfc_olmayanlar`, `normalizasyon_cekismeleri`.
  - `pars/standart/turkce.py`: 35. standart modül (`türkçe` / `turkce`);
    `pars/standart/__init__.py` `__all__` ve `yurutucu.py`
    `STANDART_MODULLER` kaydı. **Köprü takma adları:** `lower = kucuk_harf`,
    `upper = buyuk_harf`; `türkçe.küçük_harf("İSTANBUL")` → `istanbul`,
    `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`,
    `türkçe.upper("i")` → `İ`. Metin metotlarında `"I".küçük_harf()` → `i`
    (Python `lower()` davranışı) korunur.
  - `pars/cekirdek/tokenizer.py`: birleşik işaretler (`U+0300–U+036F`,
    `U+1AB0–U+1AFF`, `U+1DC0–U+1DFF`, `U+20D0–U+20FF`, `U+FE20–U+FE2F`)
    tanımlayıcı **devamı** olarak kabul edilir; çekirdek kimlik doğrulaması
    bunları reddeder.
  - `pars/cekirdek/esleme.py`: 10 yeni Türkçe/Unicode ad `PARS_BUILTINS`'e
    eklendi (toplam 125); `METOT_ESLEME` 21 → 25 (`büyük_harf`→`upper`,
    `küçük_harf`→`lower`, `sil`→`remove`, `güncelle`→`update`).
  - `pars/cekirdek/ceviri.py`: `ekle`/`sil`/`güncelle` için çalışma zamanı
    köprüsü istisnası; `fonksiyon`/`def` sonrasında `sil` adının korunması;
    `tembel içe_aktar` → `lazy import`; `ş"..."`/`Ş"..."` → `t"..."`;
    `verden` → `yield from`; `hariç*` → `except*`; `hariç A, B:` →
    `except A, B:`.
- **Sürüme bağlı sözdizimi testleri (H4–H8):** `testler/test_turkce_dil.py`
  içinde `hariç*` (PEP 654, 3.11+), `fonksiyon f[T]` (PEP 695, 3.12+),
  `ş"..."`/`Ş"..."` (PEP 750, 3.14+), `tembel içe_aktar` (PEP 810, 3.15+),
  `hariç A, B:` (PEP 758, 3.14+) için çeviri + AST/analiz + sürüme duyarlı
  çalışma zamanı testleri vardır. `tip Sayi = int` yalnız AST/denetim
  katmanındadır (çalışma zamanı çevirisi bilinçli olarak yoktur).
  `parse_ast` sınırları: PEP 758 parantezsiz çoklu `hariç` ve PEP 810
  `tembel içe_aktar` biçimlerini henüz ayrıştırmaz; `ş"..."` önekini
  ayrıştırır, Python `t"..."` biçimini henüz ayrıştırmaz.
- **Otopilot altyapısı (commit `a804534` + `789738b` + `6df4bfc`):**
  - `tools/pars_autopilot/`: `versioning.py` (9-devri), `state.py` (atomik
    JSON, kilit, görev durumları, ilerleme; **ASAMA-0 sentinel düzeltmesi** ve
    **bozuk kilit zamanı devralma düzeltmesi**), `inventory.py`, 
    `cpython_tarayici.py`, `cli.py` (9 komut),
    `veriler/python_surumleri.json` (**16 sürüm / 91 özellik**) ve
    `veriler/pypi_kategorileri.json` (15 kategori / 75 paket).
  - `.autopilot/`: `STATE.json`, `ROADMAP.json` (23 aşama / 54 görev; her
    aşamada `hedef_surum` ve üst düzey `surum_dagitimi`), `INVENTORY.json`,
    `PROGRESS.json`, `FAILURES.json`, `VERSION.json`, `LOCK.json`,
    `PYTHON_KATALOGU.json`.
  - `ROADMAP.json` durumu: **18 görev `passed`** (`0.1`, `0.2`, `1.1`–`1.9`,
    `2.1`–`2.6`, `21.1`), **36 `pending`**; `ASAMA-0/1/2` passed, `ASAMA-21`
    `in_progress` (21.1 sürüm geçişi tamamlandı, 21.2 yayın adımı bekliyor);
    `siradaki_gorev` `3.1`. `21.2`/`22.1`/`22.2` yayın adımı bekliyor;
    `PROGRESS.json` özeti `tamamlanan_gorev: 18/54`, `gecen_gorev: 18`
    (18 passed / 36 pending). Ayrıntı:
    [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md).
  - `python_surumleri.json` durum güncellemeleri: PEP 654 `destekleniyor`,
    PEP 695 tür parametreleri `destekleniyor`, PEP 695 `type` `kismi`,
    PEP 750 `destekleniyor`, PEP 758 `kismi`, PEP 810 `kismi`; toplam 91
    özellik (13 `destekleniyor`, 20 `kismi`, 41 `uyumluluk`, 17 `planlandi`).
  - `PYTHON_KATALOGU.json`: 13.384 benzersiz, 10.975 mevcut, 2.409
    kaldırılmış; 3.15 builtins 73 doğrulaması; PyPI anlık görüntüsü.
- **Testler/CI:** `test_turkce_dil.py`, `test_pars_autopilot.py` (91 → 97
  test; state regresyon testleri dâhil), `test_cpython_tarayici.py`,
  `test_standart_duman.py` (35 modül), `.github/workflows/otopilot.yml`;
  nihai tam koşu **2115 passed, 3 skipped, 3 warnings (2118 toplam),
  189.36 sn (3 dk 09 sn)**; `test_guncelleme.py` sürüm beklentileri
  sürümden bağımsız hâle getirildi. Nihai kayıt `PROGRESS.json`
  `2026-12-24-02` (2 kayıt).
- **Belgeler:** `PARS_MEVCUT_DURUM.md` (bu dosya),
  `PYTHON_UYUMLULUK.md`, `PARS_SURUM_POLITIKASI.md`, `SURUM_POLITIKASI.md`,
  `PARS_STANDART_KUTUPHANE.md`, `TURKCE_DIL_STANDARDI.md`, `TURKCE_API.md`,
  `PARS_SOZDIZIMI.md`, `PARS_PAKET_YONETICISI.md`, `PARS_OTOPILOT.md`,
  `PARS_YOL_HARITASI.md`, `PARS_1.0.6_UYARLAMA_PLANI.md`,
  `BUILTIN_FONKSIYONLAR.md`, `SOZDIZIMI_REHBERI.md`,
  `STANDART_KUTUPHANE.md`, `README.md`, `PYTHON_SOZDIZIMI_KAPSAMI.md`,
  `DEGISIKLIK_GUNLUGU.md` ve kök `CHANGELOG.md`.

### Kalan işler ve riskler

1. **Yayın adımı:** 1.0.6 kararlı sürüm hazırlığı ve `21.1` sürüm geçişi
   tamamlandı; `21.2` (aday sürüm notları/dokümantasyon), `22.1` (son kalite
   kapısı ve teslim onayı), `22.2` (kararlı sürüm etiketi ve yayımlama
   kontrolü) **yayın adımı bekliyor**. Etiket/yayın kullanıcının açık yayın
   yetkisiyle prosedüre göre yapılır; otopilot kendi başına yayın yapmaz.
2. **Nihai test sayısı:** Nihai tam koşu (25 Aralık 2026) **2115 passed,
   3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**;
   `.autopilot/PROGRESS.json` içindeki `2026-12-24-02` kaydı
   (`2026-12-24-01` ve `2026-12-24-02` olmak üzere 2 kayıt).
3. **Sürüme bağlı sözdizimi ve `parse_ast` sınırları:** `hariç*` 3.11+,
   `fonksiyon f[T]` 3.12+, `ş"..."`/`hariç A, B:` 3.14+, `tembel içe_aktar`
   3.15+ çalışma zamanı gerektirir (Python 3.12'de 3 test skip).
   `tip Sayi = int` yalnız AST/denetimdedir; `parse_ast` PEP 758 parantezsiz
   çoklu `hariç` ve PEP 810 `tembel içe_aktar` biçimlerini henüz ayrıştırmaz;
   `t"..."` biçimini henüz ayrıştırmaz.
4. **Katalog durumu:** 91 özellikten 17'si `planlandi`, 20'si `kismi`
   durumundadır; `frozendict`/`sentinel` Türkçe adları 1.0.8'e, standart
   kütüphane Türkçeleştirmesi 1.1.x dalgalarına planlandı. "Planlandı"
   maddeler hayata geçirilmiş sayılmamalıdır.
5. **Türkçe `I/İ` metot sınırı:** Metin metotlarında `.küçük_harf()` /
   `.büyük_harf()` Python `lower()`/`upper()` davranışı verir
   (`"I".küçük_harf()` → `i`); Türkçe `I/İ` duyarlılığı için bağımsız
   `küçük_harf(...)` / `büyük_harf(...)` veya `türkçe.küçük_harf(...)` /
   `türkçe.büyük_harf(...)` kullanılır.
6. **PR birleştirme:** [bölüm 4](#4-pr-1--2--3-ve-yetki-durumu) sınırları
   geçerlidir; PR #1/#2/#3 birleştirilmedi.
7. **Kapsam borcu:** Yerleşik %45,33, metot %22,91; CPython kataloğundaki
   13.384 kimlikten yalnızca küçük bir bölümünün Türkçe adı vardır; çok
   sürümlü dağıtım [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)
   içindedir.
8. **Belge borcu:** Kök `README.md` ile tarihsel belgeler
   (`dokuman/SURUM_1.0.5_PLANI.md`, `dokuman/SURUM_1.0.3_PLANI.md`,
   `dokuman/YAPAY_ZEKA_YENIDEN_YAZIM_PROMPTU.md`, AST/tip mimarisi
   belgelerindeki `(1.0.5)` başlıkları) kendi dönemlerine ait ifadeler taşır;
   güncel rehberler bu güncellemede düzeltilmiştir.

## 8. Yayın prosedürü (kalıcı kural)

Kullanıcı **1.0.6 tamamlandığında Release + PyPI + site yayınına açık
yetki** vermiştir; bu yetki sonraki her tamamlanan sürüm için **varsayılan**
prosedürdür ve tamamlanma/CI koşuluna bağlıdır:

1. Sürüm tamamlanır; tüm testler ve CI (Ubuntu + Windows, sistem Python
   3.10–3.15 matrisi, `flake8`, `mypy`, `pars --denetle`, `%84` kapsam)
   geçer.
2. `pars/__init__.py` içindeki `__version__` ilgili sürüme yükseltilir
   (1.0.6 için yapıldı; `vscode-uzantisi/package.json` = 1.0.6).
3. `python -m tools.pars_autopilot surum --yaz` ile `VERSION.json` güncellenir
   ve `python -m tools.pars_autopilot kontrol` temiz çıkar.
4. `CHANGELOG.md` içindeki 1.0.6 girişi (`[1.0.6] - 2026-12-25`) yayın gövdesi
   olarak hazırdır.
5. `v1.0.6` etiketi oluşturulup uzak depoya itilir.
6. [`.github/workflows/yayin.yml`](../.github/workflows/yayin.yml) etiket
   tetiklemesiyle paket adını (`pars-turkce-dil`) ve `__version__` ↔ etiket
   eşleşmesini doğrular; PyPI (`pars-turkce-dil`) paketini ve GitHub Release
   gövdesini (`CHANGELOG.md` + `dist/*`) yayımlar.
7. [`.github/workflows/web.yml`](../.github/workflows/web.yml) `main`
   itmesinde GitHub Pages sitesini derleyip yayımlar.

**Koşullar ve yetki:** Eksik/kırık sürüm veya başarısız CI durumunda **yayın
yapılmaz**; etiket/sürüm uyuşmazlığında `yayin.yml` yayın adımlarını atlar.
Yayın için push yetkisi ve `secrets.PYPI_API_TOKEN` erişimi gerekir. Otopilot
kendi başına Release, PyPI veya `main` push'ı yapmaz;
[`.github/workflows/otopilot.yml`](../.github/workflows/otopilot.yml) en fazla
`.autopilot/` durum PR'ı açar. Bu belge güncellemesi sürüm yükseltmesi, etiket
veya yayın yapmaz. Ayrıntılar:
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md),
[`PARS_OTOPILOT.md`](PARS_OTOPILOT.md).

## 9. Kaynak doğrulama notları

- **Sayılar:** `python -m tools.pars_autopilot envanter` (canlı) ve
  `.autopilot/INVENTORY.json` (kayıtlı);
  `python -m tools.pars_autopilot katalog --ozet` ve
  `.autopilot/PYTHON_KATALOGU.json`;
  `python -m tools.pars_autopilot kontrol` tutarlılık denetimi.
- **Sürüm:** `pars/__init__.py` → `1.0.6`; `vscode-uzantisi/package.json` →
  `1.0.6`; `python -m tools.pars_autopilot surum` → mevcut `1.0.6`, sonraki
  `1.0.7` (9-devri).
- **Kod doğrulaması:** `pars/cekirdek/turkce.py`, `pars/standart/turkce.py`,
  `pars/cekirdek/esleme.py`, `pars/cekirdek/ceviri.py`,
  `pars/cekirdek/metot_koprusu.py`, `pars/cekirdek/tokenizer.py`,
  `pars/cli/paket.py`. `türkçe.küçük_harf("İSTANBUL")` → `istanbul`,
  `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`,
  `türkçe.upper("i")` → `İ`; `"I".küçük_harf()` → `i` (Python `lower()`)
  regresyon testleriyle doğrulandı.
- **Test sayıları:** Nihai tam koşu (25 Aralık 2026) **2115 passed,
  3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**; atlanan 3
  test Python 3.12'de PEP 750 `ş"..."`, PEP 758 `hariç A, B:` ve PEP 810
  `tembel içe_aktar` çalışma zamanı testleridir. Nihai kayıt
  `.autopilot/PROGRESS.json` `2026-12-24-02` (2 kayıt).
- **Python 3.15 yayın durumu (doğrulandı):**
  - [What's New in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html):
    "Python 3.15 was released on 9 October 2026".
  - [Developer's Guide — Status of Python versions](https://devguide.python.org/versions/):
    3.15 ilk sürüm `2026-10-09`, durum `bugfix`.
  - [Python 3.15.3 sürüm sayfası](https://www.python.org/downloads/release/python-3153/):
    yayın tarihi `Dec. 8, 2026`; kaynak arşivi `Python-3.15.3.tgz`, SHA-256
    `c2ff884704a084b8c9ef7b63f4ab2f1c533901fad36be52cfac6835be8e6baf6`
    (katalogdaki 3.15.3 kaydıyla aynı).
- **PyPI:** Katalogdaki `pypi_durumu` kaydı 2026-12-24T17:37:30Z'de
  `https://pypi.org/` üzerinden alınmış anlık görüntüdür (979.172 /
  10.650.254 / 24.146.212). Eski kullanıcı değerleri (978.450 / 10.641.056 /
  24.120.697) daha eski bir anlık görüntüdür; depo geneli olduğu için
  uyumluluk sayısı olarak kullanılmaz.
- **Katalog yöntemi:** 16 CPython resmi kaynak arşivi; Doc RST yönergeleri,
  `Grammar/Grammar` + `Grammar/python.gram` + `Lib/keyword.py`,
  `Parser/Python.asdl`, `Lib/*.py` AST (Python 3.12; gerekirse regex
  yedeği). Ayrıntı ve sınırlar: [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md).
- **İlgili belgeler:** [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md),
  [`TURKCE_API.md`](TURKCE_API.md), [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md),
  [`PARS_SOZDIZIMI.md`](PARS_SOZDIZIMI.md),
  [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md),
  [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md),
  [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md),
  [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md),
  [`../CHANGELOG.md`](../CHANGELOG.md).
