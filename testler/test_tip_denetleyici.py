"""Anotasyon, fonksiyon, koleksiyon, kontrol akışı ve hata testleri."""

from pars.cekirdek.tipler import (
    BirlikTur,
    FonksiyonTur,
    TamSayiTur,
    MetinTur,
    tip_analiz_et,
)


def test_anotasyonlu_atama_uyumlu():
    assert tip_analiz_et('x: tam_sayı = 1\n').basarili


def test_anotasyonlu_atama_uyumsuz():
    sonuc = tip_analiz_et('x: tam_sayı = "a"\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'TypeMismatch'
    assert sonuc.hatalar[0].beklenen == TamSayiTur()
    assert sonuc.hatalar[0].bulunan == MetinTur()


def test_anotasyonsuz_yeniden_atama_serbest():
    assert tip_analiz_et('x = 1\nx = "a"\nyaz(x)\n').basarili


def test_anotasyonlu_yeniden_atama_denetlenir():
    assert not tip_analiz_et('x: tam_sayı = 1\nx = "a"\n').basarili


def test_fonksiyon_parametre_ve_donus():
    assert tip_analiz_et(
        'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a + 1\n').basarili


def test_donus_uyumsuz():
    sonuc = tip_analiz_et('fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür "x"\n')
    assert sonuc.hatalar[0].kategori.value == 'InvalidReturn'


def test_eksik_donus():
    sonuc = tip_analiz_et('fonksiyon f() -> tam_sayı:\n    yaz(1)\n')
    assert sonuc.hatalar[0].kategori.value == 'MissingReturn'


def test_donus_tam_ise_eksik_donus_yok():
    kod = ('fonksiyon f(x: tam_sayı) -> tam_sayı:\n'
           '    eğer x > 0:\n        döndür x\n    döndür 0\n')
    assert tip_analiz_et(kod).basarili


def test_cagri_arguman_hatasi():
    sonuc = tip_analiz_et(
        'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nf("x")\n')
    assert sonuc.hatalar[0].kategori.value == 'InvalidArgument'


def test_cagri_parametre_sayisi():
    sonuc = tip_analiz_et(
        'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nf(1, 2)\n')
    assert sonuc.hatalar[0].kategori.value == 'InvalidArgument'


def test_varsayilan_deger_uyumsuz():
    sonuc = tip_analiz_et('fonksiyon f(a: tam_sayı = "x") -> tam_sayı:\n    döndür a\n')
    assert sonuc.hatalar[0].kategori.value == 'InvalidArgument'


def test_koleksiyon_anotasyonu():
    assert tip_analiz_et('sayilar: liste[tam_sayı] = [1, 2, 3]\n').basarili
    assert not tip_analiz_et('sayilar: liste[tam_sayı] = [1, "iki"]\n').basarili


def test_sozluk_anotasyonu():
    assert tip_analiz_et('veriler: sözlük[metin, tam_sayı] = {"a": 1}\n').basarili
    assert not tip_analiz_et(
        'veriler: sözlük[metin, tam_sayı] = {"a": "b"}\n').basarili


def test_dal_birlestirme():
    sonuc = tip_analiz_et('eğer doğru:\n    x = 1\ndeğilse:\n    x = "a"\nyaz(x)\n')
    assert sonuc.basarili
    assert isinstance(sonuc.son_tipler['x'], BirlikTur)


def test_dongu_degiskeni_tipi():
    sonuc = tip_analiz_et('için x içinde [1, 2]:\n    yaz(x)\n')
    assert sonuc.basarili
    assert ('x', TamSayiTur()) in sonuc.cikarilan


def test_sinif_metodu_donusu():
    kod = ('sınıf A:\n    fonksiyon f(self) -> tam_sayı:\n        döndür 1\n'
           'a = A()\nyaz(a.f())\n')
    assert tip_analiz_et(kod).basarili


def test_coklu_hata_toplanir():
    sonuc = tip_analiz_et('a: tam_sayı = "x"\nb: metin = 1\n')
    assert len(sonuc.hatalar) == 2


def test_hata_konumu():
    sonuc = tip_analiz_et('x = 1\ny: tam_sayı = "a"\n')
    assert sonuc.hatalar[0].konum is not None
    assert sonuc.hatalar[0].konum.satir == 2


def test_sonuc_istatistikleri():
    sonuc = tip_analiz_et('x = 1\n')
    assert sonuc.istatistikler['deyim'] >= 1
    assert sonuc.hata_mesajlari() == []


def test_bekle_disi_hata():
    sonuc = tip_analiz_et('bekle 1\n')
    assert sonuc.hatalar[0].kategori.value == 'InvalidOperation'


def test_bekle_async_icinde():
    assert tip_analiz_et('eşzamansız fonksiyon f():\n    bekle g()\n').basarili


def test_ile_hedefi_bilinmeyen():
    assert tip_analiz_et('ile iplik.Kilit() olarak k:\n    yaz(1)\n').basarili


def test_esles_kalip_baglar():
    sonuc = tip_analiz_et('eşleş [1, 2]:\n    kalıp [a, b]:\n        yaz(a)\n')
    assert sonuc.basarili
    assert any(ad == 'a' for ad, _tur in sonuc.cikarilan)


def test_ileri_duzeyde_bilinmeyen_hata_uretmez():
    sonuc = tip_analiz_et('x = herhangi_bir_sey()\ny: tam_sayı = x\n')
    assert sonuc.basarili


# ── ikinci dalga: kapsamı tamamlayan gerçek davranış testleri ──────────

def test_ile_blogu_tipi():
    assert tip_analiz_et('ile iplik.Kilit():\n    x = 1\n').basarili


def test_ile_olarak_demet():
    assert tip_analiz_et('ile iplik.Kilit() olarak (a, b):\n    yaz(1)\n').basarili


def test_dene_harc_sonunda_tipi():
    kod = ('dene:\n    x = 1\nhariç Hata olarak h:\n    yaz(h)\n'
           'sonunda:\n    yaz(1)\n')
    assert tip_analiz_et(kod).basarili


def test_dene_dallari_birlestirir():
    sonuc = tip_analiz_et('dene:\n    x = 1\nhariç Hata:\n    x = "a"\nyaz(x)\n')
    assert sonuc.basarili
    assert isinstance(sonuc.son_tipler['x'], BirlikTur)


def test_esles_kalip_tipleri():
    kod = ('eşleş [1, 2]:\n'
           '    kalıp [a, b]:\n        yaz(a)\n'
           '    kalıp {"k": v}:\n        yaz(v)\n'
           '    kalıp _:\n        geç\n')
    assert tip_analiz_et(kod).basarili


def test_esles_sinif_kalibi():
    kod = ('sınıf N:\n    fonksiyon __init__(self, x):\n        self.x = x\n'
           'eşleş N(1):\n    kalıp N(x):\n        yaz(x)\n')
    assert tip_analiz_et(kod).basarili


def test_esles_or_ve_as():
    assert tip_analiz_et('eşleş 1:\n    kalıp 1 | 2 olarak d:\n        yaz(d)\n').basarili


def test_ice_aktarma_tanimlar():
    sonuc = tip_analiz_et('içe_aktar os\nden_aktar os içe_aktar path\n')
    assert sonuc.basarili
    assert 'os' in sonuc.son_tipler
    assert 'path' in sonuc.son_tipler


def test_tip_takma_adi():
    sonuc = tip_analiz_et('tip Sayi = tam_sayı\n')
    assert sonuc.basarili
    assert 'Sayi' in sonuc.son_tipler


def test_sil_tipi_kaldirir():
    assert tip_analiz_et('x = 1\nsil x\n').basarili


def test_iddia_ve_yukselt():
    assert tip_analiz_et('iddia 1 == 1, "m"\n').basarili
    assert tip_analiz_et('yükselt DeğerHatası("x")\n').basarili


def test_ver_ve_bekle_ifadeleri():
    assert tip_analiz_et('fonksiyon g():\n    ver 1\n    ver içinden [1]\n').basarili
    assert tip_analiz_et('eşzamansız fonksiyon f():\n    x = bekle g()\n').basarili


def test_f_dize_ve_sablon():
    assert tip_analiz_et('isim = "M"\na = f"x {isim}"\nb = ş"y {isim}"\n').basarili


def test_indeks_ve_dilim():
    kod = 'l = [1, 2]\nx = l[1:2]\ny = l[0]\nm = "abc"\nz = m[0]\n'
    assert tip_analiz_et(kod).basarili


def test_demet_indeksi():
    sonuc = tip_analiz_et('t = (1, "a")\nx = t[0]\n')
    assert sonuc.son_tipler['x'] == TamSayiTur()


def test_nitelik_erisimi_sinif():
    kod = ('sınıf A:\n    deger = 5\n    fonksiyon f(self) -> tam_sayı:\n'
           '        döndür 1\na = A()\nyaz(a.deger)\nyaz(a.f())\n')
    assert tip_analiz_et(kod).basarili


def test_iken_dongusu_birlestirir():
    assert tip_analiz_et('i = 0\niken i < 3:\n    x = i\n    i = i + 1\n').basarili


def test_for_sozluk_anahtarlari():
    assert tip_analiz_et('d = {"a": 1}\niçin k içinde d:\n    yaz(k)\n').basarili


def test_anotasyon_cesitleri():
    kod = ('a: küme[tam_sayı] = {1}\n'
           'b: demet[tam_sayı, metin] = (1, "a")\n'
           'c: sözlük[metin] = {"a": "b"}\n')
    assert tip_analiz_et(kod).basarili


def test_genel_parametre_anotasyonu():
    assert tip_analiz_et(
        'fonksiyon f[T](x: T) -> T:\n    döndür x\n').basarili


def test_hata_mesaji_bicimi():
    from pars.cekirdek.sozdizimi import Konum
    from pars.cekirdek.tipler import (
        MetinTur,
        TamSayiTur,
        TipHatasi,
        TipHatasiKategorisi,
    )
    hata = TipHatasi(
        TipHatasiKategorisi.UYUMSUZLUK, 'deneme', Konum(1, 2, 1, 3),
        TamSayiTur(), MetinTur())
    metin = str(hata)
    assert 'satır 1' in metin
    assert 'Beklenen' in metin and 'Bulunan' in metin


def test_tum_tur_gosterimleri():
    from pars.cekirdek.tipler import (
        BilinmeyenTur,
        DemetTur,
        FonksiyonTur,
        GenelTur,
        HerhangiTur,
        KumeTur,
        ListeTur,
        MantiksalTur,
        MetinTur,
        NesneTur,
        SinifTur,
        SozlukTur,
        YokTur,
    )
    gosterimler = [
        str(BilinmeyenTur()), str(HerhangiTur()), str(YokTur()),
        str(MantiksalTur()), str(ListeTur()), str(KumeTur()),
        str(SozlukTur()), str(DemetTur()), str(DemetTur((MetinTur(),))),
        str(FonksiyonTur()), str(SinifTur('A')), str(NesneTur('A')),
        str(GenelTur('T')),
    ]
    assert len(set(gosterimler)) == len(gosterimler)


def test_gosterim_ek_turleri():
    from pars.cekirdek.tipler import BirlikTur, OndalikTur, SinifTur, Tur, birlik
    assert str(Tur()) == 'Tur'
    assert str(OndalikTur()) == 'ondalık'
    assert str(SinifTur('A')) == 'sınıf A'
    assert str(birlik(TamSayiTur(), MetinTur())) == 'tam sayı | metin'
    assert isinstance(birlik(TamSayiTur(), MetinTur()), BirlikTur)


def test_kume_ve_nesne_uyumlulugu():
    from pars.cekirdek.tipler import KumeTur, NesneTur, uyumlu_mu
    assert uyumlu_mu(KumeTur(TamSayiTur()), KumeTur(TamSayiTur()))
    assert not uyumlu_mu(KumeTur(TamSayiTur()), KumeTur(MetinTur()))
    assert uyumlu_mu(NesneTur('A'), NesneTur('A'))
    assert not uyumlu_mu(NesneTur('A'), NesneTur('B'))
    assert not uyumlu_mu(MetinTur(), TamSayiTur())


def test_demet_uzunluk_uyumsuzlugu():
    from pars.cekirdek.tipler import DemetTur, uyumlu_mu
    assert not uyumlu_mu(DemetTur((TamSayiTur(),)), DemetTur((TamSayiTur(), MetinTur())))


def test_coklu_atama_uzunluk_hatasi():
    sonuc = tip_analiz_et('x, y = (1, 2, 3)\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidAssignment'


def test_ciplak_haric():
    assert tip_analiz_et('dene:\n    yaz(1)\nhariç:\n    yaz(2)\n').basarili


def test_liste_ve_sozluk_toplama():
    assert tip_analiz_et('a = [1] + [2]\nb = {"a": 1} + {"b": 2}\n').basarili


def test_indeks_sinir_durumlari():
    from pars.cekirdek.tipler import MetinTur, TamSayiTur, tip_analiz_et as analiz
    sonuc = analiz('t = (1, "a")\nx = t[5]\ny = "abc"\nz = y[0]\n')
    assert sonuc.basarili
    assert sonuc.son_tipler['z'] == MetinTur()
    sonuc = analiz('x = 1\ny = x[0]\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidIndex'
    sonuc = analiz('t = (1, 2)\nx = t[0]\n')
    assert sonuc.son_tipler['x'] == TamSayiTur()


def test_nitelik_bilinmeyen():
    assert tip_analiz_et('x = herhangi()\ny = x.herhangi_nitelik\n').basarili


def test_anotasyon_sinif_adi():
    kod = 'sınıf A:\n    geç\nx: A = A()\n'
    assert tip_analiz_et(kod).basarili


def name_turu_metin_yinelenir(self=None):  # yardımcı, testlerde kullanılmaz
    return None


def test_metin_uzerinde_yineleme():
    assert tip_analiz_et('için c içinde "abc":\n    yaz(c)\n').basarili


def test_api_dugum_ile():
    from pars.cekirdek.sozdizimi import parse_ast
    from pars.cekirdek.tipler import tip_analiz_et_dugum
    sonuc = tip_analiz_et_dugum(parse_ast('x = 1\n'))
    assert sonuc.basarili
    assert sonuc.son_tipler['x'] == TamSayiTur()


def test_kalitim_uyumlulugu():
    kod = 'sınıf A:\n    geç\nsınıf B(A):\n    geç\nx: A = B()\n'
    assert tip_analiz_et(kod).basarili


def test_kalitim_uyumsuz():
    kod = 'sınıf A:\n    geç\nsınıf B:\n    geç\nx: A = B()\n'
    assert not tip_analiz_et(kod).basarili


def test_kalitim_niteligi():
    kod = ('sınıf A:\n    deger = 5\nsınıf B(A):\n    geç\n'
           'b = B()\nyaz(b.deger)\n')
    assert tip_analiz_et(kod).basarili


def test_coklu_kalitim_mro():
    kod = ('sınıf A:\n    geç\nsınıf B(A):\n    geç\nsınıf C(A):\n    geç\n'
           'sınıf D(B, C):\n    geç\nx: A = D()\n')
    assert tip_analiz_et(kod).basarili


def test_dongusel_kalitim():
    assert not tip_analiz_et('sınıf A(B):\n    geç\nsınıf B(A):\n    geç\n').basarili


def test_tutarsiz_mro():
    kod = ('sınıf A:\n    geç\nsınıf B:\n    geç\nsınıf X(A, B):\n    geç\n'
           'sınıf Y(B, A):\n    geç\nsınıf Z(X, Y):\n    geç\n')
    assert not tip_analiz_et(kod).basarili


def test_tanimsiz_nitelik():
    sonuc = tip_analiz_et('sınıf A:\n    geç\na = A()\nyaz(a.olmayan)\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'InvalidAttribute'


def test_ornek_niteligi_self_ile():
    kod = ('sınıf A:\n    fonksiyon __init__(self):\n        self.x = 1\n'
           'a = A()\nyaz(a.x)\n')
    assert tip_analiz_et(kod).basarili


def test_dunder_nitelik_serbest():
    assert tip_analiz_et('sınıf A:\n    geç\na = A()\nyaz(a.__class__)\n').basarili


def test_dinamik_getattr():
    kod = ('sınıf A:\n    fonksiyon __getattr__(self, ad):\n        döndür 1\n'
           'a = A()\nyaz(a.herhangi)\n')
    assert tip_analiz_et(kod).basarili


# ── gelişmiş tipler, çağrı denetimi, dönüş çıkarımı ─────────────────────

def test_literal_anotasyonu_uyumlu():
    assert tip_analiz_et('x: Literal[1, 2] = 1\n').basarili


def test_literal_anotasyonu_uyumsuz():
    assert not tip_analiz_et('x: Literal[1, 2] = 3\n').basarili
    assert not tip_analiz_et('x: Literal["a"] = 1\n').basarili


def test_literal_metin_anotasyonuna_uyar():
    assert tip_analiz_et('x: Literal["a"] = "a"\ny: metin = x\n').basarili


def test_self_anotasyonu():
    kod = ('sınıf A:\n    fonksiyon kopyala(self) -> Self:\n        döndür self\n'
           'a = A()\nb: A = a.kopyala()\n')
    assert tip_analiz_et(kod).basarili


def test_final_ve_classvar():
    assert tip_analiz_et('x: Final[tam_sayı] = 1\ny: ClassVar[metin] = "a"\n').basarili


def test_donus_tipi_cikarilir():
    imza = tip_analiz_et('fonksiyon f():\n    döndür 1\n').son_tipler['f']
    assert isinstance(imza, FonksiyonTur)
    assert imza.donus == TamSayiTur()


def test_donus_tipi_birlestirilir():
    imza = tip_analiz_et(
        'fonksiyon f(x):\n    eğer x:\n        döndür 1\n    döndür "a"\n').son_tipler['f']
    assert isinstance(imza.donus, BirlikTur)


def test_anahtar_arguman_adi_denetimi():
    kod = 'fonksiyon f(a: tam_sayı, b: metin) -> tam_sayı:\n    döndür a\nf(b=1)\n'
    assert not tip_analiz_et(kod).basarili


def test_anahtar_arguman_bilinmeyen_ad():
    kod = 'fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nf(k=1)\n'
    assert not tip_analiz_et(kod).basarili


def test_anahtar_arguman_dogru():
    kod = ('fonksiyon f(a: tam_sayı, b: metin) -> tam_sayı:\n    döndür a\n'
           'f(b="x", a=1)\n')
    assert tip_analiz_et(kod).basarili


def test_varargs_fazla_arguman():
    assert tip_analiz_et('fonksiyon f(*args):\n    döndür 1\nf(1, 2, 3)\n').basarili


def test_kwargs_fazla_anahtar():
    assert tip_analiz_et('fonksiyon f(**kwargs):\n    döndür 1\nf(a=1, b=2)\n').basarili


def test_varsayilan_parametre_eksik_arguman():
    kod = ('fonksiyon f(a: tam_sayı, b: tam_sayı = 1) -> tam_sayı:\n    döndür a\n'
           'f(1)\n')
    assert tip_analiz_et(kod).basarili


def test_zorunlu_parametre_eksik():
    kod = 'fonksiyon f(a: tam_sayı, b: tam_sayı) -> tam_sayı:\n    döndür a\nf(1)\n'
    assert not tip_analiz_et(kod).basarili


def test_sabit_tur_gosterimi_ve_uyumlulugu():
    from pars.cekirdek.tipler import SabitTur, uyumlu_mu
    assert str(SabitTur(('a',))) == "sabit['a']"
    assert uyumlu_mu(MetinTur(), SabitTur(('a',)))
    assert uyumlu_mu(SabitTur((1, 2)), SabitTur((1,)))
    assert not uyumlu_mu(SabitTur((1,)), MetinTur())


def test_sabit_turu_bilinmeyen():
    from pars.cekirdek.tipler import BilinmeyenTur
    from pars.cekirdek.tipler.turler import sabit_turu
    assert sabit_turu(object()) == BilinmeyenTur()


def test_self_sinif_disinda_bilinmeyen():
    assert tip_analiz_et('x: Self = 1\n').basarili


def test_yildizli_cagri_denetimi_atlanir():
    assert tip_analiz_et('fonksiyon f(a):\n    döndür a\nf(*[1])\n').basarili


def test_donus_yok_anotasyonu():
    assert tip_analiz_et('fonksiyon f() -> yok:\n    yaz(1)\n').basarili


def test_eksik_donus_dalda():
    sonuc = tip_analiz_et('fonksiyon f() -> tam_sayı:\n    eğer doğru:\n        döndür 1\n')
    assert not sonuc.basarili
    assert sonuc.hatalar[0].kategori.value == 'MissingReturn'


def test_yildiz_acma_tipleri():
    assert tip_analiz_et('yaz(*[1], **{"sep": "-"})\n').basarili


def test_tekli_ve_mantiksal_islemler():
    assert tip_analiz_et('x = -1\ny = değil doğru\nz = 1 ve 2\n').basarili


def test_sinif_niteligi_sinif_uzerinden():
    kod = 'sınıf A:\n    x = 1\nyaz(A.x)\nyaz(A.__name__)\n'
    assert tip_analiz_et(kod).basarili


def test_kalip_kalan_ve_yildiz():
    kod = ('eşleş {"a": 1, "b": 2}:\n'
           '    kalıp {"a": x, **kalan}:\n        yaz(x)\n'
           'eşleş [1, 2]:\n    kalıp [ilk, *gerisi]:\n        yaz(ilk)\n')
    assert tip_analiz_et(kod).basarili


def test_ice_aktarma_takma_ve_yildiz():
    assert tip_analiz_et('içe_aktar os olarak sistem\nden_aktar os içe_aktar *\n').basarili


def test_tip_takma_adi_parametreli():
    assert tip_analiz_et('tip Cift[T] = liste[T]\n').basarili


def test_ile_hedefsiz_ve_liste_hedef():
    assert tip_analiz_et('ile iplik.Kilit():\n    geç\nile iplik.Kilit() olarak [a]:\n    geç\n').basarili


def test_dene_degilse_blogu():
    assert tip_analiz_et('dene:\n    x = 1\nhariç Hata:\n    yaz(1)\ndeğilse:\n    yaz(2)\n').basarili
