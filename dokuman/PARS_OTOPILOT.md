# PARS Otopilot Kılavuzu

> Otopilot, PARS 1.0.6 yol haritasını, kalıcı durumu, canlı çalışma zamanı
> envanterini ve CPython 3.0–3.15 kaynak tabanlı API kataloğunu yöneten
> yardımcı altyapıdır. Kaynak: [`tools/pars_autopilot/`](../tools/pars_autopilot/),
> durum dizini: [`.autopilot/`](../.autopilot/).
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
| `STATE.json` | Anlık durum özeti | `proje: PARS`, `mevcut_surum: 1.0.5`, `hedef_surum: 1.0.6`, `aktif_asama: ASAMA-1`, `aktif_gorev: null`, `siradaki_gorev: "0.1"`, `durum: devam`, `son_calistirma`, `guncelleme_zamani`, `sema_surumu: 1` |
| `ROADMAP.json` | Aşama ve görev listesi | `hedef_surum: 1.0.6`, `mevcut_surum: 1.0.5`, `surum_kurali: 9-devri`, `asamalar` (23 aşama, 54 görev), `guncelleme_zamani: 2026-12-24T17:33:25Z` |
| `INVENTORY.json` | Canlı çalışma zamanı envanteri | `uyumluluk_ozeti`, `yerlesik_kapsami`, `metot_kapsami`, `python_metotlari`, `turkce_eslemeler`, `standart_kutuphane`, `pypi_kategorileri`, `python_katalogu` özeti, `tarayici` |
| `PROGRESS.json` | Çalıştırma kayıtları ve özet | `kayitlar` (şu an boş), `ozet`: `toplam_gorev: 54`, `tamamlanan_gorev: 13`, `gecen_gorev: 0`, `gorev_durum_sayilari` (`implemented: 13`, `pending: 41`, diğerleri `0`), `asama_durumlari` |
| `FAILURES.json` | Başarısız/engelli görev kayıtları | `hatalar` (şu an boş), `guncelleme_zamani`, `sema_surumu: 1` |
| `VERSION.json` | Sürüm motoru kaydı | `mevcut: 1.0.5`, `sonraki: 1.0.6`, `hedef: 1.0.6`, `kural: 9-devri`, `not`, `guncelleme_zamani` |
| `LOCK.json` | Süreçler arası kilit | `kilitli: false`, `pid: null`, `zaman: null` (kilit alınınca `makine` alanı da eklenir) |
| `PYTHON_KATALOGU.json` | CPython 3.0–3.15 API kataloğu | `api` (13.384 kimlik; `ilk`, `son`, `kaldirildi`, `maske`), `kategoriler`, `ayraclar`, `yeni_eklenenler_surume_gore`, `kaldirilanlar` (2.409), `builtins_73_karsilastirmasi`, `pypi_durumu`, `ek_bilgiler`, `haric_tutulan_moduller`, `kaynaklar` (16 arşiv), `taranamayan_kaynaklar` (37), `yontem`, `hesaplanan_toplamlar` |

Not: `state.py` içindeki `json_oku`/`json_yaz` yalnızca yedi anahtarı
(`STATE`, `ROADMAP`, `INVENTORY`, `PROGRESS`, `FAILURES`, `VERSION`, `LOCK`)
kabul eder. `PYTHON_KATALOGU.json` bu anahtarlar üzerinden yazılmaz; onu
`cpython_tarayici.py` ve `katalog --yaz` yönetir.

Ortam değişkeni `PARS_OTOPILOT_DIZINI` tanımlıysa durum dizini olarak o yol
kullanılır; tanımlı değilse depo kökündeki `.autopilot/` esas alınır.

## 3. Aşama ve görev durumu

`.autopilot/ROADMAP.json` şu an **23 aşama / 54 görev** içerir:

- **13 görev `implemented`:** `1.1`, `1.2`, `1.3`, `1.4`, `1.5`, `1.6`, `1.8`,
  `1.9` (Aşama 1) ve `2.1`, `2.2`, `2.3`, `2.4`, `2.5` (Aşama 2).
- **41 görev `pending`:** `0.1`, `0.2`, `1.7`, `2.6` ve Aşama 3–22'deki tüm
  görevler.
- `passed`, `in_progress`, `testing`, `blocked`, `failed` sayıları şu an
  `0`'dır.
- Aşama durumları: `ASAMA-1` ve `ASAMA-2` **`in_progress`**, diğer 21 aşama
  **`pending`**.

Dikkat: `0.1` (9-devri sürüm motoru) ve `0.2` (atomik durum, kilit ve canlı
envanter) için gereken kod bu ağaçta mevcuttur; ancak `ROADMAP.json` içindeki
durumları hâlâ `pending`, dolayısıyla `STATE.json` `siradaki_gorev: "0.1"`
gösterir. Bu bir **kayıt/kod tutarsızlığıdır**; Kalite departmanı doğrulaması
sonrası `gorev 0.1 implemented` ve `gorev 0.2 implemented` komutlarıyla
güncellenmelidir (bu belge güncellemesinin kapsamı `.autopilot/` dosyalarına
dokunmaz).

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
python -m tools.pars_autopilot.versioning 1.0.5
python -m tools.pars_autopilot.versioning --dogrula 1.0.9
python -m tools.pars_autopilot.versioning --yardim
```

Örnek oturum akışı:

```text
python -m tools.pars_autopilot durum
python -m tools.pars_autopilot kontrol
python -m tools.pars_autopilot sonraki
python -m tools.pars_autopilot gorev 1.7 in_progress --not "Regresyon testleri başladı"
python -m tools.pars_autopilot ilerleme --calistirma-id 2026-12-24-aksam \
    --toplam 1826 --basarili 1826 --basarisiz 0
