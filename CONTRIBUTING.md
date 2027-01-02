# Katkı Rehberi

Katkı sağladığınız için teşekkürler. Ayrıntılı rehber:
[`dokuman/KATKI_REHBERI.md`](dokuman/KATKI_REHBERI.md)

## Hızlı başlangıç

```bash
git clone https://github.com/mrcbrbn5361/Pars.git
cd Pars
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e ".[dev]"
```

## Kontroller

Sürüm hazırlarken [Test ve Sürüm Planı](dokuman/TEST_VE_SURUM_PLANI.md) dosyasına
numaralı sürüm kaydını ekleyin ve ortak benchmark çıktısını commit'e alın.

```bash
python -m pytest -q
python -m flake8 pars/ --max-line-length=100 --extend-ignore=E501,W503,E241
```

## Pull request

- Değişikliği tek bir konuya odaklayın.
- Test ekleyin veya mevcut testi güncelleyin.
- `python -m pytest -q` ve flake8 temiz olmalı.
- Commit mesajı kısa ve emir kipinde olsun: `fix(tokenizer): BOM temizliği`
- Davranış değişikliğinde `CHANGELOG.md`'ye not ekleyin.

## Hata ve öneri

- Hata: GitHub Issues → "Hata Bildirimi" şablonu
- Öneri: GitHub Issues → "Özellik İsteği" şablonu
- Soru / tartışma: GitHub Discussions
- Güvenlik açığı: [`SECURITY.md`](SECURITY.md) (herkese açık issue açmayın)
