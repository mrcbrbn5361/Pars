"""AST hattı ile mevcut çevirici arasında differential test altyapısı.

Aynı PARS kaynağı şu sistemlerden geçirilir:

A. Gölge AST hattı: `parse_ast` + `analiz_et`
B. Mevcut Python çeviricisi: `ceviri.cevir` + `compile`
C. Mevcut yürütücü: `yurutucu.calistir` (yalnızca gerektiğinde ve güvenliyse)

Her senaryo SONUC_SINIFLARI'ndan biriyle etiketlenir; sonuçlar deterministik
olarak JSON veya Markdown raporuna dönüştürülebilir.
"""

from __future__ import annotations

import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from typing import List

from pars.cekirdek.anlambilim import analiz_et
from pars.cekirdek.ceviri import cevir
from pars.cekirdek.sozdizimi import ParserHatasi, parse_ast
from pars.cekirdek.yurutucu import calistir

# Sonuç sınıfları
MATCH = 'MATCH'
AST_ONLY = 'AST_ONLY'
TRANSPILER_ONLY = 'TRANSPILER_ONLY'
SEMANTIC_DIFFERENCE = 'SEMANTIC_DIFFERENCE'
RUNTIME_DIFFERENCE = 'RUNTIME_DIFFERENCE'
ERROR_DIFFERENCE = 'ERROR_DIFFERENCE'
NOT_COMPARABLE = 'NOT_COMPARABLE'

SONUC_SINIFLARI = (
    MATCH, AST_ONLY, TRANSPILER_ONLY, SEMANTIC_DIFFERENCE,
    RUNTIME_DIFFERENCE, ERROR_DIFFERENCE, NOT_COMPARABLE,
)


@dataclass(frozen=True)
class Senaryo:
    """Karşılaştırılacak tek bir PARS programı ve beklenen sınıf."""

    ad: str
    alan: str
    kaynak: str
    beklenen_sinif: str
    calistir: bool = True


@dataclass(frozen=True)
class Sonuc:
    """Bir senaryonun aşama aşama gerçek sonucu."""

    ad: str
    alan: str
    sinif: str
    beklenen_sinif: str
    ast_durumu: str
    anlambilim_durumu: str
    python_durumu: str
    calisma_durumu: str
    ayrinti: str
    kaynak: str


def _ast_hatti(kaynak: str) -> tuple[str, str]:
    """Aşama A: parser + anlambilim. (durum, ayrıntı) döndürür."""
    try:
        agac = parse_ast(kaynak)
    except ParserHatasi as hata:
        return 'sozdizimi_hatasi', str(hata)
    sonuc = analiz_et(agac)
    if sonuc.basarili:
        return 'kabul', ''
    return 'anlambilim_hatasi', '; '.join(sonuc.hata_mesajlari())


def _python_durumu(kaynak: str) -> tuple[str, str]:
    """Aşama B: mevcut çevirici + Python derlemesi (yürütme yok)."""
    try:
        python_kodu = cevir(kaynak)
        compile(python_kodu, '<diferansiyel>', 'exec')
    except SyntaxError as hata:
        return 'sozdizimi_hatasi', f'{hata.msg} (satır {hata.lineno})'
    return 'kabul', ''


def _calisma_durumu(kaynak: str) -> tuple[str, str]:
    """Aşama C: mevcut yürütücüyle çalıştır (izole, in-process)."""
    tampon = io.StringIO()
    try:
        with redirect_stdout(tampon), redirect_stderr(tampon):
            basarili = calistir(kaynak, dosya_adi='<diferansiyel>')
    except Exception as hata:  # yürütücünün beklenmedik fırlatmaları
        return 'calisma_hatasi', f'{type(hata).__name__}: {hata}'
    cikti = tampon.getvalue().strip()
    if basarili:
        return 'calisti', cikti
    return 'calisma_hatasi', cikti


def _siniflandir(ast_durumu: str, python_durumu: str, calisma_durumu: str | None) -> str:
    """Aşama sonuçlarını tek bir sınıfa indirger."""
    if ast_durumu == 'sozdizimi_hatasi':
        return MATCH if python_durumu == 'sozdizimi_hatasi' else TRANSPILER_ONLY
    if ast_durumu == 'anlambilim_hatasi':
        if python_durumu == 'sozdizimi_hatasi':
            return MATCH  # ikisi de reddetti, yalnızca katman farklı
        if calisma_durumu is None:
            return NOT_COMPARABLE
        return SEMANTIC_DIFFERENCE if calisma_durumu == 'calisti' else ERROR_DIFFERENCE
    # AST hattı kabul etti
    if python_durumu == 'sozdizimi_hatasi':
        return AST_ONLY
    if calisma_durumu is None:
        return NOT_COMPARABLE
    return MATCH if calisma_durumu == 'calisti' else RUNTIME_DIFFERENCE


def degerlendir(senaryo: Senaryo) -> Sonuc:
    """Senaryoyu üç aşamadan geçirip sınıflandırılmış sonuç üretir."""
    ast_durumu, ast_ayrinti = _ast_hatti(senaryo.kaynak)
    anlambilim_durumu = 'kosulmadi' if ast_durumu == 'sozdizimi_hatasi' else ast_durumu
    python_durumu, python_ayrinti = _python_durumu(senaryo.kaynak)

    calisma_durumu: str | None = None
    calisma_ayrinti = ''
    gerekli = python_durumu == 'kabul' and ast_durumu in ('kabul', 'anlambilim_hatasi')
    if gerekli and senaryo.calistir:
        calisma_durumu, calisma_ayrinti = _calisma_durumu(senaryo.kaynak)

    sinif = _siniflandir(ast_durumu, python_durumu, calisma_durumu)

    parcalar = []
    if ast_ayrinti:
        parcalar.append(f'AST: {ast_ayrinti}')
    if python_ayrinti:
        parcalar.append(f'Python: {python_ayrinti}')
    if calisma_durumu == 'calisti':
        parcalar.append(f'çıktı: {calisma_ayrinti!r}')
    elif calisma_ayrinti:
        parcalar.append(f'Çalışma: {calisma_ayrinti[:300]!r}')
    if calisma_durumu is None and gerekli:
        parcalar.append('çalışma zamanı koşulmadı')

    return Sonuc(
        ad=senaryo.ad,
        alan=senaryo.alan,
        sinif=sinif,
        beklenen_sinif=beklenen_sinifi_veya_surum_uyarlamasi(senaryo),
        ast_durumu=ast_durumu,
        anlambilim_durumu=anlambilim_durumu,
        python_durumu=python_durumu,
        calisma_durumu=calisma_durumu or 'kosulmadi',
        ayrinti=' | '.join(parcalar),
        kaynak=senaryo.kaynak,
    )


def tum_sonuclar() -> List[Sonuc]:
    """Tüm senaryoları tanımlı sırayla değerlendirir (deterministik)."""
    return [degerlendir(senaryo) for senaryo in SENARYOLAR]


def sayilar(sonuclar: List[Sonuc]) -> dict[str, int]:
    """Sınıf başına senaryo sayısı."""
    sonuc_sayilari = {sinif: 0 for sinif in SONUC_SINIFLARI}
    for sonuc in sonuclar:
        sonuc_sayilari[sonuc.sinif] += 1
    return sonuc_sayilari


def json_rapor(sonuclar: List[Sonuc]) -> str:
    """Deterministik JSON raporu (anahtarlar sıralı)."""
    veri = {
        'toplam': len(sonuclar),
        'sayilar': sayilar(sonuclar),
        'senaryolar': [
            {
                'ad': sonuc.ad,
                'alan': sonuc.alan,
                'sinif': sonuc.sinif,
                'beklenen_sinif': sonuc.beklenen_sinif,
                'ast_durumu': sonuc.ast_durumu,
                'anlambilim_durumu': sonuc.anlambilim_durumu,
                'python_durumu': sonuc.python_durumu,
                'calisma_durumu': sonuc.calisma_durumu,
                'ayrinti': sonuc.ayrinti,
                'kaynak': sonuc.kaynak,
            }
            for sonuc in sonuclar
        ],
    }
    return json.dumps(veri, ensure_ascii=False, indent=2, sort_keys=True)


