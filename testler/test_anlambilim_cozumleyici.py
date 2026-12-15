"""Ad çözümleme ve anlamsal hata testleri."""

from pars.cekirdek.anlambilim import AnlambilimHatasi, analiz_et
from pars.cekirdek.sozdizimi import parse_ast


def _analiz(kod: str):
    return analiz_et(parse_ast(kod))


def test_gecerli_program():
    assert _analiz('isim = "Mirac"\nyaz(isim)\n').basarili


def test_tanimli_degisken_kullanimi():
    assert _analiz('x = 10\nyaz(x + 5)\n').basarili


def test_tanimsiz_degisken():
    sonuc = _analiz('yaz(tanimlanmamis)\n')
    assert not sonuc.basarili
    hata = sonuc.hatalar[0]
    assert isinstance(hata, AnlambilimHatasi)
    assert 'tanımlanmamış' in str(hata)
    assert hata.konum is not None and hata.konum.satir == 1


def test_tanimsiz_fonksiyon_cagrisi():
    sonuc = _analiz('yaz(tanimsiz_fonksiyon(1))\n')
    assert not sonuc.basarili
    assert 'tanimsiz_fonksiyon' in sonuc.hata_mesajlari()[0]


def test_atama_hedefi_kullanim_sayilmaz():
    assert _analiz('x = 1\n').basarili


def test_okuma_ve_atama_sirasi():
    assert _analiz('x = 1\nx = x + 1\n').basarili


def test_kendini_besleyen_atama_hata():
    assert not _analiz('x = x + 1\n').basarili


def test_fonksiyon_parametreleri_cozulur():
    assert _analiz('fonksiyon topla(a, b):\n    döndür a + b\nyaz(topla(5, 10))\n').basarili


def test_yerel_degisken_fonksiyon_icinde():
    assert _analiz('fonksiyon f():\n    x = 1\n    döndür x\n').basarili


def test_yinelenen_parametre():
    sonuc = _analiz('fonksiyon f(a, a):\n    döndür a\n')
    assert not sonuc.basarili
    assert 'yinelenmiş' in str(sonuc.hatalar[0])


def test_ayni_fonksiyon_iki_kez_tanimlanamaz():
    sonuc = _analiz('fonksiyon f():\n    döndür 1\nfonksiyon f():\n    döndür 2\n')
    assert not sonuc.basarili
    assert 'zaten fonksiyon' in str(sonuc.hatalar[0])


def test_fonksiyon_adi_degiskenle_ezilemez():
    assert not _analiz('fonksiyon f():\n    döndür 1\nf = 2\n').basarili


def test_parametre_yeniden_atanabilir():
    assert _analiz('fonksiyon f(a):\n    a = a + 1\n    döndür a\n').basarili


def test_ayni_ad_farkli_kapsamlarda():
    sonuc = _analiz('x = 1\nfonksiyon f():\n    x = 2\n    döndür x\n')
    assert sonuc.basarili
    fonksiyon = next(k for k in sonuc.kapsamlar() if k.ad == 'f')
    assert fonksiyon.ara('x') is not None
    assert sonuc.kok_kapsam.ara('x') is not None
    assert fonksiyon.ara('x') is not sonuc.kok_kapsam.ara('x')


def test_dongu_degiskeni_cozulur():
    kod = 'toplam = 0\niçin sayi içinde aralık(5):\n    toplam = toplam + sayi\nyaz(toplam)\n'
    assert _analiz(kod).basarili


def test_yerlesikler_cozulur():
    assert _analiz('yaz(uzunluk([1, 2]))\nyaz(tip(1))\nyaz(aralık(3))\n').basarili


def test_standart_modul_cozulur():
    assert _analiz('yaz(matematik.PI)\n').basarili


def test_kes_dongu_disinda_hata():
    sonuc = _analiz('kes\n')
    assert not sonuc.basarili
    assert 'döngü' in str(sonuc.hatalar[0])


def test_devam_dongu_disinda_hata():
    assert not _analiz('devam\n').basarili


