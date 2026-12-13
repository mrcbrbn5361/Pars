# PARS 1.0.3 Sürüm Planı

> Durum: plan notu (uygulama başlamadı)
> Tarih: 2026-12-09
> Kapsam: PARS dili + resmî web sitesi + paket indeksi

> **Güncel durum notu (2026-12-13):** Bu belge 1.0.3 sürüm planıdır ve
> tarihsel kayıt olarak korunur. Bugünkü sürüm 1.0.4'tür; standart kütüphane
> **34 modüldür**, `ornekler/` altında **33** `.pars` programı ve **10**
> `.kolay` çocuk örneği bulunur. Metin içindeki "28 modül" gibi ifadeler
> planın yazıldığı döneme aittir.

---

## 0. Yönetici Özeti

PARS 1.0.2 yayında: PyPI'de `pars-turkce-dil 1.0.2`, GitHub'da v1.0.0/1.0.1/1.0.2
sürümleri, 337 test, temiz flake8, Astro tabanlı site ve çalışan statik paket
indeksi var.

**1.0.3 için önerilen yön:** yeni büyük dil özellikleri yerine **güvenilirlik,
güvenlik, dokümantasyon ve yayın otomasyonu** sürümü. SemVer'e göre yeni dil
özellikleri 1.1.0'a aittir; 1.0.3 bir yama sürümüdür.

**Önerilen üç hedef:**
1. **Yayın hattı güvenli olsun:** PyPI Trusted Publishing (OIDC), tek kaynak
   sürüm numarası, sürüm kontrol listesi.
2. **Topluluk kapıları açılsın:** Issues, Discussions, SECURITY/CODE_OF_CONDUCT,
   katkı rehberi ve sürüm notları.
3. **Site ve paket indeksi gerçek veriyle çalışsın:** `/paketler` manifestten
   üretilsin, `/simple` doğrulansın, dokümanlar Diátaxis'e göre ayrılsın.

---

## 1. Mevcut Durum Analizi (kanıtlar)

### 1.1 Dil ve çekirdek
- `pars/` altında ~5.446 satır Python; tokenizer → çeviri → çalıştırma hattı.
- Türkçe anahtar kelimeler ve ASCII alternatifleri (`eger`, `degilse` …).
- `.pars` / `.prs` / `.kolay` dosya çalıştırma, `.pars` modül yükleme kancası.
- Türkçe REPL, `pars köprü`, `pars derle`, `pars goster`.
- 28 Türkçe standart kütüphane modülü.
- `açık/open` artık metin modunda UTF-8 varsayılanı kullanıyor (Windows düzeltmesi).

### 1.2 Test ve kalite
- **337 test geçiyor** (`pytest -q`).
- flake8 temiz (`.flake8`, `E241` dahil).
- CI: Ubuntu + Windows, Python 3.10–3.14; macOS kaldırıldı (10× ücret, yavaş).
- **Eksik:** kapsam (coverage) ölçümü CI'da yok; `pytest-cov` kurulu değil.

### 1.3 Paketleme ve yayın
- `pyproject.toml` tek kaynak; `setup.py` yalnızca shim.
- SPDX lisans ifadesi (`license = "MIT"`), uyarısız build.
- PyPI yayını **`PYPI_API_TOKEN` gizli anahtarına** bağlı.
- Sürüm numarası iki yerde elle: `pyproject.toml` + `pars/__init__.py`.

### 1.4 Web sitesi
- Astro 7 + Starlight; 61 sayfa; bağlantı denetimi 0 kırık / 0 yinelenen.
- PARS tasarım sistemi (`web/design.md`), tek tema katmanı (`tema.css`).
- Ana sayfa python.org mantığında; dokümanlar Starlight.
- GitHub Pages'e Actions ile yayın.

### 1.5 Paket indeksi
- Statik PEP 503 indeksi: `web/src/data/paketler.json` → `dist/simple/`.
- Paket dosyaları GitHub Releases'te; `sha256` zorunlu.
- `parskur` yerel indeks desteği: `--indeks`, `--ek-indeks`, `indeks`,
  `yayınla`.
