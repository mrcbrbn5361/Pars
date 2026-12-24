# -*- coding: utf-8 -*-
"""Türkçe alfabe, harf dönüşümleri, Unicode kimlik ve dil iddiaları testleri.

Python 3.10+ uyumludur; tüm testler çevrimdışıdır. Yeni Python
sürümlerine ait sözdizimi iddiaları (H4–H8) hem çeviri katmanında her
zaman, hem de çalışma zamanında yalnızca yorumlayıcı ilgili PEP'i
destekliyorsa sınanır.
"""

import sys
import unicodedata

import pytest

from pars.cli.komutlar import _denetle
from pars.cekirdek import turkce as cekirdek_turkce
from pars.cekirdek.anlambilim import analiz_et
from pars.cekirdek.ceviri import cevir
from pars.cekirdek.esleme import METOT_ESLEME, PARS_BUILTINS
from pars.cekirdek.sozdizimi import (
    FStringIfadesi,
    Identifier,
    ParserHatasi,
    TemplateString,
    TupleLiteral,
    TypeAlias,
    parse_ast,
)
from pars.cekirdek.tipler import tip_analiz_et_dugum
from pars.cekirdek.tokenizer import tokenize
from pars.cekirdek.yurutucu import (
    STANDART_MODULLER,
    ad_alani_olustur,
    calistir,
)
from pars.standart import turkce as standart_turkce

NFD_NOKTALI_I = 'I\u0307'
NFD_ISTANBUL = 'I\u0307stanbul'
NFC_ISTANBUL = '\u0130stanbul'
NFD_IZMIR = 'I\u0307zmir'
NFC_IZMIR = '\u0130zmir'


# ── Alfabe ve tokenizer ──────────────────────────────────────────────────

def test_harf_kumeleri_tutarlidir():
    kucukler = cekirdek_turkce.KUCUK_HARFLER
    buyukler = cekirdek_turkce.BUYUK_HARFLER
    harfler = cekirdek_turkce.HARFLER
    assert len(kucukler) == 29
    assert len(buyukler) == 29
    assert len(harfler) == 58
    assert len(set(harfler)) == 58
    assert set(kucukler).isdisjoint(buyukler)
    assert harfler == kucukler + buyukler
    assert set(kucukler) | set(buyukler) == set(harfler)
    for harf in 'qwxQWX':
        assert harf not in harfler
    for kucuk, buyuk in zip(kucukler, buyukler):
        assert cekirdek_turkce.buyuk_harf(kucuk) == buyuk
        assert cekirdek_turkce.kucuk_harf(buyuk) == kucuk


@pytest.mark.parametrize('harf', list(cekirdek_turkce.HARFLER))
def test_her_harf_tek_basina_isim_tokeni(harf):
    assert tokenize(harf) == [('ISIM', harf)]


def test_tum_harfler_tek_token_ve_kayipsiz():
    kod = cekirdek_turkce.HARFLER
    tokenlar = tokenize(kod)
    assert tokenlar == [('ISIM', kod)]
    assert ''.join(metin for _, metin in tokenlar) == kod


def test_harflerle_atama_kayipsiz_tokenize_ve_cevirisi():
    kod = '\n'.join(
        f'{harf} = {sira}'
        for sira, harf in enumerate(cekirdek_turkce.HARFLER)
    ) + '\n'
    tokenlar = tokenize(kod)
    assert ''.join(metin for _, metin in tokenlar) == kod
    isimler = [metin for tur, metin in tokenlar if tur == 'ISIM']
    assert len(isimler) == 58
    assert set(isimler) == set(cekirdek_turkce.HARFLER)
    assert cevir(kod) == kod


def test_tokenizer_kayipsiz_karmasik_ornek():
    kod = (
        '# Türkçe yorum: ışık\n'
        'isim = "İstanbul"\n'
        'sablon = ş"Merhaba {isim}"\n'
        'nfd = "I\u0307stanbul"\n'
        'sayi = 0xFF + 3.14e2 + 1_000j\n'
        'metin = """çok\nsatırlı ğüşıöç"""\n'
        'yorum = "# string içinde"\n'
        'birlestir = f"{isim} ışık"\n'
    )
    tokenlar = tokenize(kod)
    assert ''.join(metin for _, metin in tokenlar) == kod
    turler = {tur for tur, _metin in tokenlar}
    assert turler == {'ISIM', 'STR', 'YORUM', 'DIGER'}


