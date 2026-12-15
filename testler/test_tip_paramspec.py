"""Aşama 7.3: ParamSpec modeli ve entegrasyonu."""

from pars.cekirdek.anlambilim import analiz_et
from pars.cekirdek.sozdizimi import parse_ast
from pars.cekirdek.tipler import (
    CagrilabilirTur,
    DemetTur,
    GenelTur,
    MantiksalTur,
    MetinTur,
    ParamSpecTur,
    TamSayiTur,
    tip_analiz_et,
)

DEKORATOR = '''\
P = ParamSpec("P")
R = TypeVar("R")

fonksiyon decorator(func: Callable[P, R]) -> Callable[P, R]:
    fonksiyon wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        döndür func(*args, **kwargs)
    döndür wrapper

fonksiyon hesapla(x: tam_sayı, y: metin) -> mantıksal:
    döndür doğru
'''


def test_paramspec_tanimi():
    sonuc = tip_analiz_et('P = ParamSpec("P")\n')
    assert sonuc.basarili
    assert isinstance(sonuc.son_tipler['P'], ParamSpecTur)


def test_paramspec_typevar_ile_karismaz():
    assert ParamSpecTur('T') != GenelTur('T')


def test_decorator_paramspec():
    sonuc = tip_analiz_et(DEKORATOR + 'sonuc = decorator(hesapla)\n')
    assert sonuc.basarili
    tur = sonuc.son_tipler['sonuc']
    assert isinstance(tur, CagrilabilirTur)
    assert tur.parametreler == DemetTur((TamSayiTur(), MetinTur()))
    assert tur.donus == MantiksalTur()


def test_paramspec_args_kwargs_anlambilim():
    assert analiz_et(parse_ast(DEKORATOR)).basarili


def test_paramspec_callable_uyumsuzluk():
    sonuc = tip_analiz_et(DEKORATOR + 'sonuc = decorator(5)\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidArgument'


def test_callable_anotasyonu_bos():
    sonuc = tip_analiz_et('f: Callable\n')
    assert sonuc.basarili