- Başvuru formu + otomatik doğrulama Action'ı var.
- **Eksik:** manifesti otomatik güncelleyen araç yok; imza/Sigstore yok;
  bakımcı onayı sonrası otomatik ekleme yok.

### 1.6 Topluluk ve altyapı
- **GitHub Issues kapalı** (canlı kontrolde doğrulandı).
- Kökte `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` yok
  (katkı rehberi yalnızca `dokuman/KATKI_REHBERI.md`).
- Yerel geliştirme: WSL2 Ubuntu 24.04 `D:\WSL-Ubuntu`, veri `D:\pars-depo`,
  C: kullanılmıyor.

---

## 2. Araştırma Özeti (kaynaklı)

### 2.1 PyPI Trusted Publishing (OIDC)
PyPI, API token'ı yerine OIDC tabanlı "Trusted Publisher" öneriyor. GitHub
Actions işine `id-token: write` izni verilir, `pypa/gh-action-pypi-publish`
kullanılır; uzun ömürlü token saklanmaz. PyPI tarafında depo + workflow adı
(+ isteğe bağlı ortam) tanımlanır.
Kaynak: <https://docs.pypi.org/trusted-publishers/using-a-publisher/>,
<https://docs.pypi.org/publishing/publishing-to-pypi>

### 2.2 Sürüm kontrol listesi (PEP 101 ve topluluk pratikleri)
Python'un kendi süreci ve PyPA paketleri şu sırayı izliyor: changelog'u
tamamla → sürümü yükselt → testleri çalıştır → tag → CI ile derle/yayınla →
yayınlanan dosyayı kullanıcı gibi kur ve doğrula → GitHub release + duyuru.
Kaynak: <https://peps.python.org/pep-0101/>,
<https://py-pkgs.org/07-releasing-versioning>

### 2.3 SemVer / PEP 440
Yama sürümü (1.0.3) geriye uyumlu hata düzeltmeleri; yeni dil özellikleri bir
sonraki minor sürüme (1.1.0).

### 2.4 Diátaxis (dokümantasyon)
Dokümantasyon dört türe ayrılmalı: eğitimler (tutorial), nasıl yapılır
(how-to), referans ve açıklama (explanation).
Kaynak: <https://diataxis.fr/start-here>

### 2.5 Git sağlığı ve topluluk dosyaları
GitHub'ın önerdiği `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` ve
açık issue/discussion kanalları katkıyı hızlandırır.

---

## 3. Araştırma ↔ Analiz Karşılaştırması

| Bulgu | Mevcut durum | Araştırma önerisi | 1.0.3 eylemi |
|---|---|---|---|
| PyPI kimlik doğrulama | API token | OIDC Trusted Publishing | **P0** – token'i kaldır |
| Sürüm tek kaynağı | 2 dosyada elle | Tek kaynak + otomasyon | **P0** – `pars/__init__.py`'den türet |
| Kapsam ölçümü | Yok | CI'da eşik | **P1** – `pytest-cov`, %80 eşik |
| Sürüm kontrol listesi | Dağınık | Standart liste | **P0** – `SURUM_KONTROL_LISTESI.md` |
| Dokümantasyon türleri | Eğitim + referans | Diátaxis 4 tür | **P1** – how-to + açıklama ekle |
| Issues | Kapalı | Açık kanal | **P0** – aç |
| Güvenlik politikası | Yok | SECURITY.md | **P0** – ekle |
| Davranış kuralları | Yok | CODE_OF_CONDUCT.md | **P1** – ekle |
| Paket indeksi doğrulama | Manifest elle | Otomatik + hash | **P1** – araç yaz |
| Platform desteği | requires-python >=3.8, CI 3.10+ | Test edilen = ilan edilen | **P1** – >=3.10'a çek (veya CI'a 3.8/3.9 ekle) |
| macOS | Test edilmiyor | En az bir platform | **P2** – PR-only iş olarak geri ekle |