def test_nfd_istanbul_tokenize_ceviri_ast_ve_calisma():
    kod = f'{NFD_ISTANBUL} = 1\n'
    tokenlar = tokenize(kod)
    assert tokenlar[0] == ('ISIM', NFD_ISTANBUL)
    assert ''.join(metin for _, metin in tokenlar) == kod
    cevrilmis = cevir(kod)
    assert cevrilmis == kod
    agac = parse_ast(kod)
    atama = agac.deyimler[0]
    assert atama.hedef.ad == NFD_ISTANBUL
    assert atama.deger.deger == 1
    assert calistir(
        f'{NFD_ISTANBUL} = 1\niddia {NFD_ISTANBUL} == 1\n'
    ) is True


def test_nfd_ve_nfc_ayni_degisken_calisma_zamaninda():
    # Python tanımlayıcıları NFKC ile normalize eder; NFD ve NFC yazımlar
    # aynı değişkene bağlanır.
    assert unicodedata.normalize('NFC', NFD_ISTANBUL) == NFC_ISTANBUL
    kod = (
        f'{NFC_ISTANBUL} = 1\n'
        f'{NFD_ISTANBUL} = 2\n'
        f'iddia {NFC_ISTANBUL} == 2\n'
        f'iddia {NFD_ISTANBUL} == 2\n'
    )
    assert calistir(kod) is True


# ── Türkçe harf dönüşümleri ──────────────────────────────────────────────

def test_kucuk_harf_turkce_kurallari():
    assert cekirdek_turkce.kucuk_harf('İ') == 'i'
    sonuc = cekirdek_turkce.kucuk_harf('İ')
    assert '\u0307' not in sonuc
    assert len(sonuc) == 1
    assert cekirdek_turkce.kucuk_harf('I') == 'ı'
    assert cekirdek_turkce.kucuk_harf('İSTANBUL') == 'istanbul'
    assert cekirdek_turkce.kucuk_harf('IŞIK') == 'ışık'
    assert cekirdek_turkce.kucuk_harf('PARS') == 'pars'
    assert cekirdek_turkce.kucuk_harf('') == ''
    assert cekirdek_turkce.kucuk_harf('i') == 'i'
    assert cekirdek_turkce.kucuk_harf('ı') == 'ı'
    # ASCII dışı diğer harflerde Python lower davranışı korunur.
    assert cekirdek_turkce.kucuk_harf('ÄÖÜ') == 'äöü'
    assert cekirdek_turkce.kucuk_harf('ÉCOLE') == 'école'


def test_buyuk_harf_turkce_kurallari():
    assert cekirdek_turkce.buyuk_harf('i') == 'İ'
    assert cekirdek_turkce.buyuk_harf('ı') == 'I'
    assert cekirdek_turkce.buyuk_harf('ışık') == 'IŞIK'
    assert cekirdek_turkce.buyuk_harf('istanbul') == 'İSTANBUL'
    assert cekirdek_turkce.buyuk_harf('pars') == 'PARS'
    assert cekirdek_turkce.buyuk_harf('') == ''
    assert cekirdek_turkce.buyuk_harf('İ') == 'İ'
    assert cekirdek_turkce.buyuk_harf('I') == 'I'
    assert cekirdek_turkce.buyuk_harf('äöü') == 'ÄÖÜ'


def test_baslik_harf_turkce_kurallari():
    assert cekirdek_turkce.baslik_harf('istanbul ışık') == 'İstanbul Işık'
    assert cekirdek_turkce.baslik_harf('merhaba dünya') == 'Merhaba Dünya'
    assert cekirdek_turkce.baslik_harf('') == ''
    assert cekirdek_turkce.baslik_harf('   ') == '   '
    assert cekirdek_turkce.baslik_harf('merhaba-dünya') == 'Merhaba-Dünya'
    assert cekirdek_turkce.baslik_harf('1. sınıf') == '1. Sınıf'
    assert cekirdek_turkce.baslik_harf('(pars)') == '(Pars)'
    assert cekirdek_turkce.baslik_harf('IŞIK') == 'Işık'
    assert cekirdek_turkce.baslik_harf('veri_aktar') == 'Veri_Aktar'


