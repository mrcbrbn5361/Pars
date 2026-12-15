"""Aşama 7.3: gelişmiş generic overload çözümleme."""

from pars.cekirdek.tipler import MetinTur, TamSayiTur, tip_analiz_et

GENEL_OVERLOAD = '''\
T = TypeVar("T")

@overload
fonksiyon ilk(degerler: liste[T]) -> T:
    ...

@overload
fonksiyon ilk(degerler: demet[T]) -> T:
    ...

fonksiyon ilk(degerler):
    döndür degerler[0]
'''


def test_generic_overload_liste():
    sonuc = tip_analiz_et(GENEL_OVERLOAD + 'a = ilk([1, 2])\n')
    assert sonuc.basarili
    assert sonuc.son_tipler['a'] == TamSayiTur()


def test_generic_overload_demet():
    sonuc = tip_analiz_et(GENEL_OVERLOAD + 'b = ilk((1,))\n')
    assert sonuc.basarili
    assert sonuc.son_tipler['b'] == TamSayiTur()


def test_generic_overload_uygunsuz():
    sonuc = tip_analiz_et(GENEL_OVERLOAD + 'c = ilk("x")\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidArgument'


def test_belirsiz_overload_uyarisi():
    kod = ('@overload\nfonksiyon f(x: tam_sayı) -> metin:\n    ...\n'
           '@overload\nfonksiyon f(x: tam_sayı) -> metin:\n    ...\n'
           'fonksiyon f(x):\n    döndür x\n'
           'y = f(1)\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert sonuc.uyarilar


def test_overload_sirasi_tek_olcut_degil():
    kod = ('@overload\nfonksiyon f(x: herhangi) -> tam_sayı:\n    ...\n'
           '@overload\nfonksiyon f(x: tam_sayı) -> metin:\n    ...\n'
           'fonksiyon f(x):\n    döndür x\n'
           'y = f(1)\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert sonuc.son_tipler['y'] == MetinTur()


def test_paramspec_overload():
    kod = ('P = ParamSpec("P")\n'
           '@overload\nfonksiyon f(x: Callable[P, tam_sayı]) -> metin:\n    ...\n'
           '@overload\nfonksiyon f(x: Callable[P, metin]) -> tam_sayı:\n    ...\n'
           'fonksiyon f(x):\n    döndür "a"\n'
           'fonksiyon sayi_uret(a: tam_sayı) -> tam_sayı:\n    döndür a\n'
           'fonksiyon metin_uret(a: tam_sayı) -> metin:\n    döndür "x"\n'
           'r1 = f(sayi_uret)\nr2 = f(metin_uret)\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert sonuc.son_tipler['r1'] == MetinTur()
    assert sonuc.son_tipler['r2'] == TamSayiTur()


def test_typevartuple_overload():
    kod = ('Ts = TypeVarTuple("Ts")\n'
           '@overload\nfonksiyon f(x: tuple[*Ts]) -> tam_sayı:\n    ...\n'
           '@overload\nfonksiyon f(x: metin) -> metin:\n    ...\n'
           'fonksiyon f(x):\n    döndür 1\n'
           'a = f((1, 2))\nb = f("x")\n')
    sonuc = tip_analiz_et(kod)
    assert sonuc.basarili
    assert sonuc.son_tipler['a'] == TamSayiTur()
    assert sonuc.son_tipler['b'] == MetinTur()
