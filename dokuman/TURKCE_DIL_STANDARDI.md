# PARS Türkçe Dil Standardı

Bu belge, PARS'ın uzun vadeli dil tasarım hedefini tanımlar. Hedef yalnızca Python sözdizimini Türkçe sözcüklerle yazabilmek değil; programlama dilinin kullanıcıya görünen bütün yerel yüzeyini tutarlı, eksiksiz ve Türkçe sunmaktır.

## 1. Temel hedef

PARS iki uyumluluk katmanını birlikte geliştirir:

1. **Python davranış uyumluluğu:** Python dil özellikleri, veri modeli, yerleşik işlevler, istisnalar, standart kütüphane ve paket ekosistemi.
2. **Türkçe dil uyumluluğu:** Aynı yeteneklerin Türkçe anahtar sözcükler, yerleşik işlevler, metotlar, modül adları, tip adları, hata mesajları ve belgelerle kullanılabilmesi.

Python uyumluluğu, Türkçe arayüzün yerine geçmez. İngilizce adlar birlikte çalışabilirlik için korunabilir; ancak PARS'ın birincil ve belgelenen arayüzü Türkçe olmalıdır.

## 2. Türk alfabesi ve tanımlayıcılar

PARS, Türk alfabesinin 29 harfinin tamamını hem küçük hem büyük biçimde tanımlayıcılarda desteklemelidir:

`a b c ç d e f g ğ h ı i j k l m n o ö p r s ş t u ü v y z`

`A B C Ç D E F G Ğ H I İ J K L M N O Ö P R S Ş T U Ü V Y Z`

Kurallar:

- Kaynak kod UTF-8 olarak okunur ve yazılır.
- Türkçe harfler değişken, parametre, fonksiyon, sınıf, modül ve nitelik adlarında kullanılabilir.
- Tanımlayıcı çözümlemesi Unicode uyumlu olmalıdır; yalnızca ASCII regex'ine veya ASCII harf aralıklarına dayanmamalıdır.
- Kaynakta aynı görünen birleşik/ayrışık Unicode biçimleri için NFC normalizasyon politikası belirlenmeli ve tokenizer, parser, sembol tablosu ve çalışma zamanı aynı politikayı uygulamalıdır.
- Türkçedeki `I`, `İ`, `ı`, `i` harfleri genel Unicode casefold işlemiyle birbirine dönüştürülmemelidir. Tanımlayıcılar varsayılan olarak büyük/küçük harfe duyarlıdır.
- Türkçe karakter içeren tanımlayıcılar hata konumlarında doğru sütun ve satır bilgisiyle gösterilmelidir.
- ASCII alternatifleri geriye dönük kolaylık olarak desteklenebilir; Türkçe yazımın yerine geçmez.

## 3. Dil yüzeyinin kapsamı

Aşağıdaki bütün alanlar Türkçe adlandırma envanterine dahil edilmelidir:

- Anahtar sözcükler ve yumuşak anahtar sözcükler.
- Sabitler ve mantıksal değerler.
- Yerleşik fonksiyonlar ve tür dönüştürücüleri.
- Veri yapıları, sınıflar, protokoller ve tipler.
- Nesne metotları ve özellikleri.
- İstisna sınıfları ve hata türleri.
- Operatörlerin sözcüksel karşılıkları ve işleç açıklamaları.
- Standart kütüphane modülleri, fonksiyonları, sınıfları ve sabitleri.
- Paket/bağımlılık yönetimi ve CLI komutları.
- Dekoratörler, bağlam yöneticileri, async/await, üreteçler, eşleştirme ve tip sistemi.
- REPL, hata mesajları, yardım çıktısı, dokümantasyon ve örnekler.
- Editör/IDE desteği, sözdizimi renklendirme ve otomatik tamamlama.

## 4. Adlandırma ilkeleri

- Öncelik anlaşılır ve doğal Türkçe karşılıktır; anlamsız harf çevirisi yapılmaz.
- Aynı kavram bütün modüllerde aynı Türkçe adı kullanır.
- Bir Türkçe ad birden fazla Python kavramına belirsiz biçimde atanmaz.
- Parametre adları da mümkün olduğunda Türkçe karşılıklarıyla sunulur; Python uyumluluğu gereken yerlerde İngilizce parametre adları da belgelenir.
- Python nesneleriyle birlikte çalışırken orijinal İngilizce adlar erişilebilir kalabilir.
- Kullanıcının kendi tanımladığı adlar hiçbir zaman otomatik çevrilmez.
- Nokta sonrası kullanıcı nitelikleri ve metotları, açık bir eşleme kaydı yoksa değiştirilmez.

## 5. Örnek hedef sözdizimi

Aşağıdaki örnekler hedef tasarımı gösterir; her yapı, parser ve yürütücü testleri tamamlanmadan destekleniyor sayılmaz.

```pars
değişken yaş = 21

işlev selamla(isim):
    yazdır("Merhaba", isim)

eğer yaş >= 18:
    selamla("Dünya")
değilse:
    yazdır("Henüz reşit değil")
```

## 6. Denetim ve kabul ölçütleri

Otopilot her döngüde hem Python uyumluluğunu hem Türkçe dil yüzeyini raporlamalıdır. Türkçe denetimi en az şu envanterleri karşılaştırır:

- Python anahtar sözcükleri ↔ PARS Türkçe anahtar sözcük eşlemeleri.
- Python built-in fonksiyonları/türleri/istisnaları ↔ Türkçe yerleşik adlar.
- Python metotları ve protokolleri ↔ Türkçe metot köprüsü/eşleme kayıtları.
- Python standart kütüphane API'si ↔ PARS standart modülleri ve Türkçe dışa aktarımlar.
- Türk alfabesindeki 58 küçük/büyük harf biçimi ↔ tanımlayıcı tokenizer testleri.
- Türkçe karakterlerle değişken, fonksiyon, sınıf, parametre, modül ve nitelik tanımlama testleri.
- NFC/NFD eşdeğerliği, büyük-küçük harf duyarlılığı ve özellikle I/İ/ı/i davranışı testleri.

Her envanter öğesi `tam`, `kısmi`, `eksik`, `uygulanamaz` veya `doğrulanmadı` olarak işaretlenmelidir. Sadece dokümana eklenmiş bir karşılık uygulanmış kabul edilmez; gerçek yürütme ve regresyon testi gerekir.

## 7. Güvenli geliştirme sırası

1. Mevcut Türkçe özelliklerin tam envanterini çıkar.
2. Eksik ve tutarsız adları belirle; mevcut PARS kodlarını kırabilecek değişiklikleri ayrı işaretle.
3. Unicode tanımlayıcı kurallarını ve test matrisini sabitle.
4. Küçük, bağımsız bir özelliği uygulayıp regresyon testlerini ekle.
5. Python uyumluluk testlerini ve Türkçe dil testlerini birlikte çalıştır.
6. Sonuçları taslak PR olarak sun; otomatik birleştirme ve yayınlama yapma.

**Tam Türkçe desteği**, yalnızca Türkçe anahtar sözcüklerin bulunması değil; dilin bütün kullanıcıya açık yüzeyinin envanterlenmiş, uygulanmış ve test edilmiş olmasıdır.
