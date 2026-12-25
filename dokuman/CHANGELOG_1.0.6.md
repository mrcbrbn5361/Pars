# PARS 1.0.6 Sürüm Notları

**Sürüm tarihi:** 2026-12-25

Kurulum: `pip install pars-turkce-dil==1.0.6`

> **Sürüm durumu:** 1.0.6 kararlı sürüm hazırlığı tamamlandı;
> `pars/__init__.py`, `vscode-uzantisi/package.json`, `.autopilot/VERSION.json`
> ve `STATE`/`ROADMAP` sürüm alanları **1.0.6**'yı gösterir; bir sonraki hedef
> sürüm **1.0.7**'dir (9-devri). `21.1` sürüm geçişi tamamlandı; `21.2`,
> `22.1`, `22.2` yayın adımı bekliyor. Etiket/yayın adımı (`v1.0.6` etiketi,
> PyPI, GitHub Release ve GitHub Pages) kullanıcının açık yayın yetkisiyle
> `PARS_SURUM_POLITIKASI.md` prosedürüne göre yürütülür. Ayrıntılı durum:
> [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md); uyarlama planı:
> [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

## Eklenen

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
- 1.0.6 uyarlama planı ve belge seti: `PARS_1.0.6_UYARLAMA_PLANI.md`,
  `PARS_OTOPILOT.md`, `PARS_YOL_HARITASI.md`,
  `PARS_MEVCUT_DURUM.md`, `PYTHON_UYUMLULUK.md`,
  `PARS_SURUM_POLITIKASI.md`, `TURKCE_DIL_STANDARDI.md`,
  `TURKCE_API.md`, `PARS_STANDART_KUTUPHANE.md`,
  `PARS_SOZDIZIMI.md`, `PARS_PAKET_YONETICISI.md`,
  `PYTHON_SOZDIZIMI_KAPSAMI.md`, `README.md`,
  `DEGISIKLIK_GUNLUGU.md` ve güncellenen
  `BUILTIN_FONKSIYONLAR.md`, `SOZDIZIMI_REHBERI.md`,
  `STANDART_KUTUPHANE.md` ile bu dosya.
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

## Düzeltilen / Değişen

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

## Bilinen sınırlar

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
  ([`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)).
- Yayın/CI: sistem Python 3.10–3.15 matrisi, `%84` kapsam eşiği; nihai tam
  koşu **2115 passed, 3 skipped, 3 warnings (2118 toplam), 189.36 sn** ve
  `PROGRESS.json` `2026-12-24-02` kaydıyla kayıtlıdır. `21.2`/`22.1`/`22.2`
  yayın adımı bekliyor; etiket/yayın (`v1.0.6`) kullanıcının açık yayın
  yetkisiyle prosedüre göre yapılır.

Tam giriş: [CHANGELOG.md — [1.0.6]](../CHANGELOG.md).
Sürüm politikası: [PARS_SURUM_POLITIKASI.md](PARS_SURUM_POLITIKASI.md).