def test_kes_dongu_icinde_gecerli():
    assert _analiz('için i içinde [1, 2]:\n    kes\n').basarili


def test_dondur_fonksiyon_disinda_hata():
    sonuc = _analiz('döndür 1\n')
    assert not sonuc.basarili
    assert 'fonksiyon' in str(sonuc.hatalar[0])


def test_dondur_fonksiyon_icinde_gecerli():
    assert _analiz('fonksiyon f():\n    döndür 1\n').basarili


def test_konum_satir_sutun():
    sonuc = _analiz('x = 1\nyaz(bilinmeyen)\n')
    konum = sonuc.hatalar[0].konum
    assert konum is not None
    assert (konum.satir, konum.sutun) == (2, 5)


def test_mevcut_parser_ile_uyum():
    agac = parse_ast('fonksiyon f(x):\n    döndür x\n')
    sonuc = analiz_et(agac)
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('f').tur.value == 'fonksiyon'


def test_yan_etki_yok(capsys):
    _analiz('yaz("GORUNMEZ")\n')
    assert capsys.readouterr().out == ''


def test_sozluk_anahtar_ve_deger_cozulur():
    assert _analiz('a = "k"\nx = {a: 1}\nyaz(x[a])\n').basarili


def test_sozluk_icinde_tanimsiz():
    sonuc = _analiz('x = {"a": bilinmeyen}\n')
    assert not sonuc.basarili
    assert 'bilinmeyen' in sonuc.hata_mesajlari()[0]


def test_kume_ve_demet_icinde_tanimsiz():
    assert not _analiz('x = {bilinmeyen}\n').basarili
    assert not _analiz('x = (bilinmeyen,)\n').basarili


def test_veri_yapisi_icinde_fonksiyon_cagrisi():
    kod = 'fonksiyon f():\n    döndür 5\nx = {"a": f(), "b": [f()]}\nyaz(x["a"])\n'
    assert _analiz(kod).basarili


def test_kosullu_ifade_cozulur():
    assert _analiz('x = 1\ny = "a" eğer x değilse "b"\n').basarili


def test_kosullu_ifade_tanimsiz():
    assert not _analiz('y = "a" eğer bilinmeyen değilse "b"\n').basarili


def test_lambda_parametreleri():
    sonuc = _analiz('kare = lambda n: n * n\nyaz(kare(4))\n')
    assert sonuc.basarili
    lam = next(k for k in sonuc.kapsamlar() if k.ad == '<lambda>')
    assert lam.ara('n').tur.value == 'parametre'


def test_lambda_parametre_golgeleme():
    assert _analiz('x = 10\nf = lambda x: x + 1\nyaz(f(2))\n').basarili


def test_lambda_tanimsiz_govde():
    sonuc = _analiz('f = lambda x: x + yok_ad\n')
    assert not sonuc.basarili
    assert 'yok_ad' in sonuc.hata_mesajlari()[0]


