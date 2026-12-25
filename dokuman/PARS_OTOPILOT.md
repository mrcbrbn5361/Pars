# PARS Otopilot Kılavuzu

> Otopilot, PARS'ın 9-devri sürüm dağılımını (güncel **1.0.6**, sonraki hedef
> **1.0.7**), kalıcı durumu, canlı çalışma zamanı envanterini ve CPython
> 3.0–3.15 kaynak tabanlı API kataloğunu yöneten yardımcı altyapıdır. Kaynak:
> [`tools/pars_autopilot/`](../tools/pars_autopilot/), durum dizini:
> [`.autopilot/`](../.autopilot/).
> Yol haritası özeti: [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md);
> sürüm kuralları: [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).

## 1. Amaç ve sınır

Otopilot üç işi yapar:

1. **Sürüm ve durum yönetimi:** `pars/__init__.py` içindeki tek sürüm
   kaynağını okur, 9-devri kuralına göre sonraki sürümü hesaplar ve kalıcı
   durum dosyalarını günceller.
2. **Gerçek envanter:** Çalışan PARS ağacının Python yerleşikleri, anahtar
   kelimeleri, istisnaları, metot eşlemeleri ve standart modüllerine dair
   sayıları çalışma zamanından yeniden üretir; sabit sayı kullanmaz.
3. **Kaynak tabanlı katalog:** CPython'un 16 final kaynak arşivini (3.0–3.15)
   tarayarak API kimliklerini, sürüm maskelerini, kaldırılanları ve
   `builtins` 73 doğrulamasını üretir.

