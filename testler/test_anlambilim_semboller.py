"""Sembol modeli ve yerleşik ad çözümlemesi testleri."""

from pars.cekirdek.anlambilim import Kapsam, Sembol, SembolTuru, yerlesik_adlari
from pars.cekirdek.sozdizimi.ast_dugumleri import Konum

KONUM = Konum(1, 1, 1, 5)


def test_sembol_alanlari():
    sembol = Sembol('x', SembolTuru.DEGISKEN, KONUM)
    assert (sembol.ad, sembol.tur, sembol.konum) == ('x', SembolTuru.DEGISKEN, KONUM)
    assert sembol.kapsam is None
    assert sembol.parametreler == ()


def test_sembol_str():
    assert str(Sembol('f', SembolTuru.FONKSIYON)) == "fonksiyon 'f'"


def test_sembol_turleri():
    assert {tur.value for tur in SembolTuru} == {
        'değişken', 'fonksiyon', 'sınıf', 'tip', 'parametre',
        'döngü değişkeni', 'yerleşik', 'modül'}


def test_kapsam_tanimla_ve_ara():
    kapsam = Kapsam('modül', '<program>')
    sembol = kapsam.tanimla(Sembol('x', SembolTuru.DEGISKEN, KONUM))
    assert kapsam.ara('x') is sembol
    assert sembol.kapsam is kapsam
    assert kapsam.ara('y') is None


def test_kapsam_zincirde_ara():
    ust = Kapsam('modül', '<program>')
    alt = Kapsam('fonksiyon', 'f', ust=ust)
    ust.tanimla(Sembol('x', SembolTuru.DEGISKEN, KONUM))
    assert alt.zincirde_ara('x') is not None
    assert alt.ara('x') is None


def test_kapsam_kok_ve_yol():
    ust = Kapsam('modül', '<program>')
    alt = Kapsam('fonksiyon', 'f', ust=ust)
    assert alt.kok is ust
    assert alt.yol() == '<program> > f'
    assert ust.cocuklar == [alt]


def test_yerlesik_adlari_temel():
    adlar = yerlesik_adlari()
    for ad in ('yaz', 'aralık', 'uzunluk', 'tip', 'matematik', 'Hata', 'print'):
        assert ad in adlar, ad


def test_yerlesik_adlari_sabit():
    assert isinstance(yerlesik_adlari(), frozenset)
