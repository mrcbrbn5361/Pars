# -*- coding: utf-8 -*-
"""Python 3.10–3.15 uyumluluk ve Türkçe dil testleri.

PARS çalışma zamanı Python 3.10–3.15 aralığını hedefler (bkz.
``pyproject.toml`` içindeki ``requires-python``). Bu dosya:

* sürüm aralığı ile paket gereksinimini denetler,
* sürüme bağlı PEP biçimlerini (654, 695, 750, 758, 810) çeviri/AST
  katmanında her Python sürümünde, çalışma zamanında ise yalnızca ilgili
  PEP'i destekleyen yorumlayıcıda sınar,
* Türkçe harf dönüşümleri, Unicode normalizasyonu, kimlik doğrulama,
  anahtar kelime çevirisi, dosya adı/yorum ve hata mesajlarını doğrular.

Tüm testler çevrimdışıdır ve deterministiktir.
"""

import sys
from pathlib import Path

import pytest

from pars.cekirdek import turkce as cekirdek_turkce
from pars.cekirdek.ceviri import cevir
from pars.cekirdek.sozdizimi import (
    ParserHatasi,
    TemplateString,
    TypeAlias,
    parse_ast,
)
from pars.cekirdek.yurutucu import calistir
from pars.cli.komutlar import _denetle

PROJE_KOKU = Path(__file__).resolve().parents[1]


# ── Sürüm aralığı ────────────────────────────────────────────────────────


def test_python_surum_araligi():
    """Çalışma zamanı Python 3.10–3.15 aralığında olmalı."""
    surum = sys.version_info
    assert surum.major == 3
    assert 10 <= surum.minor <= 15

    pyproject = (PROJE_KOKU / "pyproject.toml").read_text(encoding="utf-8")
    assert 'requires-python = ">=3.10"' in pyproject


# ── PEP 654: Exception Groups (Python 3.11+) ─────────────────────────────


def test_pep654_haric_yildiz_cevirisi():
    kaynak = (
        "dene:\n"
        '    yükselt DeğerHatası("patladı")\n'
        "hariç* DeğerHatası olarak h:\n"
        "    yaz(h)\n"
    )
    cevrilmis = cevir(kaynak)
    assert "try:" in cevrilmis
    assert 'raise ValueError("patladı")' in cevrilmis
    assert "except* ValueError as h:" in cevrilmis


def test_pep654_haric_yildiz_ast_alanlari():
    agac = parse_ast("dene:\n    yaz(1)\nhariç* Hata:\n    yaz(2)\n")
    isleyici = agac.deyimler[0].isleyiciler[0]
    assert isleyici.yildizli is True
    assert isleyici.ad is None

    normal = parse_ast("dene:\n    yaz(1)\nhariç Hata:\n    yaz(2)\n")
    assert normal.deyimler[0].isleyiciler[0].yildizli is False


@pytest.mark.skipif(
    sys.version_info < (3, 11),
    reason="PEP 654 except* yalnızca Python 3.11+ çalışma zamanında geçerlidir.",
)
def test_pep654_haric_yildiz_calisma_zamani():
    kod = (
        "yakalandi = 0\n"
        "dene:\n"
        '    yükselt DeğerHatası("patladı")\n'
        "hariç* DeğerHatası olarak h:\n"
        "    yakalandi = 1\n"
        '    iddia tip(h).__name__ == "ExceptionGroup"\n'
        "iddia yakalandi == 1\n"
    )
    assert calistir(kod) is True


# ── PEP 695: Type Parameter Syntax (Python 3.12+) ────────────────────────


def test_pep695_fonksiyon_tip_parametresi_cevirisi():
    kaynak = "fonksiyon f[T](x: T) -> T:\n    döndür x\n"
    assert cevir(kaynak) == "def f[T](x: T) -> T:\n    return x\n"
    assert cevir("fonksiyon f(x):\n    döndür x\n") == "def f(x):\n    return x\n"


def test_pep695_tip_takma_adi_ast_dugumu():
    agac = parse_ast("tip Sayi = int\n")
    takma = agac.deyimler[0]
    assert isinstance(takma, TypeAlias)
    assert takma.ad == "Sayi"
    assert takma.deger.ad == "int"
    assert takma.tip_parametreleri == []