def test_turkce_takma_adlar_ayni_islevi_gosterir():
    assert cekirdek_turkce.küçük_harf is cekirdek_turkce.kucuk_harf
    assert cekirdek_turkce.büyük_harf is cekirdek_turkce.buyuk_harf
    assert cekirdek_turkce.başlık_harf is cekirdek_turkce.baslik_harf
    assert cekirdek_turkce.küçük_harf('İSTANBUL') == 'istanbul'
    assert cekirdek_turkce.büyük_harf('ışık') == 'IŞIK'
    assert cekirdek_turkce.başlık_harf('istanbul ışık') == 'İstanbul Işık'


# ── Kimlik doğrulama ─────────────────────────────────────────────────────

@pytest.mark.parametrize('ad', [
    'değişken', '_gizli', '_', 'a1', 'İstanbul', 'ı', 'A_Z9', 'foo_bar',
    'ğ', 'Ş', '__x__', 'eğer', 'sınıf', 'türkçe',
])
def test_kimlik_dogrula_gecerli(ad):
    assert cekirdek_turkce.kimlik_dogrula(ad) is True


@pytest.mark.parametrize('ad', [
    '', '1abc', '123', '\u0307abc', 'a\u0307b', NFD_ISTANBUL,
    'a b', ' a', 'a ', 'a-b', 'a.b', 'a١', 'a²', 'a/b', 'a+b',
    'a\tb', 'a\nb', 'ç-ğ', 'İ\u0307',
])
def test_kimlik_dogrula_gecersiz(ad):
    assert cekirdek_turkce.kimlik_dogrula(ad) is False


def test_kimlik_dogrula_str_olmayan_girdi():
    assert cekirdek_turkce.kimlik_dogrula(None) is False
    assert cekirdek_turkce.kimlik_dogrula(123) is False
    assert cekirdek_turkce.kimlik_dogrula(['a']) is False


@pytest.mark.parametrize('ad', [
    'İstanbul', NFD_ISTANBUL, 'değişken', '_x1', 'eğer', 'π', 'a\u0307b',
])
def test_python_kimlik_dogrula_python_kurallari(ad):
    assert cekirdek_turkce.python_kimlik_dogrula(ad) is True
    assert ad.isidentifier() is True


@pytest.mark.parametrize('ad', ['', '1abc', 'a-b', 'a b', 'a.b'])
def test_python_kimlik_dogrula_gecersiz(ad):
    assert cekirdek_turkce.python_kimlik_dogrula(ad) is False
    assert ad.isidentifier() is False


def test_nfd_kimlik_celiskisi_cekirdek_ve_python_katmani():
    assert cekirdek_turkce.kimlik_dogrula(NFD_ISTANBUL) is False
    assert cekirdek_turkce.python_kimlik_dogrula(NFD_ISTANBUL) is True
    assert cekirdek_turkce.kimlik_dogrula(NFC_ISTANBUL) is True
    assert cekirdek_turkce.python_kimlik_dogrula(NFC_ISTANBUL) is True


# ── Unicode normalizasyon ────────────────────────────────────────────────

def test_nfc_nfd_donusumu():
    assert cekirdek_turkce.nfd(NFC_ISTANBUL) == NFD_ISTANBUL
    assert cekirdek_turkce.nfc(NFD_ISTANBUL) == NFC_ISTANBUL
    assert cekirdek_turkce.nfc(NFD_NOKTALI_I) == '\u0130'
    assert cekirdek_turkce.nfd(cekirdek_turkce.nfc('ğüşıöçİ')) == \
        cekirdek_turkce.nfd('ğüşıöçİ')
    assert cekirdek_turkce.nfc(cekirdek_turkce.nfd('ğüşıöçİ')) == 'ğüşıöçİ'
    assert cekirdek_turkce.nfc('İstanbul') == 'İstanbul'


def test_nfc_olmayanlar_yalniz_cakisanlar_sirali_tekil_degismez():
    adlar = [
        NFC_ISTANBUL, NFD_ISTANBUL, 'Ankara', NFD_ISTANBUL,
        NFD_IZMIR, 'ğ', 'g\u0306',
    ]
    kopya = list(adlar)
    sonuc = cekirdek_turkce.nfc_olmayanlar(adlar)
    assert sonuc == [NFD_ISTANBUL, NFD_IZMIR, 'g\u0306']
    assert adlar == kopya
    assert cekirdek_turkce.nfc_olmayanlar([]) == []
    assert cekirdek_turkce.nfc_olmayanlar(
        [NFC_ISTANBUL, 'Ankara', 'ğ']
    ) == []
    assert cekirdek_turkce.nfc_olmayanlar(
        iter([NFD_ISTANBUL, NFD_ISTANBUL])
    ) == [NFD_ISTANBUL]