Otopilot **kendi başına yayın yapmaz**: `pars/__init__.py` sürümünü
yükseltmez, git commit/etiket oluşturmaz, `main` dalına push etmez, GitHub
Release veya PyPI yayını başlatmaz. Yayın, sürüm tamamlanıp tüm testler ve CI
geçtikten sonra ayrı ve onaylı bir adımdır (bkz. [bölüm 8](#8-yayın-prosedürü)).

## 2. `.autopilot/` dosya şeması

`tools/pars_autopilot/state.py` içindeki `DOSYA_ADLARI` yedi kalıcı durum
dosyasını tanımlar; `PYTHON_KATALOGU.json` bunların dışında ayrı bir katalog
dosyasıdır ve `kontrol` komutu tarafından ayrıca doğrulanır. Yedi durum
dosyası `state.py` içindeki `json_yaz` ile UTF-8, LF satır sonlu, sıralı
anahtarlı ve atomik yazılır (aynı dizinde geçici dosya + `flush`/`fsync` +
`os.replace`); `PYTHON_KATALOGU.json` `cpython_tarayici.py` tarafından
yazılır.

| Dosya | Rol | Temel alanlar / güncel özet |
| --- | --- | --- |
| `STATE.json` | Anlık durum özeti | `proje: PARS`, `mevcut_surum: 1.0.6`, `hedef_surum: 1.0.7`, `aktif_asama: ASAMA-3`, `aktif_gorev: null`, `siradaki_gorev: "3.1"`, `durum: devam`, `son_calistirma` (`2026-12-24-02`: 2115/2118 başarılı, 0 başarısız; lint/mypy temiz, zaman 2026-12-25T09:40:28Z), `guncelleme_zamani`, `sema_surumu: 1` |
| `ROADMAP.json` | Aşama ve görev listesi | üst düzey `mevcut_surum: 1.0.6`, `hedef_surum: 1.0.7`, `surum_kurali: 9-devri`, `surum_dagitimi` (aşağıda), `asamalar` (23 aşama, 54 görev; her aşamada `hedef_surum`), `guncelleme_zamani` |
| `INVENTORY.json` | Canlı çalışma zamanı envanteri | `uyumluluk_ozeti` (`python_ozellik_sayisi: 91`), `yerlesik_kapsami`, `metot_kapsami`, `python_metotlari`, `turkce_eslemeler`, `standart_kutuphane`, `pypi_kategorileri`, `python_katalogu` özeti, `tarayici` |
| `PROGRESS.json` | Çalıştırma kayıtları ve özet | `kayitlar` (**2 kayıt**): ilk koşu `2026-12-24-01` ve **nihai tam koşu `2026-12-24-02`** (**2115 passed, 3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**; `basarisiz: 0`, `lint: temiz`, `mypy: temiz`); `ozet`: `toplam_gorev: 54`, `tamamlanan_gorev: 18`, `gecen_gorev: 18`, `gorev_durum_sayilari` (`passed: 18`, `pending: 36`, diğerleri `0`), `asama_durumlari` |
| `FAILURES.json` | Başarısız/engelli görev kayıtları | `hatalar` (güncel olarak boş), `guncelleme_zamani`, `sema_surumu: 1` |
| `VERSION.json` | Sürüm motoru kaydı | `mevcut: 1.0.6`, `sonraki: 1.0.7`, `hedef: 1.0.7`, `kural: 9-devri`, `not`, `guncelleme_zamani` |
| `LOCK.json` | Süreçler arası kilit | `kilitli: false`, `pid: null`, `zaman: null` (kilit alınınca `makine` alanı da eklenir) |
| `PYTHON_KATALOGU.json` | CPython 3.0–3.15 API kataloğu | `api` (13.384 kimlik; `ilk`, `son`, `kaldirildi`, `maske`), `kategoriler`, `ayraclar`, `yeni_eklenenler_surume_gore`, `kaldirilanlar` (2.409), `builtins_73_karsilastirmasi`, `pypi_durumu`, `ek_bilgiler`, `haric_tutulan_moduller`, `kaynaklar` (16 arşiv), `taranamayan_kaynaklar` (37), `yontem`, `hesaplanan_toplamlar` |

`ROADMAP.json` üst düzey `surum_dagitimi` (9-devri sırası):

| Sürüm | Aşamalar | Kapsam |
| --- | --- | --- |
| 1.0.6 | ASAMA-0, ASAMA-1, ASAMA-2, ASAMA-21, ASAMA-22 | Türkçe çekirdek, otopilot, CPython 3.0–3.15 API kataloğu, belge ve aday/kararlı 1.0.6 sürümü |
| 1.0.7 | ASAMA-3, ASAMA-4 | Tokenizer/parser sağlamlaştırma ve anahtar kelime kapsamı |
| 1.0.8 | ASAMA-5, ASAMA-6 | Yerleşik fonksiyonlar, veri tipleri ve metot eşlemeleri |
| 1.0.9 | ASAMA-7, ASAMA-8, ASAMA-9, ASAMA-10 | İstisna hiyerarşisi, sınıf/nesne modeli, fonksiyon/dekoratör ve üreteçler |
| 1.1.0 | ASAMA-11, ASAMA-12, ASAMA-13 | Eşzamansızlık, yapısal kalıp eşleştirme, tip açıklamaları ve typing |
| 1.1.1 | ASAMA-14, ASAMA-15, ASAMA-16 | Standart kütüphane derinliği, harici Python paketleri ve yerel PARS paketleri |
| 1.1.2 | ASAMA-17, ASAMA-18 | AST/derleyici katmanı, performans ve bellek |
| 1.1.3 | ASAMA-19, ASAMA-20 | Geliştirici araçları, regresyon ve uyumluluk taraması |

Not: `state.py` içindeki `json_oku`/`json_yaz` yalnızca yedi anahtarı
(`STATE`, `ROADMAP`, `INVENTORY`, `PROGRESS`, `FAILURES`, `VERSION`, `LOCK`)
kabul eder. `PYTHON_KATALOGU.json` bu anahtarlar üzerinden yazılmaz; onu
`cpython_tarayici.py` ve `katalog --yaz` yönetir. `STATE.json` ve `ROADMAP.json`
içindeki sürüm alanları `pars/__init__.py` (1.0.6) ve 9-devri sonraki sürüm
(1.0.7) ile eşitlenmiştir: `mevcut_surum: 1.0.6`, `hedef_surum: 1.0.7`;
`VERSION.json` mevcut `1.0.6`, sonraki `1.0.7`, hedef `1.0.7`.

Ortam değişkeni `PARS_OTOPILOT_DIZINI` tanımlıysa durum dizini olarak o yol
kullanılır; tanımlı değilse depo kökündeki `.autopilot/` esas alınır.

## 3. Aşama ve görev durumu

`.autopilot/ROADMAP.json` **23 aşama / 54 görev** içerir:

- **18 görev `passed`:** `0.1`, `0.2` (Aşama 0), `1.1`–`1.9` (Aşama 1),
  `2.1`–`2.6` (Aşama 2) ve `21.1` (Aşama 21 — sürüm geçişi). Bu görevler
  Kalite testleri ve CI kapısıyla onaylanmıştır (`test_turkce_dil.py`,
  `test_pars_autopilot.py` 97 test, `test_cpython_tarayici.py`,
  `test_standart_duman.py` dâhil).
- **36 görev `pending`:** Aşama 3–20'nin tamamı (33 görev) ile `21.2`, `22.1`,
  `22.2` yayın adımına bağlı 3 görev. **Sıradaki görev `3.1`**'dir (Aşama 3
  — Kayıpsız tokenizasyon ve kaçış dizisi kenar durumları).
- `implemented`, `in_progress`, `testing`, `blocked`, `failed` sayıları
  güncel olarak `0`'dır.
- Aşama durumları: `ASAMA-0`, `ASAMA-1`, `ASAMA-2` **`passed`**; `ASAMA-21`
  **`in_progress`** (`21.1` passed, `21.2` pending); diğer 19 aşama
  **`pending`**.

**Aşama 21–22 ve yayın adımı:** `21.1` sürüm geçişi **`passed`**
(`pars/__init__.py`, `vscode-uzantisi/package.json`, `.autopilot/VERSION.json`
ve `STATE`/`ROADMAP` sürüm alanları **1.0.6**; sonraki hedef **1.0.7**).
`21.2` (aday sürüm notları/dokümantasyon), `22.1` (son kalite kapısı ve
teslim onayı) ve `22.2` (kararlı sürüm etiketi ve yayımlama kontrolü)
**yayın adımı bekliyor**. `PROGRESS.json` özeti `tamamlanan_gorev: 18/54`,
`gecen_gorev: 18`, `gorev_durum_sayilari`: `passed: 18`, `pending: 36`
(**18 passed / 36 pending**).

### 3.1 Görev durumu yaşam döngüsü

`state.GOREV_DURUMLARI` yedi durumu tanımlar:

| Durum | Anlamı |
| --- | --- |
| `pending` | Henüz başlanmadı |
| `in_progress` | Seçildi/üzerinde çalışılıyor (`sonraki --sec` bu duruma alır) |
| `implemented` | Uygulandı; bağımsız test/onay bekliyor |
| `testing` | Test/doğrulama aşamasında |
| `passed` | Test ve kalite kapısı geçti (tamamlanmış sayılır) |
| `blocked` | Bir engel nedeniyle ilerleyemiyor; `FAILURES.json` kaydı düşer |
| `failed` | Başarısız oldu; `FAILURES.json` kaydı düşer |

Aşama durumu görevlerden türetilir (`_asama_durumu`):

1. Tüm görevler `passed` ise aşama `passed`;
2. herhangi bir görev `failed` ise aşama `failed`;
3. herhangi bir görev `in_progress`/`implemented`/`testing`/`passed` ise
   aşama `in_progress`;
4. tüm görevler `pending` ise aşama `pending`;
5. herhangi bir görev `blocked` ise aşama `blocked`; aksi hâlde `pending`.

`_state_guncelle` içindeki `aktif_asama` seçimi düzeltilmiştir: sentinel
`ASAMA-0` yerine `None` kullanılır, ilk `pending`/`in_progress` aşama bulunur;
hiç uygun aşama yoksa `ASAMA-0`'a düşülür. Böylece Aşama 0 `passed`
olduğunda `aktif_asama` yanlışlıkla `ASAMA-0`'a sabitlenmez.

`PROGRESS.json` özetinde `tamamlanan_gorev = passed + implemented`,
`gecen_gorev = passed` olarak hesaplanır. `gorev` komutuyla bir görev
`failed` veya `blocked` yapılırsa `FAILURES.json` içine `id`, `asama`,
`durum`, `zaman`, `notlar` alanlı kayıt eklenir.

## 4. Kilit ve eşzamanlılık

- Kilit, `.autopilot/LOCK.json` dosyasıdır; `kilit_al()` içine `kilitli: true`,
  `pid`, UTC ISO zaman ve `makine` (ana bilgisayar adı) yazar.
- Varsayılan bayatlık süresi **1800 saniye (30 dakika)**:
  `_VARSAYILAN_BAYAT_SANIYE = 1800`. Dolu bir kilit bu süreden daha gençse
  `KilitHatasi` yükselir; süre geçmişse ya da zaman alanı eksik/bozuksa kilit
  devralınabilir.
- **Bozuk kilit zamanı düzeltmesi:** `kilit_al()` içinde `_zaman_al` geçersiz
  zaman damgasında `KilitHatasi` yükseltir; bu istisna yakalanıp zaman `None`
  kabul edilir ve kilit bayat sayılarak devralınır (eski davranışta bozuk
  zaman damgalı kilit süreci kilitleyebiliyordu).
- `kilit()` bağlam yöneticisi işi bitince `finally` ile kilidi serbest bırakır.
- Takılı kalan kilidi açmak için:
  `python -m tools.pars_autopilot kilidi-ac`.
- Kilidi kullanan komutlar: `gorev`, `envanter --yaz`, `katalog --yaz`,
  `surum --yaz`, `ilerleme`.

## 5. Komut satırı arayüzü

Giriş noktası `python -m tools.pars_autopilot` (kaynak: `cli.py`). Genel
seçenek `--yardim` / `-h`; hatalı kullanımda çıkış kodu `1` döner.

| Komut | Seçenekler | Ne yapar |
| --- | --- | --- |
| `durum` | — | `STATE`, `ROADMAP`, `VERSION`, `LOCK` ve `PROGRESS` özetinden genel durum raporu yazdırır |
| `sonraki` | `--sec` | Yol haritası sırasındaki ilk `pending` görevi gösterir; `--sec` görevi `in_progress` yapar ve `STATE.json`'ı günceller |
| `gorev <gorev_id> <durum>` | `--not METIN` | Görevin durumunu/notunu günceller; aşama durumunu, `STATE.json`'ı ve gerekiyorsa `FAILURES.json`'ı türetir. Aynı durum ve not yoksa dosyaya dokunmaz |
| `envanter` | `--yaz` | Canlı çalışma zamanı envanterini yazdırır; `--yaz` ile `INVENTORY.json`'ı günceller (içerik değişmediyse yeniden yazmaz) |
| `katalog` | `--indir`, `--tara`, `--yaz`, `--ozet`, `--pypi-yenile` | CPython kaynak arşivlerini indirir/çıkarır, tarar, `.autopilot/PYTHON_KATALOGU.json` yazar, Türkçe özet yazdırır ve istenirse PyPI canlı depo sayılarını yeniler |
| `surum` | `--sonraki`, `--yaz` | `pars/__init__.py` sürümünü okur, 9-devri kuralına göre sonraki sürümü hesaplar; `--sonraki` yalnızca sonraki sürümü yazdırır; `--yaz` `VERSION.json`'ı günceller |
| `ilerleme` | `--calistirma-id ID --toplam N --basarili N --basarisiz N [--lint METIN] [--mypy METIN] [--not METIN]` | Bir test/çalıştırma sonucunu `PROGRESS.json`'a kaydeder (aynı kimlik güncellenir), özeti yeniden hesaplar, `STATE.json` `son_calistirma` alanını günceller |
| `kontrol` | — | Tüm durum dosyalarını, sürüm uyumunu, yol haritası kimlik/durum tutarlılığını, `PROGRESS` özetini, `FAILURES` hedeflerini, `INVENTORY`'nin canlı envanterle eşitliğini, `PYTHON_KATALOGU.json` doğrulamasını ve kilit alanlarını denetler |
| `kilidi-ac` | — | `LOCK.json`'ı serbest bırakır |

Sürüm motoru ayrıca doğrudan çalıştırılabilir:

```text
python -m tools.pars_autopilot.versioning 1.0.6
python -m tools.pars_autopilot.versioning --dogrula 1.0.9
python -m tools.pars_autopilot.versioning --yardim
```

Örnek oturum akışı:

```text
python -m tools.pars_autopilot durum
python -m tools.pars_autopilot kontrol
python -m tools.pars_autopilot sonraki
python -m tools.pars_autopilot gorev 3.1 in_progress --not "Tokenizer kenar durumları başladı"
python -m tools.pars_autopilot ilerleme --calistirma-id 2026-12-24-02 \
    --toplam 2118 --basarili 2115 --basarisiz 0 --lint temiz --mypy temiz
python -m tools.pars_autopilot gorev 3.1 implemented
python -m tools.pars_autopilot kontrol
```

Not: Yukarıdaki `ilerleme` örneği gerçek nihai koşu değerlerini gösterir
(`2026-12-24-02`: 2115 başarılı / 2118 toplam; 3 atlanan test `basarisiz`
sayılmaz). Nihai tam koşu **2115 passed, 3 skipped, 3 warnings (2118
toplam), 189.36 sn (3 dk 09 sn)**; kayıtlar `2026-12-24-01` ve
`2026-12-24-02` olmak üzere 2 tanedir. Özet için
[bölüm 10](#10-güncel-sayılar-ve-katalog-özeti) sayılarına bakın.

## 6. `versioning.py` ve 9-devri kuralı

`tools/pars_autopilot/versioning.py` sürüm metnini katı bir düzenle doğrular:
`^(0|[1-9][0-9]*)\.([0-9])\.([0-9])$`.

- `MAJOR` sınırsızdır (önde sıfır olamaz); `MINOR` ve `PATCH` tek basamaklıdır
  (0–9).
- PATCH `9` → MINOR bir artar, PATCH `0` olur: `1.0.9` → **`1.1.0`**.
- MINOR `9` → MAJOR bir artar, MINOR/PATCH `0` olur: `1.9.9` → **`2.0.0`**;
  `9.9.9` → `10.0.0`; `99.9.9` → `100.0.0`.
- `1.0.10`, `1.10.0`, `1.9.10`, `v1.0.6`, `01.0.6` gibi metinler reddedilir.
- Dışa aktarılan işlevler: `ayristir`, `gecerli_mi`, `bicimle`,
  `sonraki_surum`, `sonraki_surum_metni`.

Tek sürüm kaynağı `pars/__init__.py` içindeki `__version__` değeridir
(güncel: **`1.0.6`**; sonraki hedef: **`1.0.7`**). `kontrol` komutu bu değeri
`STATE.mevcut_surum`, `VERSION.mevcut`, `VERSION.sonraki`, `VERSION.hedef` ve
`STATE.hedef_surum` ile karşılaştırır. Ayrıntılı politika:
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).

## 7. CI etkileşimi ve yetki sınırı

Otopilot için [`.github/workflows/otopilot.yml`](../.github/workflows/otopilot.yml)
iş akışı eklendi:

- **`kontrol` işi:** `tools/**`, `.autopilot/**`, `testler/**` değişimlerinde
  (push `main`/`develop`, PR, zamanlanmış günlük 03:17 UTC ve `workflow_dispatch`)
  Python 3.12 ile sürüm motoru sınır testlerini, `envanter --yaz`, `kontrol`,
  `katalog --ozet`, `flake8`, `mypy` ve otopilot/Türkçe testlerini çalıştırır.
  Üst düzey izin `contents: read`'tir.
- **`durum-pr` işi:** yalnızca `schedule` veya `workflow_dispatch` ile çalışır;
  envanteri günceller, değişiklik varsa `otopilot/durum` dalına commit atıp
  **PR açar/günceller**. `main` dalına doğrudan push, etiket, GitHub Release
  veya PyPI yüklemesi **yapmaz**; PR gövdesinde bunun bir yayın olmadığı
  açıkça yazılır. `durum-pr` işi `contents: write`, `pull-requests: write`
  izni kullanır; inceleme ve birleştirme bakımcıya aittir.

Diğer iş akışları:

- [`.github/workflows/test.yml`](../.github/workflows/test.yml): Ubuntu +
  Windows, Python 3.10–3.15 matrisinde `flake8`, `mypy`, `pars --denetle`
  (temiz/hatalı örnek), `pytest testler/ -v`; Ubuntu + Python 3.11'de `%84`
  kapsam eşiği; PR'lerde tek sürüm macOS işi; `parsc` C11 derleme işi.
- [`.github/workflows/yayin.yml`](../.github/workflows/yayin.yml): yalnızca
  `v*` etiketlerinde (veya `workflow_dispatch`) çalışır; paket adı
  `pars-turkce-dil` ve `__version__` ↔ etiket uyumunu denetler; uyumluysa
  `python -m build`, `twine check dist/*`, PyPI yüklemesi
  (`secrets.PYPI_API_TOKEN`) ve GitHub Release (`CHANGELOG.md` gövdesi +
  `dist/*`) yapar.
- [`.github/workflows/web.yml`](../.github/workflows/web.yml): `main` itmesinde
  GitHub Pages sitesini derler, bağlantı/yineleme kontrolünden geçirir ve
  yayımlar.

**Otopilot kuralı:** Otopilot ve otopilot otomasyonu yalnızca `.autopilot/`
durum güncellemesi için **durum PR'ı** açabilir; `main` dalına doğrudan push,
etiket oluşturma, GitHub Release veya PyPI yayını yapamaz. `cli.py` içinde
git, `gh`, `twine` veya yayın çağrısı yoktur; `katalog --indir` yalnızca
CPython kaynak arşivlerini indirir (bu makinede `D:\tmp\cpython-kaynak`
altına; depoya yazılmaz), `katalog --pypi-yenile` yalnızca PyPI canlı
sayılarını okur.

## 8. Yayın prosedürü

Kullanıcı, **1.0.6 tamamlandığında Release + PyPI + site yayınına açık
yetki** vermiştir; bu yetki sonraki her tamamlanan sürüm için varsayılan
prosedürdür. 1.0.6 kararlı sürüm hazırlığı tamamlanmıştır; `21.1` sürüm geçişi
`passed`, `21.2`/`22.1`/`22.2` yayın adımı bekliyor:

1. Sürüm tamamlanır; tüm testler ve CI (test, lint, mypy, denetim, kapsam)
   geçer. 1.0.6 için nihai tam koşu (25 Aralık 2026) **2115 passed,
   3 skipped, 3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**; nihai kayıt
   `PROGRESS.json` `2026-12-24-02` (2 kayıt).
2. `pars/__init__.py` içindeki `__version__` ilgili sürüme yükseltilir
   (1.0.6 için yapıldı; `vscode-uzantisi/package.json` = 1.0.6).
3. `python -m tools.pars_autopilot surum --yaz` ile `VERSION.json` güncellenir
   ve `kontrol` başarılı olur (mevcut `1.0.6`, sonraki `1.0.7`, hedef `1.0.7`).
4. `CHANGELOG.md` içindeki 1.0.6 girişi yayın gövdesi olarak hazırdır
   (`[1.0.6] - 2026-12-25`).
5. `v1.0.6` etiketi oluşturulup uzak depoya itilir; `yayin.yml` PyPI
   (`pars-turkce-dil`) ve GitHub Release'i yayımlar; `main` itmesiyle
   `web.yml` GitHub Pages'i günceller. (Sonraki her tamamlanan sürümde aynı
   adımlar yeni sürüm numarasıyla, ör. 1.0.7, varsayılan olarak uygulanır.)

