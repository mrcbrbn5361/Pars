"""
PARS Türkçe Alfabe ve Unicode Yardımcıları
------------------------------------------
Türkçe büyük/küçük harf dönüşümleri, tanımlayıcı doğrulaması ve
Unicode normalizasyon (NFC/NFD) yardımcıları.

Bu modül yalnızca standart kütüphaneyi kullanır ve döngüsel içe aktarma
oluşturmaz.
"""

import unicodedata
from typing import Dict, Iterable, List

# Türk alfabesinin 29 küçük ve 29 büyük harfi.
KUCUK_HARFLER = 'abcçdefgğhıijklmnoöprsştuüvyz'
BUYUK_HARFLER = 'ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ'
HARFLER = KUCUK_HARFLER + BUYUK_HARFLER

_ASCII_HARFLER = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
_ASCII_RAKAMLAR = '0123456789'

# PARS çekirdek tanımlayıcı kümesi (Türkçe 29 harf + ASCII harfler + _).
_ILK_KARAKTERLER = frozenset(
    _ASCII_HARFLER + KUCUK_HARFLER + BUYUK_HARFLER + '_'
)
_DEVAM_KARAKTERLERI = frozenset(_ILK_KARAKTERLER | set(_ASCII_RAKAMLAR))

_KUCUK_TABLO = {ord('I'): 'ı', ord('İ'): 'i'}
_BUYUK_TABLO = {ord('i'): 'İ', ord('ı'): 'I'}


def kucuk_harf(metin: str) -> str:
    """Türkçe kurallarına göre küçük harfe çevirir.

    'I' → 'ı', 'İ' → 'i' dönüşümü birleşik nokta (U+0307) oluşturmaz.
    Diğer karakterlerde Python ``str.lower()`` davranışı korunur.
    """
    return metin.translate(_KUCUK_TABLO).lower()


def buyuk_harf(metin: str) -> str:
    """Türkçe kurallarına göre büyük harfe çevirir.

    'i' → 'İ', 'ı' → 'I' dönüşümü yapılır; diğer karakterlerde Python
    ``str.upper()`` davranışı korunur.
    """
    return metin.translate(_BUYUK_TABLO).upper()


def baslik_harf(metin: str) -> str:
    """Sözcük başlarını Türkçe büyük, kalan harfleri Türkçe küçük yapar.

    Alfabetik olmayan her karakter sözcük sınırı kabul edilir.
    Örn. ``"istanbul ışık"`` → ``"İstanbul Işık"``.
    """
    parcalar: List[str] = []
    kelime_basi = True
    for karakter in metin:
        if karakter.isalpha():
            if kelime_basi:
                parcalar.append(buyuk_harf(karakter))
                kelime_basi = False
            else:
                parcalar.append(kucuk_harf(karakter))
        else:
            parcalar.append(karakter)
            kelime_basi = True
    return ''.join(parcalar)


def kimlik_dogrula(ad: str) -> bool:
    """PARS çekirdek tanımlayıcı standardına uygunluğu doğrular.

    - Boş olamaz.
    - İlk karakter ASCII harf (a-zA-Z), Türkçe 29 harf (küçük/büyük)
      veya ``_`` olmalıdır.
    - Devam karakterleri aynı küme ile ASCII rakamlarından (0-9) oluşur.

    Birleşik işaretler, boşluk, tire, nokta ve ASCII dışı rakamlar kabul
    edilmez. NOT: Anahtar kelime denetimi bu fonksiyonun işi DEĞİLDİR.
    """
    if not isinstance(ad, str) or not ad:
        return False
    if ad[0] not in _ILK_KARAKTERLER:
        return False
    return all(karakter in _DEVAM_KARAKTERLERI for karakter in ad[1:])


def python_kimlik_dogrula(ad: str) -> bool:
    """Python uyumluluk katmanı için ``str.isidentifier()`` sonucunu döndürür."""
    return ad.isidentifier()


def nfc(metin: str) -> str:
    """Metni Unicode NFC (birleşik) biçimine dönüştürür."""
    return unicodedata.normalize('NFC', metin)


def nfd(metin: str) -> str:
    """Metni Unicode NFD (ayrıştırılmış) biçimine dönüştürür."""
    return unicodedata.normalize('NFD', metin)


def nfc_olmayanlar(adlar: Iterable[str]) -> List[str]:
    """NFC biçiminde olmayan özgün yazımları girdi sırasıyla döndürür.

    Dönüş listesi tekildir; adların kendisi değiştirilmez.
    """
    gorulen = set()
    sonuc: List[str] = []
    for ad in adlar:
        if nfc(ad) != ad and ad not in gorulen:
            gorulen.add(ad)
            sonuc.append(ad)
    return sonuc


def normalizasyon_cekismeleri(adlar: Iterable[str]) -> Dict[str, List[str]]:
    """Aynı NFC biçimine düşen farklı özgün yazımları gruplar.

    Yalnızca birden fazla FARKLI özgün yazımın aynı NFC biçimine düştüğü
    çakışan gruplar ``{nfc_bicim: sıralı_özgün_yazımlar}`` biçiminde
    döndürülür. Kullanıcı adları değiştirilmez.
    """
    gruplar: Dict[str, List[str]] = {}
    for ad in adlar:
        bicim = nfc(ad)
        grup = gruplar.setdefault(bicim, [])
        if ad not in grup:
            grup.append(ad)

    sonuc: Dict[str, List[str]] = {}
    for bicim, grup in gruplar.items():
        if len(grup) > 1:
            sonuc[bicim] = sorted(grup)
    return sonuc


# Türkçe karakterli takma adlar
küçük_harf = kucuk_harf
büyük_harf = buyuk_harf
başlık_harf = baslik_harf

__all__ = [
    'KUCUK_HARFLER',
    'BUYUK_HARFLER',
    'HARFLER',
    'kucuk_harf',
    'küçük_harf',
    'buyuk_harf',
    'büyük_harf',
    'baslik_harf',
    'başlık_harf',
    'kimlik_dogrula',
    'python_kimlik_dogrula',
    'nfc',
    'nfd',
    'nfc_olmayanlar',
    'normalizasyon_cekismeleri',
]
