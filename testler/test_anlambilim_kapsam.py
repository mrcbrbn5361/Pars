"""Kapsam yönetimi testleri: fonksiyonlar, bloklar, döngüler, closure."""

from pars.cekirdek.anlambilim import analiz_et
from pars.cekirdek.sozdizimi import parse_ast


def _analiz(kod: str):
    return analiz_et(parse_ast(kod))


def _kapsam(sonuc, ad: str):
    for kapsam in sonuc.kapsamlar():
        if kapsam.ad == ad:
            return kapsam
    raise AssertionError(f'kapsam yok: {ad}')


def test_modul_kapsami():
    sonuc = _analiz('x = 1\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.tur == 'modül'
    assert sonuc.kok_kapsam.ara('x') is not None


def test_fonksiyon_kapsami_ve_parametreler():
    sonuc = _analiz('fonksiyon topla(a, b):\n    sonuc = a + b\n    döndür sonuc\n')
    assert sonuc.basarili
    fonksiyon = _kapsam(sonuc, 'topla')
    assert fonksiyon.tur == 'fonksiyon'
    assert fonksiyon.ara('a').tur.value == 'parametre'
    assert fonksiyon.ara('b') is not None
    assert fonksiyon.ara('sonuc') is not None
    assert sonuc.kok_kapsam.ara('a') is None


def test_ic_ice_fonksiyon_kapsami():
    kod = 'fonksiyon dis():\n    fonksiyon ic():\n        döndür 1\n    döndür ic()\n'
    sonuc = _analiz(kod)
    assert sonuc.basarili
    assert _kapsam(sonuc, 'ic').ust.ad == 'dis'


def test_closure_ust_kapsamdan_okur():
    kod = 'fonksiyon dis():\n    x = 1\n    fonksiyon ic():\n        döndür x\n    döndür ic()\n'
    assert _analiz(kod).basarili


def test_bloklar_yeni_kapsam_olmaz():
    sonuc = _analiz('eğer doğru:\n    x = 1\nyaz(x)\n')
    assert sonuc.basarili
    assert [kapsam.ad for kapsam in sonuc.kapsamlar()] == ['<program>']


def test_dongu_degiskeni_sonrasinda_gorunur():
    sonuc = _analiz('için i içinde [1, 2]:\n    yaz(i)\nyaz(i)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('i').tur.value == 'döngü değişkeni'


def test_ayri_fonksiyonlar_izole():
    kod = (
        'fonksiyon f():\n    yerel = 1\n    döndür yerel\n'
        'fonksiyon g():\n    döndür yerel\n'
    )
    sonuc = _analiz(kod)
    assert not sonuc.basarili
    assert 'tanımlanmamış' in str(sonuc.hatalar[0])


def test_ic_ice_donguler():
    assert _analiz('için i içinde [1]:\n    için j içinde [2]:\n        yaz(i + j)\n').basarili


def test_bos_program():
    sonuc = _analiz('')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.semboller == {}