**Koşullar:** Eksik/kırık sürüm veya başarısız CI durumunda **yayın
yapılmaz**; etiket/sürüm uyuşmazlığında `yayin.yml` yayın adımlarını atlar.
Push ve `secrets.PYPI_API_TOKEN` erişimi yayın adımını yürüten yetkili
kişide bulunur. Otopilot kendi başına Release, PyPI veya `main` push'ı
yapmaz. Ayrıntılar: [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).

## 9. Oturumlar arası devam prosedürü

Yeni bir oturumda işe başlarken:

1. `git status --short` ve `git log --oneline -5` ile ağacı tanı.
2. `python -m tools.pars_autopilot durum` ve
   `python -m tools.pars_autopilot kontrol` çalıştır; `kontrol` hata
   veriyorsa önce onu gider (ör. `envanter --yaz` ile eskiyen envanteri
   yenile).
3. `LOCK.json` dolu ama süreç yoksa veya 1800 saniyeden eskiyse ya da zaman
   damgası bozuksa `python -m tools.pars_autopilot kilidi-ac` (veya kilit
   çağrısı bayat kilidi devralır).
4. `python -m tools.pars_autopilot sonraki` ile sıradaki görevi gör (güncel:
   `3.1`); üstlenirken `sonraki --sec` veya `gorev <id> in_progress` kullan.
