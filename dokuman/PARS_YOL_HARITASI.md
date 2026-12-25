# PARS Yol Haritası (1.0.6 → 1.1.3)

> Tek kaynak: [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json)
> (`sema_surumu: 1`, `surum_kurali: 9-devri`; her aşamada `hedef_surum` ve
> üst düzeyde `surum_dagitimi`). Güncel sürüm **1.0.6**, sonraki hedef
> **1.0.7**; aşama dağılımı: 1.0.6 → Aşama 0,1,2,21,22; 1.0.7 → 3,4;
> 1.0.8 → 5,6; 1.0.9 → 7–10; 1.1.0 → 11–13; 1.1.1 → 14–16; 1.1.2 → 17–18;
> 1.1.3 → 19–20. Bu belge yol haritasının okunabilir özetidir; çelişki hâlinde
> JSON dosyası esastır. Otopilot kullanımı:
> [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md); çok sürümlü uyarlama planı:
> [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

## 1. Özet

| Gösterge | Gerçek değer |
| --- | --- |
| Aşama sayısı | **23** (`ASAMA-0` … `ASAMA-22`) |
| Görev sayısı | **54** |
| `passed` görev | **18** (`0.1`, `0.2`, `1.1`–`1.9`, `2.1`–`2.6`, `21.1`) |
| `pending` görev | **36** (Aşama 3–20 + `21.2`, `22.1`, `22.2`) |
| Aşama durumu | `ASAMA-0`, `ASAMA-1`, `ASAMA-2`: **`passed`**; `ASAMA-21`: **`in_progress`** (`21.1` passed, `21.2` pending); diğer 19 aşama: **`pending`** |
| Sürüm geçişi | `21.1` **`passed`**: `pars/__init__.py`, `vscode-uzantisi/package.json`, `.autopilot/VERSION.json` ve `STATE`/`ROADMAP` **1.0.6** (sonraki hedef 1.0.7) |
| Yayın adımı | `21.2`, `22.1`, `22.2` **yayın adımı bekliyor** |
| Güncel sürüm / sonraki hedef | **1.0.6** / **1.0.7** (9-devri) |
| Sıradaki görev | **`3.1`** — Kayıpsız tokenizasyon ve kaçış dizisi kenar durumları |

Doğrulama: `python -m tools.pars_autopilot durum`,
`python -m tools.pars_autopilot kontrol`.

## 2. Aşamalar ve görevler

Durum sütunu `ROADMAP.json` durumunu yansıtır. `21.1` sürüm geçişi
**`passed`**; `21.2`/`22.1`/`22.2` yayın adımına bağlıdır ve `pending`
görünür. `ASAMA-21`, `21.1` `passed` ve `21.2` `pending` olduğu için
`in_progress` aşama durumundadır.

| Aşama | Hedef sürüm | Ad | Aşama durumu | Görev | Görev adı | Görev durumu |
| --- | --- | --- | --- | --- | --- | --- |
| `ASAMA-0` | `1.0.6` | Aşama 0 — Otopilot temeli ve sürüm hazırlığı | `passed` | `0.1` | 9-devri sürüm motoru ve tek kaynak sürüm denetimi | `passed` |
| `ASAMA-0` | `1.0.6` | | | `0.2` | Atomik durum, kilit ve canlı çalışma zamanı envanteri | `passed` |
| `ASAMA-1` | `1.0.6` | Aşama 1 — Türkçe alfabe ve Unicode kimlik desteği | `passed` | `1.1` | Türkçe karakter normalize yardımcıları | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.2` | Unicode ve Türkçe kimlik doğrulama | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.3` | NFC/NFD kimlik karşılaştırması | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.4` | Türkçe büyük/küçük ve başlık harfi dönüşümleri | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.5` | Türkçe harf yardımcılarının PARS yerleşiklerine bağlanması | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.6` | Standart türkçe modülünün kayıt ve dışa aktarımı | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.7` | Alfabe ve kimlik regresyon testleri | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.8` | CPython 3.0–3.15 kaynak tabanlı API kataloğu (kimlik + sürüm matrisi + kaldırılanlar) | `passed` |
| `ASAMA-1` | `1.0.6` | | | `1.9` | PyPI canlı depo sayıları anlık görüntüsü (uyumluluk değil, envanter notu) | `passed` |
| `ASAMA-2` | `1.0.6` | Aşama 2 — Türkçe standart modüller ve dinamik köprü | `passed` | `2.1` | 35 Türkçe standart modülün çalışma zamanı kaydı | `passed` |
| `ASAMA-2` | `1.0.6` | | | `2.2` | pars.standart.__all__ dışa aktarma listesi | `passed` |
| `ASAMA-2` | `1.0.6` | | | `2.3` | Otomatik dinamik Türkçe vekil köprüsü | `passed` |
| `ASAMA-2` | `1.0.6` | | | `2.4` | Türkçe/İngilizce üye adı çözümleme | `passed` |
| `ASAMA-2` | `1.0.6` | | | `2.5` | Standart modül yükleme ve çözümleme entegrasyonu | `passed` |
| `ASAMA-2` | `1.0.6` | | | `2.6` | Standart modül ve köprü dokümantasyonu ile testleri | `passed` |
| `ASAMA-3` | `1.0.7` | Aşama 3 — Tokenizer ve parser sağlamlaştırma | `pending` | `3.1` | Kayıpsız tokenizasyon ve kaçış dizisi kenar durumları | `pending` |
| `ASAMA-3` | `1.0.7` | | | `3.2` | Satır numarası koruyan çeviri ve hata konumu | `pending` |
| `ASAMA-4` | `1.0.7` | Aşama 4 — Anahtar kelime kapsamı | `pending` | `4.1` | Eksik Python anahtar kelimeleri için Türkçe eşlemeler | `pending` |
| `ASAMA-4` | `1.0.7` | | | `4.2` | Anahtar kelime çakışma ve bağlam testleri | `pending` |
| `ASAMA-5` | `1.0.8` | Aşama 5 — Yerleşik fonksiyon kapsamı | `pending` | `5.1` | Eşlenmemiş Python yerleşiklerinin Türkçe karşılıkları | `pending` |
| `ASAMA-5` | `1.0.8` | | | `5.2` | Sarmalayıcı davranış ve parametre uyumluluğu | `pending` |
| `ASAMA-6` | `1.0.8` | Aşama 6 — Veri tipleri ve metot eşlemeleri | `pending` | `6.1` | 14 temel tip için metot kapsamı genişletme | `pending` |
| `ASAMA-6` | `1.0.8` | | | `6.2` | Türkçe metot adı çakışmalarının giderilmesi | `pending` |
| `ASAMA-7` | `1.0.9` | Aşama 7 — İstisna hiyerarşisi | `pending` | `7.1` | Python istisna sınıflarının eksik Türkçe adları | `pending` |
| `ASAMA-7` | `1.0.9` | | | `7.2` | İstisna yükseltme ve yakalama uçtan uca testleri | `pending` |
| `ASAMA-8` | `1.0.9` | Aşama 8 — Sınıf ve nesne modeli | `pending` | `8.1` | Kalıtım, süper() ve nitelik protokolü doğrulaması | `pending` |
| `ASAMA-8` | `1.0.9` | | | `8.2` | Veri sınıfları ve özellik dekoratörü desteği | `pending` |
| `ASAMA-9` | `1.0.9` | Aşama 9 — Fonksiyonlar ve dekoratörler | `pending` | `9.1` | Konumsal/anahtar sözcük parametre ve immutability denetimi | `pending` |
| `ASAMA-9` | `1.0.9` | | | `9.2` | Dekoratör ve kapsam (nonlocal/global) testleri | `pending` |
| `ASAMA-10` | `1.0.9` | Aşama 10 — Üreteçler ve yineleyiciler | `pending` | `10.1` | ver / verden ve yineleyici protokolü doğrulaması | `pending` |
| `ASAMA-11` | `1.1.0` | Aşama 11 — Eşzamansızlık ve eşzamanlılık | `pending` | `11.1` | eşzamansız / bekle ve async kavrama kapsamı | `pending` |
| `ASAMA-11` | `1.1.0` | | | `11.2` | asyncio ve concurrent.futures Türkçe erişim desteği | `pending` |
| `ASAMA-12` | `1.1.0` | Aşama 12 — Yapısal kalıp eşleştirme | `pending` | `12.1` | eşleş / kalıp kalıplarının uçtan uca çevirisi | `pending` |
| `ASAMA-13` | `1.1.0` | Aşama 13 — Tip açıklamaları ve typing | `pending` | `13.1` | Türkçe tip açıklaması ve birleşim tipi desteği | `pending` |
| `ASAMA-13` | `1.1.0` | | | `13.2` | PEP 649/695 uyumluluk değerlendirmesi | `pending` |
| `ASAMA-14` | `1.1.1` | Aşama 14 — Standart kütüphane derinliği | `pending` | `14.1` | Yeni Python sürümlerindeki standart modüllerin incelenmesi | `pending` |
| `ASAMA-14` | `1.1.1` | | | `14.2` | Kaldırılan modüller (PEP 594) için uyumluluk uyarıları | `pending` |
| `ASAMA-15` | `1.1.1` | Aşama 15 — Harici Python paket uyumu | `pending` | `15.1` | PyPI başlangıç kataloğü ve dinamik vekil testleri | `pending` |
| `ASAMA-15` | `1.1.1` | | | `15.2` | Modül_al / içe_aktar ile üçüncü taraf paket senaryoları | `pending` |
| `ASAMA-16` | `1.1.1` | Aşama 16 — Yerel PARS paketleri | `pending` | `16.1` | parskur paket yükleme ve listeleme akışı doğrulaması | `pending` |
| `ASAMA-17` | `1.1.2` | Aşama 17 — AST ve derleyici katmanı | `pending` | `17.1` | Çeviri çıktısının AST denetimi ve güvenli dönüşüm | `pending` |
| `ASAMA-17` | `1.1.2` | | | `17.2` | Hata mesajlarının Türkçeleştirilmesi | `pending` |
| `ASAMA-18` | `1.1.2` | Aşama 18 — Performans ve bellek | `pending` | `18.1` | Tokenizasyon ve çeviri için performans ölçümü | `pending` |
| `ASAMA-18` | `1.1.2` | | | `18.2` | Bellek profilleme ve gereksiz kopyaların azaltılması | `pending` |
| `ASAMA-19` | `1.1.3` | Aşama 19 — Geliştirici araçları | `pending` | `19.1` | Otopilot CLI ve durum raporlamasının olgunlaştırılması | `pending` |
| `ASAMA-19` | `1.1.3` | | | `19.2` | VS Code uzantısı ve sözdizimi eşlemesinin güncellenmesi | `pending` |
| `ASAMA-20` | `1.1.3` | Aşama 20 — Regresyon ve uyumluluk | `pending` | `20.1` | Tam test paketi ve Python 3.10–3.15 uyumluluk taraması | `pending` |
| `ASAMA-20` | `1.1.3` | | | `20.2` | flake8 ve mypy kapılarının doğrulanması | `pending` |
| `ASAMA-21` | `1.0.6` | Aşama 21 — 1.0.6 aday sürüm | `in_progress` | `21.1` | Sürüm 1.0.5 → 1.0.6 geçişi ve VERSION/STATE eşlemesi | `passed` |
| `ASAMA-21` | `1.0.6` | | | `21.2` | Aday sürüm notları ve dokümantasyon güncellemesi | `pending` — yayın adımı bekliyor |
| `ASAMA-22` | `1.0.6` | Aşama 22 — 1.0.6 kararlı sürüm | `pending` | `22.1` | Son kalite kapısı ve teslim onayı | `pending` — yayın adımı bekliyor |
| `ASAMA-22` | `1.0.6` | | | `22.2` | Kararlı sürüm etiketi ve yayımlama kontrolü | `pending` — yayın adımı bekliyor |

Toplam doğrulaması: 23 aşama; 54 görev satırı; **18 `passed`** (`0.1`, `0.2`,
`1.1`–`1.9`, `2.1`–`2.6`, `21.1`) + **36 `pending`** = **54**.
`21.2`/`22.1`/`22.2` yayın adımı bekliyor. `PROGRESS.json` özeti
`tamamlanan_gorev: 18/54`, `gecen_gorev: 18` (2 kayıt: `2026-12-24-01` ve
`2026-12-24-02`).

## 3. 1.0.6 kapsam sınırı

`ROADMAP.json` artık sürüm dağılımını aşama bazında `hedef_surum` ve üst
düzeyde `surum_dagitimi` ile tutar. **1.0.6 kapsamı:** Aşama 0, 1, 2 (temel,
Türkçe çekirdek, 35 standart modül/köprü) ile Aşama 21–22 (aday/kararlı sürüm
kapıları). Bu kapsamın uygulama ve test görevleri (`0.1`, `0.2`, `1.1`–`1.9`,
`2.1`–`2.6`) `passed` durumundadır; `21.1` sürüm geçişi tamamlanmıştır.
`21.2`, `22.1`, `22.2` yayın adımı bekliyor; yayın adımı tamamlanmadan sürüm
yayımlanmış sayılmaz.

**Sıradaki görevler:** `3.1` (Aşama 3) → `3.2` → `4.1` → `4.2` → `5.1` → …
→ `20.2` (1.0.7–1.1.3 dağılımına göre).

> **Uzun vadeli dağıtım notu:** [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)
> §3.3 tablosu, 1.0.6 → 1.1.3 arası ROADMAP dağılımıyla uyumludur; 1.1.3
> sonrasındaki 1.2.0–2.0.0 dalgaları katalog Türkçeleştirmesi için ek
> önerilerdir. Bu belge güncellemesi `.autopilot/ROADMAP.json` dosyasını
> değiştirmez.

## 4. Aşama notları ve kabul kapıları

- **Aşama 0:** `0.1` ve `0.2` **`passed`** — 9-devri sürüm motoru, atomik
  durum/kilit ve canlı envanter testleri (`test_pars_autopilot.py` **91 → 97
  test**) eklendi. `state.py` ASAMA-0 sentinel ve bozuk kilit zamanı devralma
  düzeltmeleri yapıldı; state regresyon testleri (bozuk/eksik/`None` kilit
  zamanı devralma, taze kilit reddi, ASAMA-0 `in_progress` `aktif_asama`
  korunması) eklendi.
- **Aşama 1:** `1.1`–`1.9` **`passed`** — Türkçe çekirdek, harf/kimlik/NFC
  yardımcıları, `türkçe` modülü, `türkçe.küçük_harf`/`büyük_harf` köprü
  düzeltmesi (`lower`/`upper` takma adları), alfabe/kimlik regresyon testleri
  (`test_turkce_dil.py`), CPython 3.0–3.15 kataloğu ve PyPI anlık görüntüsü.
- **Aşama 2:** `2.1`–`2.6` **`passed`** — 35 modül, `pars.standart.__all__`,
  dinamik köprü, üye adı çözümleme, yükleme entegrasyonu, dokümantasyon ve
  `test_standart_duman.py` (35 modül) testleri.
- **Aşama 3–20:** Henüz başlanmadı; hedef sürümler sırasıyla 1.0.7 (3–4),
  1.0.8 (5–6), 1.0.9 (7–10), 1.1.0 (11–13), 1.1.1 (14–16), 1.1.2 (17–18),
  1.1.3 (19–20). Sıradaki görev `3.1`.
- **Aşama 21–22:** 1.0.6 aday ve kararlı sürüm kapılarıdır; `21.1` sürüm
  geçişi **`passed`** (`pars/__init__.py`, `vscode-uzantisi/package.json`,
  `.autopilot/VERSION.json` ve `STATE`/`ROADMAP` 1.0.6; sonraki hedef 1.0.7),
  `21.2`/`22.1`/`22.2` yayın adımı bekliyor. Nihai tam koşu (25 Aralık 2026)
  **2115 passed, 3 skipped, 3 warnings, 2118 toplam, 189.36 sn
  (3 dk 09 sn)**; `PROGRESS.json` `2026-12-24-02` kaydı (2 kayıt).

## 5. Kaynak durumu ve belge bağlantıları

- Durum özeti: [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md)
- Otopilot: [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md)
- Uyarlama planı: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)
- Python uyumluluk: [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md)
- Sürüm politikası: [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md)
- Değişiklik günlüğü: [`../CHANGELOG.md`](../CHANGELOG.md)
