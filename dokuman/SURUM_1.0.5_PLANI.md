# PARS 1.0.5 Güçlendirme Planı — Uygulama Kaydı

Bu belge 1.0.5 sürüm güçlendirme planının uygulama kaydıdır. Sürüm henüz
**yayınlanmadı**: CHANGELOG başlığı "Geliştiriliyor"dur; etiket/push yapılmadı.

## Durum özeti

| Dilim | Kapsam | Durum |
| --- | --- | --- |
| A | UTF-8 temeli | Tamamlandı |
| B | Sürüm eşitlemesi | Tamamlandı |
| C | Kendi kendini güncelleme | Tamamlandı |
| D | Tip kapanışı | 1.0.6'ya ertelendi |
| E | parsc eşliği | 1.0.6'ya ertelendi |
| F | Belge ve kalite adımları | Uygulandı |

## A. UTF-8 temeli (tamamlandı)

- `.gitattributes`: satır sonları `lf` olarak sabitlendi.
- `pars/cekirdek/kodlama.py`: `ortami_utf8_yap()` ortak yardımcısı (stdin
  strict, stdout/stderr `replace`) tüm giriş noktalarında çağrılır.
- `pars/cekirdek/esleme.py`: `aç()` metin modunda varsayılan olarak UTF-8 kullanır.
- `parsc`: lexer geçersiz UTF-8 dizisini reddeder; codegen `uzunluk()` kod
  noktası sayar (`uzunluk("şğİı")` = 4).
- Testler: `testler/test_kodlama.py`, `testler/test_surum.py`.

## B. Sürüm (tamamlandı)

- `pars.__version__ = "1.0.5"` (tek kaynak: `pars/__init__.py`).
- `testler/test_surum.py` sürümü VS Code `package.json` (1.0.5) ile eşitler.
- Kural: 9-devri (1.0.9 → 1.1.0; 1.9.9 → 2.0.0; `1.0.10` yok) —
  `dokuman/SURUM_POLITIKASI.md`.

## C. Kendi kendini güncelleme (tamamlandı)

- `pars/cli/guncelleme.py` eklendi.
- `pars güncelle [--kontrol-et]`: PyPI (`pars-turkce-dil`) üzerinden; yalnızca
  HTTPS (`https://pypi.org`), editable kurulumda yükseltme atlanır.
- `PARS_GUNCELLEME_KONTROLU=1` iken `pars --sürüm` yeni sürümü bildirir.
- `parskur güncelle` (PARS paketleri) ile `pars güncelle` (dilin kendisi)
  ayrımı yardım metnine işlendi.
- Testler: `testler/test_guncelleme.py` (50 test).

## Test zinciri

- Zincir: 1739 → 1788 passed.
- Son tam paket: **1788 passed**, flake8 0, mypy 0 (75 dosya).
- Coverage son ölçüm: %91,57 (bu belge diliminde yeniden ölçülmedi).

## D. Tip kapanışı (1.0.6'ya ertelendi)

1.0.5 kapsamı dışında bırakılıp 1.0.6'ya aktarılan maddeler:

- `**kwargs: P.kwargs` çıkarımının güçlendirilmesi.
- Genel amaçlı kısıt çözücü (constraint solver).
- Dekoratör uygulamasının fonksiyon adını yeniden bağlamasının modellenmesi.
- Differential tip analizinde ERROR_DIFFERENCE sayısının azaltılması.

## E. parsc eşliği (1.0.6'ya ertelendi)

- f-dizeleri, `yoksa`, `dene/hariç` desteği.
- İndeksleme genişletmeleri.

## F. Belge ve kalite adımları

- `CHANGELOG.md` 1.0.5 maddeleri (tarih kapanışı son kalite kapısından sonra).
- `README.md` 1.0.5 satırları.
- `dokuman/TIP_SISTEMI_MIMARISI.md` belge kaymalarının düzeltilmesi.
- `dokuman/PARSC_C11_DERLEYICI.md` UTF-8 notu.
- `web/src/content/docs/ozellikler.md` 1.0.5 satırları (site derlenmedi;
  yalnızca kaynak düzenlendi).
- `AGENTS.md` sürüm kuralı notu (yalnızca yerel; `.git/info/exclude` altında).
- Son kalite kapısı: flake8, mypy ve tam test paketi.