python -m tools.pars_autopilot gorev 1.7 implemented
python -m tools.pars_autopilot kontrol
```

Not: Yukarıdaki `ilerleme` örneği yalnızca biçim göstergesidir; güncel
kayıtlı test tabanı için [bölüm 9](#9-güncel-sayılar-ve-katalog-özeti)
sayılarına bakın.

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
(şu an `1.0.5`). `kontrol` komutu bu değeri `STATE.mevcut_surum`,
`VERSION.mevcut`, `VERSION.sonraki`, `VERSION.hedef` ve `STATE.hedef_surum`
ile karşılaştırır. Ayrıntılı politika:
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).

## 7. CI etkileşimi ve yetki sınırı

Bu ağaçta otopilota özel bir GitHub Actions iş akışı **henüz yoktur**; mevcut
iş akışları şunlardır:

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

**Otopilot kuralı:** Otopilot ve ileride eklenecek otopilot otomasyonu
yalnızca `.autopilot/` durum güncellemesi için **durum PR'ı** açabilir.
`main` dalına doğrudan push, etiket oluşturma, GitHub Release veya PyPI
yayını yapamaz. `cli.py` içinde git, `gh`, `twine` veya yayın çağrısı yoktur;
`katalog --indir` yalnızca CPython kaynak arşivlerini indirir (bu makinede
`D:\tmp\cpython-kaynak` altına; depoya yazılmaz), `katalog --pypi-yenile`
yalnızca PyPI canlı sayılarını okur.

## 8. Yayın prosedürü

Kullanıcıdan 1.0.6 tamamlandığında yayın için açık yetki alınmıştır; bu yetki
tamamlanma koşuluna bağlıdır ve sonraki her tamamlanan sürüm için varsayılan
prosedürdür:

1. Sürüm tamamlanır; tüm testler ve CI (test, lint, mypy, denetim, kapsam)
   geçer.
2. `pars/__init__.py` içindeki `__version__` `1.0.6` değerine yükseltilir
   (tek kaynak).
3. `python -m tools.pars_autopilot surum --yaz` ile `VERSION.json` güncellenir
   ve `kontrol` başarılı olur.
4. `CHANGELOG.md` içindeki 1.0.6 girişi yayınlanabilir hâle getirilir.
5. `v1.0.6` etiketi oluşturulup uzak depoya itilir; `yayin.yml` PyPI
   (`pars-turkce-dil`) ve GitHub Release'i yayımlar; `main` itmesiyle
   `web.yml` GitHub Pages'i günceller.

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
3. `LOCK.json` dolu ama süreç yoksa veya 1800 saniyeden eskiyse
   `python -m tools.pars_autopilot kilidi-ac`.
4. `python -m tools.pars_autopilot sonraki` ile sıradaki görevi gör;
   üstlenirken `sonraki --sec` veya `gorev <id> in_progress` kullan.
5. Görevi ilgili departman sınırlarına göre tamamla; test/doğrulama çalıştır.
6. `ilerleme` ile çalıştırma sonucunu kaydet; görevi `implemented` yap.
   Bağımsız doğrulama ve kalite onayı sonrası `passed` yap.
7. Her adımda `kontrol` ve `git status --short` ile tutarlılığı doğrula.
8. `.autopilot/` JSON dosyalarını elle düzenlemek yerine CLI kullan; zorunlu
   düzeltmelerde UTF-8 + LF ve atomik yazım kuralını koru.

## 10. Güncel sayılar ve katalog özeti

Ayrıntılı doğrulama: [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md),
[`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md).

- **Envanter (canlı, Python 3.12.10 / Windows):** 150 Python yerleşiğinden 68
  eşlenen (%45,33); 125 PARS yerleşiğinden 112 eşlenen (%89,60); 66 istisna
  kaydı / 32 benzersiz Python sınıfı; 62 anahtar kelime kaydı / 39 benzersiz
  Python anahtar kelimesi; 25 metot eşlemesi / 14 tip / 23 eşlenen metot /
  ortalama %22,91 kapsam; 35 standart modül; 50 dinamik köprü adı; 15 PyPI
  kategorisi / 75 paket.
- **CPython kataloğu (`PYTHON_KATALOGU.json`, oluşturma
  2026-12-24T17:39:33Z):** 16 arşiv (3.0.1–3.15.3; toplam 367.950.866 bayt),
  13.384 benzersiz kimlik, 3.15'te mevcut 10.975, kaldırılmış 2.409;
  taranamayan 37 kaynak kaydı; hariç 5 modül (`__future__`, `__main__`,
  `_dummy_thread`, `_thread`, `_tkinter`); 3.15 `builtins` 73 doğrulaması
  yalnızca `functions.rst` özet tablosu tanımıyla eşleşir.
- **PyPI anlık görüntüsü (2026-12-24T17:37:30Z):** 979.172 proje /
  10.650.254 release / 24.146.212 dosya. Bu depo geneli sayılardır; 3.0–3.15
  uyumlu paket sayısı değildir ve Python özellik toplamına eklenemez.

İlgili belgeler: [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md),
[`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md),
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md),
[`../CHANGELOG.md`](../CHANGELOG.md).
