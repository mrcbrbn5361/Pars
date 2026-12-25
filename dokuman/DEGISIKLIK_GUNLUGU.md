# Değişiklik Günlüğü

Sürüm notlarının **tek kaynağı** depo kökündeki
[CHANGELOG.md](../CHANGELOG.md) dosyasıdır. Bu sayfa yalnızca yönlendirme ve
kısa özet tutar; ayrıntılı kayıtlar için kök dosyaya bakın.

## 1.0.7 — 2026-12-25

> Uyumluluk doğrulama ve test sürümü; yeni dil özelliği eklenmedi.

- **Sürüm:** `pars/__init__.py` `__version__` **1.0.7**'ye yükseltildi;
  `vscode-uzantisi/package.json` sürümü ve otopilot `VERSION`/`STATE`/`ROADMAP`
  alanları mevcut **1.0.7**, hedef/sonraki **1.0.8** (9-devri) olacak şekilde
  eşitlendi.
- **Uyumluluk test seti:** `testler/test_python_uyumluluk.py` — Python
  3.10–3.15 aralık denetimi, PEP 654/695/750/758/810 çeviri/AST testleri ve
  sürüm koşullu çalışma zamanı testleri; Türkçe harf dönüşümleri, alfabe,
  Unicode normalizasyonu, kimlik doğrulama, anahtar kelime çevirisi, dosya
  adı/yorum, hata mesajı ve satır sonu testleri.
- **Plan belgesi:** `dokuman/PARS_1.0.7_UYARLAMA_PLANI.md` — Python 3.10–3.15
  çalışma zamanı hedefi, doğru PEP tanımları, sürüm tablosu, test/doğrulama
  stratejisi ve risk planı.
- **Sürüm notları:** ayrı dosya [CHANGELOG_1.0.7.md](CHANGELOG_1.0.7.md).
- **Bilinen sınırlar:** yeni dil özelliği yoktur; 1.0.6'da eklenen sürüme
  bağlı sözdiziminin çalışma zamanı ilgili Python sürümüne bağlıdır; Python
  3.0–3.9 çalışma zamanı desteklenmez; CI matrisi Python 3.10–3.15'tir.

Tam giriş: [CHANGELOG.md — [1.0.7]](../CHANGELOG.md).
Sürüm notu: [CHANGELOG_1.0.7.md](CHANGELOG_1.0.7.md).

## 1.0.6 — 2026-12-25

> Kararlı sürüm hazırlığı tamamlandı; `pars/__init__.py`, VS Code
> `package.json`, `.autopilot/VERSION.json` ve `STATE`/`ROADMAP` sürüm
> alanları **1.0.6**'dır; bir sonraki hedef sürüm **1.0.7**'dir (9-devri).
> `21.1` sürüm geçişi tamamlandı; `21.2`/`22.1`/`22.2` yayın adımı bekliyor.
> Etiket/yayın adımı (`v1.0.6` etiketi, PyPI, GitHub Release, GitHub Pages)
> kullanıcının açık yayın yetkisiyle prosedüre göre yürütülür.

- **Türkçe/Unicode çekirdek:** 29+29 Türk harfi, Türkçe harf dönüşümleri,
  kimlik doğrulama, NFC/NFD yardımcıları (`pars/cekirdek/turkce.py`);
  35. standart modül `türkçe`/`turkce` (`pars/standart/turkce.py`) ve
  `lower`/`upper` köprü takma adları; tokenizer'da birleşik işaret devamı;
  `PARS_BUILTINS` içine 10 yeni ad (toplam 125); `METOT_ESLEME` 21 → 25.
- **Sürüme bağlı sözdizimi:** `hariç*` (3.11+), `fonksiyon f[T]` (3.12+),
  `ş"..."` (3.14+), `tembel içe_aktar` (3.15+), `hariç A, B:` (3.14+)
  çeviri + AST/analiz + sürüme duyarlı testlerle desteklenir; `tip Sayi = int`
  yalnız AST/denetim katmanındadır (çalışma zamanı yok).
- **Otopilot:** `tools/pars_autopilot/` ve `.autopilot/` (7 durum dosyası +
  `PYTHON_KATALOGU.json`); 9-devri sürüm motoru, atomik durum/kilit
  (1800 sn bayat), canlı envanter, 23 aşama / 54 görev; `ROADMAP.json`
  aşama `hedef_surum` alanları ve üst düzey `surum_dagitimi` (1.0.6 → 0,1,2,
  21,22; 1.0.7 → 3,4; 1.0.8 → 5,6; 1.0.9 → 7–10; 1.1.0 → 11–13;
  1.1.1 → 14–16; 1.1.2 → 17–18; 1.1.3 → 19–20). `state.py` ASAMA-0 sentinel
  ve bozuk kilit zamanı devralma düzeltmeleri. `.github/workflows/otopilot.yml`
  eklendi (kontrol + yalnızca durum PR'ı; etiket/Release/PyPI yok).
- **CPython kataloğu:** 16 arşiv (3.0.1–3.15.3), 13.384 benzersiz kimlik,
  3.15'te 10.975 mevcut, 2.409 kaldırılmış; 3.15 `builtins` 73 doğrulaması;
  PyPI depo geneli anlık görüntüsü (979.172 / 10.650.254 / 24.146.212 —
  uyumluluk sayısı değildir); `python_surumleri.json` 16 sürüm / **91**
  özellik (13 `destekleniyor`, 20 `kismi`, 41 `uyumluluk`, 17 `planlandi`).
- **Testler/CI:** `test_turkce_dil.py`, `test_pars_autopilot.py` (91 → 97
  test; state regresyon testleri dâhil), `test_cpython_tarayici.py`,
  `test_standart_duman.py` (35 modül); `test_surum.py` 1.0.6 eşlemesini
  doğruladı. `test_guncelleme.py` sürüm beklentileri sürümden bağımsız hâle
  getirildi (`GUNCEL_SURUM = pars.__version__`, `YENI_SURUM = major+1.0.0`).
  Nihai tam koşu (25 Aralık 2026): **2115 passed, 3 skipped, 3 warnings,
  2118 toplam, 189.36 sn (3 dk 09 sn)**; nihai kayıt
  `.autopilot/PROGRESS.json` `2026-12-24-02` (2 kayıt: `2026-12-24-01` ve
  `2026-12-24-02`).
- **Durum kayıtları:** `0.1`, `0.2`, `1.1`–`1.9`, `2.1`–`2.6` ve `21.1`
  `passed` (**18 görev**); **36 görev `pending`**; sıradaki görev `3.1`;
  `21.2`/`22.1`/`22.2` yayın adımı bekliyor.
- **Belgeler:** yeni `PARS_OTOPILOT.md`, `PARS_YOL_HARITASI.md`,
  `PARS_1.0.6_UYARLAMA_PLANI.md`; güncellenen durum, uyumluluk, sürüm
  politikası, Türkçe standardı/API, standart kütüphane ve rehberler.
- **Bilinen sınırlar:** `değişken`/`işlev`/`döngü` yok; `frozendict`/
  `sentinel` Türkçe adları 1.0.8'e, stdlib Türkçeleştirmesi 1.1.x'e
  planlandı; `parse_ast` PEP 758 parantezsiz çoklu `hariç` ve PEP 810
  `tembel içe_aktar` biçimlerini henüz ayrıştırmıyor; `tip Sayi = int`
  çalışma zamanında yok.

Tam giriş: [CHANGELOG.md — [1.0.6]](../CHANGELOG.md).
Sürüm politikası: [PARS_SURUM_POLITIKASI.md](PARS_SURUM_POLITIKASI.md).