def markdown_rapor(sonuclar: List[Sonuc]) -> str:
    """İnsan okunur Markdown raporu."""
    rapor_sayilari = sayilar(sonuclar)
    satirlar = [
        '# AST Differential Test Raporu', '',
        f'Toplam senaryo: {len(sonuclar)}', '',
        '| Sınıf | Sayı |', '| --- | --- |',
    ]
    for sinif in SONUC_SINIFLARI:
        satirlar.append(f'| {sinif} | {rapor_sayilari[sinif]} |')
    for sinif in SONUC_SINIFLARI:
        ilgili = [sonuc for sonuc in sonuclar if sonuc.sinif == sinif]
        if not ilgili:
            continue
        satirlar.extend(['', f'## {sinif}', ''])
        for sonuc in ilgili:
            satirlar.append(f'- `{sonuc.ad}` ({sonuc.alan})')
            if sonuc.ayrinti:
                satirlar.append(f'  - {sonuc.ayrinti}')
    return '\n'.join(satirlar) + '\n'


# ── Senaryolar ──────────────────────────────────────────────────────────

SENARYOLAR: List[Senaryo] = [
    # 4.1 Temel ifadeler
    Senaryo('sayi-sabiti', '4.1 temel ifadeler', 'x = 42\nyaz(x)\n', MATCH),
    Senaryo('ondalik-sabiti', '4.1 temel ifadeler', 'x = 2.5\nyaz(x)\n', MATCH),
    Senaryo('metin-sabiti', '4.1 temel ifadeler', 'x = "PARS"\nyaz(x)\n', MATCH),
    Senaryo('degisken-tanim-oku', '4.1 temel ifadeler', 'x = 1\ny = x + 2\nyaz(y)\n', MATCH),
    Senaryo('aritmetik-oncelik', '4.1 temel ifadeler', 'yaz(2 + 3 * 4)\n', MATCH),
    Senaryo('parantez', '4.1 temel ifadeler', 'yaz((2 + 3) * 4)\n', MATCH),
    Senaryo('karsilastirma', '4.1 temel ifadeler', 'yaz(1 < 3)\n', MATCH),
    Senaryo('mantiksal', '4.1 temel ifadeler', 'yaz(1 < 2 ve 3 > 2)\n', MATCH),

    # 4.2 Kontrol akışı
    Senaryo('eger', '4.2 kontrol akışı', 'x = 5\neğer x > 3:\n    yaz("buyuk")\n', MATCH),
    Senaryo(
        'degilse', '4.2 kontrol akışı',
        'x = 1\neğer x > 3:\n    yaz("buyuk")\ndeğilse:\n    yaz("kucuk")\n', MATCH),
    Senaryo(
        'iken', '4.2 kontrol akışı',
        'i = 0\niken i < 3:\n    yaz(i)\n    i = i + 1\n', MATCH),
    Senaryo('icin', '4.2 kontrol akışı', 'için i içinde [1, 2]:\n    yaz(i)\n', MATCH),
    Senaryo('aralik', '4.2 kontrol akışı', 'için i içinde aralık(3):\n    yaz(i)\n', MATCH),
    Senaryo(
        'kes', '4.2 kontrol akışı',
        'için i içinde aralık(5):\n    eğer i == 2:\n        kes\n    yaz(i)\n', MATCH),
    Senaryo(
        'devam', '4.2 kontrol akışı',
        'için i içinde aralık(4):\n    eğer i == 2:\n        devam\n    yaz(i)\n', MATCH),
    Senaryo('kir-takma-ad', '4.2 kontrol akışı', 'için i içinde [1, 2]:\n    kır\n',
            RUNTIME_DIFFERENCE),
    Senaryo('devam_et-takma-ad', '4.2 kontrol akışı', 'için i içinde [1, 2]:\n    devam_et\n',
            RUNTIME_DIFFERENCE),

    # 4.3 Fonksiyonlar
    Senaryo(
        'fonksiyon', '4.3 fonksiyonlar',
        'fonksiyon topla(a, b):\n    döndür a + b\nyaz(topla(1, 2))\n', MATCH),
    Senaryo(
        'parametreler', '4.3 fonksiyonlar',
        'fonksiyon f(a, b, c):\n    döndür a + b + c\nyaz(f(1, 2, 3))\n', MATCH),
    Senaryo('cagri', '4.3 fonksiyonlar', 'yaz(uzunluk("abc"))\n', MATCH),
    Senaryo('dondur', '4.3 fonksiyonlar', 'fonksiyon f():\n    döndür 5\nyaz(f())\n', MATCH),
    Senaryo(
        'ic-ice-fonksiyon', '4.3 fonksiyonlar',
        'fonksiyon dis():\n    fonksiyon ic():\n        döndür 1\n    döndür ic()\nyaz(dis())\n',
        MATCH),
    Senaryo(
        'ozyineleme', '4.3 fonksiyonlar',
        'fonksiyon faktoriyel(n):\n    eğer n <= 1:\n        döndür 1\n'
        '    döndür n * faktoriyel(n - 1)\nyaz(faktoriyel(5))\n', MATCH),

    # 4.4 Veri yapıları
    Senaryo('liste-olustur', '4.4 veri yapıları', 'x = [1, 2, 3]\nyaz(x)\n', MATCH),
    Senaryo('liste-indeks', '4.4 veri yapıları', 'yaz([10, 20][1])\n', MATCH),
    Senaryo('liste-metot', '4.4 veri yapıları', 'x = [1]\nx.ekle(2)\nyaz(x)\n', MATCH),
    Senaryo('ic-ice-liste', '4.4 veri yapıları', 'x = [[1], [2]]\nyaz(x[0][0])\n', MATCH),
    Senaryo('uzunluk', '4.4 veri yapıları', 'yaz(uzunluk([1, 2, 3]))\n', MATCH),

    # 4.5 Türkçe ve ASCII sözdizimi
    Senaryo('eger-turkce', '4.5 türkçe/ascii', 'x = 1\neğer x:\n    yaz("a")\n', MATCH),
    Senaryo('eger-ascii', '4.5 türkçe/ascii', 'x = 1\neger x:\n    yaz("a")\n', MATCH),
    Senaryo('icin-ascii', '4.5 türkçe/ascii', 'icin i icinde [1]:\n    yaz(i)\n', MATCH),
    Senaryo('dondur-ascii', '4.5 türkçe/ascii',
            'fonksiyon f():\n    dondur 1\nyaz(f())\n', MATCH),

    # 4.6 Hata senaryoları
    Senaryo('tanimsiz-degisken', '4.6 hata senaryoları', 'yaz(tanimlanmamis)\n',
            ERROR_DIFFERENCE),
    Senaryo('hatali-sozdizimi', '4.6 hata senaryoları', 'eğer x\n    yaz(1)\n', MATCH),
    Senaryo('yinelenen-parametre', '4.6 hata senaryoları',
            'fonksiyon f(a, a):\n    döndür a\n', MATCH),
    Senaryo('fonksiyon-disi-dondur', '4.6 hata senaryoları', 'döndür 1\n', MATCH),
    Senaryo('dongu-disi-kes', '4.6 hata senaryoları', 'kes\n', MATCH),
    Senaryo('dongu-disi-devam', '4.6 hata senaryoları', 'devam\n', MATCH),
    Senaryo('fonksiyon-adi-ezme', '4.6 hata senaryoları',
            'fonksiyon f():\n    döndür 1\nf = 2\nyaz(f)\n', SEMANTIC_DIFFERENCE),
    Senaryo('eksik-parantez', '4.6 hata senaryoları', 'yaz(1\n', MATCH),

    # 4.7 Kapsam farkları (AST hattının henüz tanımadığı özellikler)
    Senaryo('f-dizesi', '4.7 kapsam farkları', 'x = 1\nyaz(f"{x}")\n', MATCH),
    Senaryo('yoksa-elif', '4.7 kapsam farkları',
            'x = 2\neğer x == 1:\n    yaz("bir")\nyoksa x == 2:\n    yaz("iki")\n',
            MATCH),
    Senaryo('sinif', '4.7 kapsam farkları', 'sınıf A:\n    geç\nyaz(A)\n', MATCH),
    Senaryo('esles-kalip', '4.7 kapsam farkları',
            'eşleş 1:\n    kalıp 1:\n        yaz("bir")\n', MATCH),
    Senaryo('dekorator', '4.7 kapsam farkları',
            'fonksiyon susle(f):\n    döndür f\n@susle\nfonksiyon g():\n    döndür 1\nyaz(g())\n',
            MATCH),
    Senaryo('ile-kapsam', '4.7 kapsam farkları',
            'içe_aktar contextlib\nile contextlib.suppress(Hata):\n    yaz(1)\n',
            MATCH),
    Senaryo('ver-uretec', '4.7 kapsam farkları', 'fonksiyon g():\n    ver 1\n', MATCH),
    Senaryo('eszamansiz', '4.7 kapsam farkları',
            'eşzamansız fonksiyon f():\n    döndür 1\n', MATCH),
    Senaryo('girdial', '4.7 kapsam farkları', 'ad = girdial()\nyaz(ad)\n', NOT_COMPARABLE,
            calistir=False),
    Senaryo('sozluk-literali', '4.4 veri yapıları', 'x = {"a": 1}\nyaz(x)\n', MATCH),
    Senaryo('kume-literali', '4.4 veri yapıları', 'x = {1, 2}\nyaz(x)\n', MATCH),
    Senaryo('demet', '4.4 veri yapıları', 'x = (1, 2)\nyaz(x)\n', MATCH),
    Senaryo('lambda', '4.4 veri yapıları', 'f = lambda x: x + 1\nyaz(f(1))\n', MATCH),
    Senaryo('walrus', '4.7 kapsam farkları', 'eğer (n := 3) > 2:\n    yaz(n)\n', MATCH),
    Senaryo('coklu-atama', '4.4 veri yapıları', 'a, b = 1, 2\nyaz(a)\n', MATCH),

    # 4.8 Veri yapısı literalleri (sözlük/küme/demet)
    Senaryo('sozluk-bos', '4.8 veri yapıları', 'x = {}\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('sozluk-basit', '4.8 veri yapıları', 'x = {"a": 1}\nyaz(x["a"])\n', MATCH),
    Senaryo('sozluk-ic-ice', '4.8 veri yapıları',
            'x = {"a": {"b": 2}}\nyaz(x["a"]["b"])\n', MATCH),
    Senaryo('sozluk-liste-deger', '4.8 veri yapıları',
            'x = {"a": [1, 2]}\nyaz(x["a"][1])\n', MATCH),
    Senaryo('liste-icinde-sozluk', '4.8 veri yapıları',
            'x = [{"a": 1}]\nyaz(x[0]["a"])\n', MATCH),
    Senaryo('sozluk-ifade-anahtar', '4.8 veri yapıları',
            'a = "k"\nx = {a: 1}\nyaz(x["k"])\n', MATCH),
    Senaryo('sozluk-cagri-deger', '4.8 veri yapıları',
            'fonksiyon f():\n    döndür 5\nx = {"a": f()}\nyaz(x["a"])\n', MATCH),
    Senaryo('sozluk-cok-satirli', '4.8 veri yapıları',
            'x = {\n    "a": 1,\n    "b": 2\n}\nyaz(x["b"])\n', MATCH),
    Senaryo('sozluk-tanimsiz-deger', '4.8 veri yapıları',
            'x = {"a": bilinmeyen}\nyaz(x)\n', ERROR_DIFFERENCE),
    Senaryo('sozluk-eksik-iki-nokta', '4.8 veri yapıları', 'x = {"a" 1}\n', MATCH),
    Senaryo('sozluk-eksik-kapatma', '4.8 veri yapıları', 'x = {"a": 1\n', MATCH),
    Senaryo('kume-basit', '4.8 veri yapıları', 'x = {1, 2, 3}\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('kume-tekilleştirme', '4.8 veri yapıları', 'x = {1, 1, 2}\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('kume-bos', '4.8 veri yapıları', 'x = küme()\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('kume-ifade', '4.8 veri yapıları',
            'a = 1\nx = {a, a + 1}\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('kume-yazdir', '4.8 veri yapıları', 'yaz({1, 2})\n', MATCH),
    Senaryo('kume-tanimsiz', '4.8 veri yapıları', 'x = {bilinmeyen}\n', ERROR_DIFFERENCE),
    Senaryo('demet-bos', '4.8 veri yapıları', 'x = ()\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('demet-tek', '4.8 veri yapıları', 'x = (1,)\nyaz(x[0])\n', MATCH),
    Senaryo('demet-cok', '4.8 veri yapıları', 'x = (1, 2)\nyaz(x[1])\n', MATCH),
    Senaryo('demet-ic-ice', '4.8 veri yapıları', 'x = ((1, 2), 3)\nyaz(x[0][1])\n', MATCH),
    Senaryo('demet-sondaki-virgul', '4.8 veri yapıları',
            'x = (1, 2,)\nyaz(uzunluk(x))\n', MATCH),
    Senaryo('demet-fonksiyon-donusu', '4.8 veri yapıları',
            'fonksiyon f():\n    döndür (1, 2)\nyaz(f()[0])\n', MATCH),
    Senaryo('demet-tanimsiz', '4.8 veri yapıları', 'x = (bilinmeyen,)\n', ERROR_DIFFERENCE),
    Senaryo('demet-eksik-kapatma', '4.8 veri yapıları', 'x = (1, 2\n', MATCH),
    Senaryo('parantezli-ifade-demet-degil', '4.8 veri yapıları',
            'x = (1 + 2)\nyaz(x)\n', MATCH),

    # 4.9 Modern ifadeler ve atama sözdizimi
    Senaryo('kosullu-ifade', '4.9 modern ifadeler',
            'x = 5\ny = "buyuk" eğer x > 3 değilse "kucuk"\nyaz(y)\n', MATCH),
    Senaryo('kosullu-ifade-ic-ice', '4.9 modern ifadeler',
            'x = 2\ny = "a" eğer x == 1 değilse "b" eğer x == 2 değilse "c"\nyaz(y)\n',
            MATCH),
    Senaryo('kosullu-ifade-hatali', '4.9 modern ifadeler', 'x = "a" eğer 1\n', MATCH),
    Senaryo('lambda-tek', '4.9 modern ifadeler',
            'kare = lambda x: x * x\nyaz(kare(4))\n', MATCH),
    Senaryo('lambda-cok-parametre', '4.9 modern ifadeler',
            'topla = lambda a, b: a + b\nyaz(topla(1, 2))\n', MATCH),
    Senaryo('lambda-parametresiz', '4.9 modern ifadeler',
            'f = lambda: 7\nyaz(f())\n', MATCH),
    Senaryo('lambda-ic-ice', '4.9 modern ifadeler',
            'f = lambda x: (lambda y: x + y)\nyaz(f(1)(2))\n', MATCH),
    Senaryo('lambda-tanimsiz', '4.9 modern ifadeler',
            'f = lambda x: x + bilinmeyen\n', SEMANTIC_DIFFERENCE),
    Senaryo('zincirleme-atama', '4.9 modern ifadeler',
            'a = b = 10\nyaz(a + b)\n', MATCH),
    Senaryo('demet-cozumleme', '4.9 modern ifadeler',
            'x, y = 5, 8\nyaz(x + y)\n', MATCH),
    Senaryo('liste-cozumleme', '4.9 modern ifadeler',
            '[a, b] = [1, 2]\nyaz(a + b)\n', MATCH),
    Senaryo('ic-ice-cozumleme', '4.9 modern ifadeler',
            '(a, (b, c)) = (1, (2, 3))\nyaz(a + b + c)\n', MATCH),
    Senaryo('gecersiz-hedef', '4.9 modern ifadeler', '1 = x\n', MATCH),
    Senaryo('deger-uyusmazligi', '4.9 modern ifadeler', 'x, y = 5\n', RUNTIME_DIFFERENCE),
    Senaryo('f-dize-degisken', '4.9 modern ifadeler',
            'isim = "M"\nyaz(f"Merhaba {isim}")\n', MATCH),
    Senaryo('f-dize-aritmetik', '4.9 modern ifadeler',
            'x = 2\nyaz(f"sonuc {x * 3}")\n', MATCH),
    Senaryo('f-dize-cok-ifade', '4.9 modern ifadeler',
            'a = 1\nb = 2\nyaz(f"{a} + {b} = {a + b}")\n', MATCH),
    Senaryo('f-dize-kacis', '4.9 modern ifadeler', 'yaz(f"{{kacis}} {1 + 1}")\n', MATCH),
    Senaryo('f-dize-gecersiz-ifade', '4.9 modern ifadeler', 'yaz(f"{1 +}")\n', MATCH),
    Senaryo('f-dize-tanimsiz', '4.9 modern ifadeler', 'yaz(f"{bilinmeyen}")\n',
            ERROR_DIFFERENCE),
    Senaryo('f-dize-bicim', '4.9 modern ifadeler', 'x = 3.14159\nyaz(f"{x:.2f}")\n', MATCH),
    Senaryo('f-dize-indeks', '4.9 modern ifadeler', 'yaz(f"{[1, 2][0]}")\n', MATCH),
    Senaryo('yoksa-zinciri', '4.9 modern ifadeler',
            'x = 2\neğer x == 1:\n    yaz("bir")\nyoksa x == 2:\n    yaz("iki")\n'
            'değilse:\n    yaz("diger")\n', MATCH),
    Senaryo('yoksa-tanimsiz', '4.9 modern ifadeler',
            'x = 2\neğer x == 1:\n    yaz("a")\nyoksa bilinmeyen:\n    yaz("b")\n',
            ERROR_DIFFERENCE),

    # 4.10 Walrus operatörü (:=)
    Senaryo('walrus-parantez', '4.10 walrus',
            'eğer (n := 5) > 3:\n    yaz(n)\n', MATCH),
    Senaryo('walrus-kosul', '4.10 walrus', 'eğer n := 5:\n    yaz(n)\n', MATCH),
    Senaryo('walrus-iken', '4.10 walrus',
            'i = 6\niken (i := i - 2) > 0:\n    yaz(i)\n', MATCH),
    Senaryo('walrus-arguman', '4.10 walrus', 'yaz(x := 3)\nyaz(x)\n', MATCH),
    Senaryo('walrus-liste', '4.10 walrus', 'x = [y := 2, y + 1]\nyaz(x)\n', MATCH),
    Senaryo('walrus-ic-ice', '4.10 walrus',
            'eğer (x := (y := 3)) > 2:\n    yaz(x + y)\n', MATCH),
    Senaryo('walrus-coklu', '4.10 walrus',
            'eğer (a := 1) < (b := 2):\n    yaz(a + b)\n', MATCH),
    Senaryo('walrus-ust-duzey', '4.10 walrus', 'x := 1\n', MATCH),
    Senaryo('walrus-normal-atama-ayrimi', '4.10 walrus',
            'x = (y := 1)\nyaz(x + y)\n', MATCH),
    Senaryo('walrus-eksik-sag', '4.10 walrus', '(x := )\n', MATCH),
    Senaryo('walrus-gecersiz-hedef', '4.10 walrus', '(1 := 2)\n', MATCH),
    Senaryo('walrus-tanimsiz-deger', '4.10 walrus',
            'eğer (x := bilinmeyen):\n    yaz(x)\n', ERROR_DIFFERENCE),
    Senaryo('walrus-lambda', '4.10 walrus',
            'f = lambda: (x := 1)\nyaz(f())\n', MATCH),
    Senaryo('walrus-dongu', '4.10 walrus',
            'için x içinde [1, 2, 3]:\n    eğer (y := x * 2) > 2:\n        yaz(y)\n',
            MATCH),
    Senaryo('walrus-fonksiyon-ici', '4.10 walrus',
            'fonksiyon f():\n    eğer (x := 2) > 1:\n        döndür x\n'
            '    döndür 0\nyaz(f())\n', MATCH),
    Senaryo('walrus-f-dize', '4.10 walrus', 'yaz(f"{(x := 3)}")\n', MATCH),

    # 4.11 ile (with) bağlam yöneticisi
    Senaryo('ile-basit', '4.11 ile', 'ile iplik.Kilit():\n    yaz("ic")\n', MATCH),
    Senaryo('ile-olarak', '4.11 ile',
            'ile iplik.Kilit() olarak k:\n    yaz("ok")\n', MATCH),
    Senaryo('ile-coklu', '4.11 ile',
            'ile iplik.Kilit(), iplik.Kilit():\n    yaz("iki")\n', MATCH),
    Senaryo('ile-parantezli', '4.11 ile',
            'ile (iplik.Kilit(), iplik.Kilit()):\n    yaz("p")\n', MATCH),
    Senaryo('ile-ic-ice', '4.11 ile',
            'ile iplik.Kilit():\n    ile iplik.Kilit():\n        yaz("nested")\n', MATCH),
    Senaryo('ile-cok-satirli', '4.11 ile',
            'ile (\n    iplik.Kilit(),\n    iplik.Kilit(),\n):\n    yaz("cok")\n', MATCH),
    Senaryo('ile-dem-coklu', '4.11 ile',
            'ile iplik.Kilit() olarak a, iplik.Kilit() olarak b:\n    yaz("dem")\n', MATCH),
    Senaryo('ile-parantezli-olarak', '4.11 ile',
            'ile (iplik.Kilit(), iplik.Kilit()) olarak x:\n    yaz("t")\n',
            RUNTIME_DIFFERENCE),
    Senaryo('ile-tanimsiz-baglam', '4.11 ile', 'ile bilinmeyen:\n    yaz(1)\n',
            ERROR_DIFFERENCE),
    Senaryo('ile-eksik-iki-nokta', '4.11 ile', 'ile iplik.Kilit()\n    yaz(1)\n', MATCH),
    Senaryo('ile-eksik-ifade', '4.11 ile', 'ile :\n    yaz(1)\n', MATCH),
    Senaryo('ile-gecersiz-hedef', '4.11 ile',
            'ile iplik.Kilit() olarak 1:\n    yaz(1)\n', MATCH),
    Senaryo('ile-eksik-parantez', '4.11 ile',
            'ile (iplik.Kilit(), iplik.Kilit():\n    yaz(1)\n', MATCH),
    Senaryo('ile-olarak-eksik', '4.11 ile',
            'ile iplik.Kilit() olarak:\n    yaz(1)\n', MATCH),
    Senaryo('ile-walrus', '4.11 ile',
            'ile iplik.Kilit():\n    yaz((x := 1) + 1)\n', MATCH),
    Senaryo('ile-lambda', '4.11 ile',
            'f = lambda: 1\nile iplik.Kilit():\n    yaz(f())\n', MATCH),
    Senaryo('ile-iceride-hata', '4.11 ile',
            'ile iplik.Kilit():\n    yaz(bilinmeyen)\n', ERROR_DIFFERENCE),
    Senaryo('ile-hedef-sonrasi', '4.11 ile',
            'ile iplik.Kilit() olarak k:\n    yaz("ok")\nyaz(1)\n', MATCH),

    # 4.12 ver / ver içinden (yield)
    Senaryo('ver-tek', '4.12 ver', 'fonksiyon g():\n    ver 1\nyaz("bitti")\n', MATCH),
    Senaryo('ver-cok', '4.12 ver',
            'fonksiyon g():\n    ver 1\n    ver 2\nyaz("bitti")\n', MATCH),
    Senaryo('ver-degersiz', '4.12 ver', 'fonksiyon g():\n    ver\nyaz("bitti")\n', MATCH),
    Senaryo('ver-icinden', '4.12 ver',
            'fonksiyon g():\n    ver içinden [1, 2]\niçin x içinde g():\n    yaz(x)\n',
            RUNTIME_DIFFERENCE),
    Senaryo('verden', '4.12 ver',
            'fonksiyon g():\n    verden [1, 2]\nyaz("bitti")\n', MATCH),
    Senaryo('ver-ic-ice', '4.12 ver',
            'fonksiyon g():\n    ver 1 + (ver 2)\nyaz("bitti")\n', MATCH),
    Senaryo('ver-atama-ici', '4.12 ver',
            'fonksiyon g():\n    x = ver 5\n    yaz(x)\nyaz("bitti")\n', MATCH),
    Senaryo('ver-cagri-parantezli', '4.12 ver',
            'fonksiyon g():\n    yaz((ver 5))\nyaz("bitti")\n', MATCH),
    Senaryo('ver-cagri-parantezsiz', '4.12 ver',
            'fonksiyon g():\n    yaz(ver 5)\nyaz("bitti")\n', MATCH),
    Senaryo('ver-liste-parantezsiz', '4.12 ver',
            'fonksiyon g():\n    [ver 5]\nyaz("bitti")\n', MATCH),
    Senaryo('ver-liste-parantezli', '4.12 ver',
            'fonksiyon g():\n    [(ver 5)]\nyaz("bitti")\n', MATCH),
    Senaryo('ver-kosullu-ifade', '4.12 ver',
            'fonksiyon g():\n    x = 1 eğer (ver 2) değilse 3\n    yaz(x)\nyaz("bitti")\n',
            MATCH),
    Senaryo('ver-sozluk-icinde', '4.12 ver',
            'fonksiyon g():\n    x = {"a": (ver 5)}\n    yaz(x)\nyaz("bitti")\n', MATCH),
    Senaryo('ver-fonksiyon-disi', '4.12 ver', 'ver 1\n', MATCH),
    Senaryo('ver-lambda-parantezli', '4.12 ver',
            'f = lambda: (ver 1)\nyaz("bitti")\n', MATCH),
    Senaryo('ver-lambda-parantezsiz', '4.12 ver', 'f = lambda: ver 1\n', MATCH),
    Senaryo('ver-dongu-cagri', '4.12 ver',
            'fonksiyon g():\n    ver 1\niçin x içinde g():\n    yaz(x)\n', MATCH),
    Senaryo('ver-ic-fonksiyon', '4.12 ver',
            'fonksiyon dis():\n    fonksiyon ic():\n        ver 1\n    döndür ic()\n'
            'yaz("bitti")\n', MATCH),
    Senaryo('ver-walrus', '4.12 ver',
            'fonksiyon g():\n    x = (n := 3)\n    ver x\nyaz("bitti")\n', MATCH),
    Senaryo('ver-fstring', '4.12 ver',
            'fonksiyon g():\n    ver f"{(x := 1)}"\nyaz("bitti")\n', MATCH),
    Senaryo('ver-atama-ve-ic-ice', '4.12 ver',
            'fonksiyon g():\n    x = ver 1\n    ver x\nyaz("bitti")\n', MATCH),
    Senaryo('ver-from-atama', '4.12 ver',
            'fonksiyon g():\n    x = verden [1]\n    yaz(x)\nyaz("bitti")\n', MATCH),
    Senaryo('ver-icinden-cagri', '4.12 ver',
            'fonksiyon g():\n    yaz(ver içinden [1])\n', MATCH),

    # 4.13 dekoratörler
    Senaryo('dekorator-tek', '4.13 dekorator',
            'fonksiyon zamanla(f):\n    döndür f\n@zamanla\n'
            'fonksiyon hesapla():\n    döndür 10\nyaz("bitti")\n', MATCH),
    Senaryo('dekorator-coklu', '4.13 dekorator',
            'fonksiyon a(f):\n    döndür f\nfonksiyon b(f):\n    döndür f\n'
            '@a\n@b\nfonksiyon g():\n    döndür 1\nyaz("bitti")\n', MATCH),
    Senaryo('dekorator-parametreli', '4.13 dekorator',
            'fonksiyon kayit(tur):\n    fonksiyon sarmal(f):\n        döndür f\n'
            '    döndür sarmal\n@kayit(tur="kullanici")\n'
            'fonksiyon olustur():\n    döndür 1\nyaz("bitti")\n', MATCH),
    Senaryo('dekorator-nitelikli-tanimsiz', '4.13 dekorator',
            '@uygulama.rotalar\nfonksiyon f():\n    döndür 1\n', ERROR_DIFFERENCE),
    Senaryo('dekorator-ic-ice-nitelikli', '4.13 dekorator',
            '@a.b.c\nfonksiyon f():\n    döndür 1\n', ERROR_DIFFERENCE),
    Senaryo('dekorator-indeksli', '4.13 dekorator',
            'uygulama = {"rotalar": lambda f: f}\n@uygulama["rotalar"]\n'
            'fonksiyon f():\n    döndür 1\nyaz("bitti")\n', MATCH),
    Senaryo('dekorator-pozisyonel-arguman', '4.13 dekorator',
            'fonksiyon kayit(x, y):\n    fonksiyon s(f):\n        döndür f\n'
            '    döndür s\n@kayit(1, 2)\nfonksiyon f():\n    döndür 1\nyaz("bitti")\n',
            MATCH),
    Senaryo('dekorator-tanimsiz', '4.13 dekorator',
            '@tanimsiz\nfonksiyon f():\n    döndür 1\n', ERROR_DIFFERENCE),
    Senaryo('dekorator-arguman-tanimsiz', '4.13 dekorator',
            'fonksiyon kayit(x):\n    döndür x\n@kayit(bilinmeyen)\n'
            'fonksiyon f():\n    döndür 1\n', ERROR_DIFFERENCE),
    Senaryo('dekorator-ic-fonksiyon', '4.13 dekorator',
            'fonksiyon dis():\n    fonksiyon susle(f):\n        döndür f\n'
            '    @susle\n    fonksiyon ic():\n        döndür 1\n'
            '    döndür ic\nyaz("bitti")\n', MATCH),
    Senaryo('dekorator-lambda', '4.13 dekorator',
            'susle = lambda f: f\n@susle\nfonksiyon g():\n    döndür 1\nyaz("bitti")\n',
            MATCH),
    Senaryo('dekorator-yield', '4.13 dekorator',
            'fonksiyon susle(f):\n    döndür f\n@susle\nfonksiyon g():\n    ver 1\n'
            'yaz("bitti")\n', MATCH),
    Senaryo('dekorator-walrus', '4.13 dekorator',
            'fonksiyon susle(f):\n    döndür f\n@(d := susle)\n'
            'fonksiyon g():\n    döndür 1\nyaz("bitti")\n', MATCH),
    Senaryo('dekorator-gecersiz-konum', '4.13 dekorator', '@susle\nx = 1\n', MATCH),
    Senaryo('dekorator-hatali-sozdizimi', '4.13 dekorator',
            '@\nfonksiyon f():\n    döndür 1\n', MATCH),
    Senaryo('dekorator-satir-sonu-eksik', '4.13 dekorator',
            '@susle fonksiyon f():\n    döndür 1\n', MATCH),
    Senaryo('dekorator-sinif', '4.13 dekorator', '@susle\nsınıf A:\n    geç\n',
            ERROR_DIFFERENCE),
    Senaryo('dekorator-noncallable', '4.13 dekorator',
            '@matematik.pi\nfonksiyon f():\n    döndür 1\n', RUNTIME_DIFFERENCE),
    Senaryo('dekorator-uc-dekorator', '4.13 dekorator',
            'fonksiyon a(f):\n    döndür f\n@a\n@a\n@a\nfonksiyon g():\n    döndür 1\n'
            'yaz("bitti")\n', MATCH),
    Senaryo('dekorator-arguman-ifade', '4.13 dekorator',
            'fonksiyon kayit(x):\n    fonksiyon s(f):\n        döndür f\n'
            '    döndür s\n@kayit(1 + 2)\nfonksiyon f():\n    döndür 1\nyaz("bitti")\n',
            MATCH),

    # 4.14 Aşama 1 tamamlama: dilim, deyim, parametre, içe aktarma, f-string
    Senaryo('dilim-liste', '4.14 aşama 1', 'x = [1, 2, 3, 4]\nyaz(x[1:3])\n', MATCH),
    Senaryo('dilim-adim', '4.14 aşama 1', 'x = [1, 2, 3, 4]\nyaz(x[::2])\n', MATCH),
    Senaryo('dilim-metin', '4.14 aşama 1', 's = "PARS"\nyaz(s[1:])\n', MATCH),
    Senaryo('gec-deyimi', '4.14 aşama 1', 'eğer doğru:\n    geç\nyaz(1)\n', MATCH),
    Senaryo('iddia-basarili', '4.14 aşama 1', 'iddia 1 == 1\nyaz(1)\n', MATCH),
    Senaryo('iddia-basarisiz', '4.14 aşama 1', 'iddia 1 == 2\n', RUNTIME_DIFFERENCE),
    Senaryo('sil-degisken', '4.14 aşama 1', 'x = 1\nsil x\nyaz(1)\n', MATCH),
    Senaryo('sil-tanimsiz', '4.14 aşama 1', 'sil x\n', ERROR_DIFFERENCE),
    Senaryo('genel-fonksiyon', '4.14 aşama 1',
            'x = 0\nfonksiyon f():\n    genel x\n    x = 5\nf()\nyaz(x)\n', MATCH),
    Senaryo('nonlocal-fonksiyon', '4.14 aşama 1',
            'fonksiyon dis():\n    x = 1\n    fonksiyon ic():\n'
            '        yerel_değil x\n        x = 2\n    ic()\n    döndür x\nyaz(dis())\n',
            MATCH),
    Senaryo('nonlocal-baglayici-yok', '4.14 aşama 1',
            'fonksiyon f():\n    yerel_değil y\n', MATCH),
    Senaryo('parametre-varsayilan', '4.14 aşama 1',
            'fonksiyon f(a, b=1):\n    döndür a + b\nyaz(f(2))\n', MATCH),
    Senaryo('parametre-varargs', '4.14 aşama 1',
            'fonksiyon f(*args):\n    döndür uzunluk(args)\nyaz(f(1, 2, 3))\n', MATCH),
    Senaryo('parametre-kwargs', '4.14 aşama 1',
            'fonksiyon f(**kwargs):\n    döndür uzunluk(kwargs)\nyaz(f(a=1))\n', MATCH),
    Senaryo('parametre-kwonly', '4.14 aşama 1',
            'fonksiyon f(a, *, b):\n    döndür a + b\nyaz(f(1, b=2))\n', MATCH),
    Senaryo('parametre-posonly', '4.14 aşama 1',
            'fonksiyon f(a, /, b):\n    döndür a + b\nyaz(f(1, 2))\n', MATCH),
    Senaryo('parametre-aciklama', '4.14 aşama 1',
            'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nyaz(f(1))\n', MATCH),
    Senaryo('parametre-varsayilan-tanimsiz', '4.14 aşama 1',
            'fonksiyon f(a=bilinmeyen):\n    döndür a\n', ERROR_DIFFERENCE),
    Senaryo('ice-aktar', '4.14 aşama 1',
            'içe_aktar matematik\nyaz(matematik.PI > 3)\n', MATCH),
    Senaryo('den-aktar', '4.14 aşama 1',
            'den_aktar matematik içe_aktar PI\nyaz(PI > 3)\n', MATCH),
    Senaryo('ice-aktar-takma', '4.14 aşama 1',
            'içe_aktar os olarak isletim\nyaz(1)\n', MATCH),
    Senaryo('ice-aktar-olmayan', '4.14 aşama 1',
            'içe_aktar olmayan_modul_xyz\n', RUNTIME_DIFFERENCE),
    Senaryo('den-aktar-olmayan', '4.14 aşama 1',
            'den_aktar os içe_aktar olmayan_ad_xyz\n', RUNTIME_DIFFERENCE),
    Senaryo('f-dize-debug', '4.14 aşama 1', 'x = 1\nyaz(f"{x=}")\n', MATCH),
    Senaryo('f-dize-ic-ice', '4.14 aşama 1', 'x = 1\nyaz(f"{f\'{x}\'}")\n', MATCH),
    Senaryo('cagri-yildiz-acma', '4.14 aşama 1',
            'fonksiyon f(a, b):\n    döndür a + b\nyaz(f(*[1, 2]))\n', MATCH),
    Senaryo('cagri-cift-yildiz-acma', '4.14 aşama 1',
            'yaz(*[1, 2], **{"sep": "-"})\n', MATCH),
    Senaryo('liste-yildiz-acma', '4.14 aşama 1', 'x = [1, *[2, 3]]\nyaz(x)\n', MATCH),
    Senaryo('demet-yildiz-acma', '4.14 aşama 1', 'x = (1, *[2])\nyaz(x)\n', MATCH),
    Senaryo('kume-yildiz-acma', '4.14 aşama 1', 'x = {1, *[2]}\nyaz(x)\n', MATCH),
    Senaryo('cagri-yildiz-tanimsiz', '4.14 aşama 1', 'yaz(*bilinmeyen)\n',
            ERROR_DIFFERENCE),
    Senaryo('sozluk-cift-yildiz-acma', '4.14 aşama 1',
            'd = {"a": 1}\nx = {**d, "b": 2}\nyaz(x)\n', MATCH),
    Senaryo('sozluk-cift-yildiz-tanimsiz', '4.14 aşama 1',
            'x = {**bilinmeyen}\n', ERROR_DIFFERENCE),

    # 4.15 sınıf/nesne sistemi
    Senaryo('sinif-kalitim', '4.15 sınıf',
            'sınıf A:\n    geç\nsınıf B(A):\n    geç\nyaz(B.__name__)\n', MATCH),
    Senaryo('sinif-metot', '4.15 sınıf',
            'sınıf A:\n    fonksiyon f(self):\n        döndür 1\nyaz(A().f())\n', MATCH),
    Senaryo('sinif-baslatici', '4.15 sınıf',
            'sınıf A:\n    fonksiyon __init__(self, x):\n        self.x = x\n'
            'a = A(5)\nyaz(a.x)\n', MATCH),
    Senaryo('sinif-dekorator', '4.15 sınıf',
            'fonksiyon susle(c):\n    döndür c\n@susle\nsınıf A:\n    geç\n'
            'yaz(A.__name__)\n', MATCH),
    Senaryo('sinif-coklu-kalitim', '4.15 sınıf',
            'sınıf A:\n    geç\nsınıf B:\n    geç\nsınıf C(A, B):\n    geç\n'
            'yaz(C.__name__)\n', MATCH),
    Senaryo('sinif-ic-ice', '4.15 sınıf',
            'sınıf A:\n    sınıf B:\n        geç\nyaz(A.B.__name__)\n', MATCH),
    Senaryo('sinif-tanimsiz-temel', '4.15 sınıf',
            'sınıf A(Bilinmeyen):\n    geç\n', ERROR_DIFFERENCE),
    Senaryo('sinif-yinelenen', '4.15 sınıf',
            'sınıf A:\n    geç\nsınıf A:\n    geç\n', SEMANTIC_DIFFERENCE),
    Senaryo('sinif-metot-kapsam', '4.15 sınıf',
            'sınıf A:\n    x = 1\n    fonksiyon f(self):\n        döndür x\n'
            'yaz(A().f())\n', ERROR_DIFFERENCE),

    # 4.16 match/case
    Senaryo('esles-basit', '4.16 eşleş',
            'x = 2\neşleş x:\n    kalıp 1:\n        yaz("bir")\n    kalıp _:\n'
            '        yaz("diger")\n', MATCH),
    Senaryo('esles-dizi', '4.16 eşleş',
            'x = [1, 2]\neşleş x:\n    kalıp [a, b]:\n        yaz(a + b)\n', MATCH),
    Senaryo('esles-sozluk', '4.16 eşleş',
            'x = {"isim": "M"}\neşleş x:\n    kalıp {"isim": i}:\n        yaz(i)\n', MATCH),
    Senaryo('esles-sinif', '4.16 eşleş',
            'sınıf N:\n    __match_args__ = ("x",)\n'
            '    fonksiyon __init__(self, x):\n        self.x = x\n'
            'n = N(5)\neşleş n:\n    kalıp N(x):\n        yaz(x)\n', MATCH),
    Senaryo('esles-veya', '4.16 eşleş',
            'x = 2\neşleş x:\n    kalıp 1 | 2:\n        yaz("kucuk")\n    kalıp _:\n'
            '        yaz("diger")\n', MATCH),
    Senaryo('esles-as', '4.16 eşleş',
            'x = 5\neşleş x:\n    kalıp 5 olarak deger:\n        yaz(deger)\n', MATCH),
    Senaryo('esles-guard', '4.16 eşleş',
            'x = 5\neşleş x:\n    kalıp n eğer n > 3:\n        yaz("buyuk")\n'
            '    kalıp _:\n        yaz("kucuk")\n', MATCH),
    Senaryo('esles-yildiz', '4.16 eşleş',
            'x = [1, 2, 3]\neşleş x:\n    kalıp [ilk, *kalan]:\n        yaz(ilk)\n'
            '        yaz(kalan)\n', MATCH),
    Senaryo('esles-tanimsiz-konu', '4.16 eşleş',
            'eşleş bilinmeyen:\n    kalıp _:\n        geç\n', ERROR_DIFFERENCE),
    Senaryo('esles-kalip-tanimsiz-deger', '4.16 eşleş',
            'eşleş 1:\n    kalıp Bilinmeyen.A:\n        geç\n', ERROR_DIFFERENCE),
    Senaryo('esles-guard-tanimsiz', '4.16 eşleş',
            'eşleş 1:\n    kalıp _ eğer bilinmeyen:\n        geç\n', ERROR_DIFFERENCE),
    Senaryo('esles-yinelenen-baglama', '4.16 eşleş',
            'eşleş [1, 2]:\n    kalıp [x, x]:\n        geç\n', MATCH),
    Senaryo('esles-veya-farkli-adlar', '4.16 eşleş',
            'eşleş 1:\n    kalıp [x] | [y]:\n        geç\n', MATCH),
    Senaryo('esles-kalip-yok', '4.16 eşleş', 'eşleş 1:\n    yaz(1)\n', MATCH),
    Senaryo('esles-govde-kapsam', '4.16 eşleş',
            'eşleş 2:\n    kalıp _:\n        y = 5\nyaz(y)\n', MATCH),

    # 4.17 async/await
    Senaryo('bekle-fonksiyon', '4.17 async',
            'eşzamansız fonksiyon g():\n    döndür 2\n\n'
            'eşzamansız fonksiyon f():\n    x = bekle g()\n    döndür x\nyaz("bitti")\n',
            MATCH),
    Senaryo('bekle-disi', '4.17 async', 'bekle 1\n', MATCH),
    Senaryo('bekle-lambda', '4.17 async', 'f = lambda: bekle 1\n', MATCH),
    Senaryo('bekle-ic-fonksiyon', '4.17 async',
            'eşzamansız fonksiyon f():\n    fonksiyon ic():\n        bekle 1\n', MATCH),
    Senaryo('eszamansiz-icin-icinde', '4.17 async',
            'eşzamansız fonksiyon f():\n    eşzamansız için x içinde [1]:\n'
            '        geç\nyaz("bitti")\n', MATCH),
    Senaryo('eszamansiz-icin-disi', '4.17 async',
            'eşzamansız için x içinde [1]:\n    geç\n', MATCH),
    Senaryo('eszamansiz-ile-icinde', '4.17 async',
            'eşzamansız fonksiyon f():\n    eşzamansız ile iplik.Kilit():\n'
            '        geç\nyaz("bitti")\n', MATCH),
    Senaryo('eszamansiz-ile-disi', '4.17 async',
            'eşzamansız ile iplik.Kilit():\n    geç\n', MATCH),
    Senaryo('async-generator', '4.17 async',
            'eşzamansız fonksiyon f():\n    ver 1\nyaz("bitti")\n', MATCH),
    Senaryo('bekle-tanimsiz', '4.17 async',
            'eşzamansız fonksiyon f():\n    bekle bilinmeyen()\nyaz("bitti")\n',
            SEMANTIC_DIFFERENCE),
    Senaryo('dekoratorlu-async', '4.17 async',
            'fonksiyon susle(f):\n    döndür f\n@susle\n'
            'eşzamansız fonksiyon f():\n    döndür 1\nyaz("bitti")\n', MATCH),

    # 4.18 istisna yönetimi
    Senaryo('dene-haric', '4.18 istisna',
            'dene:\n    x = 1\nhariç Hata:\n    yaz("hata")\nyaz("bitti")\n', MATCH),
    Senaryo('dene-sonunda', '4.18 istisna',
            'dene:\n    yaz(1)\nsonunda:\n    yaz(2)\n', MATCH),
    Senaryo('dene-haric-sonunda', '4.18 istisna',
            'dene:\n    yaz(1)\nhariç Hata:\n    yaz(2)\nsonunda:\n    yaz(3)\n', MATCH),
    Senaryo('dene-haric-olarak', '4.18 istisna',
            'dene:\n    1 / 0\nhariç SıfıraBölmeHatası olarak h:\n    yaz("yakalandi")\n',
            MATCH),
    Senaryo('dene-degilse', '4.18 istisna',
            'dene:\n    x = 1\nhariç Hata:\n    yaz("hata")\ndeğilse:\n    yaz("temiz")\n',
            MATCH),
    Senaryo('dene-yukselt', '4.18 istisna',
            'dene:\n    yükselt DeğerHatası("x")\nhariç DeğerHatası:\n    yaz("yakalandi")\n',
            MATCH),
    Senaryo('dene-yildiz', '4.18 istisna',
            'dene:\n    yaz(1)\nhariç* Hata:\n    yaz("grup")\n', MATCH),
    Senaryo('dene-yildiz-karisik', '4.18 istisna',
            'dene:\n    yaz(1)\nhariç Hata:\n    yaz(2)\nhariç* Hata:\n    yaz(3)\n',
            MATCH),
    Senaryo('dene-yildiz-ciblak', '4.18 istisna',
            'dene:\n    yaz(1)\nhariç*:\n    yaz(2)\n', MATCH),
    Senaryo('dene-tanimsiz-istisna', '4.18 istisna',
            'dene:\n    1 / 0\nhariç Bilinmeyen:\n    yaz(2)\n', ERROR_DIFFERENCE),
    Senaryo('dene-haric-degiskeni', '4.18 istisna',
            'dene:\n    1 / 0\nhariç SıfıraBölmeHatası olarak h:\n    yaz("x")\nyaz(h)\n',
            RUNTIME_DIFFERENCE),
    Senaryo('ciplak-yukselt', '4.18 istisna', 'yükselt\n', ERROR_DIFFERENCE),

    # 4.19 genel tip parametreleri
    Senaryo('tip-parametresi-fonksiyon', '4.19 tip parametreleri',
            'fonksiyon kimlik[T](deger: T) -> T:\n    döndür deger\nyaz(kimlik(5))\n',
            MATCH),
    Senaryo('tip-parametresi-sinif', '4.19 tip parametreleri',
            'sınıf Kutu[T]:\n    geç\nyaz(Kutu.__name__)\n', MATCH),
    Senaryo('tip-takma-adi', '4.19 tip parametreleri', 'tip Sayi = tam_sayı\n', AST_ONLY),
    Senaryo('tip-takma-tanimsiz', '4.19 tip parametreleri', 'tip X = bilinmeyen\n', MATCH),

    # 4.20 anotasyonlu atama (tip denetimi ayrı katmandır; differential onu ölçmez)
    Senaryo('anotasyonlu-atama', '4.20 anotasyon', 'x: tam_sayı = 1\nyaz(x)\n', MATCH),
    Senaryo('anotasyonlu-atama-ascii', '4.20 anotasyon', 'x: int = 1\nyaz(x)\n', MATCH),
    Senaryo('anotasyonlu-uyumsuz', '4.20 anotasyon', 'x: tam_sayı = "a"\nyaz(x)\n', MATCH),
    Senaryo('anotasyon-degersiz', '4.20 anotasyon', 'x: tam_sayı\nyaz(1)\n', MATCH),

    # 4.21 Aşama 4: daraltma anahtarları olan karşılaştırmalar ve bit düzeyi veya
    Senaryo('dir-karsilastirma', '4.21 aşama 4',
            'x = yok\neğer x dır yok:\n    yaz("yok")\n', MATCH),
    Senaryo('dir-degil-karsilastirma', '4.21 aşama 4',
            'x = 1\neğer x dır değil yok:\n    yaz("var")\n', MATCH),
    Senaryo('bit-veya', '4.21 aşama 4', 'x = 1 | 2\nyaz(x)\n', MATCH),

    # 4.22 Aşama 5: generic, Protocol, TypedDict, overload (tip katmanı ayrıdır)
    Senaryo('genel-sinif', '4.22 aşama 5',
            'sınıf Kutu[T]:\n    geç\nyaz(Kutu.__name__)\n', MATCH),
    Senaryo('genel-fonksiyon-cagri', '4.22 aşama 5',
            'fonksiyon ilk[T](x: T) -> T:\n    döndür x\nyaz(ilk(1))\n', MATCH),
    Senaryo('protokol-tanimi', '4.22 aşama 5',
            'sınıf K(Protocol):\n    fonksiyon f(self) -> metin:\n        ...\nyaz("bitti")\n',
            RUNTIME_DIFFERENCE),
    Senaryo('yazili-sozluk-tanimi', '4.22 aşama 5',
            'sınıf K(TypedDict):\n    ad: metin\nyaz("bitti")\n', RUNTIME_DIFFERENCE),
    Senaryo('overload-tanimi', '4.22 aşama 5',
            '@overload\nfonksiyon f(x: tam_sayı) -> metin:\n    ...\n'
            'fonksiyon f(x):\n    döndür x\nyaz("bitti")\n', RUNTIME_DIFFERENCE),
]


# ── Sürüme bağlı beklenti uyarlaması (AST hattı) ───────────────────────
# Referans Python sürümü değiştikçe bazı senaryoların gerçek sınıfı değişir.
# Varsayılan beklenti senaryo tanımında yazılıdır; yalnızca aşağıdaki
# senaryolarda sürüm uyarlaması devreye girer. Eşikler saf fonksiyonda
# tutulur ki farklı sürümler birim testle (sahte sürüm demetleriyle)
# doğrulanabilsin.

# PEP 695 generic sözdizimi (fonksiyon/sınıf tip parametreleri) 3.12'de geldi.
_PEP695_SENARYOLARI = frozenset({
    'tip-parametresi-fonksiyon',
    'tip-parametresi-sinif',
    'genel-sinif',
    'genel-fonksiyon-cagri',
})


def _surum_ikilisi(surum_bilgisi: tuple[int, ...] | None) -> tuple[int, int]:
    """Sürüm bilgisini (major, minor) demetine indirger; yoksa çalışan sürüm."""
    if surum_bilgisi is None:
        return (sys.version_info[0], sys.version_info[1])
    return (surum_bilgisi[0], surum_bilgisi[1])


def beklenen_sinifi_veya_surum_uyarlamasi(
        senaryo: Senaryo,
        surum_bilgisi: tuple[int, ...] | None = None) -> str:
    """AST senaryosunun beklentisini referans Python sürümüne göre çözer.

    `surum_bilgisi` verilmezse çalışan Python sürümü kullanılır. Sürüme bağlı
    bir senaryo değilse senaryodaki varsayılan beklenti aynen döner.
    """
    surum = _surum_ikilisi(surum_bilgisi)
    if senaryo.ad in _PEP695_SENARYOLARI:
        # 3.12 öncesinde çevirici PEP 695 sözdizimini derleyemez: AST_ONLY.
        return AST_ONLY if surum < (3, 12) else MATCH
    if senaryo.ad == 'dene-yildiz':
        # except* 3.11'de geldi; 3.10'da çevirici sözdizimini tanımaz: AST_ONLY.
        return AST_ONLY if surum < (3, 11) else MATCH
    return senaryo.beklenen_sinif


# ── Tip analizi karşılaştırması (AST/anlambilim differential'ından bağımsız) ──

TIP_MATCH = 'TYPE_MATCH'
TIP_FARK = 'TYPE_DIFFERENCE'
TIP_HATA_FARKI = 'TYPE_ERROR_DIFFERENCE'
TIP_KARSILASTIRILAMAZ = 'TYPE_NOT_COMPARABLE'

TIP_SONUC_SINIFLARI = (
    TIP_MATCH, TIP_FARK, TIP_HATA_FARKI, TIP_KARSILASTIRILAMAZ)


@dataclass(frozen=True)
class TipSenaryo:
    """Tip analizi karşılaştırması için tek bir PARS programı."""

    ad: str
    kaynak: str
    beklenen: str
    calistir: bool = True


@dataclass(frozen=True)
class TipSonuc:
    """PARS tip denetimi ile Python çalışma zamanı referansının sonucu."""

    ad: str
    sinif: str
    tip_hatalari: tuple[str, ...]
    calisma_durumu: str
    ayrinti: str


def tip_degerlendir(senaryo: TipSenaryo) -> TipSonuc:
    """Tip denetimini Python referans davranışıyla karşılaştırır."""
    from pars.cekirdek.tipler import tip_analiz_et_dugum

    try:
        agac = parse_ast(senaryo.kaynak)
    except ParserHatasi:
        return TipSonuc(
            senaryo.ad, TIP_KARSILASTIRILAMAZ, (), 'kosulmadi',
            'AST ayrıştıramadı')
    tip = tip_analiz_et_dugum(agac)
    tip_hatalari = tuple(hata.kategori.value for hata in tip.hatalar)
    if not senaryo.calistir:
        return TipSonuc(
            senaryo.ad, TIP_KARSILASTIRILAMAZ, tip_hatalari, 'kosulmadi',
            'çalışma zamanı koşulmadı')
    python_durumu, python_ayrinti = _python_durumu(senaryo.kaynak)
    if python_durumu == 'sozdizimi_hatasi':
        return TipSonuc(
            senaryo.ad, TIP_KARSILASTIRILAMAZ, tip_hatalari,
            'sozdizimi_hatasi', python_ayrinti)
    calisma, calisma_ayrinti = _calisma_durumu(senaryo.kaynak)
    if tip.basarili and calisma == 'calisti':
        return TipSonuc(senaryo.ad, TIP_MATCH, tip_hatalari, calisma, '')
    if not tip.basarili and calisma == 'calisma_hatasi':
        return TipSonuc(
            senaryo.ad, TIP_HATA_FARKI, tip_hatalari, calisma,
            'ikisi de reddetti (statik/dinamik)')
    if tip.basarili:
        return TipSonuc(
            senaryo.ad, TIP_FARK, tip_hatalari, calisma,
            'tip denetçisi kaçırdı: ' + calisma_ayrinti[:150])
    return TipSonuc(
        senaryo.ad, TIP_FARK, tip_hatalari, calisma,
        'tip denetçisi fazla katı: ' + python_ayrinti[:150])


def tum_tip_sonuclari() -> List[TipSonuc]:
    """Tüm tip senaryolarını tanımlı sırayla değerlendirir."""
    return [tip_degerlendir(senaryo) for senaryo in TIP_SENARYOLARI]


def tip_sayilari(sonuclar: List[TipSonuc]) -> dict[str, int]:
    sayilar = {sinif: 0 for sinif in TIP_SONUC_SINIFLARI}
    for sonuc in sonuclar:
        sayilar[sonuc.sinif] += 1
    return sayilar


def tip_json_rapor(sonuclar: List[TipSonuc]) -> str:
    """Deterministik JSON tip karşılaştırma raporu."""
    veri = {
        'toplam': len(sonuclar),
        'sayilar': tip_sayilari(sonuclar),
        'senaryolar': [
            {
                'ad': sonuc.ad,
                'sinif': sonuc.sinif,
                'tip_hatalari': list(sonuc.tip_hatalari),
                'calisma_durumu': sonuc.calisma_durumu,
                'ayrinti': sonuc.ayrinti,
            }
            for sonuc in sonuclar
        ],
    }
    return json.dumps(veri, ensure_ascii=False, indent=2, sort_keys=True)


TIP_SENARYOLARI: List[TipSenaryo] = [
    TipSenaryo('anotasyon-uyumlu', 'x: tam_sayı = 1\nyaz(x)\n', TIP_MATCH),
    TipSenaryo('anotasyon-uyumsuz', 'x: tam_sayı = "a"\n', TIP_FARK),
    TipSenaryo('tanimsiz-degisken', 'yaz(tanimlanmamis)\n', TIP_FARK),
    TipSenaryo('sifira-bolme', 'x = 1 / 0\n', TIP_FARK),
    TipSenaryo(
        'cagri-arguman',
        'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nf("x")\n', TIP_FARK),
    TipSenaryo(
        'cagri-dogru',
        'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nf(1)\n', TIP_MATCH),
    TipSenaryo(
        'donus-uyumsuz',
        'fonksiyon f() -> tam_sayı:\n    döndür "a"\nyaz(f())\n', TIP_FARK),
    TipSenaryo(
        'eksik-donus', 'fonksiyon f() -> tam_sayı:\n    yaz(1)\n', TIP_FARK),
    TipSenaryo('liste-anotasyon', 'x: liste[tam_sayı] = [1, "a"]\n', TIP_HATA_FARKI),
    TipSenaryo('liste-dogru', 'x: liste[tam_sayı] = [1, 2]\n', TIP_FARK),
    TipSenaryo('ikili-islem', 'x = "a" - 1\n', TIP_HATA_FARKI),
    TipSenaryo('tanimsiz-fonksiyon', 'f()\n', TIP_FARK),
    TipSenaryo('dongu', 'için x içinde [1, 2]:\n    yaz(x)\n', TIP_MATCH),
    TipSenaryo(
        'dal-birlestirme',
        'eğer doğru:\n    x = 1\ndeğilse:\n    x = "a"\nyaz(x)\n', TIP_MATCH),
    TipSenaryo('kosullu-ifade', 'x = 1 eğer doğru değilse "a"\nyaz(x)\n', TIP_MATCH),
    TipSenaryo(
        'demet-anotasyon', 't: demet[tam_sayı, metin] = (1, "a")\n', TIP_MATCH),
    TipSenaryo('demet-yanlis', 't: demet[tam_sayı] = (1, 2)\n', TIP_FARK),
    TipSenaryo(
        'sinif-metot',
        'sınıf A:\n    fonksiyon f(self) -> tam_sayı:\n        döndür 1\n'
        'a = A()\nyaz(a.f())\n', TIP_MATCH),
    TipSenaryo('girdial', 'x = girdial()\n', TIP_KARSILASTIRILAMAZ, calistir=False),
    TipSenaryo(
        'sozluk-anotasyon', 'd: sözlük[metin, tam_sayı] = {"a": 1}\n', TIP_MATCH),
    TipSenaryo('f-dize', 'isim = "M"\nyaz(f"x {isim}")\n', TIP_MATCH),
]


def beklenen_tip_sinifi_veya_surum_uyarlamasi(
        senaryo: TipSenaryo,
        surum_bilgisi: tuple[int, ...] | None = None) -> str:
    """Tip senaryosunun beklentisini referans Python sürümüne göre çözer.

    `surum_bilgisi` verilmezse çalışan Python sürümü kullanılır. Sürüme bağlı
    bir senaryo değilse senaryodaki varsayılan beklenti aynen döner.
    """
    surum = _surum_ikilisi(surum_bilgisi)
    if senaryo.ad == 'liste-anotasyon':
        # PEP 649: 3.14+ anotasyonları erteler; liste[T] çalışma zamanında
        # hata vermez, bu yüzden HATA_FARKI yerine FARK gözlenir.
        return TIP_FARK if surum >= (3, 14) else TIP_HATA_FARKI
    if senaryo.ad == 'liste-dogru':
        # PEP 649 sayesinde anotasyon değerlendirilmez ve çalışma başarılı olur.
        return TIP_MATCH if surum >= (3, 14) else TIP_FARK
    return senaryo.beklenen


if __name__ == '__main__':  # pragma: no cover - elle çalıştırma
    print(markdown_rapor(tum_sonuclar()))