def test_normalizasyon_cekismeleri_yalniz_cakisan_gruplar():
    adlar = [
        NFD_ISTANBUL, NFC_ISTANBUL, 'Ankara', NFD_ISTANBUL,
        NFD_IZMIR, NFC_IZMIR, 'ğ', 'g\u0306', '\u00e9', 'e\u0301', 'abc',
    ]
    kopya = list(adlar)
    sonuc = cekirdek_turkce.normalizasyon_cekismeleri(adlar)
    assert set(sonuc) == {NFC_ISTANBUL, NFC_IZMIR, 'ğ', '\u00e9'}
    assert sonuc[NFC_ISTANBUL] == sorted([NFD_ISTANBUL, NFC_ISTANBUL])
    assert sonuc[NFC_ISTANBUL] == [NFD_ISTANBUL, NFC_ISTANBUL]
    assert sonuc[NFC_IZMIR] == [NFD_IZMIR, NFC_IZMIR]
    assert sonuc['ğ'] == ['g\u0306', 'ğ']
    assert sonuc['\u00e9'] == ['e\u0301', '\u00e9']
    assert all(len(grup) == 2 for grup in sonuc.values())
    assert adlar == kopya
    assert cekirdek_turkce.normalizasyon_cekismeleri([]) == {}
    assert cekirdek_turkce.normalizasyon_cekismeleri(['abc', 'abc']) == {}
    assert cekirdek_turkce.normalizasyon_cekismeleri(
        ['Ankara', 'İstanbul']
    ) == {}


# ── pars.standart.turkce arayüzü ve kaydı ────────────────────────────────

def test_standart_turkce_arayuzu():
    assert standart_turkce.kucuk_harf is cekirdek_turkce.kucuk_harf
    assert standart_turkce.buyuk_harf is cekirdek_turkce.buyuk_harf
    assert standart_turkce.baslik is cekirdek_turkce.baslik_harf
    assert standart_turkce.küçük_harf is cekirdek_turkce.kucuk_harf
    assert standart_turkce.büyük_harf is cekirdek_turkce.buyuk_harf
    assert standart_turkce.başlık is cekirdek_turkce.baslik_harf
    assert standart_turkce.lower is cekirdek_turkce.kucuk_harf
    assert standart_turkce.upper is cekirdek_turkce.buyuk_harf
    assert standart_turkce.kimlik_dogrula is cekirdek_turkce.kimlik_dogrula
    assert standart_turkce.python_kimlik_dogrula is (
        cekirdek_turkce.python_kimlik_dogrula
    )
    assert standart_turkce.nfc_olmayanlar is cekirdek_turkce.nfc_olmayanlar
    assert standart_turkce.normalizasyon_cekismeleri is (
        cekirdek_turkce.normalizasyon_cekismeleri
    )
    assert standart_turkce.harfler() == cekirdek_turkce.HARFLER
    assert standart_turkce.kucuk_harfler() == (
        cekirdek_turkce.KUCUK_HARFLER
    )
    assert standart_turkce.buyuk_harfler() == (
        cekirdek_turkce.BUYUK_HARFLER
    )
    assert len(standart_turkce.harfler()) == 58
    for ad in standart_turkce.__all__:
        assert hasattr(standart_turkce, ad), ad
    assert standart_turkce.küçük_harf('İSTANBUL') == 'istanbul'
    assert standart_turkce.büyük_harf('ışık') == 'IŞIK'
    assert standart_turkce.başlık('istanbul ışık') == 'İstanbul Işık'
    assert standart_turkce.lower('I') == 'ı'
    assert standart_turkce.upper('i') == 'İ'