---

## 4. 1.0.3 Kapsamı

### A. Dil / çekirdek
- [A1] `match/case` (yapısal eşleşme) çevirisinin desteklenip desteklenmediğini test et; desteklenmiyorsa belgele ve 1.1.0'a planla.
- [A2] Python anahtar kelime kapsamını `ceviri.py` üzerinden tabloyla karşılaştır (eksik/yanlış eşleme raporu).
- [A3] f-string, dekoratör, `async/await`, `yield` için regresyon testlerini genişlet.
- [A2] Hata mesajlarını gözden geçir: tür, satır, sütun ve Türkçe ipucu.

### B. Standart kütüphane
- [B1] 28 modülün her biri için en az 1 "duman testi" (import + temel fonksiyon).
- [B2] Eksik belgelenmiş fonksiyonları `STANDART_KUTUPHANE.md` ile eşleştir.

### C. CLI / parskur
- [C1] `parskur ara` yerel indekste paket arasın (şu an yüklü paketleri arıyor).
- [C2] `parskur indeks --json` çıktısı (otomasyon için).
- [C3] `parskur yayınla` için `--indeks` ve kimlik doğrulama seçenekleri belgelenmeli.
- [C4] `pars --surum` çıktısına Python sürümü ve platform ekle.
- [C5] Komutlar için `--yardim` metinlerini Türkçe ve tutarlı yap.

### D. Paketleme / yayın
- [D1] PyPI Trusted Publishing'e geç; `PYPI_API_TOKEN` gizli anahtarını kaldır.
- [D2] Sürümü tek kaynaktan türet (`pars/__init__.py` → `pyproject.toml` dinamik sürüm).
- [D3] `CHANGELOG.md`'yi Keep a Changelog formatına çevir (kök dosya, `dokuman/` ile senkron).
- [D4] Release workflow'u sürüm etiketi kontrolüyle koru (mevcut koruma kalsın).
- [D5] TestPyPI'ye kuru çalıştırma (dry-run) ekle.

### E. Test / kalite
- [E1] `pytest-cov` ekle, CI'da `--cov=pars --cov-fail-under=80`.
- [E2] Windows + Linux matrisi, Python 3.10–3.14.
- [E3] macOS'u yalnızca PR'larda tek sürümle geri ekle (opsiyonel).
- [E4] `mypy` uyarılarını say; `continue-on-error` kaldırılmadan önce kaç hata olduğunu raporla.

### F. Güvenlik
- [F1] `SECURITY.md` (bildirim yolu, desteklenen sürümler).
- [F2] Paket indeksi yükleme kuralları: yalnızca https, izinli alan adı, sha256, boyut sınırı.
- [F3] Bağımlılık taraması: `pip-audit` (dev) ve Dependabot.
- [F4] `parskur yayınla` komutunda kullanıcı/şifre çıktısının loglanmadığını doğrula.

### G. Dokümantasyon
- [G1] Diátaxis'e göre yapı: `eğitim/`, `nasil-yapilir/`, `referans/`, `aciklama/`.
- [G2] Katkı rehberini köke taşı (`CONTRIBUTING.md` → `dokuman/KATKI_REHBERI.md` bağlantısı).
- [G3] "İlk paketini yayımla" nasıl-yapılır rehberi.
- [G4] 1.0.3 sürüm notları + değişiklik günlüğü.
- [G5] SSS'yi güncelle (Windows UTF-8, paket indeksi, WSL).

### H. Web sitesi
- [H1] `/paketler` sayfası `paketler.json`'dan üretilsin (elle kart yok).
- [H2] Paket detay sayfaları manifestten üretilsin.
- [H3] Koyu tema sayfa sayfa doğrulansın (kontrast tablosu).
- [H4] Türkçe 404 sayfası ve `sitemap.xml` doğrulaması.
- [H5] `robots.txt` + canonical/OG meta.
- [H6] Erişilebilirlik: axe/Lighthouse kontrolü, klavye turu, `lang="tr"`.
- [H7] Performans bütçesi: ana sayfa < 300 KB, LCP < 2.5 s.

