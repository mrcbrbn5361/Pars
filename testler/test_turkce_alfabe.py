"""Türk alfabesinin tokenizer ve çevirici boyunca korunma testleri."""

from pars import cevir
from pars.cekirdek.tokenizer import tokenize

KUCUK_HARFLER = "abcçdefgğhıijklmnoöprsştuüvyz"
BUYUK_HARFLER = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"


def test_turk_alfabesinin_58_bicimi_tokenizer_tarafindan_taninir() -> None:
    """Türk alfabesindeki her küçük ve büyük harf bir tanımlayıcı olmalıdır."""
    assert len(KUCUK_HARFLER) == 29
    assert len(BUYUK_HARFLER) == 29

    for harf in KUCUK_HARFLER + BUYUK_HARFLER:
        assert tokenize(harf) == [("ISIM", harf)]


def test_turkce_harflerden_olusmus_tanimlayicilar_korunur() -> None:
    """Çeviri, Türkçe tanımlayıcıları değiştirmeden Python'a aktarır."""
    kod = "öğrenci_çağrı = 1\nŞİİR = öğrenci_çağrı + 1\nışık = ŞİİR"
    assert cevir(kod) == kod
    compile(cevir(kod), "<pars-turkce-tanimlayici>", "exec")


def test_turkce_i_harfleri_birbirinden_ayri_tanimlayicilardir() -> None:
    """I, İ, ı ve i büyük/küçük harf ayrımı korunarak farklı adlardır."""
    kod = 'I = "I"\nİ = "İ"\nı = "ı"\ni = "i"'
    cevrilmis = cevir(kod)
    assert cevrilmis == kod

    ad_alani: dict[str, object] = {}
    exec(compile(cevrilmis, "<pars-turkce-i>", "exec"), ad_alani)
    assert [ad_alani[ad] for ad in ("I", "İ", "ı", "i")] == ["I", "İ", "ı", "i"]



def test_ayrisik_unicode_turkce_anahtar_sozcuk_nfc_ile_cozulur() -> None:
    """NFD biçimindeki Türkçe anahtar sözcükler NFC eşlemesiyle tanınır."""
    import unicodedata

    anahtar = unicodedata.normalize("NFD", "eğer")
    kod = f"{anahtar} doğru:\n    sonuc = 1"
    cevrilmis = cevir(kod)
    assert cevrilmis == "if True:\n    sonuc = 1"
    compile(cevrilmis, "<pars-nfc-keyword>", "exec")


def test_ayrisik_turkce_tanimlayici_tek_token_olarak_korunur() -> None:
    """Birleşik işaretli NFD tanımlayıcı tokenizer tarafından bölünmez."""
    import unicodedata

    ad = unicodedata.normalize("NFD", "çağrı")
    assert tokenize(ad) == [("ISIM", ad)]
    kod = f"{ad} = 42"
    assert cevir(kod) == kod
    compile(kod, "<pars-nfd-name>", "exec")