@pytest.mark.skipif(
    sys.version_info < (3, 12),
    reason="PEP 695 tip parametreli fonksiyon Python 3.12+ gerektirir.",
)
def test_pep695_tip_parametresi_calisma_zamani():
    kod = (
        "fonksiyon f[T](x: T) -> T:\n"
        "    döndür x\n"
        "iddia f(5) == 5\n"
        'iddia f("metin") == "metin"\n'
    )
    assert calistir(kod) is True


# ── PEP 750: Template Strings (Python 3.14+) ─────────────────────────────


def test_pep750_sablon_dizesi_cevirisi():
    assert cevir('ş"Merhaba {isim}"\n') == 't"Merhaba {isim}"\n'
    assert cevir('Ş"Merhaba {isim}"\n') == 't"Merhaba {isim}"\n'
    # Ş harfi tek başına değişken adı olarak korunmalı.
    assert cevir("ş = 5\n") == "ş = 5\n"


def test_pep750_sablon_dizesi_ast_dugumu():
    agac = parse_ast('x = ş"Merhaba {isim}"\n')
    atama = agac.deyimler[0]
    assert isinstance(atama.deger, TemplateString)
    parcalar = atama.deger.parcalar
    assert parcalar[0].deger == "Merhaba "
    assert parcalar[1].ifade.ad == "isim"


@pytest.mark.skipif(
    sys.version_info < (3, 14),
    reason="PEP 750 şablon dizeleri Python 3.14+ çalışma zamanında geçerlidir.",
)
def test_pep750_sablon_dizesi_calisma_zamani():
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
    reason="PEP 750 öncesi t\"...\" sözdizimi çalışma zamanında geçersizdir.",
)
def test_pep750_sozdizimi_3_14_oncesi_gecersiz():
    with pytest.raises(SyntaxError):
        compile(
            cevir('isim = "x"\nsablon = ş"Merhaba {isim}"\n'),
            "<pars>",
            "exec",
        )


# ── PEP 758: Parantezsiz çoklu hariç (Python 3.14+) ──────────────────────


def test_pep758_haric_virgullu_cevirisi():
    parantezsiz = (
        "dene:\n"
        '    yükselt DeğerHatası("x")\n'
        "hariç DeğerHatası, SıfıraBölmeHatası:\n"
        '    yaz("yakalandı")\n'
    )
    cevrilmis = cevir(parantezsiz)
    assert "except ValueError, ZeroDivisionError:" in cevrilmis

    parantezli = (
        "dene:\n"
        '    yükselt DeğerHatası("x")\n'
        "hariç (DeğerHatası, SıfıraBölmeHatası):\n"
        '    yaz("yakalandı")\n'
    )
    assert "except (ValueError, ZeroDivisionError):" in cevir(parantezli)


def test_pep758_parantezli_bicim_calisma_zamani():
    kod = (
        "sonuc = 0\n"
        "dene:\n"
        '    yükselt DeğerHatası("x")\n'
        "hariç (DeğerHatası, SıfıraBölmeHatası):\n"
        "    sonuc = 1\n"
        "iddia sonuc == 1\n"
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info < (3, 14),
    reason="PEP 758 parantezsiz çoklu hariç Python 3.14+ gerektirir.",
)
def test_pep758_haric_virgullu_calisma_zamani():
    kod = (
        "sonuc = 0\n"
        "dene:\n"
        '    yükselt DeğerHatası("x")\n'
        "hariç DeğerHatası, SıfıraBölmeHatası:\n"
        "    sonuc = 1\n"
        "iddia sonuc == 1\n"
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info >= (3, 14),
    reason="PEP 758 öncesi parantezsiz çoklu hariç sözdizimi geçersizdir.",
)
def test_pep758_haric_virgullu_3_14_oncesi_gecersiz():
    parantezsiz = (
        "dene:\n"
        "    geç\n"
        "hariç DeğerHatası, SıfıraBölmeHatası:\n"
        "    geç\n"
    )
    with pytest.raises(SyntaxError):
        compile(cevir(parantezsiz), "<pars>", "exec")


def test_pep758_parser_hariç_virgullu_henuz_ayristirilamaz():
    # Çeviri katmanı parantezsiz biçimi destekler; gölge AST ayrıştırıcısı
    # bu biçimi henüz kabul etmez (bilinen boşluk).
    with pytest.raises(ParserHatasi):
        parse_ast(
            "dene:\n"
            "    geç\n"
            "hariç DeğerHatası, SıfıraBölmeHatası:\n"
            "    geç\n"
        )


# ── PEP 810: Tembel içe aktarma (Python 3.15+) ───────────────────────────