def test_standart_modul_kaydi_turkce():
    import pars.standart as standart

    assert len(STANDART_MODULLER) == 35
    assert len(standart.__all__) == 35
    assert ('türkçe', 'turkce', 'pars.standart.turkce') in STANDART_MODULLER
    kayitli = {
        yol.rsplit('.', 1)[-1] for _tr, _ascii, yol in STANDART_MODULLER
    }
    assert kayitli == set(standart.__all__)
    assert {'türkçe', 'turkce'} <= {
        ad for tr_ad, ascii_ad, _yol in STANDART_MODULLER
        for ad in (tr_ad, ascii_ad)
    }


def test_ad_alani_turkce_modulunu_kaydeder():
    alan = ad_alani_olustur('<test>')
    assert alan['türkçe'] is standart_turkce
    assert alan['turkce'] is standart_turkce
    assert sys.modules.get('türkçe') is standart_turkce
    assert sys.modules.get('turkce') is standart_turkce


def test_pars_builtins_ve_metot_esleme_turkce_kayitlari():
    assert PARS_BUILTINS['küçük_harf'] is cekirdek_turkce.kucuk_harf
    assert PARS_BUILTINS['kucuk_harf'] is cekirdek_turkce.kucuk_harf
    assert PARS_BUILTINS['büyük_harf'] is cekirdek_turkce.buyuk_harf
    assert PARS_BUILTINS['buyuk_harf'] is cekirdek_turkce.buyuk_harf
    assert PARS_BUILTINS['başlık_harf'] is cekirdek_turkce.baslik_harf
    assert PARS_BUILTINS['baslik_harf'] is cekirdek_turkce.baslik_harf
    assert PARS_BUILTINS['kimlik_doğrula'] is cekirdek_turkce.kimlik_dogrula
    assert PARS_BUILTINS['kimlik_dogrula'] is cekirdek_turkce.kimlik_dogrula
    assert PARS_BUILTINS['python_kimlik_doğrula'] is (
        cekirdek_turkce.python_kimlik_dogrula
    )
    assert PARS_BUILTINS['python_kimlik_dogrula'] is (
        cekirdek_turkce.python_kimlik_dogrula
    )
    assert METOT_ESLEME['büyük_harf'] == 'upper'
    assert METOT_ESLEME['küçük_harf'] == 'lower'
    assert METOT_ESLEME['sil'] == 'remove'
    assert METOT_ESLEME['güncelle'] == 'update'


# ── PARS çalıştırma testleri ─────────────────────────────────────────────

def test_pars_yerlesik_kucuk_harf_ciktisi(capsys):
    assert calistir('yaz(küçük_harf("İSTANBUL"))\n') is True
    assert capsys.readouterr().out.strip() == 'istanbul'


def test_pars_yerlesik_harf_donusumleri_calisma_zamani():
    kod = (
        'iddia küçük_harf("İSTANBUL") == "istanbul"\n'
        'iddia büyük_harf("ışık") == "IŞIK"\n'
        'iddia başlık_harf("istanbul ışık") == "İstanbul Işık"\n'
        'iddia uzunluk(küçük_harf("İ")) == 1\n'
        'iddia küçük_harf("İ") == "i"\n'
        'iddia büyük_harf("i") == "İ"\n'
        'iddia kimlik_doğrula("değişken") == doğru\n'
        'iddia kimlik_doğrula("a b") == yanlış\n'
    )
    assert calistir(kod) is True


def test_pars_turkce_modulu_noktali_cagri_duzeltmesi():
    assert cevir('türkçe.küçük_harf("İSTANBUL")') == (
        'türkçe.lower("İSTANBUL")'
    )
    assert cevir('türkçe.büyük_harf("ışık")') == 'türkçe.upper("ışık")'
    kod = (
        'iddia türkçe.küçük_harf("İSTANBUL") == "istanbul"\n'
        'iddia türkçe.büyük_harf("ışık") == "IŞIK"\n'
        'iddia türkçe.baslik("istanbul ışık") == "İstanbul Işık"\n'
        'iddia türkçe.kucuk_harfler() == "abcçdefgğhıijklmnoöprsştuüvyz"\n'
        'iddia uzunluk(türkçe.harfler()) == 58\n'
        'içe_aktar türkçe\n'
        'iddia türkçe.küçük_harf("İ") == "i"\n'
    )
    assert calistir(kod) is True


def test_pars_string_metodu_python_lower_davranisi():
    assert cevir('"I".küçük_harf()') == '"I".lower()'
    assert cevir('"I".büyük_harf()') == '"I".upper()'
    kod = (
        'iddia "I".küçük_harf() == "i"\n'
        'iddia "ışık".büyük_harf() == "IŞIK"\n'
        'iddia uzunluk("İ".küçük_harf()) == 2\n'
        'iddia "İ".küçük_harf() != "i"\n'
    )
    assert calistir(kod) is True