def test_zincirleme_atama_tanimlar():
    sonuc = _analiz('a = b = 10\nyaz(a + b)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('a') is not None
    assert sonuc.kok_kapsam.ara('b') is not None


def test_demet_cozumleme_tanimlar():
    sonuc = _analiz('x, y = 5, 8\nyaz(x + y)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('x') is not None
    assert sonuc.kok_kapsam.ara('y') is not None


def test_f_dize_gomulu_ifade_cozulur():
    assert _analiz('isim = "M"\nyaz(f"Merhaba {isim}")\n').basarili


def test_f_dize_tanimsiz_ifade():
    assert not _analiz('yaz(f"{bilinmeyen}")\n').basarili


def test_walrus_yeni_degisken_tanimlar():
    sonuc = _analiz('eğer (x := 1) > 0:\n    yaz(x)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('x') is not None


def test_walrus_mevcut_degiskeni_gunceller():
    sonuc = _analiz('x = 0\neğer (x := 5) > 1:\n    yaz(x)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('x') is not None


def test_walrus_sonraki_ifadelerde_okunur():
    assert _analiz('(x := 2)\nyaz(x + 1)\n').basarili


def test_walrus_fonksiyon_kapsami():
    sonuc = _analiz('fonksiyon f():\n    (x := 1)\n    döndür x\nyaz(f())\n')
    assert sonuc.basarili
    fonksiyon = next(k for k in sonuc.kapsamlar() if k.ad == 'f')
    assert fonksiyon.ara('x') is not None
    assert sonuc.kok_kapsam.ara('x') is None


def test_walrus_parametre_cakismasi():
    assert _analiz('fonksiyon f(a):\n    (a := a + 1)\n    döndür a\n').basarili


def test_walrus_lambda_govdesi():
    sonuc = _analiz('f = lambda: (x := 1)\nyaz(f())\n')
    assert sonuc.basarili
    lam = next(k for k in sonuc.kapsamlar() if k.ad == '<lambda>')
    assert lam.ara('x') is not None


def test_walrus_dongu_kosulunda():
    assert _analiz('i = 5\niken (i := i - 1) > 0:\n    yaz(i)\n').basarili


def test_walrus_tanimsiz_deger():
    sonuc = _analiz('eğer (x := bilinmeyen):\n    yaz(x)\n')
    assert not sonuc.basarili
    assert 'bilinmeyen' in sonuc.hata_mesajlari()[0]


def test_ile_baglam_ifadesi_cozulur():
    assert _analiz('ile iplik.Kilit():\n    yaz(1)\n').basarili


def test_ile_hedefi_kapsamda_tanimlanir():
    sonuc = _analiz('ile iplik.Kilit() olarak k:\n    yaz(1)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('k') is not None


def test_ile_hedefi_blok_sonrasi_gorunur():
    assert _analiz('ile iplik.Kilit() olarak k:\n    yaz(1)\nyaz(1)\n').basarili


def test_ile_tanimsiz_baglam():
    assert not _analiz('ile bilinmeyen:\n    yaz(1)\n').basarili


def test_ile_demet_hedefi_tanimlar():
    sonuc = _analiz('ile iplik.Kilit() olarak (a, b):\n    yaz(1)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('a') is not None
    assert sonuc.kok_kapsam.ara('b') is not None


def test_ile_walrus_ve_lambda():
    assert _analiz('f = lambda: 1\nile iplik.Kilit():\n    yaz((x := f()))\n').basarili


def test_ver_fonksiyon_icinde_gecerli():
    assert _analiz('fonksiyon g():\n    ver 1\n').basarili


def test_ver_fonksiyon_disinda_hata():
    sonuc = _analiz('ver 1\n')
    assert not sonuc.basarili
    assert 'fonksiyon' in sonuc.hata_mesajlari()[0]


def test_uretec_fonksiyon_isaretlenir():
    sonuc = _analiz('fonksiyon g():\n    ver 1\n')
    assert sonuc.kok_kapsam.ara('g').uretec is True


def test_uretec_olmayan_fonksiyon():
    sonuc = _analiz('fonksiyon f():\n    döndür 1\n')
    assert sonuc.kok_kapsam.ara('f').uretec is False


def test_ic_fonksiyon_uretec_disi_etkilemez():
    sonuc = _analiz(
        'fonksiyon dis():\n    fonksiyon ic():\n        ver 1\n    döndür ic()\n')
    assert sonuc.basarili
    dis_kapsam = next(k for k in sonuc.kapsamlar() if k.ad == 'dis')
    assert dis_kapsam.ara('ic').uretec is True
    assert sonuc.kok_kapsam.ara('dis').uretec is False


def test_ver_lambda_icinde_gecerli():
    assert _analiz('f = lambda: (ver 1)\n').basarili


def test_ver_degeri_cozulur():
    assert _analiz('fonksiyon g():\n    x = 1\n    ver x\n').basarili


def test_ver_tanimsiz_deger():
    sonuc = _analiz('fonksiyon g():\n    ver bilinmeyen\n')
    assert not sonuc.basarili
    assert 'bilinmeyen' in sonuc.hata_mesajlari()[0]


def test_ver_walrus_ile():
    assert _analiz('fonksiyon g():\n    ver (x := 1)\n    döndür x\n').basarili


def test_ver_ile_blogunda():
    assert _analiz('fonksiyon g():\n    ile iplik.Kilit():\n        ver 1\n').basarili


def test_dekorator_tanimli_cozulur():
    assert _analiz(
        'fonksiyon susle(f):\n    döndür f\n@susle\nfonksiyon g():\n    döndür 1\n').basarili


def test_dekorator_tanimsiz():
    sonuc = _analiz('@tanimsiz\nfonksiyon f():\n    döndür 1\n')
    assert not sonuc.basarili
    assert 'tanimsiz' in sonuc.hata_mesajlari()[0]


def test_dekorator_argumani_tanimsiz():
    sonuc = _analiz(
        'fonksiyon kayit(x):\n    döndür x\n@kayit(deger)\nfonksiyon f():\n    döndür 1\n')
    assert not sonuc.basarili
    assert 'deger' in sonuc.hata_mesajlari()[0]


def test_dekorator_argumani_tanimli():
    assert _analiz(
        'fonksiyon kayit(x):\n    döndür x\ny = 1\n'
        '@kayit(y)\nfonksiyon f():\n    döndür 1\n').basarili


def test_dekorator_fonksiyon_kapsamini_etkilemez():
    sonuc = _analiz(
        'fonksiyon susle(f):\n    döndür f\n@susle\n'
        'fonksiyon g():\n    yerel = 1\n    döndür yerel\n')
    assert sonuc.basarili
    g_kapsam = next(k for k in sonuc.kapsamlar() if k.ad == 'g')
    assert g_kapsam.ara('susle') is None


def test_dekorator_coklu_sirada_cozulur():
    assert _analiz(
        'fonksiyon a(f):\n    döndür f\nfonksiyon b(f):\n    döndür f\n'
        '@a\n@b\nfonksiyon g():\n    döndür 1\n').basarili


def test_dekorator_lambda_ile():
    assert _analiz(
        'fonksiyon susle(f):\n    döndür f\n@susle\n'
        'fonksiyon g():\n    f = lambda x: x + 1\n    döndür f(1)\n').basarili


def test_dekorator_uretec_ile():
    sonuc = _analiz(
        'fonksiyon susle(f):\n    döndür f\n@susle\nfonksiyon g():\n    ver 1\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('g').uretec is True


def test_dilim_cozulur():
    assert _analiz('x = [1, 2, 3]\nyaz(x[1:2])\n').basarili


def test_dilim_tanimsiz_parca():
    assert not _analiz('x = [1]\nyaz(x[1:bilinmeyen])\n').basarili


def test_gec_ve_iddia():
    assert _analiz('eğer doğru:\n    geç\niddia 1 == 1, "mesaj"\n').basarili


def test_iddia_tanimsiz():
    assert not _analiz('iddia bilinmeyen\n').basarili


def test_sil_tanimsiz():
    assert not _analiz('sil bilinmeyen\n').basarili


def test_sil_tanimli():
    assert _analiz('x = 1\nsil x\n').basarili


def test_genel_kok_kapsamda_tanimlar():
    sonuc = _analiz('x = 0\nfonksiyon f():\n    genel x\n    x = 5\nf()\nyaz(x)\n')
    assert sonuc.basarili
    f_kapsam = next(k for k in sonuc.kapsamlar() if k.ad == 'f')
    assert f_kapsam.ara('x') is None


def test_genel_tanimsiz_kokte_olusturur():
    sonuc = _analiz('fonksiyon f():\n    genel yeni\n    yeni = 1\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('yeni') is not None


def test_nonlocal_ust_kapsama_baglar():
    kod = ('fonksiyon dis():\n    x = 1\n    fonksiyon ic():\n'
           '        yerel_değil x\n        x = 2\n    ic()\n    döndür x\n')
    assert _analiz(kod).basarili


def test_nonlocal_baglayici_yok():
    sonuc = _analiz('fonksiyon f():\n    yerel_değil y\n')
    assert not sonuc.basarili
    assert 'bağlayıcı' in sonuc.hata_mesajlari()[0]


def test_parametre_varsayilani_cozulur():
    assert _analiz('fonksiyon f(a, b=1):\n    döndür a + b\n').basarili


def test_parametre_varsayilani_tanimsiz():
    assert not _analiz('fonksiyon f(a=bilinmeyen):\n    döndür a\n').basarili


def test_parametre_aciklamasi_cozulur():
    assert _analiz('fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\n').basarili


def test_parametre_yildiz_turleri():
    assert _analiz('fonksiyon f(*args, **kwargs):\n    döndür 1\n').basarili


def test_ice_aktar_tanimlar():
    sonuc = _analiz('içe_aktar os\nyaz(os)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('os').tur.value == 'modül'


def test_den_aktar_tanimlar():
    sonuc = _analiz('den_aktar os içe_aktar path\nyaz(path)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('path') is not None


def test_ice_aktar_takma_ad():
    sonuc = _analiz('içe_aktar os olarak işletim\nyaz(işletim)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('işletim') is not None


def test_f_dize_hata_ayiklama_cozulur():
    assert _analiz('x = 1\nyaz(f"{x=}")\n').basarili


def test_f_dize_hata_ayiklama_tanimsiz():
    assert not _analiz('yaz(f"{yok_ad=}")\n').basarili


def test_yildiz_acma_cozulur():
    assert _analiz('x = [1, 2]\nyaz(*x)\n').basarili


def test_yildiz_acma_tanimsiz():
    assert not _analiz('yaz(*bilinmeyen)\n').basarili


def test_sablon_dizesi_cozulur():
    assert _analiz('isim = "M"\nyaz(ş"Merhaba {isim}")\n').basarili


def test_sablon_dizesi_tanimsiz():
    assert not _analiz('yaz(ş"Merhaba {bilinmeyen}")\n').basarili


def test_sinif_sembolu():
    sonuc = _analiz('sınıf A:\n    geç\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('A').tur.value == 'sınıf'


def test_sinif_temeli_cozulur():
    assert _analiz('sınıf A:\n    geç\nsınıf B(A):\n    geç\n').basarili


def test_sinif_tanimsiz_temel():
    sonuc = _analiz('sınıf A(Bilinmeyen):\n    geç\n')
    assert not sonuc.basarili
    assert 'Bilinmeyen' in sonuc.hata_mesajlari()[0]


def test_sinif_metodu_sinif_kapsamini_gormez():
    sonuc = _analiz('sınıf A:\n    x = 1\n    fonksiyon f(self):\n        döndür x\n')
    assert not sonuc.basarili
    assert "'x'" in sonuc.hata_mesajlari()[0]


def test_sinif_ic_ice_kapsam():
    assert _analiz('sınıf A:\n    sınıf B:\n        x = 1\n    y = B\n').basarili


def test_sinif_yinelenen():
    sonuc = _analiz('sınıf A:\n    geç\nsınıf A:\n    geç\n')
    assert not sonuc.basarili
    assert 'zaten sınıf' in sonuc.hata_mesajlari()[0]


def test_sinif_dekoratoru_cozulur():
    assert _analiz('fonksiyon susle(c):\n    döndür c\n@susle\nsınıf A:\n    geç\n').basarili


def test_esles_baglar_tanimlanir():
    sonuc = _analiz('eşleş [1, 2]:\n    kalıp [a, b]:\n        yaz(a + b)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('a') is not None
    assert sonuc.kok_kapsam.ara('b') is not None


def test_esles_yinelenen_baglama():
    sonuc = _analiz('eşleş [1, 2]:\n    kalıp [x, x]:\n        geç\n')
    assert not sonuc.basarili
    assert 'yinelenen' in sonuc.hata_mesajlari()[0]


def test_esles_veya_farkli_adlar():
    assert not _analiz('eşleş 1:\n    kalıp [x] | [y]:\n        geç\n').basarili


def test_esles_guard_baglamayi_gorur():
    assert _analiz('eşleş 5:\n    kalıp n eğer n > 0:\n        yaz(n)\n').basarili


def test_esles_tanimsiz_konu():
    assert not _analiz('eşleş bilinmeyen:\n    kalıp _:\n        geç\n').basarili


def test_esles_sinif_kalibi():
    kod = ('sınıf N:\n    fonksiyon __init__(self, x):\n        self.x = x\n'
           'n = N(5)\neşleş n:\n    kalıp N(x):\n        yaz(x)\n')
    assert _analiz(kod).basarili


def test_esles_kalip_govdesi_kapsam_acmaz():
    assert _analiz('eşleş 1:\n    kalıp _:\n        y = 5\nyaz(y)\n').basarili


def test_bekle_eszamansiz_icinde():
    kod = ('eşzamansız fonksiyon g():\n    döndür 1\n'
           'eşzamansız fonksiyon f():\n    x = bekle g()\n    döndür x\n')
    assert _analiz(kod).basarili


def test_bekle_disi_hata():
    sonuc = _analiz('bekle 1\n')
    assert not sonuc.basarili
    assert 'eşzamansız' in sonuc.hata_mesajlari()[0]


def test_bekle_lambda_icinde_hata():
    assert not _analiz('f = lambda: bekle 1\n').basarili


def test_bekle_ic_fonksiyonda_hata():
    assert not _analiz(
        'eşzamansız fonksiyon f():\n    fonksiyon ic():\n        bekle 1\n').basarili


def test_eszamansiz_icin_disi_hata():
    assert not _analiz('eşzamansız için x içinde [1]:\n    geç\n').basarili


def test_eszamansiz_icin_icinde():
    assert _analiz(
        'eşzamansız fonksiyon f():\n'
        '    eşzamansız için x içinde [1]:\n        geç\n').basarili


def test_async_generator_siniflandirmasi():
    sonuc = _analiz('eşzamansız fonksiyon f():\n    ver 1\n')
    sembol = sonuc.kok_kapsam.ara('f')
    assert sembol.uretec is True
    assert sembol.eszamansiz is True


def test_dene_blogu_cozulur():
    assert _analiz('dene:\n    x = 1\nhariç Hata:\n    yaz(x)\n').basarili


def test_dene_istisna_degiskeni_tanimlanir():
    sonuc = _analiz('dene:\n    yaz(1)\nhariç Hata olarak h:\n    yaz(h)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('h') is not None


def test_dene_tanimsiz_istisna():
    assert not _analiz('dene:\n    yaz(1)\nhariç Bilinmeyen:\n    yaz(2)\n').basarili


def test_yukselt_ciplak_haric_icinde():
    assert _analiz('dene:\n    yaz(1)\nhariç Hata:\n    yükselt\n').basarili


def test_yukselt_ciplak_disinda():
    assert not _analiz('yükselt\n').basarili


def test_haric_ve_yildiz_karisik():
    assert not _analiz(
        'dene:\n    yaz(1)\nhariç Hata:\n    yaz(2)\nhariç* Hata:\n    yaz(3)\n').basarili


def test_tip_parametresi_kapsamda():
    sonuc = _analiz('fonksiyon f[T](x: T) -> T:\n    döndür x\n')
    assert sonuc.basarili
    tip_kapsam = next(k for k in sonuc.kapsamlar() if k.tur == 'tip')
    assert tip_kapsam.ara('T') is not None


def test_tip_parametresi_disinda_gorunmez():
    assert not _analiz('fonksiyon f[T](x: T) -> T:\n    döndür x\nyaz(T)\n').basarili


def test_tip_takma_adi_tanimlanir():
    sonuc = _analiz('tip Sayi = tam_sayı\nyaz(Sayi)\n')
    assert sonuc.basarili
    assert sonuc.kok_kapsam.ara('Sayi').tur.value == 'tip'


def test_tip_takma_adi_tanimsiz_deger():
    assert not _analiz('tip X = bilinmeyen\n').basarili