### I. Paket indeksi
- [I1] `scripts/paket-ekle.mjs`: dosyayı indir → sha256 hesapla → manifeste ekle.
- [I2] `/simple` sayfalarını manifestten üret (mevcut).
- [I3] Bakımcı onayı sonrası otomatik manifest PR'ı (issue kapandığında).
- [I4] İlk gerçek topluluk paketi yayını (varsa).
- [I5] İndeks durumu sayfası (`/paketler` üstünde "son güncelleme").

### J. Topluluk / altyapı
- [J1] GitHub Issues'i aç; hata/öneri şablonları ekle.
- [J2] Discussions aç.
- [J3] Etiketler: `hata`, `özellik`, `doküman`, `paket-basvurusu`, `iyi-ilk-issue`.
- [J4] `pars.is-a.dev` PR'ı (#64654) sonucunu takip et; birleşince custom domain.

---

## 5. Görev Tablosu (öncelik, efor, kabul kriteri)

| Kimlik | Öncelik | Efor | Bağımlılık | Kabul kriteri |
|---|---|---|---|---|
| D1 Trusted Publishing | P0 | M | PyPI erişimi | Token olmadan `v1.0.3` yayınlanır |
| D2 Tek kaynak sürüm | P0 | S | — | Sürüm yalnızca `__init__.py`'de |
| J1 Issues aç | P0 | S | — | Hata/öneri şablonları görünür |
| F1 SECURITY.md | P0 | S | — | Kökte dosya + iletişim |
| A2 Anahtar kelime denetimi | P1 | M | — | Eksik eşleme raporu |
| E1 Coverage eşiği | P1 | S | `pytest-cov` | CI %80 altında kırmızı |
| G1 Diátaxis yapısı | P1 | L | — | 4 bölüm ayrı |
| H1 Manifestten paketler | P1 | M | I1 | Elle kart yok |
| I1 Paket ekleme aracı | P1 | M | Manifest | Tek komutla güncellenir |
| C1 `parskur ara` | P1 | S | İndeks | Yerel indekste arar |
| B1 Modül duman testleri | P1 | M | — | 28 modül kapsanır |
| D3 CHANGELOG formati | P2 | S | — | Keep a Changelog |
| H3 Koyu tema doğrulama | P2 | M | — | Kontrast tablosu |
| E3 macOS PR işi | P2 | S | — | PR'da yeşil |
| A1 match/case | P2 | M | Araştırma | Rapor + test |

---

## 6. Sürüm Kontrol Listesi (1.0.3)

```bash
# 1) Temiz başlangıç
git switch main && git pull --ff-only

# 2) Sürümü yükselt (tek kaynak)
#    pars/__init__.py içinde __version__ = '1.0.3'

# 3) Changelog
#    CHANGELOG.md: [1.0.3] - YYYY-MM-DD

# 4) Kontroller
python -m pytest -q
python -m flake8 pars/ --max-line-length=100 --extend-ignore=E501,W503,E241
cd web && pnpm build && node scripts/baglanti-kontrol.mjs && cd ..

# 5) Derleme ve yerel doğrulama
python -m build
python -m twine check dist/*
python -m venv D:\tmp\pars-103 && D:\tmp\pars-103\Scripts\pip install dist\pars_turkce_dil-1.0.3-py3-none-any.whl
D:\tmp\pars-103\Scripts\pars --surum

# 6) Etiket ve yayın
git add -A && git commit -m "1.0.3: <özet>"
git tag -a v1.0.3 -m "PARS 1.0.3"
git push origin main --follow-tags
# GitHub Actions: PyPI (OIDC) + GitHub Release

# 7) Yayın sonrası doğrulama
pip index versions pars-turkce-dil
pip install --upgrade pars-turkce-dil==1.0.3
pars --surum
```

