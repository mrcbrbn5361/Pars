# PARS Mevcut Durum Raporu

> **Durum:** Sürüm **1.0.5** yayımlanmıştır. Çalışan ağaç **1.0.6** yolundadır;
> 1.0.6 henüz tamamlanmamış ve yayımlanmamıştır. `pars/__init__.py` içindeki
> `__version__` hâlâ `1.0.5` değerindedir.
>
> Bu belge, varsayımlar yerine çalışma zamanından üretilen
> [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json),
> [`.autopilot/PYTHON_KATALOGU.json`](../.autopilot/PYTHON_KATALOGU.json),
> [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json) ve depodaki gerçek
> kaynak dosyalar esas alınarak hazırlanmıştır (belge güncelleme tarihi:
> 2026-12-24).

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
  `pars/standart/turkce.py` (1.0.6 yolunda eklendi; commit `f520eff`).
  Ayrıntılar: [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md),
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
| Sözdizimi | `eğer`/`yoksa`/`değilse`, `iken`, `için ... içinde`, `fonksiyon`, `döndür`, `sınıf`, `dene`/`hariç`/`sonunda`, `içe_aktar`/`den_aktar`, `eşleş`/`kalıp`, `eşzamansız`/`bekle`, `ver`/`verden`, `ile`, f-dizeleri; bağlamsal `tembel içe_aktar`, `ş"..."` | `değişken`, `işlev`, `döngü` anahtar kelimeleri **1.0.6'da yok — planlandı**; [`PARS_SOZDIZIMI.md`](PARS_SOZDIZIMI.md), [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) |
| Yerleşik adlar | 125 PARS yerleşiği; `yaz` → `print`, `yazdır` → `repr`; 10 yeni Türkçe/Unicode ad (5 çift) | `yazdır` yazdırma değil **repr**'dır; 13 PARS yerleşiği doğrudan Python yerleşiğine eşlenmez (10 Türkçe harf/kimlik adı + `paket_listele`/`paket_yükle`/`paket_yukle` grubu) |
| Metotlar | 25 `METOT_ESLEME` kaydı; `ekle`/`sil`/`güncelle` çalışma zamanı köprüsüyle çözülür | Ortalama metot kapsamı %22,91; `.küçük_harf()` Python `lower()`'a gider, Türkçe `I/İ` duyarlılığı için bağımsız `küçük_harf(...)` gerekir. `fonksiyon sil(...)` tanımında `sil` adı korunur |
| Standart kütüphane | **35** Türkçe modül (`pars/standart/`, `pars.standart.__all__` 35 ad) + dinamik Python stdlib vekil köprüsü (50 ad eşleme) | 35. modül `türkçe`/`turkce` (`pars.standart.turkce`); [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json), [`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md) |
| Harici paketler | `parskur` (10 alt komut), `içe_aktar`, `köprü`/`parskopru`, PyPI başlangıç kataloğu (15 kategori / 75 paket) | Katalog paketleri gömülü değildir; [`PARS_PAKET_YONETICISI.md`](PARS_PAKET_YONETICISI.md) |
| Statik denetim | `pars --denetle` (AST + anlambilim + kademeli tip denetimi) | Çalışma zamanı çeviricisiyle tam eşdeğer değildir; diferansiyel havuz bilinen farkları belgeler |
| `parsc` (C11) | Fonksiyonlar, metin/liste, döngüler, mantıksal işleçler, sözlük/küme, `uzunluk` | Ana hatta göre çok dar alt küme; `--native` derleme platforma bağlıdır |
| Otopilot | 23 aşama / 54 görev; 13 `implemented`, 41 `pending`; 9-devri sürüm motoru; atomik durum ve kilit (1800 sn bayat) | Kendi başına yayın yapmaz; `.autopilot/ROADMAP.json` kayıt tutarlılığı [bölüm 7](#7-106-için-yapılanlar-ve-kalan-işler) |

## 3. Test tabanı

1.0.6 değişikliklerinden **önce** ölçülen taban:

| Koşu | Sonuç |
| --- | --- |
| Tam koşu (`pytest testler/`) | **1826 passed** (5 dk 25 sn) |
| `parsc` / native testleri hariç | **1768 passed** |

Bu sayılar 1.0.6 sonrası final test sonuçları **değildir**; 1.0.6 için
regresyon testleri (`1.7`, `2.6`) ve tam CI koşusu beklenmektedir. Durum
"**Kalite kapısı bekleniyor**"dur.

CI (`.github/workflows/test.yml`) Ubuntu ve Windows üzerinde Python
3.10–3.15 matrisinde `flake8`, `mypy`, `pars --denetle` (temiz ve hatalı
örnek), `pytest testler/ -v` ve Ubuntu + Python 3.11'de `%84` kapsam eşiğini
çalıştırır; PR'lerde tek sürüm macOS (Python 3.12) işi ve `parsc` C11 derleme
işi de yer alır. Mevcut iş akışlarında otopilota özel bir CI dosyası yoktur.

## 4. PR #1 / #2 / #3 ve yetki durumu

- **PR #1 — açık, eskimiş/UNSTABLE, birleştirilmedi:** kaynak
  `mrcbrbn5361/Pars:main` → hedef `Omerfaruk-aydn/Pars:main`, 100 commit,
  baş `fd78483` (`fix(test): diferansiyel beklentilerini Python sürümüne
  duyarlı yap`). `main` dalı 1.0.5 ve sonrası çalışmalarla bu geçmişin yerini
  aldığı için PR eskimiş ve UNSTABLE olarak değerlendirilir. Bu durum önceki
  oturum kaydından aktarılmıştır; güncel GitHub durumu bu ağaçtan
  doğrulanamaz.
- **PR #2 / #3:** fork'ta `pr/1.0.1` ve `pr/1.0.2` eski dalları mevcuttur
  (`git branch -a` ile görülür); upstream `main` (`b6bb333`, `v1.0.0`) ile
  birleştirilmiş değildir. Bu PR'ların güncel GitHub durumları bu çalışma
  ağacından doğrulanamaz; **birleştirilmedi** ve **birleştirme yetkisi
  yoktur**.
- **Yetki durumu:** Bu belge güncellemesi kapsamında commit, etiket, push,
  PR birleştirme veya yayın yapılmaz. Sürüm tamamlanıp tüm testler/CI
  geçtiğinde `v1.0.6` etiketiyle yayın için kullanıcıdan **açık yayın
  yetkisi** alınmıştır; bu yetki koşulludur ve otopilotun kendi başına yayın
  yapacağı anlamına gelmez ([bölüm 8](#8-yayın-prosedürü--kalıcı-kural)).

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
| Python sürüm kataloğu (öne çıkan özellikler) | 16 sürüm / 90 özellik | 3.0–3.15; durum dağılımı: 10 `destekleniyor`, 18 `kismi`, 41 `uyumluluk`, 21 `planlandi` |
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

- **Türkçe çekirdek (commit `f520eff`):**
  - `pars/cekirdek/turkce.py`: 29 küçük + 29 büyük Türk harfi; `kucuk_harf`/
    `küçük_harf`, `buyuk_harf`/`büyük_harf`, `baslik_harf`/`başlık_harf`,
    `kimlik_dogrula`, `python_kimlik_dogrula`, `nfc`, `nfd`,
    `nfc_olmayanlar`, `normalizasyon_cekismeleri`.
  - `pars/standart/turkce.py`: 35. standart modül (`türkçe` / `turkce`);
    `pars/standart/__init__.py` `__all__` ve `yurutucu.py`
    `STANDART_MODULLER` kaydı.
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
    `verden` → `yield from`; `hariç*` → `except*`.
- **Otopilot altyapısı (commit `a804534` + `789738b`):**
  - `tools/pars_autopilot/`: `versioning.py` (9-devri), `state.py` (atomik
    JSON, kilit, görev durumları, ilerleme), `inventory.py` (canlı envanter),
    `cpython_tarayici.py` (CPython 3.0–3.15 tarayıcı), `cli.py` (9 komut),
    `veriler/python_surumleri.json` (16 sürüm / 90 özellik) ve
    `veriler/pypi_kategorileri.json` (15 kategori / 75 paket).
  - `.autopilot/`: `STATE.json`, `ROADMAP.json`, `INVENTORY.json`,
    `PROGRESS.json`, `FAILURES.json`, `VERSION.json`, `LOCK.json`,
    `PYTHON_KATALOGU.json`.
  - `ROADMAP.json`: **23 aşama / 54 görev**; `PROGRESS.json` özeti **13
    `implemented`, 41 `pending`** (diğer durumlar 0): `1.1`–`1.6`, `1.8`,
    `1.9`, `2.1`–`2.5` implemented; `0.1`, `0.2`, `1.7`, `2.6` ve
    Aşama 3–22 pending. Ayrıntı: [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md).
  - `PYTHON_KATALOGU.json`: 13.384 benzersiz, 10.975 mevcut, 2.409
    kaldırılmış; 3.15 builtins 73 doğrulaması; PyPI anlık görüntüsü.
- **Belgeler (bu güncelleme):** `PARS_MEVCUT_DURUM.md` (bu dosya),
  `PYTHON_UYUMLULUK.md`, `PARS_SURUM_POLITIKASI.md`, `SURUM_POLITIKASI.md`,
  `PARS_STANDART_KUTUPHANE.md`, `TURKCE_DIL_STANDARDI.md`, `TURKCE_API.md`,
  `PARS_SOZDIZIMI.md`, `PARS_PAKET_YONETICISI.md`, yeni
  `PARS_OTOPILOT.md`, `PARS_YOL_HARITASI.md`,
  `PARS_1.0.6_UYARLAMA_PLANI.md`, `BUILTIN_FONKSIYONLAR.md`,
  `SOZDIZIMI_REHBERI.md`, `STANDART_KUTUPHANE.md`, `README.md`,
  `PYTHON_SOZDIZIMI_KAPSAMI.md`, `DEGISIKLIK_GUNLUGU.md` ve kök
  `CHANGELOG.md`.

### Kalan işler ve riskler

1. **Sürüm yükseltmesi, test ve CI kapısı:** `pars/__init__.py` hâlâ `1.0.5`;
   1.0.6'ya geçiş ve son kalite onayı tamamlanmadı. 1.0.6 için regresyon
   testleri (`1.7`) ve standart modül/köprü testleri (`2.6`) yazılmadı; tam
   `pytest` + CI koşusu bekleniyor. Yayın yapılmadı.
2. **Bilinen çalışma zamanı hatası — `türkçe.küçük_harf`/`büyük_harf`:**
   Çevirici noktadan sonra gelen `küçük_harf`/`büyük_harf` çağrılarını
   `METOT_ESLEME` üzerinden `lower`/`upper`'a çevirdiği için
   `türkçe.küçük_harf("IŞIK")` → `module 'pars.standart.turkce' has no
   attribute 'lower'` hatası verir. Çalışan yollar: `küçük_harf(...)`
   yerleşiği, ASCII `türkçe.kucuk_harf(...)`, `türkçe.buyuk_harf(...)` veya
   `den_aktar türkçe içe_aktar büyük_harf`. Düzeltme 1.0.6 hedefidir
   (`pars/` değişikliği gerektirir; bu belge güncellemesinin kapsamı dışında).
3. **ROADMAP / kod tutarsızlığı:** `0.1` ve `0.2` için kod mevcut olmasına
   karşın `.autopilot/ROADMAP.json` içinde hâlâ `pending`,
   `STATE.json` `siradaki_gorev: "0.1"` gösteriyor. 13 görev `implemented`,
   41 `pending`, `passed` 0. Kalite onayıyla `gorev 0.1 implemented` ve
   `gorev 0.2 implemented` yapılmalıdır.
4. **Kod/katalog durum farkları:** `hariç*` (PEP 654), PEP 695 tür
   parametreleri, `ş"..."` şablon dizesi ve `tembel içe_aktar` çeviri/AST
   katmanında kısmen vardır; katalogda ilgili özellikler `planlandi`
   görünür ve uçtan uca test yoktur. 1.0.6'da doğrulanıp katalog
   kayıtlarının sahibi tarafından güncellenmesi gerekir.
5. **PR birleştirme ve yayın yetkisi:** [bölüm 4](#4-pr-1--2--3-ve-yetki-durumu)
   ve [bölüm 8](#8-yayın-prosedürü--kalıcı-kural) sınırları geçerlidir.
6. **Türkçe `I/İ` metot sınırı:** Metot eşlemesi Python `lower()`/`upper()`
   davranışını taşır; Türkçe harf duyarlılığı yalnızca bağımsız
   `küçük_harf(...)` / `büyük_harf(...)` ile sağlanır.
7. **Kapsam borcu:** Yerleşik %45,33, metot %22,91; 90 özellikten 21'i
   `planlandi`. CPython kataloğundaki 13.384 kimlikten yalnızca küçük bir
   bölümünün Türkçe adı vardır; çok sürümlü dağıtım önerisi
   [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)
   içindedir. "Planlandı" maddeler hayata geçirilmiş sayılmamalıdır.
8. **Belge borcu:** Kök `README.md` ile tarihsel belgeler
   (`dokuman/SURUM_1.0.3_PLANI.md`, `dokuman/YAPAY_ZEKA_YENIDEN_YAZIM_PROMPTU.md`)
   hâlâ 34 modül / eski sürüm dönemine ait ifadeler içerebilir; bu
   güncellemede `dokuman/` içindeki güncel rehberler (durum, uyumluluk,
   standart kütüphane, SSS, Python kütüphaneleri dâhil) düzeltilmiş, kök
   `README.md` ve tarihsel belgeler kapsam dışı bırakılmıştır.

## 8. Yayın prosedürü (kalıcı kural)

Kullanıcıdan **1.0.6 tamamen bitip tüm testler ve CI geçince**
`pars/__init__.py` sürümünün `1.0.6`'ya yükseltilmesi ve `v1.0.6` etiketinin
itilmesi için açık yayın yetkisi alınmıştır. Bu, sonraki her tamamlanan sürüm
için varsayılan prosedürdür ve şu adımları içerir:

1. Sürüm tamamlanır; tüm testler ve CI (Ubuntu + Windows, Python 3.10–3.15
   matrisi, `flake8`, `mypy`, `pars --denetle`, `%84` kapsam) geçer.
2. `pars/__init__.py` içindeki `__version__` değeri `1.0.6`'ya yükseltilir
   (tek kaynak kuralı).
3. `python -m tools.pars_autopilot surum --yaz` ile `VERSION.json` güncellenir
   ve `python -m tools.pars_autopilot kontrol` temiz çıkar.
4. `v1.0.6` etiketi oluşturulup uzak depoya itilir.
5. [`.github/workflows/yayin.yml`](../.github/workflows/yayin.yml) etiket
   tetiklemesiyle paket adını (`pars-turkce-dil`) ve `__version__` ↔ etiket
   eşleşmesini doğrular; PyPI (`pars-turkce-dil`) paketini ve GitHub Release
   gövdesini (`CHANGELOG.md` + `dist/*`) yayımlar.
6. [`.github/workflows/web.yml`](../.github/workflows/web.yml) `main`
   itmesinde GitHub Pages sitesini derleyip yayımlar.

**Koşullar ve yetki:** Eksik/kırık sürüm veya başarısız CI durumunda **yayın
yapılmaz**; etiket/sürüm uyuşmazlığında `yayin.yml` yayın adımlarını atlar.
Yayın için push yetkisi ve `secrets.PYPI_API_TOKEN` erişimi gerekir. Otopilot
kendi başına Release, PyPI veya `main` push'ı yapmaz; otopilot otomasyonu en
fazla durum PR'ı açabilir. Bu belge güncellemesi sürüm yükseltmesi, etiket
veya yayın yapmaz. Ayrıntılar:
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md),
[`PARS_OTOPILOT.md`](PARS_OTOPILOT.md).

## 9. Kaynak doğrulama notları

- **Sayılar:** `python -m tools.pars_autopilot envanter` (canlı) ve
  `.autopilot/INVENTORY.json` (kayıtlı);
  `python -m tools.pars_autopilot katalog --ozet` ve
  `.autopilot/PYTHON_KATALOGU.json`;
  `python -m tools.pars_autopilot kontrol` tutarlılık denetimi.
- **Sürüm:** `python -m tools.pars_autopilot surum` → `1.0.5 → 1.0.6`,
  tek kaynak `pars/__init__.py`.
- **Kod doğrulaması:** `pars/cekirdek/turkce.py`, `pars/standart/turkce.py`,
  `pars/cekirdek/esleme.py`, `pars/cekirdek/ceviri.py`,
  `pars/cekirdek/metot_koprusu.py`, `pars/cekirdek/tokenizer.py`,
  `pars/cli/paket.py`. Çeviri örnekleri (`fonksiyon f[T]`, `hariç A, B:`,
  `ş"..."`, `tembel içe_aktar`, `verden`, `sil`/`güncelle`) çalışma
  zamanında `pars.cekirdek.ceviri.cevir` ile denendi; `türkçe` modülü
  `python -m pars` ile çalıştırılarak doğrulandı (bilinen
  `türkçe.küçük_harf` hatası dâhil).
- **Test sayıları:** 1.0.6 değişiklikleri öncesi tam `pytest` koşusunun
  raporlanan sonucu: 1826 passed (5 dk 25 sn); `parsc`/native hariç 1768
  passed. 1.0.6 final sayısı değildir.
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