def test_pars_sil_ve_guncelle_kopru_istisnasi():
    assert cevir('l.sil(1)') == 'l.sil(1)'
    assert cevir("d.güncelle({'b': 2})") == "d.güncelle({'b': 2})"
    kod = (
        'l = [1, 2]\n'
        'l.sil(1)\n'
        'iddia l == [2]\n'
        'd = {"a": 1}\n'
        'd.güncelle({"b": 2})\n'
        'iddia d == {"a": 1, "b": 2}\n'
    )
    assert calistir(kod) is True


def test_pars_kullanici_sinifi_kendi_metodu_oncelikli():
    kod = (
        'sınıf Kutu:\n'
        '    fonksiyon sil(öz, x):\n'
        '        döndür x * 10\n'
        '    fonksiyon güncelle(öz, x):\n'
        '        döndür x + 1\n'
        'k = Kutu()\n'
        'iddia k.sil(3) == 30\n'
        'iddia k.güncelle(4) == 5\n'
        'kutu = Kutu()\n'
        'iddia kutu.sil(0) == 0\n'
    )
    assert calistir(kod) is True


# ── H4: hariç* (PEP 654, Python 3.11+) ──────────────────────────────────

def test_h4_haric_yildiz_cevirisi():
    kaynak = (
        'dene:\n'
        '    yükselt DeğerHatası("patladı")\n'
        'hariç* DeğerHatası olarak h:\n'
        '    yaz(h)\n'
    )
    cevrilmis = cevir(kaynak)
    assert 'raise ValueError("patladı")' in cevrilmis
    assert 'except* ValueError as h:' in cevrilmis
    assert 'try:' in cevrilmis


def test_h4_haric_yildiz_ast_alanlari():
    agac = parse_ast('dene:\n    yaz(1)\nhariç* Hata:\n    yaz(2)\n')
    isleyici = agac.deyimler[0].isleyiciler[0]
    assert isleyici.yildizli is True
    assert isleyici.ad is None
    assert isleyici.istisna is not None
    normal = parse_ast('dene:\n    yaz(1)\nhariç Hata:\n    yaz(2)\n')
    assert normal.deyimler[0].isleyiciler[0].yildizli is False


@pytest.mark.skipif(
    sys.version_info < (3, 11),
    reason='PEP 654 except* yalnızca Python 3.11+ çalışma zamanında geçerlidir.',
)
def test_h4_haric_yildiz_calisma_zamani_3_11():
    kod = (
        'yakalandi = 0\n'
        'dene:\n'
        '    yükselt DeğerHatası("patladı")\n'
        'hariç* DeğerHatası olarak h:\n'
        '    yakalandi = 1\n'
        '    iddia tip(h).__name__ == "ExceptionGroup"\n'
        'iddia yakalandi == 1\n'
    )
    assert calistir(kod) is True


# ── H5: fonksiyon f[T](x: T) -> T (PEP 695, Python 3.12+) ──────────────

def test_h5_fonksiyon_tip_parametresi_cevirisi():
    kaynak = 'fonksiyon f[T](x: T) -> T:\n    döndür x\n'
    assert cevir(kaynak) == 'def f[T](x: T) -> T:\n    return x\n'
    assert cevir('fonksiyon f(x):\n    döndür x\n') == (
        'def f(x):\n    return x\n'
    )


def test_h5_fonksiyon_tip_parametresi_ast_dugumu():
    agac = parse_ast('fonksiyon f[T](x: T) -> T:\n    döndür x\n')
    tanim = agac.deyimler[0]
    assert tanim.ad == 'f'
    assert [parametre.ad for parametre in tanim.tip_parametreleri] == ['T']
    assert tanim.parametreler[0].ad == 'x'
    assert isinstance(tanim.donus_turu, Identifier)
    assert tanim.donus_turu.ad == 'T'


def test_h5_fonksiyon_tip_parametresi_anlambilim_ve_tip_denetimi():
    agac = parse_ast(
        'fonksiyon f[T](x: T) -> T:\n'
        '    döndür x\n'
    )
    assert analiz_et(agac).basarili is True
    assert tip_analiz_et_dugum(agac).basarili is True