5. Görevi ilgili departman sınırlarına göre tamamla; test/doğrulama çalıştır.
6. `ilerleme` ile çalıştırma sonucunu kaydet; görevi `implemented` yap.
   Bağımsız doğrulama ve kalite onayı sonrası `passed` yap.
7. Her adımda `kontrol` ve `git status --short` ile tutarlılığı doğrula.
8. `.autopilot/` JSON dosyalarını elle düzenlemek yerine CLI kullan; zorunlu
   düzeltmelerde UTF-8 + LF ve atomik yazım kuralını koru.
9. `21.2`/`22.1`/`22.2` (yayın adımı) tamamlanmadan yeni sürüm yayınlanmış
   sayılmaz; etiket/yayın adımı için [bölüm 8](#8-yayın-prosedürü) uygulanır.

## 10. Güncel sayılar ve katalog özeti

Ayrıntılı doğrulama: [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md),
[`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md).

- **Sürüm:** `pars/__init__.py` = **1.0.6**, `vscode-uzantisi/package.json` =
  **1.0.6**; sonraki hedef **1.0.7** (9-devri).
- **Envanter (canlı, Python 3.12.10 / Windows):** 150 Python yerleşiğinden 68
  eşlenen (%45,33); 125 PARS yerleşiğinden 112 eşlenen (%89,60); 66 istisna
  kaydı / 32 benzersiz Python sınıfı; 62 anahtar kelime kaydı / 39 benzersiz
  Python anahtar kelimesi; 25 metot eşlemesi / 14 tip / 23 eşlenen metot /
  ortalama %22,91 kapsam; 35 standart modül; 50 dinamik köprü adı; 15 PyPI
  kategorisi / 75 paket; 16 sürüm / **91** özellik (`destekleniyor` 13,
  `kismi` 20, `uyumluluk` 41, `planlandi` 17).
- **CPython kataloğu (`PYTHON_KATALOGU.json`, oluşturma
  2026-12-24T17:39:33Z):** 16 arşiv (3.0.1–3.15.3; toplam 367.950.866 bayt),
  13.384 benzersiz kimlik, 3.15'te mevcut 10.975, kaldırılmış 2.409;
  taranamayan 37 kaynak kaydı; hariç 5 modül (`__future__`, `__main__`,
  `_dummy_thread`, `_thread`, `_tkinter`); 3.15 `builtins` 73 doğrulaması
  yalnızca `functions.rst` özet tablosu tanımıyla eşleşir.
- **PyPI anlık görüntüsü (2026-12-24T17:37:30Z):** 979.172 proje /
  10.650.254 release / 24.146.212 dosya. Bu depo geneli sayılardır; 3.0–3.15
  uyumlu paket sayısı değildir ve Python özellik toplamına eklenemez.
- **Testler:** nihai tam koşu (25 Aralık 2026) **2115 passed, 3 skipped,
  3 warnings, 2118 toplam, 189.36 sn (3 dk 09 sn)**; atlanan 3 test Python
  3.12'de PEP 750 `ş"..."`, PEP 758 `hariç A, B:` ve PEP 810
  `tembel içe_aktar` çalışma zamanı testleridir. `test_pars_autopilot.py`
  91 → 97 test; `test_guncelleme.py` sürüm beklentileri sürümden bağımsız.
  Nihai kayıt `PROGRESS.json` `2026-12-24-02` (`2026-12-24-01` ve
  `2026-12-24-02`: 2 kayıt).

İlgili belgeler: [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md),
[`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md),
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md),
[`../CHANGELOG.md`](../CHANGELOG.md).
