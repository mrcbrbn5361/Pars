"""Aşama 7.3: TypeVarTuple modeli ve variadic generic çözümleme."""

from pars.cekirdek.tipler import (
    DemetTur,
    GenelTur,
    MantiksalTur,
    MetinTur,
    ParamSpecTur,
    TamSayiTur,
    TypeVarTupleTur,
    tip_analiz_et,
)

COMBINE = '''\
Ts = TypeVarTuple("Ts")

fonksiyon combine(values: tuple[*Ts]) -> tuple[*Ts]:
    döndür values
'''


def test_typevartuple_tanimi():
    sonuc = tip_analiz_et('Ts = TypeVarTuple("Ts")\n')
    assert sonuc.basarili
    assert isinstance(sonuc.son_tipler['Ts'], TypeVarTupleTur)


def test_typevartuple_ayrimi():
    assert TypeVarTupleTur('T') != GenelTur('T')
    assert TypeVarTupleTur('T') != ParamSpecTur('T')


def test_yildizli_tuple_anotasyonu():
    assert tip_analiz_et('Ts = TypeVarTuple("Ts")\nx: tuple[*Ts]\n').basarili


def test_unpack_anotasyonu():
    assert tip_analiz_et('Ts = TypeVarTuple("Ts")\nx: Unpack[Ts]\n').basarili


def test_variadic_cikarim():
    sonuc = tip_analiz_et(COMBINE + 'x = combine((1, "a"))\n')
    assert sonuc.basarili
    assert sonuc.son_tipler['x'] == DemetTur((TamSayiTur(), MetinTur()))


def test_variadic_coklu_ogeler():
    sonuc = tip_analiz_et(COMBINE + 'x = combine((1, 2, 3))\n')
    assert sonuc.son_tipler['x'] == DemetTur(
        (TamSayiTur(), TamSayiTur(), TamSayiTur()))


def _norm(tur):
    return str(tur)


def test_variadic_gosterim():
    assert _norm(DemetTur((TypeVarTupleTur('Ts'),))) == 'demet[Ts]'
    assert str(MetinTur()) == 'metin'


def test_variadic_parametre():
    kod = ('Ts = TypeVarTuple("Ts")\n'
           'fonksiyon paketle(*degerler: *Ts) -> tuple[*Ts]:\n    döndür degerler\n'
           'sonuc = paketle(1, "a", doğru)\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert sonuc.son_tipler['sonuc'] == DemetTur(
        (TamSayiTur(), MetinTur(), MantiksalTur()))


def test_variadic_bos_demet():
    kod = ('Ts = TypeVarTuple("Ts")\n'
           'fonksiyon paketle(*degerler: *Ts) -> tuple[*Ts]:\n    döndür degerler\n'
           'bos = paketle()\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert sonuc.son_tipler['bos'] == DemetTur(())


def test_variadic_tek_eleman():
    kod = ('Ts = TypeVarTuple("Ts")\n'
           'fonksiyon paketle(*degerler: *Ts) -> tuple[*Ts]:\n    döndür degerler\n'
           'tek = paketle(1)\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.son_tipler['tek'] == DemetTur((TamSayiTur(),))


def test_variadic_ic_ice():
    kod = ('Ts = TypeVarTuple("Ts")\n'
           'fonksiyon paketle(*degerler: *Ts) -> tuple[*Ts]:\n    döndür degerler\n'
           'sonuc = paketle([1, 2], (3,))\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert isinstance(sonuc.son_tipler['sonuc'], DemetTur)


def test_generic_sinif_yildiz():
    kod = ('Ts = TypeVarTuple("Ts")\n'
           'sınıf Kutu[*Ts]:\n    fonksiyon __init__(self, *degerler: *Ts):\n'
           '        self.degerler = degerler\nk = Kutu(1, "a")\n')
    assert tip_analiz_et(kod).basarili