---

## 7. Riskler ve Geri Alma

| Risk | Etki | Önlem |
|---|---|---|
| Trusted Publishing yapılandırması yanlış | Yayın durabilir | TestPyPI'de dene; token yedek olarak 1 sürüm sakla |
| Kapsam eşiği mevcut testlerle tutmaz | CI kırmızı | Önce ölç, eşiği gerçekçi başlat (%70 → %80) |
| Paket indeksi güvenliği | Zararlı paket | Yalnızca hash'li, incelemeden geçen paketler |
| Diátaxis geçişi bağlantıları bozar | 404 | Yönlendirme haritası + bağlantı denetimi |
| macOS geri gelince yavaşlık | Uzun CI | Yalnızca PR'larda tek iş |

Geri alma: sürüm etiketi yayınlandıysa **asla taşınmaz**; hata varsa 1.0.4 çıkarılır.
Web için önceki commit'e revert: `git revert <sha>`.

---

## 8. Önerilen Zaman Çizelgesi (5 gün)

| Gün | İş |
|---|---|
| 1 | Issues/SECURITY/CODE_OF_CONDUCT, sürüm tek kaynak, changelog |
| 2 | Trusted Publishing + TestPyPI denemesi, kapsam ölçümü |
| 3 | Dokümantasyon Diátaxis geçişi + nasıl-yapılır rehberleri |
| 4 | Site: manifestten paket sayfaları, koyu tema, 404/SEO |
| 5 | Paket indeksi araçları, duman testleri, 1.0.3 sürümü ve doğrulama |

---

## 9. Başarı Ölçütleri

- `v1.0.3` PyPI'de token kullanmadan yayınlanmış
- CI: Ubuntu + Windows, 3.10–3.14 yeşil; kapsam ≥ %80
- Issues ve Discussions açık, güvenlik politikası yayında
- Site: 0 kırık bağlantı, Türkçe 404, koyu tema doğrulanmış
- `/simple` indeksi manifestten üretilmiş ve pip ile kurulabilir
- Dokümantasyon dört Diátaxis türünü de içeriyor

---

## 10. Kapsam Dışı (1.1.0'a)

- Yeni dil anahtar kelimeleri / sözdizimi değişiklikleri
- Dil sunucusu (LSP), hata ayıklayıcı
- Tarayıcı tabanlı PARS oyun alanı (playground)
- Paket imzalama (Sigstore) ve ayrıntılı kimlik doğrulama
- Çok dilli dokümantasyon (İngilizce)
- Gerçek PyPI benzeri web yükleme arayüzü

---

## 11. Uygulama Durumu (2026-12-09)

Tamamlananlar:
- [x] Sürüm politikası (`dokuman/SURUM_POLITIKASI.md`): 1.0.9 -> 1.1.0, 1.9.0 -> 2.0.0
- [x] D2 Tek kaynak sürüm (`pyproject.toml` dinamik, `pars/__init__.py`)
- [x] D1 Trusted Publishing workflow'u (PyPI'de trusted publisher tanımı kullanıcı tarafında yapılmalı)
- [x] D3 Kök `CHANGELOG.md` (Keep a Changelog)
- [x] J1 GitHub Issues açıldı + hata/özellik şablonları
- [x] J2 GitHub Discussions açıldı
- [x] F1 `SECURITY.md`
- [x] Davranış kuralları (`CODE_OF_CONDUCT.md`)
- [x] Kök `CONTRIBUTING.md`
- [x] E1 Kapsam ölçümü: %58; CI eşiği şimdilik %55 (hedef %80)

Kalanlar: Diátaxis geçişi, manifestten paket sayfaları, paket-ekle aracı,
`parskur ara`, 28 modül duman testi, koyu tema doğrulaması, macOS PR işi,
match/case araştırması.
