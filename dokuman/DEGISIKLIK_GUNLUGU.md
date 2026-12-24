# Değişiklik Günlüğü

Sürüm notlarının **tek kaynağı** depo kökündeki
[CHANGELOG.md](../CHANGELOG.md) dosyasıdır. Bu sayfa yalnızca yönlendirme ve
kısa özet tutar; ayrıntılı kayıtlar için kök dosyaya bakın.

## 1.0.6 — yayımlanmadı (geliştirme, 2026-12-24)

> `pars/__init__.py` hâlâ `1.0.5`'tir; 1.0.6 geliştirme aşamasındadır ve
> **yayımlanmamıştır**. Test/CI kalite kapısı bekleniyor.

- **Türkçe/Unicode çekirdek:** `pars/cekirdek/turkce.py` (29+29 Türk harfi,
  Türkçe harf dönüşümleri, kimlik doğrulama, NFC/NFD yardımcıları),
  `pars/standart/turkce.py` (35. standart modül `türkçe`/`turkce`),
  tokenizer'da birleşik işaret devamı, `PARS_BUILTINS` içine 10 yeni ad
  (toplam 125), `METOT_ESLEME` 21 → 25.
- **Otopilot:** `tools/pars_autopilot/` ve `.autopilot/` (7 durum dosyası +
  `PYTHON_KATALOGU.json`); 9-devri sürüm motoru, atomik durum/kilit
  (1800 sn bayat), canlı envanter, 23 aşama / 54 görev (13 `implemented`,
  41 `pending`).
- **CPython kataloğu:** 16 arşiv (3.0.1–3.15.3), 13.384 benzersiz kimlik,
  3.15'te 10.975 mevcut, 2.409 kaldırılmış; 3.15 `builtins` 73 doğrulaması;
  PyPI depo geneli anlık görüntüsü (979.172 / 10.650.254 / 24.146.212 —
  uyumluluk sayısı değildir).
- **Belgeler:** yeni `PARS_OTOPILOT.md`, `PARS_YOL_HARITASI.md`,
  `PARS_1.0.6_UYARLAMA_PLANI.md`; güncellenen durum, uyumluluk, sürüm
  politikası, Türkçe standardı/API, standart kütüphane ve rehberler.
- **Bilinen sınır:** `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)`
  noktalı çağrıları çevirici tarafından `lower`/`upper`'a çevrilir;
  1.0.6 hedefi olarak düzeltilecektir (`küçük_harf(...)` yerleşiği veya
  `türkçe.kucuk_harf(...)` çalışır).

Tam giriş: [CHANGELOG.md — [1.0.6]](../CHANGELOG.md).
Sürüm politikası: [PARS_SURUM_POLITIKASI.md](PARS_SURUM_POLITIKASI.md).
