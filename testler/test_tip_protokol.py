"""Aşama 7.2: generic Protocol (yapısal tip uyumluluğu) testleri."""

from pars.cekirdek.tipler import tip_analiz_et

GENEL_PROTOKOL = '''\
sınıf Uretici[T](Protocol):
    fonksiyon al(self) -> T:
        ...

sınıf SayiUretici:
    fonksiyon al(self) -> tam_sayı:
        döndür 1

sınıf MetinUretici:
    fonksiyon al(self) -> metin:
        döndür "a"
'''


def test_generic_protokol_kabul():
    kod = GENEL_PROTOKOL + 'x: Uretici[tam_sayı] = SayiUretici()\n'
    assert tip_analiz_et(kod).basarili


def test_generic_protokol_yanlis_uye_turu():
    kod = GENEL_PROTOKOL + 'x: Uretici[tam_sayı] = MetinUretici()\n'
    sonuc = tip_analiz_et(kod)
    assert not sonuc.basarili
    assert 'al' in sonuc.hata_mesajlari()[0]


def test_generic_protokol_metin_ornegi():
    kod = GENEL_PROTOKOL + 'x: Uretici[metin] = MetinUretici()\n'
    assert tip_analiz_et(kod).basarili


def test_protokol_kalitimi():
    kod = '''\
sınıf Temel(Protocol):
    fonksiyon deger(self) -> tam_sayı:
        ...

sınıf Gelismis(Temel, Protocol):
    fonksiyon ek(self) -> metin:
        ...

sınıf Uygulama:
    fonksiyon deger(self) -> tam_sayı:
        döndür 1
    fonksiyon ek(self) -> metin:
        döndür "a"

x: Gelismis = Uygulama()
'''
    assert tip_analiz_et(kod).basarili


def test_protokol_kalitimi_eksik():
    kod = '''\
sınıf Temel(Protocol):
    fonksiyon deger(self) -> tam_sayı:
        ...

sınıf Gelismis(Temel, Protocol):
    fonksiyon ek(self) -> metin:
        ...

sınıf Kismi:
    fonksiyon ek(self) -> metin:
        döndür "a"

x: Gelismis = Kismi()
'''
    assert not tip_analiz_et(kod).basarili


def test_protokol_parametre_kontravaryansi():
    kod = '''\
sınıf Nesne:
    geç

sınıf Hayvan(Nesne):
    geç

sınıf Isleyici(Protocol):
    fonksiyon isle(self, deger: Hayvan) -> yok:
        ...

sınıf GenelIsleyici:
    fonksiyon isle(self, deger: Nesne) -> yok:
        geç

x: Isleyici = GenelIsleyici()
'''
    assert tip_analiz_et(kod).basarili


def test_protokol_parametre_uyumsuz():
    kod = '''\
sınıf Nesne:
    geç

sınıf Hayvan(Nesne):
    geç

sınıf Isleyici(Protocol):
    fonksiyon isle(self, deger: Nesne) -> yok:
        ...

sınıf DarIsleyici:
    fonksiyon isle(self, deger: Hayvan) -> yok:
        geç

x: Isleyici = DarIsleyici()
'''
    assert not tip_analiz_et(kod).basarili


def test_protokol_unknown_uyumu():
    kod = '''\
sınıf Konusabilir(Protocol):
    fonksiyon konus(self) -> metin:
        ...

x: Konusabilir = bilinmeyen_kaynak()
'''
    assert tip_analiz_et(kod).basarili
