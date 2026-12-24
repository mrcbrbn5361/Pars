# PARS Yol Haritası (1.0.6)

> Tek kaynak: [`.autopilot/ROADMAP.json`](../.autopilot/ROADMAP.json)
> (`sema_surumu: 1`, `mevcut_surum: 1.0.5`, `hedef_surum: 1.0.6`,
> `surum_kurali: 9-devri`, `guncelleme_zamani: 2026-12-24T17:33:25Z`).
> Bu belge yol haritasının okunabilir özetidir; çelişki hâlinde JSON dosyası
> esastır. Otopilot kullanımı: [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md);
> çok sürümlü uyarlama önerisi:
> [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

## 1. Özet

| Gösterge | Gerçek değer |
| --- | --- |
| Aşama sayısı | **23** (`ASAMA-0` … `ASAMA-22`) |
| Görev sayısı | **54** |
| `implemented` görev | **13** (Aşama 1'de 8 + Aşama 2'de 5) |
| `pending` görev | **41** |
| `passed` / `in_progress` / `testing` / `blocked` / `failed` görev | **0** / **0** / **0** / **0** / **0** |
| Aşama durumu | `ASAMA-1` ve `ASAMA-2`: **`in_progress`**; diğer 21 aşama: **`pending`** |
| Hedef sürüm | `1.0.6` (geliştirme aşamasında, yayımlanmadı) |
| Sıradaki görev | `0.1` — 9-devri sürüm motoru ve tek kaynak sürüm denetimi |

Doğrulama: `python -m tools.pars_autopilot durum`,
`python -m tools.pars_autopilot kontrol`.

## 2. Aşamalar ve görevler

Durum kısaltmaları: **impl.** = `implemented`, **pend.** = `pending`.
Aşama durumu tümüyle `pending` ise parantez içinde ayrıca gösterilmez.

| Aşama | Ad | Aşama durumu | Görev | Görev adı | Görev durumu |
| --- | --- | --- | --- | --- | --- |
| `ASAMA-0` | Aşama 0 — Otopilot temeli ve sürüm hazırlığı | `pending` | `0.1` | 9-devri sürüm motoru ve tek kaynak sürüm denetimi | `pending` |
| `ASAMA-0` | | | `0.2` | Atomik durum, kilit ve canlı çalışma zamanı envanteri | `pending` |
| `ASAMA-1` | Aşama 1 — Türkçe alfabe ve Unicode kimlik desteği | `in_progress` | `1.1` | Türkçe karakter normalize yardımcıları | `implemented` |
| `ASAMA-1` | | | `1.2` | Unicode ve Türkçe kimlik doğrulama | `implemented` |
| `ASAMA-1` | | | `1.3` | NFC/NFD kimlik karşılaştırması | `implemented` |
| `ASAMA-1` | | | `1.4` | Türkçe büyük/küçük ve başlık harfi dönüşümleri | `implemented` |
| `ASAMA-1` | | | `1.5` | Türkçe harf yardımcılarının PARS yerleşiklerine bağlanması | `implemented` |
| `ASAMA-1` | | | `1.6` | Standart türkçe modülünün kayıt ve dışa aktarımı | `implemented` |
| `ASAMA-1` | | | `1.7` | Alfabe ve kimlik regresyon testleri | `pending` |
| `ASAMA-1` | | | `1.8` | CPython 3.0–3.15 kaynak tabanlı API kataloğu (kimlik + sürüm matrisi + kaldırılanlar) | `implemented` |
| `ASAMA-1` | | | `1.9` | PyPI canlı depo sayıları anlık görüntüsü (uyumluluk değil, envanter notu) | `implemented` |
| `ASAMA-2` | Aşama 2 — Türkçe standart modüller ve dinamik köprü | `in_progress` | `2.1` | 35 Türkçe standart modülün çalışma zamanı kaydı | `implemented` |
| `ASAMA-2` | | | `2.2` | pars.standart.__all__ dışa aktarma listesi | `implemented` |
| `ASAMA-2` | | | `2.3` | Otomatik dinamik Türkçe vekil köprüsü | `implemented` |
| `ASAMA-2` | | | `2.4` | Türkçe/İngilizce üye adı çözümleme | `implemented` |
| `ASAMA-2` | | | `2.5` | Standart modül yükleme ve çözümleme entegrasyonu | `implemented` |
| `ASAMA-2` | | | `2.6` | Standart modül ve köprü dokümantasyonu ile testleri | `pending` |
| `ASAMA-3` | Aşama 3 — Tokenizer ve parser sağlamlaştırma | `pending` | `3.1` | Kayıpsız tokenizasyon ve kaçış dizisi kenar durumları | `pending` |
| `ASAMA-3` | | | `3.2` | Satır numarası koruyan çeviri ve hata konumu | `pending` |
| `ASAMA-4` | Aşama 4 — Anahtar kelime kapsamı | `pending` | `4.1` | Eksik Python anahtar kelimeleri için Türkçe eşlemeler | `pending` |
| `ASAMA-4` | | | `4.2` | Anahtar kelime çakışma ve bağlam testleri | `pending` |
| `ASAMA-5` | Aşama 5 — Yerleşik fonksiyon kapsamı | `pending` | `5.1` | Eşlenmemiş Python yerleşiklerinin Türkçe karşılıkları | `pending` |
| `ASAMA-5` | | | `5.2` | Sarmalayıcı davranış ve parametre uyumluluğu | `pending` |
| `ASAMA-6` | Aşama 6 — Veri tipleri ve metot eşlemeleri | `pending` | `6.1` | 14 temel tip için metot kapsamı genişletme | `pending` |
| `ASAMA-6` | | | `6.2` | Türkçe metot adı çakışmalarının giderilmesi | `pending` |
| `ASAMA-7` | Aşama 7 — İstisna hiyerarşisi | `pending` | `7.1` | Python istisna sınıflarının eksik Türkçe adları | `pending` |
| `ASAMA-7` | | | `7.2` | İstisna yükseltme ve yakalama uçtan uca testleri | `pending` |
| `ASAMA-8` | Aşama 8 — Sınıf ve nesne modeli | `pending` | `8.1` | Kalıtım, süper() ve nitelik protokolü doğrulaması | `pending` |
| `ASAMA-8` | | | `8.2` | Veri sınıfları ve özellik dekoratörü desteği | `pending` |
| `ASAMA-9` | Aşama 9 — Fonksiyonlar ve dekoratörler | `pending` | `9.1` | Konumsal/anahtar sözcük parametre ve immutability denetimi | `pending` |
| `ASAMA-9` | | | `9.2` | Dekoratör ve kapsam (nonlocal/global) testleri | `pending` |
| `ASAMA-10` | Aşama 10 — Üreteçler ve yineleyiciler | `pending` | `10.1` | ver / verden ve yineleyici protokolü doğrulaması | `pending` |
| `ASAMA-11` | Aşama 11 — Eşzamansızlık ve eşzamanlılık | `pending` | `11.1` | eşzamansız / bekle ve async kavrama kapsamı | `pending` |
| `ASAMA-11` | | | `11.2` | asyncio ve concurrent.futures Türkçe erişim desteği | `pending` |
| `ASAMA-12` | Aşama 12 — Yapısal kalıp eşleştirme | `pending` | `12.1` | eşleş / kalıp kalıplarının uçtan uca çevirisi | `pending` |
| `ASAMA-13` | Aşama 13 — Tip açıklamaları ve typing | `pending` | `13.1` | Türkçe tip açıklaması ve birleşim tipi desteği | `pending` |
| `ASAMA-13` | | | `13.2` | PEP 649/695 uyumluluk değerlendirmesi | `pending` |
| `ASAMA-14` | Aşama 14 — Standart kütüphane derinliği | `pending` | `14.1` | Yeni Python sürümlerindeki standart modüllerin incelenmesi | `pending` |
| `ASAMA-14` | | | `14.2` | Kaldırılan modüller (PEP 594) için uyumluluk uyarıları | `pending` |
| `ASAMA-15` | Aşama 15 — Harici Python paket uyumu | `pending` | `15.1` | PyPI başlangıç kataloğü ve dinamik vekil testleri | `pending` |
| `ASAMA-15` | | | `15.2` | Modül_al / içe_aktar ile üçüncü taraf paket senaryoları | `pending` |
| `ASAMA-16` | Aşama 16 — Yerel PARS paketleri | `pending` | `16.1` | parskur paket yükleme ve listeleme akışı doğrulaması | `pending` |
| `ASAMA-17` | Aşama 17 — AST ve derleyici katmanı | `pending` | `17.1` | Çeviri çıktısının AST denetimi ve güvenli dönüşüm | `pending` |
| `ASAMA-17` | | | `17.2` | Hata mesajlarının Türkçeleştirilmesi | `pending` |
| `ASAMA-18` | Aşama 18 — Performans ve bellek | `pending` | `18.1` | Tokenizasyon ve çeviri için performans ölçümü | `pending` |
| `ASAMA-18` | | | `18.2` | Bellek profilleme ve gereksiz kopyaların azaltılması | `pending` |
| `ASAMA-19` | Aşama 19 — Geliştirici araçları | `pending` | `19.1` | Otopilot CLI ve durum raporlamasının olgunlaştırılması | `pending` |
| `ASAMA-19` | | | `19.2` | VS Code uzantısı ve sözdizimi eşlemesinin güncellenmesi | `pending` |
| `ASAMA-20` | Aşama 20 — Regresyon ve uyumluluk | `pending` | `20.1` | Tam test paketi ve Python 3.10–3.15 uyumluluk taraması | `pending` |
| `ASAMA-20` | | | `20.2` | flake8 ve mypy kapılarının doğrulanması | `pending` |
| `ASAMA-21` | Aşama 21 — 1.0.6 aday sürüm | `pending` | `21.1` | Sürüm 1.0.5 → 1.0.6 geçişi ve VERSION/STATE eşlemesi | `pending` |
| `ASAMA-21` | | | `21.2` | Aday sürüm notları ve dokümantasyon güncellemesi | `pending` |
| `ASAMA-22` | Aşama 22 — 1.0.6 kararlı sürüm | `pending` | `22.1` | Son kalite kapısı ve teslim onayı | `pending` |
| `ASAMA-22` | | | `22.2` | Kararlı sürüm etiketi ve yayımlama kontrolü | `pending` |

Toplam doğrulaması: 23 aşama; 54 görev satırı; 13 `implemented`
(`1.1`–`1.6`, `1.8`, `1.9`, `2.1`–`2.5`) + 41 `pending` = **54**.

## 3. 1.0.6 kapsam sınırı

`.autopilot/ROADMAP.json` tüm 23 aşamayı `hedef_surum: 1.0.6` altında
listeler; Aşama 21 "1.0.6 aday sürüm", Aşama 22 "1.0.6 kararlı sürüm"
olarak adlandırılmıştır. Buna göre **yol haritasının 1.0.6 tamamlanma
kapısı**: 54 görevin tamamının `passed` olması, tüm testlerin ve CI'ın
geçmesi, `pars/__init__.py` sürümünün `1.0.6` yapılması ve yayın
prosedürünün onaylı adımla yürütülmesidir. Bu nedenle 1.0.6, yol haritası
değiştirilmeden yayımlanmamalıdır.

Öte yandan mevcut gerçeklik şudur:

- Çalışma ağacında 1.0.6 için **Türkçe çekirdek** (Aşama 1'in 1.1–1.6, 1.8,
  1.9 görevleri) ve **standart modül/köprü** (Aşama 2'nin 2.1–2.5 görevleri)
  uygulanmıştır; toplam 13 görev `implemented`.
- `ASAMA-0` görevleri (`0.1`, `0.2`) için kod mevcut olmasına karşın kayıt
  hâlâ `pending`'dir; `1.7` (alfabe/kimlik regresyon testleri) ve `2.6`
  (standart modül/köprü dokümantasyonu ve testleri) `pending`'dir.
- `passed` durumunda görev yoktur; test/CI kalite kapısı ve sürüm yükseltmesi
  tamamlanmamıştır. `pars/__init__.py` hâlâ `1.0.5`'tir.

**Sıradaki görevler (yol haritası sırasına göre):** `0.1` → `0.2` → `1.7` →
`2.6` → `3.1` → `3.2` → `4.1` → … → `22.2`.

> **Uzun vadeli dağıtım notu:** [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)
> Python 3.0–3.15 API kataloğunun 1.0.6 → 1.0.7 → 1.0.8 → 1.0.9 → 1.1.0 …
> 2.0.0 sürümlerine kademeli dağıtımını önerir. Bu öneri, Aşama 3–22'nin
> tamamını 1.0.6'ya bağlayan mevcut `ROADMAP.json` ile çelişebilir; öneri
> kabul edilirse `ROADMAP.json` ilgili departmanlarca güncellenmelidir. Bu
> belge güncellemesi `.autopilot/ROADMAP.json` dosyasını değiştirmez.

## 4. Aşama notları ve kabul kapıları

- **Aşama 0:** `0.1` ve `0.2` **kodda mevcut, kayıtta `pending`**. Kalite
  doğrulamasıyla `gorev 0.1 implemented`, `gorev 0.2 implemented`
  yapılmalıdır; `kontrol` komutu `STATE.siradaki_gorev` değerini ilk
  `pending` göreve göre denetler.
- **Aşama 1:** 1.1–1.6 tamamlandı; 1.7 regresyon testleri Kalite
  departmanı görevidir (`notlar: "Kalite departmanı görevidir."`). 1.8
  kaynağında 16 CPython arşivi taranarak 13.384 benzersiz kimlik üretildi;
  1.9 PyPI canlı depo anlık görüntüsüdür. Ayrıntılar:
  [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md).
- **Aşama 2:** 2.1–2.5 tamamlandı (35 modül, `pars.standart.__all__`,
  dinamik köprü, üye adı çözümleme, yükleme entegrasyonu); 2.6 doküman ve
  test işi bu belge güncellemesiyle kısmen ilerlemiştir, test kısmı hâlâ
  açıktır.
- **Aşama 3–20:** Henüz başlanmadı. Bu aşamalar sözdizimi/çeviri
  sağlamlaştırma, yerleşik ve metot kapsamı, istisnalar, nesne modeli,
  eşzamansızlık, kalıp eşleştirme, tipler, standart kütüphane, harici/yerel
  paketler, AST/derleyici, performans, geliştirici araçları ve regresyon
  kapılarını kapsar.
- **Aşama 21–22:** 1.0.6 aday ve kararlı sürüm kapılarıdır; sürüm yükseltme,
  son test/CI doğrulaması ve yayın kontrolünü içerir.

## 5. Kaynak durumu ve belge bağlantıları

- Durum özeti: [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md)
- Otopilot: [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md)
- Uyarlama planı: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md)
- Python uyumluluk: [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md)
- Sürüm politikası: [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md)
- Değişiklik günlüğü: [`../CHANGELOG.md`](../CHANGELOG.md)