@pytest.mark.skipif(
    sys.version_info < (3, 12),
    reason='PEP 695 tip parametreli fonksiyon Python 3.12+ gerektirir.',
)
def test_h5_fonksiyon_tip_parametresi_calisma_zamani_3_12():
    kod = (
        'fonksiyon f[T](x: T) -> T:\n'
        '    döndür x\n'
        'iddia f(5) == 5\n'
        'iddia f("metin") == "metin"\n'
    )
    assert calistir(kod) is True


# ── H6: tip Sayi = int (yalnızca AST ve denetim katmanı) ────────────────

def test_h6_tip_takma_adi_ceviri_katmani_donusturmez():
    kaynak = 'tip Sayi = int\n'
    assert cevir(kaynak) == kaynak
    with pytest.raises(SyntaxError):
        compile(cevir(kaynak), '<pars>', 'exec')


def test_h6_tip_takma_adi_ast_ve_denetim_katmani(tmp_path):
    kaynak = 'tip Sayi = int\n'
    agac = parse_ast(kaynak)
    takma = agac.deyimler[0]
    assert isinstance(takma, TypeAlias)
    assert takma.ad == 'Sayi'
    assert isinstance(takma.deger, Identifier)
    assert takma.deger.ad == 'int'
    assert takma.tip_parametreleri == []
    assert analiz_et(agac).basarili is True
    assert tip_analiz_et_dugum(agac).basarili is True

    dosya = tmp_path / 'tip_takma.pars'
    dosya.write_text(
        'tip Sayi = int\ntip Cift = tuple[tam_sayı, tam_sayı]\nx: Sayi = 5\n',
        encoding='utf-8',
        newline='\n',
    )
    assert _denetle(str(dosya)) == 0


def test_h6_tip_takma_adi_calisma_zamani_destegi_yok():
    # Çalışma zamanı çevirisi bilinçli olarak yoktur: calistir başarısız olur.
    assert calistir('tip Sayi = int\n') is False


# ── H7: ş"Merhaba {isim}" → t"..." (PEP 750, Python 3.14+) ─────────────

def test_h7_sablon_dizesi_cevirisi():
    assert cevir('ş"Merhaba {isim}"\n') == 't"Merhaba {isim}"\n'
    assert cevir('Ş"Merhaba {isim}"\n') == 't"Merhaba {isim}"\n'
    assert cevir('x = ş"a {b} c"\n') == 'x = t"a {b} c"\n'
    assert cevir('ş = 5\n') == 'ş = 5\n'
    assert cevir('ş "Merhaba"\n') == 'ş "Merhaba"\n'
    assert cevir("ş'tek {x}'\n") == "t'tek {x}'\n"


def test_h7_sablon_dizesi_ast_dugumu():
    agac = parse_ast('x = ş"Merhaba {isim}"\n')
    atama = agac.deyimler[0]
    assert isinstance(atama.deger, TemplateString)
    parcalar = atama.deger.parcalar
    assert parcalar[0].deger == 'Merhaba '
    assert isinstance(parcalar[1], FStringIfadesi)
    assert isinstance(parcalar[1].ifade, Identifier)
    assert parcalar[1].ifade.ad == 'isim'


@pytest.mark.skipif(
    sys.version_info < (3, 14),
    reason='PEP 750 şablon dizeleri Python 3.14+ çalışma zamanında geçerlidir.',
)
def test_h7_sablon_dizesi_calisma_zamani_3_14():
    kod = (
        'isim = "Dünya"\n'
        'sablon = ş"Merhaba {isim}"\n'
        'iddia tip(sablon).__name__ == "Template"\n'
        'iddia sablon.strings == ("Merhaba ", "")\n'
        'iddia sablon.interpolations[0].value == "Dünya"\n'
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info >= (3, 14),
    reason='PEP 750 öncesi t"..." sözdizimi çalışma zamanında geçersizdir.',
)
def test_h7_sablon_dizesi_3_14_oncesi_sozdizimi_gecersiz():
    with pytest.raises(SyntaxError):
        compile(cevir('isim = "x"\nsablon = ş"Merhaba {isim}"\n'),
                '<pars>', 'exec')


# ── H8: tembel içe_aktar (PEP 810, Python 3.15+) ────────────────────────

