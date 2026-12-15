# Sürüm Politikası

PARS [Semantic Versioning](https://semver.org/lang/tr/) (MAJOR.MINOR.PATCH)
kullanır, ancak PATCH numarası **0–9** aralığında tutulur; 9'dan sonra
MINOR sürüme geçilir. MINOR numarası da aynı 9-devri kuralına uyar:
1.9.0 → 1.9.1 → … → 1.9.9 → **2.0.0**.

## Kural

| Mevcut | Sonraki |
| --- | --- |
| 1.0.3 | 1.0.4 |
| 1.0.9 | **1.1.0** |
| 1.1.9 | **1.2.0** |
| 1.9.9 | **2.0.0** |
| 2.0.0 | 2.0.1 |

- **PATCH (1.0.x):** Geriye uyumlu düzeltmeler, doküman, CI ve güvenlik işleri.
- **MINOR (1.x.0):** Geriye uyumlu yeni dil özellikleri, yeni komutlar.
- **MAJOR (x.0.0):** Kırıcı değişiklikler (sözdizimi kaldırma, davranış değişikliği).

## Örnek

1.0.2 → 1.0.3 → … → 1.0.9 → **1.1.0** → 1.1.1 → … → 1.9.0 → 1.9.1 → … → 1.9.9 → **2.0.0**

## Uygulama

- Sürüm yalnızca `pars/__init__.py` içindeki `__version__` değerinde tutulur.
- Etiket adı: `v<surum>` (ör. `v1.0.3`).
- Her sürüm için `CHANGELOG.md` girişi ve GitHub Release zorunludur.
- Yayınlanmış etiket taşınmaz; hata varsa yeni sürüm çıkarılır.
