# PARS Python Uyum Otopilotu

Bu araç takımı GitHub Actions üzerinde, bilgisayar kapalıyken çalışır. Public depo
için GitHub-hosted runner ve GitHub Models ücretsiz erişim katmanını kullanmayı
hedefler. Ücretsiz model kotaları sınırsız değildir; kota veya model hatasında
otomasyon tarama raporunu üretir ve kod PR'ı açmadan durur.

## Akış

1. Python 3.12 yorumlayıcısının yerleşik adlarını, istisnalarını, anahtar
   sözcüklerini, AST düğümlerini ve standart kütüphane modüllerini tarar.
2. PYTHON_SOZDIZIMI_KAPSAMI.md içindeki açık/test bekleyen özellikleri raporlar.
3. GitHub Models üzerinden tek bir küçük uyarlama ve test yaması ister.
4. Yama, Git'in ayrıştırdığı gerçek dosya yollarıyla doğrulanır; yalnızca
   izinli dizinlerdeki düzenli Python, PARS ve Markdown dosyaları kabul edilir.
   Sürüm, workflow, yapılandırma ve yayın dosyalarına modelin dokunmasına
   izin verilmez.
5. Yama Python 3.10 ve 3.15 üzerinde lint, tip kontrolü, pytest ve parsc testinden
   geçirilir.
6. Testler geçerse 9-devri kuralına göre sonraki sürüm hazırlanır ve taslak PR açılır.

## Sürüm kuralı

Biçim z.y.x. y ve x tek basamaklıdır (0-9); z sınırsız büyüyebilir.

- 1.0.5 -> 1.0.6
- 1.0.9 -> 1.1.0
- 1.9.9 -> 2.0.0
- 9.9.9 -> 10.0.0
- 10.9.9 -> 11.0.0

Yeni döngü, önceki sürümün PR'ı main dalına birleştirildikten sonra başlar.
Birleştirme veya yayınlama otomatik yapılmaz. Her sürüm için insan incelemesi gerekir.

## Çalıştırma

GitHub Actions sekmesinden PARS Python Uyum Otopilotu workflow'unu
manuel başlatabilir veya haftalık zamanlamayı bekleyebilirsin.

Yerel tarama:

```bash
python tools/pars_autopilot/scan.py
python -m tools.pars_autopilot.versioning --next
pytest testler/test_surum.py
```

## Güvenlik

- Model yalnızca dar bir dosya listesi için diff üretebilir.
- AI çıktısı test edilmeden PR'a alınmaz.
- Model çağrısı ve kod testi ayrı job'larda çalışır; test job'unda yazma token'ı
  yoktur ve checkout erişim bilgilerini kalıcı saklamaz.
- Doğrulama ve yayınlama işlerinde yama dosya izinleri tekrar denetlenir.
- Yayınlama job'ı modelin ürettiği PARS kodunu içe aktarmaz veya çalıştırmaz;
  sürümü güvenilir versioning aracından alır ve test edilmiş yamayı ayrı bir
  dalda commit eder.
- Otomasyon main dalına doğrudan yazmaz, otomatik merge veya PyPI yayını yapmaz.
- PyPI yayını mevcut tag tabanlı yayın workflow'unda kalır.
