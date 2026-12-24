# PARS Sürüm Politikası ve Yayın Prosedürü

> Tek kaynak: [`pars/__init__.py`](../pars/__init__.py) içindeki `__version__`.
> Hesaplama motoru: [`tools/pars_autopilot/versioning.py`](../tools/pars_autopilot/versioning.py).
> Güncel durum: `1.0.5` yayımlandı; **1.0.6 geliştirme aşamasında, yayımlanmadı**.
> Kısa özet: [`SURUM_POLITIKASI.md`](SURUM_POLITIKASI.md).

## 1. 9-devri kuralı

PARS, [Semantic Versioning](https://semver.org/lang/tr/) biçimini
(`MAJOR.MINOR.PATCH`) kullanır; ancak **MINOR ve PATCH basamakları yalnızca
0–9 aralığındadır**. `MAJOR` sınırsızdır.

- PATCH `9` → MINOR bir artar, PATCH `0` olur: `1.0.9` → **`1.1.0`**.
- MINOR da `9` → MAJOR bir artar, MINOR ve PATCH `0` olur:
  `1.9.9` → **`2.0.0`**, `9.9.9` → **`10.0.0`**, `99.9.9` → **`100.0.0`**.
- `1.0.10`, `1.10.0` veya `1.9.10` diye bir sürüm **yoktur**; motor bu
  biçimleri katı doğrulama ile reddeder.

| Mevcut | Sonraki |
| --- | --- |
| `1.0.5` | `1.0.6` |
| `1.0.9` | **`1.1.0`** |
| `1.9.9` | **`2.0.0`** |
| `9.9.9` | **`10.0.0`** |
| `99.9.9` | **`100.0.0`** |

Anlamı: **PATCH** geriye uyumlu düzeltme/doküman/CI/güvenlik; **MINOR** geriye
uyumlu dil özelliği ve yeni komut; **MAJOR** kırıcı değişiklik (sözdizimi
kaldırma veya davranış değişikliği; örneğin `değişken`/`işlev`/`döngü` anahtar
kelimelerinin eklenmesi karar gerektirir, bkz.
[`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md)).

## 2. Tek kaynak ve otopilot sürüm komutu

`pars/__init__.py` içindeki `__version__` sürümün tek kaynağıdır. Otopilot bu
değeri okur ve `.autopilot/VERSION.json`, `.autopilot/STATE.json` ile
eşleşmesini doğrular:

```text
python -m tools.pars_autopilot surum            # mevcut ve sonraki sürüm
python -m tools.pars_autopilot surum --sonraki  # yalnızca sonraki sürüm
python -m tools.pars_autopilot surum --yaz      # VERSION.json güncelle
python -m tools.pars_autopilot kontrol          # tutarlılık denetimi
python -m tools.pars_autopilot versioning --dogrula 1.0.9
```

Etiket biçimi `v<surum>` (ör. `v1.0.6`). Yayımlanmış etiket taşınmaz; hata
varsa yeni sürüm çıkarılır. Otopilot kendi başına `pars/__init__.py` sürümünü
yükseltmez, etiket oluşturmaz veya yayın yapmaz
([`PARS_OTOPILOT.md`](PARS_OTOPILOT.md)).

## 3. Yayın prosedürü (sonraki her tamamlanan sürüm için varsayılan)

Kullanıcıdan **1.0.6 tamamen bitip tüm testler ve CI geçince**
`pars/__init__.py` sürümünün `1.0.6`'ya yükseltilmesi ve `v1.0.6` etiketinin
itilmesi için **açık yayın yetkisi** alınmıştır. Bu yetki koşulludur: eksik
veya kırık sürüm yayımlanmaz. Aşağıdaki prosedür 1.0.6 ve sonraki her
tamamlanan sürüm için varsayılandır:

1. `pars/__init__.py` sürümü yükseltilir (`1.0.5` → `1.0.6`); tek kaynak
   değişir, `CHANGELOG.md` ilgili sürüm girişi tamamlanır.
2. `v1.0.6` etiketi oluşturulup uzak depoya itilir.
3. [`.github/workflows/yayin.yml`](../.github/workflows/yayin.yml) etiket
   tetiklemesiyle `pyproject.toml` paket adını (`pars-turkce-dil`) ve
   `__version__` ↔ etiket eşleşmesini doğrular; `python -m build` ve
   `twine check dist/*` sonrasında **PyPI** (`pars-turkce-dil`) paketini ve
   **GitHub Release** gövdesini (`CHANGELOG.md` + `dist/*`) yayımlar.
4. [`.github/workflows/web.yml`](../.github/workflows/web.yml) `main` itmesinde
   **GitHub Pages** sitesini derler, bağlantı kontrolünden geçirir ve yayımlar.
5. [`.github/workflows/test.yml`](../.github/workflows/test.yml) Ubuntu +
   Windows / Python 3.10–3.15 matrisinde test, `flake8`, `mypy`,
   `pars --denetle` ve kapsam kapısını çalıştırır.

### Zorunlu koşullar ve yetki

- **Eksik/kırık sürüm veya başarısız CI durumunda yayın yapılmaz.**
  Etiket/sürüm uyuşmazlığında `yayin.yml` yayın adımlarını atlar.
- Yayın adımını yürütecek yetkili kişide **push yetkisi** ve
  **`secrets.PYPI_API_TOKEN`** erişimi bulunmalıdır. Kullanıcının verdiği
  yayın yetkisi bu koşulların sağlanmasıyla sınırlıdır; bu belge güncellemesi
  sürüm yükseltmez, etiket oluşturmaz, push veya PR birleştirme yapmaz.
- Otopilot iş akışı kendi başına Release, PyPI veya `main` push'ı yapmaz;
  otopilot otomasyonu en fazla `.autopilot/` durum güncellemesi için **durum
  PR'ı** açabilir. Yayın yalnızca sürüm tamamlandıktan sonra **manuel /
  onaylı** bir adımdır.
- Bu nedenle her sürüm için `CHANGELOG.md` girişi ve onaylı yayın adımı
  standart sürecin parçasıdır; \"GitHub Release zorunludur\" ifadesi yalnızca
  yukarıdaki tamamlanma, CI ve yetki koşulları sağlandığında geçerlidir.

## 4. Mevcut durum ve ilgili belgeler

- [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md) — 1.0.6 kapsamı ve kalan riskler
- [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md) — 23 aşama / 54 görev
- [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md) — otopilot, yayın prosedürü ve yetki sınırı
- [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) — Python 3.0–3.15 uyarlama planı
- [`CHANGELOG.md`](../CHANGELOG.md) — sürüm notlarının tek kaynağı
