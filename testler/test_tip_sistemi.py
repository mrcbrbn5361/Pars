"""Tip modeli, uyumluluk ve birleştirme testleri."""

from pars.cekirdek.tipler import (
    BilinmeyenTur,
    BirlikTur,
    DemetTur,
    FonksiyonTur,
    HerhangiTur,
    ListeTur,
    MantiksalTur,
    MetinTur,
    SozlukTur,
    TamSayiTur,
    YokTur,
    birlestir,
    birlik,
    istege_bagli,
    uyumlu_mu,
)
from pars.cekirdek.tipler import OndalikTur


def test_temel_tur_esitligi():
    assert TamSayiTur() == TamSayiTur()
    assert TamSayiTur() != MetinTur()


def test_bilinmeyen_her_turle_uyumlu():
    assert uyumlu_mu(TamSayiTur(), BilinmeyenTur())
    assert uyumlu_mu(BilinmeyenTur(), MetinTur())


def test_herhangi_iki_yonde_uyumlu():
    assert uyumlu_mu(TamSayiTur(), HerhangiTur())
    assert uyumlu_mu(HerhangiTur(), MetinTur())


def test_tam_sayi_ondaliga_uyumlu():
    assert uyumlu_mu(OndalikTur(), TamSayiTur())
    assert not uyumlu_mu(TamSayiTur(), OndalikTur())


def test_liste_uyumlulugu():
    assert uyumlu_mu(ListeTur(TamSayiTur()), ListeTur(TamSayiTur()))
    assert uyumlu_mu(ListeTur(OndalikTur()), ListeTur(TamSayiTur()))
    assert not uyumlu_mu(ListeTur(TamSayiTur()), ListeTur(MetinTur()))


def test_sozluk_ve_demet():
    assert uyumlu_mu(
        SozlukTur(MetinTur(), TamSayiTur()), SozlukTur(MetinTur(), TamSayiTur()))
    assert uyumlu_mu(
        DemetTur((TamSayiTur(), MetinTur())), DemetTur((TamSayiTur(), MetinTur())))
    assert not uyumlu_mu(DemetTur((TamSayiTur(),)), DemetTur((TamSayiTur(), TamSayiTur())))


def test_fonksiyon_turu():
    sol = FonksiyonTur((TamSayiTur(),), MetinTur())
    sag = FonksiyonTur((TamSayiTur(),), MetinTur())
    assert uyumlu_mu(sol, sag)
    assert str(sol) == 'fonksiyon(tam sayı) -> metin'


def test_birlik_uyumlulugu():
    tur = birlik(TamSayiTur(), MetinTur())
    assert isinstance(tur, BirlikTur)
    assert len(tur.alternatifler) == 2
    assert uyumlu_mu(tur, TamSayiTur())
    assert not uyumlu_mu(TamSayiTur(), tur)


def test_birlik_normalizasyonu():
    assert birlik(TamSayiTur(), TamSayiTur(), BilinmeyenTur()) == TamSayiTur()
    assert birlik() == BilinmeyenTur()
    assert birlik(HerhangiTur(), MetinTur()) == HerhangiTur()


def test_istege_bagli():
    tur = istege_bagli(TamSayiTur())
    assert uyumlu_mu(tur, YokTur())
    assert uyumlu_mu(tur, TamSayiTur())
    assert not uyumlu_mu(tur, MetinTur())


def test_birlestir():
    assert birlestir(TamSayiTur(), TamSayiTur()) == TamSayiTur()
    assert birlestir(BilinmeyenTur(), MetinTur()) == MetinTur()
    assert isinstance(birlestir(TamSayiTur(), MetinTur()), BirlikTur)
    assert uyumlu_mu(birlestir(TamSayiTur(), YokTur()), YokTur())


def test_str_gosterimi():
    assert str(TamSayiTur()) == 'tam sayı'
    assert str(ListeTur(MetinTur())) == 'liste[metin]'
    assert str(MantiksalTur()) == 'mantıksal'


def test_uyumluluk_ek_dallar():
    assert uyumlu_mu(TamSayiTur(), MantiksalTur())
    assert uyumlu_mu(DemetTur((OndalikTur(),)), DemetTur((TamSayiTur(),)))
    assert not uyumlu_mu(MetinTur(), TamSayiTur())


