"""Aşama 5: generic örnekleme, Protocol, TypedDict ve overload testleri."""

from pars.cekirdek.tipler import (
    BirlikTur,
    FonksiyonTur,
    MetinTur,
    NesneTur,
    TamSayiTur,
    tip_analiz_et,
)


def _tipler(kod):
    sonuc = tip_analiz_et(kod)
    return dict(sonuc.cikarilan), sonuc


# ── generic örnekleme ──────────────────────────────────────────────────

def test_generic_fonksiyon_cikarimi():
    tipler, sonuc = _tipler(
        'fonksiyon ilk[T](deger: T) -> T:\n    döndür deger\n'
        'x: tam_sayı = ilk(10)\n')
    assert sonuc.basarili
    assert tipler['x'] == TamSayiTur()


def test_generic_coklu_arguman_birlestirme():
    tipler, _ = _tipler(
        'fonksiyon birlestir[T](a: T, b: T) -> T:\n    döndür a\n'
        'x = birlestir(10, 20)\n')
    assert tipler['x'] == TamSayiTur()


def test_generic_uyumsuz_arguman():
    sonuc = tip_analiz_et(
        'fonksiyon ilk[T](deger: T) -> T:\n    döndür deger\n'
        'x: tam_sayı = ilk("a")\n')
    assert not sonuc.basarili


def test_generic_liste_parametresi():
    tipler, _ = _tipler(
        'fonksiyon ilk[T](degerler: liste[T]) -> T:\n    döndür degerler[0]\n'
        'x: tam_sayı = ilk([1, 2])\n')
    assert tipler['x'] == TamSayiTur()


def test_generic_sinif_kurucu_cikarimi():
    kod = ('sınıf Kutu[T]:\n'
           '    fonksiyon __init__(self, değer: T):\n        self.değer = değer\n'
           '    fonksiyon al(self) -> T:\n        döndür self.değer\n'
           'k = Kutu(5)\nx = k.al()\n')
    tipler, _ = _tipler(kod)
    assert tipler['x'] == TamSayiTur()


def test_generic_sinif_anotasyonu():
    kod = ('sınıf Kutu[T]:\n'
           '    fonksiyon __init__(self, değer: T):\n        self.değer = değer\n'
           '    fonksiyon al(self) -> T:\n        döndür self.değer\n'
           'k: Kutu[tam_sayı] = Kutu(1)\ny: tam_sayı = k.al()\n')
    tipler, _ = _tipler(kod)
    assert tipler['y'] == TamSayiTur()


