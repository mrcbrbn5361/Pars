"""Aşama 7.2: varyans (kovaryant / kontravaryant / invariant) testleri."""

from pars.cekirdek.sozdizimi import parse_ast
from pars.cekirdek.tipler import tip_analiz_et

TABAN = '''\
sınıf Hayvan:
    geç

sınıf Kedi(Hayvan):
    geç

sınıf Uretici[+T]:
    fonksiyon __init__(self, değer: T):
        self.değer = değer

sınıf Tuketici[-T]:
    fonksiyon __init__(self, değer: T):
        self.değer = değer

sınıf Kutu[T]:
    fonksiyon __init__(self, değer: T):
        self.değer = değer
'''


def test_kovaryant_kabul():
    assert tip_analiz_et(TABAN + 'x: Uretici[Hayvan] = Uretici(Kedi())\n').basarili


def test_kovaryant_red():
    assert not tip_analiz_et(TABAN + 'x: Uretici[Kedi] = Uretici(Hayvan())\n').basarili


def test_kontravaryant_kabul():
    assert tip_analiz_et(TABAN + 'x: Tuketici[Kedi] = Tuketici(Hayvan())\n').basarili


def test_kontravaryant_red():
    assert not tip_analiz_et(TABAN + 'x: Tuketici[Hayvan] = Tuketici(Kedi())\n').basarili


def test_invariant_ayni_tur():
    assert tip_analiz_et(TABAN + 'x: Kutu[Hayvan] = Kutu(Hayvan())\n').basarili


def test_invariant_alt_tur_red():
    assert not tip_analiz_et(TABAN + 'x: Kutu[Hayvan] = Kutu(Kedi())\n').basarili


def test_ic_ice_generic_varyans():
    kod = TABAN + 'x: Uretici[Kutu[Hayvan]] = Uretici(Kutu(Hayvan()))\n'
    assert tip_analiz_et(kod).basarili


def test_varyans_isaretleri_parserda():
    f = parse_ast('fonksiyon f[+T, -U, V](x: T) -> T:\n    döndür x\n').deyimler[0]
    assert [p.varyans for p in f.tip_parametreleri] == [
        'kovaryant', 'kontravaryant', 'değişmez']


def test_varyans_kaydi_hiyerarside():
    from pars.cekirdek.tipler import SinifHiyerarsisi
    hiyerarsi = SinifHiyerarsisi()
    hiyerarsi.varyans_ekle('Uretici', ('kovaryant',))
    assert hiyerarsi.varyanslar['Uretici'] == ('kovaryant',)


def test_varsayilan_varyans_invariant():
    kutu = parse_ast('sınıf K[T]:\n    geç\n').deyimler[0]
    assert kutu.tip_parametreleri[0].varyans == 'değişmez'