def test_birlestir_ek_dallar():
    assert birlestir(MetinTur(), BilinmeyenTur()) == MetinTur()
    assert uyumlu_mu(birlestir(YokTur(), TamSayiTur()), YokTur())
    assert uyumlu_mu(birlestir(TamSayiTur(), YokTur()), YokTur())
    assert birlestir(HerhangiTur(), TamSayiTur()) == HerhangiTur()


def test_birlik_ic_ice():
    ic = birlik(TamSayiTur(), MetinTur())
    dis = birlik(ic, YokTur())
    assert len(dis.alternatifler) == 3


def test_sinif_hiyerarsisi():
    from pars.cekirdek.tipler import SinifHiyerarsisi
    hiyerarsi = SinifHiyerarsisi()
    hiyerarsi.temel_ekle('A', ())
    hiyerarsi.temel_ekle('B', ('A',))
    hiyerarsi.temel_ekle('C', ('A',))
    hiyerarsi.temel_ekle('D', ('B', 'C'))
    assert hiyerarsi.mro('D') == ('D', 'B', 'C', 'A')
    assert hiyerarsi.alt_mi('D', 'A')
    assert not hiyerarsi.alt_mi('A', 'D')


def test_dongusel_hiyerarsi_hata():
    import pytest
    from pars.cekirdek.tipler import SinifHiyerarsisi
    hiyerarsi = SinifHiyerarsisi()
    hiyerarsi.temel_ekle('A', ('B',))
    hiyerarsi.temel_ekle('B', ('A',))
    with pytest.raises(ValueError):
        hiyerarsi.mro('A')


def test_yazili_sozluk_uyumlulugu():
    from pars.cekirdek.tipler import YaziliSozlukTur
    assert uyumlu_mu(
        YaziliSozlukTur('K'), SozlukTur(MetinTur(), TamSayiTur()))
    assert uyumlu_mu(
        SozlukTur(MetinTur(), TamSayiTur()), YaziliSozlukTur('K'))
    assert uyumlu_mu(YaziliSozlukTur('K'), YaziliSozlukTur('K'))
    assert not uyumlu_mu(YaziliSozlukTur('K'), YaziliSozlukTur('L'))
    assert not uyumlu_mu(YaziliSozlukTur('K'), TamSayiTur())


def test_sabit_tur_uyumlulugu():
    from pars.cekirdek.tipler import SabitTur
    assert uyumlu_mu(SabitTur((1, 2)), SabitTur((1,)))
    assert not uyumlu_mu(SabitTur((1,)), TamSayiTur())


def test_cikarim_yardimcilari():
    from pars.cekirdek.tipler import (
        DemetTur,
        FonksiyonTur,
        GenelTur,
        KumeTur,
        MetinTur,
        NesneTur,
        SozlukTur,
        birlik,
    )
    from pars.cekirdek.tipler.cikarim import (
        birlesik_esle,
        imza_yerine_koy,
        yerine_koy,
    )

    esleme: dict = {}
    birlesik_esle(KumeTur(GenelTur('T')), KumeTur(TamSayiTur()), esleme)
    birlesik_esle(
        SozlukTur(GenelTur('K'), GenelTur('V')),
        SozlukTur(MetinTur(), TamSayiTur()), esleme)
    birlesik_esle(DemetTur((GenelTur('D'),)), DemetTur((MetinTur(),)), esleme)
    birlesik_esle(birlik(GenelTur('B'), MetinTur()), MetinTur(), esleme)
    assert esleme['T'] == TamSayiTur()
    assert esleme['K'] == MetinTur()
    assert esleme['V'] == TamSayiTur()
    assert esleme['D'] == MetinTur()
    assert esleme['B'] == MetinTur()

    assert yerine_koy(KumeTur(GenelTur('T')), esleme) == KumeTur(TamSayiTur())
    assert yerine_koy(
        SozlukTur(GenelTur('K'), GenelTur('V')), esleme) == SozlukTur(
            MetinTur(), TamSayiTur())
    assert yerine_koy(DemetTur((GenelTur('D'),)), esleme) == DemetTur(
        (MetinTur(),))
    assert isinstance(
        yerine_koy(birlik(GenelTur('T'), NesneTur('A')), esleme), BirlikTur)
    imza = FonksiyonTur((GenelTur('T'),), GenelTur('T'))
    assert imza_yerine_koy(imza, {}) is imza
