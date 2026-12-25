# Sürüm Politikası

PARS [Semantic Versioning](https://semver.org/lang/tr/) (MAJOR.MINOR.PATCH)
biçimini kullanır; **MINOR ve PATCH yalnızca 0–9 arasındadır** (9-devri),
MAJOR sınırsızdır. PATCH 9'dan sonra MINOR, MINOR da 9'daysa MAJOR bir artar.
Tam politika ve yayın prosedürü:
[`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).

## Kural

| Mevcut | Sonraki |
| --- | --- |
| **1.0.6** | **1.0.7** |
| 1.0.9 | **1.1.0** |
| 1.1.9 | **1.2.0** |
| 1.9.9 | **2.0.0** |
| 9.9.9 | **10.0.0** |
| 99.9.9 | **100.0.0** |

`1.0.10`, `1.10.0` veya `1.9.10` geçerli değildir.

- **PATCH (1.0.x):** Geriye uyumlu düzeltmeler, doküman, CI ve güvenlik işleri.
- **MINOR (1.x.0):** Geriye uyumlu yeni dil özellikleri, yeni komutlar.
- **MAJOR (x.0.0):** Kırıcı değişiklikler (sözdizimi kaldırma, davranış
  değişikliği).

## Örnek

1.0.2 → 1.0.3 → … → 1.0.6 → **1.0.7** → … → 1.0.9 → **1.1.0** →
1.1.1 → … → 1.9.0 → 1.9.1 → … → 1.9.9 → **2.0.0** → … → 9.9.9 →
**10.0.0** → … → 99.9.9 → **100.0.0**

## Uygulama

- Sürümün tek kaynağı `pars/__init__.py` içindeki `__version__` değeridir
  (güncel: `1.0.6`). Otopilot sürüm motoru:
  `python -m tools.pars_autopilot surum` → mevcut `1.0.6`, sonraki `1.0.7`.
- Etiket adı: `v<surum>` (ör. `v1.0.6`, sonraki `v1.0.7`). Yayımlanmış etiket
  taşınmaz; hata varsa yeni sürüm çıkarılır.
- Her tamamlanan sürüm için `CHANGELOG.md` girişi hazırlanır; sürüm tamamlanıp
  tüm testler/CI geçtiğinde `pars/__init__.py` sürümü yükseltilir ve `v<surum>`
  etiketi itilir; `.github/workflows/yayin.yml` ile PyPI (`pars-turkce-dil`)
  ve GitHub Release (`CHANGELOG.md` gövdesi + `dist/*`),
  `.github/workflows/web.yml` ile GitHub Pages yayımlanır.
- Kullanıcı **1.0.6 tamamlandığında Release + PyPI + site yayınına açık yetki**
  vermiştir; bu, sonraki her tamamlanan sürüm için **varsayılan** prosedürdür.
  Yayını yürütecek yetkili kişide push yetkisi ve `secrets.PYPI_API_TOKEN`
  erişimi gerekir.
- Eksik/kırık sürüm veya başarısız CI durumunda **yayın yapılmaz**; otopilot
  kendi başına Release, PyPI veya `main` push'ı gerçekleştirmez
  (`.github/workflows/otopilot.yml` en fazla durum PR'ı açar).
- Güncel durum: **1.0.6** kararlı sürüm hazırlığı tamamlandı (bitirme tarihi
  **25 Aralık 2026**); `pars/__init__.py`, `vscode-uzantisi/package.json`,
  `.autopilot/VERSION.json` ve `STATE`/`ROADMAP` sürüm alanları **1.0.6**
  (sonraki hedef **1.0.7**); `21.1` sürüm geçişi `passed`; `21.2`/`22.1`/
  `22.2` yayın adımı bekliyor.

İlgili belgeler: [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md),
[`PARS_OTOPILOT.md`](PARS_OTOPILOT.md), [`CHANGELOG.md`](../CHANGELOG.md).
