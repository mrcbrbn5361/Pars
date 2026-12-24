"""
PARS Türkçe Standart Kütüphane Modülü
-------------------------------------
``pars.cekirdek.turkce`` yardımcılarını Türkçe standart kütüphane
arayüzüyle sunar: Türkçe harf dönüşümleri, Türk alfabesi, tanımlayıcı
doğrulaması ve Unicode normalizasyon yardımcıları.
"""

from pars.cekirdek import turkce as _cekirdek

kucuk_harf = _cekirdek.kucuk_harf
buyuk_harf = _cekirdek.buyuk_harf
baslik = _cekirdek.baslik_harf
kimlik_dogrula = _cekirdek.kimlik_dogrula
python_kimlik_dogrula = _cekirdek.python_kimlik_dogrula
nfc_olmayanlar = _cekirdek.nfc_olmayanlar
normalizasyon_cekismeleri = _cekirdek.normalizasyon_cekismeleri

# Türkçe karakterli takma adlar
küçük_harf = _cekirdek.kucuk_harf
büyük_harf = _cekirdek.buyuk_harf
başlık = _cekirdek.baslik_harf

# Python adlı köprü takma adları.
# ``METOT_ESLEME`` noktalı çağrılarda ``küçük_harf`` → ``lower`` ve
# ``büyük_harf`` → ``upper`` olarak çevirir (metin metotları için). Bu
# modül üzerinden yapılan noktalı çağrıların (``türkçe.küçük_harf(...)``)
# çeviri sonrası doğru Türkçe duyarlı fonksiyona düşmesi için bu Python
# adlarıyla takma ad verilir.
lower = kucuk_harf
upper = buyuk_harf


def harfler() -> str:
    """Türk alfabesinin 58 harfini (29 küçük + 29 büyük) döndürür."""
    return _cekirdek.HARFLER


def kucuk_harfler() -> str:
    """Türk alfabesinin 29 küçük harfini döndürür."""
    return _cekirdek.KUCUK_HARFLER


def buyuk_harfler() -> str:
    """Türk alfabesinin 29 büyük harfini döndürür."""
    return _cekirdek.BUYUK_HARFLER


__all__ = [
    'kucuk_harf',
    'buyuk_harf',
    'baslik',
    'küçük_harf',
    'büyük_harf',
    'başlık',
    'lower',
    'upper',
    'harfler',
    'kucuk_harfler',
    'buyuk_harfler',
    'kimlik_dogrula',
    'python_kimlik_dogrula',
    'nfc_olmayanlar',
    'normalizasyon_cekismeleri',
]