def test_h8_tembel_ice_aktar_cevirisi():
    assert cevir('tembel içe_aktar matematik\n') == (
        'lazy import matematik\n'
    )
    assert cevir('tembel ice_aktar matematik\n') == (
        'lazy import matematik\n'
    )
    assert cevir('tembel = 10\n') == 'tembel = 10\n'
    assert cevir('yaz(tembel)\n') == 'yaz(tembel)\n'
    assert cevir('tembel + 1\n') == 'tembel + 1\n'
    assert cevir('tembel_degil = 1\n') == 'tembel_degil = 1\n'
    assert cevir('tembel içe_aktar x\n') == 'lazy import x\n'


def test_h8_tembel_degiskeni_calisma_zamaninda_korunur():
    kod = (
        'tembel = 10\n'
        'iddia tembel == 10\n'
        'tembel = tembel + 5\n'
        'iddia tembel == 15\n'
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info < (3, 15),
    reason='PEP 810 tembel içe aktarma Python 3.15+ gerektirir.',
)
def test_h8_tembel_ice_aktar_calisma_zamani_3_15():
    kod = (
        'tembel içe_aktar matematik\n'
        'iddia matematik.asal_mi(7) == doğru\n'
    )
    assert calistir(kod) is True


# ── PEP 758: hariç A, B: (Python 3.14+; parantezli biçim her sürümde) ──

def test_pep758_haric_virgullu_cevirisi():
    kaynak = (
        'dene:\n'
        '    yükselt DeğerHatası("x")\n'
        'hariç DeğerHatası, SıfıraBölmeHatası:\n'
        '    yaz("yakalandı")\n'
    )
    assert 'except ValueError, ZeroDivisionError:' in cevir(kaynak)
    parantezli = (
        'dene:\n'
        '    yükselt DeğerHatası("x")\n'
        'hariç (DeğerHatası, SıfıraBölmeHatası):\n'
        '    yaz("yakalandı")\n'
    )
    assert 'except (ValueError, ZeroDivisionError):' in cevir(parantezli)


def test_pep758_parantezli_bicim_ast_ve_calisma_zamani():
    parantezli = (
        'dene:\n'
        '    yükselt DeğerHatası("x")\n'
        'hariç (DeğerHatası, SıfıraBölmeHatası):\n'
        '    yaz("yakalandı")\n'
    )
    agac = parse_ast(parantezli)
    isleyici = agac.deyimler[0].isleyiciler[0]
    assert isinstance(isleyici.istisna, TupleLiteral)
    assert len(isleyici.istisna.ogeler) == 2

    kod = (
        'sonuc = 0\n'
        'dene:\n'
        '    yükselt DeğerHatası("x")\n'
        'hariç (DeğerHatası, SıfıraBölmeHatası):\n'
        '    sonuc = 1\n'
        'iddia sonuc == 1\n'
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info < (3, 14),
    reason='PEP 758 parantezsiz çoklu hariç Python 3.14+ gerektirir.',
)
def test_pep758_haric_virgullu_calisma_zamani_3_14():
    kod = (
        'sonuc = 0\n'
        'dene:\n'
        '    yükselt DeğerHatası("x")\n'
        'hariç DeğerHatası, SıfıraBölmeHatası:\n'
        '    sonuc = 1\n'
        'iddia sonuc == 1\n'
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info >= (3, 14),
    reason='PEP 758 öncesi parantezsiz çoklu hariç sözdizimi geçersizdir.',
)
def test_pep758_haric_virgullu_3_14_oncesi_gecersiz():
    parantezsiz = (
        'dene:\n'
        '    geç\n'
        'hariç DeğerHatası, SıfıraBölmeHatası:\n'
        '    geç\n'
    )
    with pytest.raises(SyntaxError):
        compile(cevir(parantezsiz), '<pars>', 'exec')


def test_parser_hariç_virgullu_sozdizimi_henuz_ayristirilamaz():
    # Çeviri katmanı parantezsiz biçimi destekler; gölge AST ayrıştırıcısı
    # bu biçimi henüz kabul etmez (bilinen boşluk, raporlanmıştır).
    with pytest.raises(ParserHatasi):
        parse_ast(
            'dene:\n'
            '    geç\n'
            'hariç DeğerHatası, SıfıraBölmeHatası:\n'
            '    geç\n'
        )