def test_generic_yanlis_arguman_sayisi():
    sonuc = tip_analiz_et('sınıf Kutu[T]:\n    geç\nk: Kutu[tam_sayı, metin]\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidGenericArgument'


# ── Protocol ───────────────────────────────────────────────────────────

PROTOKOL = (
    'sınıf Konusabilir(Protocol):\n'
    '    fonksiyon konus(self) -> metin:\n'
    '        ...\n\n'
)


def test_protokol_yapisal_uyum():
    kod = PROTOKOL + (
        'sınıf Insan:\n    fonksiyon konus(self) -> metin:\n'
        '        döndür "Merhaba"\n\nx: Konusabilir = Insan()\n')
    assert tip_analiz_et(kod).basarili


def test_protokol_eksik_uye():
    kod = PROTOKOL + 'sınıf Sessiz:\n    geç\n\nx: Konusabilir = Sessiz()\n'
    sonuc = tip_analiz_et(kod)
    assert not sonuc.basarili
    assert 'konus' in sonuc.hata_mesajlari()[0]


def test_protokol_uyumsuz_imza():
    kod = PROTOKOL + (
        'sınıf Yanlis:\n    fonksiyon konus(self) -> tam_sayı:\n        döndür 1\n\n'
        'x: Konusabilir = Yanlis()\n')
    assert not tip_analiz_et(kod).basarili


def test_protokol_semantik_adi_tanir():
    from pars.cekirdek.anlambilim import analiz_et
    from pars.cekirdek.sozdizimi import parse_ast
    assert analiz_et(parse_ast(PROTOKOL)).basarili


# ── TypedDict ─────────────────────────────────────────────────────────

def test_typeddict_gecerli():
    kod = ('sınıf Kullanici(TypedDict):\n    ad: metin\n    yas: tam_sayı\n'
           '    email: NotRequired[metin]\n\n'
           'k: Kullanici = {"ad": "M", "yas": 21}\nyaz(k["ad"])\n')
    assert tip_analiz_et(kod).basarili


def test_typeddict_eksik_zorunlu():
    kod = ('sınıf K(TypedDict):\n    ad: metin\n    yas: tam_sayı\n\n'
           'k: K = {"ad": "a"}\n')
    assert not tip_analiz_et(kod).basarili


def test_typeddict_istege_bagli_eksik_ok():
    kod = ('sınıf K(TypedDict):\n    ad: metin\n    email: NotRequired[metin]\n\n'
           'k: K = {"ad": "a"}\n')
    assert tip_analiz_et(kod).basarili


def test_typeddict_fazla_anahtar():
    kod = 'sınıf K(TypedDict):\n    ad: metin\n\nk: K = {"ad": "a", "x": 1}\n'
    assert not tip_analiz_et(kod).basarili


def test_typeddict_yanlis_deger():
    kod = 'sınıf K(TypedDict):\n    ad: metin\n\nk: K = {"ad": 1}\n'
    assert not tip_analiz_et(kod).basarili


def test_typeddict_bilinmeyen_anahtar_erisimi():
    kod = ('sınıf K(TypedDict):\n    ad: metin\n\nk: K = {"ad": "a"}\n'
           'yaz(k["yok"])\n')
    sonuc = tip_analiz_et(kod)
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidIndex'


def test_typeddict_kalitim():
    kod = ('sınıf Temel(TypedDict):\n    ad: metin\n\n'
           'sınıf Ogrenci(Temel):\n    yas: tam_sayı\n\n'
           'o: Ogrenci = {"ad": "M", "yas": 21}\n')
    assert tip_analiz_et(kod).basarili


def test_typeddict_kalitim_eksik_alan():
    kod = ('sınıf Temel(TypedDict):\n    ad: metin\n\n'
           'sınıf Ogrenci(Temel):\n    yas: tam_sayı\n\n'
           'o: Ogrenci = {"yas": 21}\n')
    assert not tip_analiz_et(kod).basarili


# ── Overload ──────────────────────────────────────────────────────────

OVERLOAD = (
    '@overload\n'
    'fonksiyon donustur(deger: tam_sayı) -> metin:\n    ...\n\n'
    '@overload\n'
    'fonksiyon donustur(deger: metin) -> tam_sayı:\n    ...\n\n'
    'fonksiyon donustur(deger):\n    döndür deger\n\n'
)


def test_overload_secimi():
    tipler, sonuc = _tipler(OVERLOAD + 'a = donustur(1)\nb = donustur("x")\n')
    assert sonuc.basarili
    assert tipler['a'] == MetinTur()
    assert tipler['b'] == TamSayiTur()


def test_overload_uygunsuz_cagri():
    sonuc = tip_analiz_et(OVERLOAD + 'c = donustur([1])\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidArgument'


def test_overload_anlambilim_izin_verir():
    from pars.cekirdek.anlambilim import analiz_et
    from pars.cekirdek.sozdizimi import parse_ast
    assert analiz_et(parse_ast(OVERLOAD)).basarili


def test_overload_sonrasi_yeniden_tanim_hata():
    from pars.cekirdek.anlambilim import analiz_et
    from pars.cekirdek.sozdizimi import parse_ast
    kod = OVERLOAD + 'fonksiyon donustur(deger):\n    döndür deger\n'
    assert not analiz_et(parse_ast(kod)).basarili


# ── diğer ─────────────────────────────────────────────────────────────

def test_tur_gosterimleri():
    assert str(NesneTur('Kutu', (TamSayiTur(),))) == 'Kutu[tam sayı]'
    assert isinstance(FonksiyonTur(), FonksiyonTur)
    assert isinstance(BirlikTur(), BirlikTur)


# ── Aşama 7.1: TypeVar sınırları, kısıtlar, varsayılanlar ──────────────

def test_coklu_typevar():
    tipler, _ = _tipler(
        'fonksiyon cift[A, B](a: A, b: B) -> A:\n    döndür a\n'
        'x = cift(1, "a")\n')
    assert tipler['x'] == TamSayiTur()


def test_typevar_sinir_ihlali():
    sonuc = tip_analiz_et(
        'fonksiyon f[T: tam_sayı](x: T) -> T:\n    döndür x\nf("a")\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidGenericArgument'


def test_typevar_sinir_uyumlu():
    assert tip_analiz_et(
        'fonksiyon f[T: tam_sayı](x: T) -> T:\n    döndür x\nf(1)\n').basarili


def test_typevar_kisit():
    kod = ('fonksiyon f[T: (tam_sayı, metin)](x: T) -> T:\n    döndür x\n'
           'a = f(1)\nb = f("x")\n')
    tipler, sonuc = _tipler(kod)
    assert sonuc.basarili
    assert tipler['a'] == TamSayiTur()
    assert tipler['b'] == MetinTur()


def test_typevar_kisit_ihlali():
    sonuc = tip_analiz_et(
        'fonksiyon f[T: (tam_sayı, metin)](x: T) -> T:\n    döndür x\nf([1])\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidGenericArgument'


def test_typevar_varsayilani_yerine_koy():
    from pars.cekirdek.tipler import GenelTur
    from pars.cekirdek.tipler.cikarim import yerine_koy
    assert yerine_koy(GenelTur('T', varsayilan=TamSayiTur()), {}) == TamSayiTur()
    assert yerine_koy(GenelTur('T'), {'T': MetinTur()}) == MetinTur()
    assert yerine_koy(GenelTur('T'), {}) != TamSayiTur()


def test_uyumluluk_sinirli_typevar():
    from pars.cekirdek.tipler import GenelTur, uyumlu_mu
    sinirli = GenelTur('T', sinir=TamSayiTur())
    assert uyumlu_mu(sinirli, TamSayiTur())
    assert not uyumlu_mu(sinirli, MetinTur())


def test_generic_temel_sinif():
    kod = ('sınıf Temel[T]:\n    geç\nsınıf Alt[T](Temel[T]):\n    geç\n'
           'x: Alt[tam_sayı] = Alt()\n')
    assert tip_analiz_et(kod).basarili


def test_generic_kapsam_izolasyonu():
    sonuc = tip_analiz_et('sınıf A[T]:\n    geç\nsınıf B[T]:\n    geç\n')
    assert sonuc.basarili
    assert 'T' not in sonuc.son_tipler


def test_typevar_varsayilani_parser_yolu():
    tipler, sonuc = _tipler(
        'fonksiyon h[T = tam_sayı](x: tam_sayı) -> tam_sayı:\n    döndür x\n'
        'x: tam_sayı = h(1)\n')
    assert sonuc.basarili
    assert tipler['x'] == TamSayiTur()


def test_generic_sozluk_parametresi():
    kod = ('fonksiyon g[K, V](x: sözlük[K, V]) -> K:\n    ...\n'
           'y = g({"a": 1})\n')
    tipler, sonuc = _tipler(kod)
    assert sonuc.basarili
    assert tipler['y'] == MetinTur()


def test_generic_sinif_indeks_ifadesi():
    sonuc = tip_analiz_et('sınıf Kutu[T, U]:\n    geç\nx = Kutu[tam_sayı, metin]\n')
    assert sonuc.basarili