def test_pep810_tembel_ice_aktar_cevirisi():
    assert cevir("tembel içe_aktar matematik\n") == "lazy import matematik\n"
    assert cevir("tembel ice_aktar matematik\n") == "lazy import matematik\n"
    # Tembel sözcüğü değişken olarak kullanıldığında korunmalı.
    assert cevir("tembel = 10\n") == "tembel = 10\n"
    assert cevir("tembel + 1\n") == "tembel + 1\n"


def test_pep810_tembel_degiskeni_calisma_zamaninda_korunur():
    kod = (
        "tembel = 10\n"
        "iddia tembel == 10\n"
        "tembel = tembel + 5\n"
        "iddia tembel == 15\n"
    )
    assert calistir(kod) is True


@pytest.mark.skipif(
    sys.version_info < (3, 15),
    reason="PEP 810 tembel içe aktarma Python 3.15+ gerektirir.",
)
def test_pep810_tembel_ice_aktar_calisma_zamani():
    kod = (
        "tembel içe_aktar matematik\n"
        "iddia matematik.asal_mi(7) == doğru\n"
    )
    assert calistir(kod) is True


# ── Türkçe harf, Unicode ve kimlik doğrulama ─────────────────────────────


def test_turkce_harf_donusumleri():
    assert cekirdek_turkce.kucuk_harf("İSTANBUL") == "istanbul"
    assert cekirdek_turkce.buyuk_harf("ışık") == "IŞIK"
    # Türkçe büyük İ tek kod noktasıdır; 8 harfli İSTANBUL 8 karakterdir.
    assert len("İSTANBUL") == 8


def test_turkce_alfabe_kumesi():
    assert len(cekirdek_turkce.HARFLER) == 58
    assert len(cekirdek_turkce.KUCUK_HARFLER) == 29
    assert len(cekirdek_turkce.BUYUK_HARFLER) == 29
    assert set("çğıöşü") <= set(cekirdek_turkce.HARFLER)
    assert not (set("qwx") & set(cekirdek_turkce.HARFLER))


def test_turkce_unicode_normalizasyonu():
    noktali_i = "I\u0307stanbul"
    birlesik_i = "\u0130stanbul"
    assert cekirdek_turkce.nfc(noktali_i) == birlesik_i
    assert cekirdek_turkce.nfd(birlesik_i) == noktali_i


def test_turkce_kimlik_dogrulama():
    assert cekirdek_turkce.kimlik_dogrula("değişken") is True
    assert cekirdek_turkce.kimlik_dogrula("değişken-ad") is False
    assert cekirdek_turkce.kimlik_dogrula("1değişken") is False


# ── Türkçe sözdizimi, çalışma zamanı ve hata mesajları ───────────────────


def test_turkce_anahtar_kelime_cevirisi():
    assert cevir('eğer doğru:\n    yaz("evet")\n') == 'if True:\n    yaz("evet")\n'
    assert cevir("# Türkçe yorum\nx = 1\n") == "# Türkçe yorum\nx = 1\n"


def test_turkce_degisken_ve_fonksiyon_calisma_zamani():
    kod = (
        "fonksiyon selamla(isim):\n"
        '    döndür f"Merhaba {isim}!"\n'
        'iddia selamla("Dünya") == "Merhaba Dünya!"\n'
    )
    assert calistir(kod) is True


def test_turkce_dosya_adi_ve_denetim(tmp_path, capsys):
    dosya = tmp_path / "Türkçe_deneme.pars"
    dosya.write_text(
        "# Türkçe yorum\n"
        "fonksiyon kare(x):\n"
        "    döndür x * x\n"
        "sonuç = kare(4)\n"
        "iddia sonuç == 16\n",
        encoding="utf-8",
        newline="\n",
    )
    assert _denetle(str(dosya)) == 0
    yakalanan = capsys.readouterr()
    assert "0 hata" in (yakalanan.out + yakalanan.err)


def test_turkce_hata_mesaji(capsys):
    assert calistir("x = 1 / 0\n") is False
    yakalanan = capsys.readouterr()
    cikti = yakalanan.out + yakalanan.err
    assert "Sıfıra Bölme Hatası" in cikti
    assert "İpucu:" in cikti


def test_capraz_platform_satir_sonu(tmp_path):
    dosya = tmp_path / "satir_sonu.pars"
    dosya.write_text("x = 1\ny = 2\n", encoding="utf-8", newline="\n")
    assert dosya.read_bytes() == b"x = 1\ny = 2\n"
