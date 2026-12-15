"""AST üzerinden tür çıkarımı testleri."""

from pars.cekirdek.tipler import (
    BilinmeyenTur,
    BirlikTur,
    DemetTur,
    FonksiyonTur,
    ListeTur,
    MantiksalTur,
    MetinTur,
    SozlukTur,
    TamSayiTur,
    OndalikTur,
    tip_analiz_et,
)


def _cikarilan(kod):
    sonuc = tip_analiz_et(kod)
    return dict(sonuc.cikarilan), sonuc


def test_literal_cikarimi():
    c, sonuc = _cikarilan('a = 10\nb = "PARS"\nc = doğru\nd = 2.5\n')
    assert c['a'] == TamSayiTur()
    assert c['b'] == MetinTur()
    assert c['c'] == MantiksalTur()
    assert c['d'] == OndalikTur()
    assert sonuc.basarili


def test_islem_cikarimi():
    c, _ = _cikarilan('x = 1 + 2\ny = 1 + 2.5\nz = "a" + "b"\n')
    assert c['x'] == TamSayiTur()
    assert c['y'] == OndalikTur()
    assert c['z'] == MetinTur()


def test_gecersiz_islem_hatasi():
    sonuc = tip_analiz_et('x = "a" - 1\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidOperation'


def test_liste_ve_sozluk_cikarimi():
    c, _ = _cikarilan('l = [1, 2]\nd = {"a": 1}\nt = (1, "a")\n')
    assert c['l'] == ListeTur(TamSayiTur())
    assert c['d'] == SozlukTur(MetinTur(), TamSayiTur())
    assert isinstance(c['t'], DemetTur)


def test_karsilastirma_mantiksal():
    c, _ = _cikarilan('b = 1 < 2\n')
    assert c['b'] == MantiksalTur()


def test_kosullu_ifade_birlestirir():
    c, _ = _cikarilan('x = 1 eğer doğru değilse "a"\n')
    assert isinstance(c['x'], BirlikTur)


def test_indeks_cikarimi():
    c, sonuc = _cikarilan('l = [1, 2]\nx = l[0]\nd = {"a": 1}\ny = d["a"]\n')
    assert c['x'] == TamSayiTur()
    assert c['y'] == TamSayiTur()
    assert sonuc.basarili


def test_indeks_hatasi():
    sonuc = tip_analiz_et('d = {"a": 1}\nx = d[5]\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidIndex'


def test_fonksiyon_cagrisi_donusu():
    c, sonuc = _cikarilan(
        'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nx = f(1)\n')
    assert c['x'] == TamSayiTur()
    assert sonuc.basarili


def test_lambda_cikarimi():
    c, _ = _cikarilan('f = lambda x: x + 1\n')
    assert isinstance(c['f'], FonksiyonTur)


def test_f_dize_metin():
    c, _ = _cikarilan('isim = "M"\nx = f"Merhaba {isim}"\n')
    assert c['x'] == MetinTur()


def test_walrus_tanimlar():
    c, _ = _cikarilan('eğer (n := 5) > 3:\n    yaz(n)\n')
    assert c['n'] == TamSayiTur()


def test_bilinmeyen_fonksiyon_donusu():
    c, sonuc = _cikarilan('x = bilinmeyen_fonksiyon(1)\n')
    assert c['x'] == BilinmeyenTur()
    assert sonuc.basarili
