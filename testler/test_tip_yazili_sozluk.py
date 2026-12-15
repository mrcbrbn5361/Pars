"""Aşama 7.2: TypedDict total=False, Required/NotRequired, ReadOnly, generic."""

from pars.cekirdek.tipler import tip_analiz_et


def test_total_false_alanlar_istege_bagli():
    kod = ('sınıf K(TypedDict, total=False):\n    ad: metin\n    yas: tam_sayı\n\n'
           'k: K = {"ad": "a"}\n')
    assert tip_analiz_et(kod).basarili


def test_total_false_required_override():
    kod = ('sınıf K(TypedDict, total=False):\n    ad: Required[metin]\n\n'
           'k: K = {}\n')
    assert not tip_analiz_et(kod).basarili


def test_total_true_varsayilan():
    assert not tip_analiz_et('sınıf K(TypedDict):\n    ad: metin\n\nk: K = {}\n').basarili


def test_total_false_kalitim_zorunluluk_korunur():
    kod = ('sınıf Temel(TypedDict):\n    ad: metin\n\n'
           'sınıf Alt(Temel, total=False):\n    yas: tam_sayı\n\n'
           'a: Alt = {"ad": "a"}\n')
    assert tip_analiz_et(kod).basarili


def test_required_ve_notrequired_birlikte():
    kod = ('sınıf K(TypedDict, total=False):\n    a: Required[metin]\n'
           '    b: NotRequired[tam_sayı]\n    c: tam_sayı\n\n'
           'k: K = {"a": "x"}\n')
    assert tip_analiz_et(kod).basarili


def test_readonly_yazma_hatasi():
    kod = ('sınıf K(TypedDict):\n    ad: ReadOnly[metin]\n\n'
           'k: K = {"ad": "a"}\nk["ad"] = "b"\n')
    sonuc = tip_analiz_et(kod)
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidAssignment'


def test_readonly_okuma_serbest():
    kod = ('sınıf K(TypedDict):\n    ad: ReadOnly[metin]\n\n'
           'k: K = {"ad": "a"}\nx: metin = k["ad"]\n')
    assert tip_analiz_et(kod).basarili


def test_readonly_kalitimda_korunur():
    kod = ('sınıf Temel(TypedDict):\n    ad: ReadOnly[metin]\n\n'
           'sınıf Alt(Temel):\n    yas: tam_sayı\n\n'
           'a: Alt = {"ad": "a", "yas": 1}\na["ad"] = "b"\n')
    assert not tip_analiz_et(kod).basarili


def test_generic_typeddict_alan_erisimi():
    kod = ('sınıf K[T](TypedDict):\n    deger: T\n\n'
           'k: K[tam_sayı] = {"deger": 1}\nx: tam_sayı = k["deger"]\n')
    assert tip_analiz_et(kod).basarili


def test_generic_typeddict_yanlis_deger():
    kod = ('sınıf K[T](TypedDict):\n    deger: T\n\n'
           'k: K[tam_sayı] = {"deger": "a"}\n')
    assert not tip_analiz_et(kod).basarili


def test_generic_typeddict_kalitim():
    kod = ('sınıf Temel[T](TypedDict):\n    deger: T\n\n'
           'sınıf Alt[T](Temel[T]):\n    ek: T\n\n'
           'a: Alt[tam_sayı] = {"deger": 1, "ek": 2}\n')
    assert tip_analiz_et(kod).basarili


def test_generic_typeddict_kalitim_yanlis():
    kod = ('sınıf Temel[T](TypedDict):\n    deger: T\n\n'
           'sınıf Alt[T](Temel[T]):\n    ek: T\n\n'
           'a: Alt[tam_sayı] = {"deger": 1, "ek": "x"}\n')
    assert not tip_analiz_et(kod).basarili
