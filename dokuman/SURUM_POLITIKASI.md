# Sürüm Politikası

PARS özel bir üç bileşenli sürüm örüntüsü kullanır: **z.y.x**.

- **z (ana sürüm):** 0 veya daha büyük tam sayı; üst sınırı yoktur.
- **y (alt sürüm):** 0-9 arasında tek basamak.
- **x (yama sürümü):** 0-9 arasında tek basamak.

Her bileşen 9'a ulaştığında bir üst bileşen devreder. Önce x artar; x=9 ise
y bir artar ve x sıfırlanır; y=9 ve x=9 ise z bir artar, y ve x sıfırlanır.

## Örnekler

| Mevcut | Sonraki |
| --- | --- |
| 1.0.5 | 1.0.6 |
| 1.0.8 | 1.0.9 |
| 1.0.9 | **1.1.0** |
| 1.1.9 | **1.2.0** |
| 1.8.9 | **1.9.0** |
| 1.9.9 | **2.0.0** |
| 2.9.9 | **3.0.0** |
| 3.0.0 | 3.0.1 |
| 3.0.9 | **3.1.0** |
| 3.9.9 | **4.0.0** |
| 4.9.9 | **5.0.0** |
| 9.9.9 | **10.0.0** |
| 10.9.9 | **11.0.0** |
| 11.9.9 | **12.0.0** |
| 99.9.9 | **100.0.0** |
| 123.9.9 | **124.0.0** |

**1.0.10, 1.10.0 veya 10.0.10 gibi sürümler geçersizdir.**
Ana sürüm sınırsızdır; 10.0.0, 100.0.0 veya başka bir ana sürüm son sürüm değildir. 3.0.0 sonrasında da aynı devir kuralı kesintisiz uygulanır: 3.0.1 → … → 3.9.9 → 4.0.0.

## Sürüm anlamı

- **PATCH (z.y.x):** Geriye uyumlu düzeltmeler, doküman, CI ve güvenlik işleri.
- **MINOR (z.y.0):** Geriye uyumlu yeni dil özellikleri ve yeni komutlar.
- **MAJOR (z.0.0):** Kırıcı değişiklikler (sözdizimi kaldırma veya davranış değişikliği).

## Uygulama

- Sürümün tek kaynağı `pars/__init__.py` içindeki `__version__` değeridir.
- VS Code uzantısı `vscode-uzantisi/package.json` sürümüyle eşit tutulur.
- Etiket adı: `v<surum>` (ör. `v1.0.6`).
- Her sürüm için `CHANGELOG.md` girişi ve GitHub Release zorunludur.
- Yayınlanmış etiket taşınmaz; hata varsa yeni sürüm çıkarılır.
- Otopilot, bir sürüm PR'ı main dalına birleştirilmeden sonraki sürümü başlatmaz.
- Otomatik PR taslak olarak açılır; birleştirme ve yayınlama bakımcı onayı gerektirir.
