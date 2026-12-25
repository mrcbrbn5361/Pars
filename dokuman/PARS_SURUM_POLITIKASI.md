# PARS Sürüm Politikası ve Yayın Prosedürü

> Tek kaynak: [`pars/__init__.py`](../pars/__init__.py) içindeki `__version__`.
> Hesaplama motoru: [`tools/pars_autopilot/versioning.py`](../tools/pars_autopilot/versioning.py).
> Güncel durum: **1.0.6** kararlı sürüm hazırlığı tamamlandı; `pars/__init__.py`
> ve `vscode-uzantisi/package.json` **1.0.6**'dır. Bir sonraki hedef **1.0.7**.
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
| **`1.0.6`** | **`1.0.7`** |
| `1.0.9` | **`1.1.0`** |
| `1.9.9` | **`2.0.0`** |
| `9.9.9` | **`10.0.0`** |
| `99.9.9` | **`100.0.0`** |

Anlamı: **PATCH** geriye uyumlu düzeltme/doküman/CI/güvenlik; **MINOR** geriye
uyumlu dil özelliği ve yeni komut; **MAJOR** kırıcı değişiklik (sözdizimi
kaldırma veya davranış değişikliği; örneğin `değişken`/`işlev`/`döngü` anahtar
kelimelerinin eklenmesi karar gerektirir, bkz.
[`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md)).

Yol haritası sürüm dağılımı (`ROADMAP.json` → `surum_dagitimi`):
1.0.6 → Aşama 0,1,2,21,22; 1.0.7 → 3,4; 1.0.8 → 5,6; 1.0.9 → 7,8,9,10;
1.1.0 → 11,12,13; 1.1.1 → 14,15,16; 1.1.2 → 17,18; 1.1.3 → 19,20.

## 2. Tek kaynak ve otopilot sürüm komutu

`pars/__init__.py` içindeki `__version__` sürümün tek kaynağıdır. Otopilot bu
değeri okur ve `.autopilot/VERSION.json`, `.autopilot/STATE.json` ile
eşleşmesini doğrular:

```text
python -m tools.pars_autopilot surum            # mevcut (1.0.6) ve sonraki (1.0.7)
python -m tools.pars_autopilot surum --sonraki  # yalnızca sonraki sürüm
python -m tools.pars_autopilot surum --yaz      # VERSION.json güncelle
python -m tools.pars_autopilot kontrol          # tutarlılık denetimi
python -m tools.pars_autopilot.versioning --dogrula 1.0.9
```

Etiket biçimi `v<surum>` (ör. `v1.0.6`, sonraki `v1.0.7`). Yayımlanmış etiket
taşınmaz; hata varsa yeni sürüm çıkarılır. Otopilot kendi başına
`pars/__init__.py` sürümünü yükseltmez, etiket oluşturmaz veya yayın yapmaz
([`PARS_OTOPILOT.md`](PARS_OTOPILOT.md)).

## 3. Yayın prosedürü (sonraki her tamamlanan sürüm için varsayılan)

Kullanıcı, **1.0.6 tamamlandığında Release + PyPI + site yayınına açık yetki**
vermiştir; bu yetki sonraki her tamamlanan sürüm için **varsayılan**
prosedürdür ve yalnızca tamamlanma/CI koşuluyla geçerlidir. 1.0.6 için kararlı
sürüm hazırlığı tamamlanmıştır (bitirme tarihi **25 Aralık 2026**); `21.1`
sürüm geçişi `passed`, `21.2`/`22.1`/`22.2` yayın adımı bekliyor. Prosedür:

1. Sürüm tamamlanır; tüm testler ve CI (Ubuntu + Windows, Python 3.10–3.15
   matrisi, `flake8`, `mypy`, `pars --denetle`, `%84` kapsam) geçer.
2. `pars/__init__.py` sürümü yükseltilir (güncel `1.0.6`; sonraki adımda
   `1.0.7`); `vscode-uzantisi/package.json` eşitlenir; tek kaynak değişir,
   `CHANGELOG.md` ilgili sürüm girişi tamamlanır.
3. `python -m tools.pars_autopilot surum --yaz` ile `VERSION.json` güncellenir
   ve `python -m tools.pars_autopilot kontrol` temiz çıkar.
4. `v1.0.6` etiketi oluşturulup uzak depoya itilir (sonraki sürümde `v1.0.7`).
5. [`.github/workflows/yayin.yml`](../.github/workflows/yayin.yml) etiket
   tetiklemesiyle `pyproject.toml` paket adını (`pars-turkce-dil`) ve
   `__version__` ↔ etiket eşleşmesini doğrular; `python -m build` ve
   `twine check dist/*` sonrasında **PyPI** (`pars-turkce-dil`) paketini ve
   **GitHub Release** gövdesini (`CHANGELOG.md` + `dist/*`) yayımlar.
6. [`.github/workflows/web.yml`](../.github/workflows/web.yml) `main` itmesinde
   **GitHub Pages** sitesini derler, bağlantı kontrolünden geçirir ve yayımlar.

### Zorunlu koşullar ve yetki

- **Eksik/kırık sürüm veya başarısız CI durumunda yayın yapılmaz.**
  Etiket/sürüm uyuşmazlığında `yayin.yml` yayın adımlarını atlar.
- Yayın adımını yürütecek yetkili kişide **push yetkisi** ve
  **`secrets.PYPI_API_TOKEN`** erişimi bulunmalıdır. Kullanıcının verdiği
  yayın yetkisi bu koşulların sağlanmasıyla sınırlıdır; bu belge güncellemesi
  sürüm yükseltmez, etiket oluşturmaz, push veya PR birleştirme yapmaz.
- [`.github/workflows/otopilot.yml`](../.github/workflows/otopilot.yml) yalnızca
  kontrol ve `.autopilot/` durum güncellemesi için **durum PR'ı** açar;
  `main` dalına doğrudan push, etiket, GitHub Release veya PyPI yayını yapmaz.
  Yayın yalnızca sürüm tamamlandıktan sonra **manuel / onaylı** adımdır.
- Her sürüm için `CHANGELOG.md` girişi ve onaylı yayın adımı standart sürecin
  parçasıdır; \"GitHub Release zorunludur\" ifadesi yalnızca yukarıdaki
  tamamlanma, CI ve yetki koşulları sağlandığında geçerlidir.

## 4. Mevcut durum ve ilgili belgeler

- [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md) — 1.0.6 durumu, kapsam ve riskler
- [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md) — 23 aşama / 54 görev ve hedef sürümler
- [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md) — otopilot, yayın prosedürü ve yetki sınırı
- [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) — Python 3.0–3.15 uyarlama planı
- [`CHANGELOG.md`](../CHANGELOG.md) — sürüm notlarının tek kaynağı
