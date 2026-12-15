"""Tür uyumluluğu ve tür birleştirme.

Kademeli tip denetimi ilkesi: `BilinmeyenTur` katılan her karşılaştırmada
uyumludur ve hata üretmez; `HerhangiTur` iki yönde de kabul eder.
"""

from __future__ import annotations

from typing import Callable, Dict, Optional, Tuple

from .turler import (
    BilinmeyenTur,
    BirlikTur,
    CagrilabilirTur,
    DemetTur,
    FonksiyonTur,
    GenelTur,
    HerhangiTur,
    KumeTur,
    ListeTur,
    MantiksalTur,
    MetinTur,
    NesneTur,
    OndalikTur,
    SozlukTur,
    SabitTur,
    TamSayiTur,
    Tur,
    YaziliSozlukTur,
    YokTur,
    birlik,
    sabit_turu,
)


class SinifHiyerarsisi:
    """Sınıf temelleri ve Python C3 MRO hesaplaması."""

    def __init__(self) -> None:
        self.temeller: Dict[str, Tuple[str, ...]] = {}
        self.varyanslar: Dict[str, Tuple[str, ...]] = {}
        self._mro_onbellek: Dict[str, Tuple[str, ...]] = {}

    def temel_ekle(self, ad: str, temeller: Tuple[str, ...]) -> None:
        self.temeller[ad] = temeller
        self._mro_onbellek.clear()

    def varyans_ekle(self, ad: str, varyanslar: Tuple[str, ...]) -> None:
        """Sınıfın generic parametrelerinin varyans yönlerini kaydeder."""
        self.varyanslar[ad] = varyanslar

    def mro(self, ad: str) -> Tuple[str, ...]:
        """C3 doğrusallaştırması; döngü veya tutarsızlıkta ValueError."""
        return self._mro(ad, ())

    def _mro(self, ad: str, yigin: Tuple[str, ...]) -> Tuple[str, ...]:
        if ad in self._mro_onbellek:
            return self._mro_onbellek[ad]
        if ad in yigin:
            raise ValueError(f'döngüsel kalıtım: {" -> ".join(yigin + (ad,))}')
        temeller = self.temeller.get(ad, ())
        if not temeller:
            sonuc: Tuple[str, ...] = (ad,)
        else:
            diziler = [list(self._mro(temel, yigin + (ad,))) for temel in temeller]
            diziler.append(list(temeller))
            birlesik = [ad]
            while any(diziler):
                aday = None
                for dizi in diziler:
                    if not dizi:
                        continue
                    bas = dizi[0]
                    if any(bas in diger[1:] for diger in diziler if diger):
                        continue
                    aday = bas
                    break
                if aday is None:
                    raise ValueError(
                        f'tutarsız MRO: {ad} için temel sıralaması çözülemedi')
                birlesik.append(aday)
                for sira, dizi in enumerate(diziler):
                    diziler[sira] = [x for x in dizi if x != aday]
            sonuc = tuple(birlesik)
        self._mro_onbellek[ad] = sonuc
        return sonuc

    def alt_mi(self, alt: str, ust: str) -> bool:
        """`alt` sınıfı `ust` sınıfından (veya kendisinden) türüyor mu?"""
        if alt == ust:
            return True
        try:
            return ust in self.mro(alt)
        except ValueError:
            return False


def uyumlu_mu(
    hedef: Tur,
    kaynak: Tur,
    hiyerarsi: Optional[SinifHiyerarsisi] = None,
    yapisal: Optional[Callable[[NesneTur, NesneTur], bool]] = None,
) -> bool:
    """`kaynak` türü `hedef` türü beklenen yere atanabilir mi?

    `yapisal` verilirse, nominal olarak ilişkisiz sınıflar için yapısal
    uyumluluk (Protocol) sorgusu olarak kullanılır.
    """
    if isinstance(hedef, BilinmeyenTur) or isinstance(kaynak, BilinmeyenTur):
        return True
    if isinstance(hedef, HerhangiTur) or isinstance(kaynak, HerhangiTur):
        return True
    if hedef == kaynak:
        return True
    if isinstance(hedef, CagrilabilirTur):
        if isinstance(kaynak, (FonksiyonTur, CagrilabilirTur)):
            return uyumlu_mu(hedef.donus, kaynak.donus, hiyerarsi, yapisal)
        return False
    if isinstance(hedef, FonksiyonTur) and isinstance(kaynak, CagrilabilirTur):
        return True
    if isinstance(hedef, GenelTur):
        if hedef.sinir is not None:
            return uyumlu_mu(hedef.sinir, kaynak, hiyerarsi, yapisal)
        if hedef.kisitlar:
            return any(uyumlu_mu(kisit, kaynak, hiyerarsi, yapisal)
                       for kisit in hedef.kisitlar)
        return False
    if isinstance(kaynak, GenelTur):
        # Bağlanmamış tip değişkeni kademeli olarak kabul edilir.
        return True
    if isinstance(kaynak, BirlikTur):
        return all(
            uyumlu_mu(hedef, alt, hiyerarsi, yapisal)
            for alt in kaynak.alternatifler)
    if isinstance(hedef, BirlikTur):
        return any(
            uyumlu_mu(alt, kaynak, hiyerarsi, yapisal)
            for alt in hedef.alternatifler)
    if isinstance(hedef, OndalikTur) and isinstance(kaynak, TamSayiTur):
        return True
    if isinstance(hedef, TamSayiTur) and isinstance(kaynak, MantiksalTur):
        return True
    if isinstance(kaynak, SabitTur):
        if isinstance(hedef, SabitTur):
            return set(kaynak.degerler) <= set(hedef.degerler)
        return all(
            uyumlu_mu(hedef, sabit_turu(deger), hiyerarsi, yapisal)
            for deger in kaynak.degerler)
    if isinstance(hedef, SabitTur):
        return False
    if isinstance(hedef, ListeTur) and isinstance(kaynak, ListeTur):
        return uyumlu_mu(hedef.oge, kaynak.oge, hiyerarsi, yapisal)
    if isinstance(hedef, KumeTur) and isinstance(kaynak, KumeTur):
        return uyumlu_mu(hedef.oge, kaynak.oge, hiyerarsi, yapisal)
    if isinstance(hedef, SozlukTur) and isinstance(kaynak, SozlukTur):
        return (uyumlu_mu(hedef.anahtar, kaynak.anahtar, hiyerarsi, yapisal)
                and uyumlu_mu(hedef.deger, kaynak.deger, hiyerarsi, yapisal))
    if isinstance(hedef, YaziliSozlukTur):
        if isinstance(kaynak, YaziliSozlukTur):
            return hedef.ad == kaynak.ad
        if isinstance(kaynak, SozlukTur):
            return uyumlu_mu(MetinTur(), kaynak.anahtar, hiyerarsi, yapisal)
        return False
    if isinstance(hedef, SozlukTur) and isinstance(kaynak, YaziliSozlukTur):
        return uyumlu_mu(hedef.anahtar, MetinTur(), hiyerarsi, yapisal)
    if isinstance(hedef, DemetTur) and isinstance(kaynak, DemetTur):
        if len(hedef.ogeler) != len(kaynak.ogeler):
            return False
        return all(uyumlu_mu(h, k, hiyerarsi, yapisal)
                   for h, k in zip(hedef.ogeler, kaynak.ogeler))
    if isinstance(hedef, NesneTur) and isinstance(kaynak, NesneTur):
        if hiyerarsi is not None and hiyerarsi.alt_mi(kaynak.ad, hedef.ad):
            if (hedef.argumanlar and kaynak.argumanlar
                    and hedef.ad == kaynak.ad and hiyerarsi is not None):
                varyanslar = hiyerarsi.varyanslar.get(hedef.ad, ())
                for i, (h, k) in enumerate(
                        zip(hedef.argumanlar, kaynak.argumanlar)):
                    varyans = varyanslar[i] if i < len(varyanslar) else 'değişmez'
                    if varyans == 'kovaryant':
                        uygun = uyumlu_mu(h, k, hiyerarsi, yapisal)
                    elif varyans == 'kontravaryant':
                        uygun = uyumlu_mu(k, h, hiyerarsi, yapisal)
                    else:
                        uygun = (uyumlu_mu(h, k, hiyerarsi, yapisal)
                                 and uyumlu_mu(k, h, hiyerarsi, yapisal))
                    if not uygun:
                        return False
            return True
        if yapisal is not None:
            return yapisal(hedef, kaynak)
        return hedef.ad == kaynak.ad
    return False


def birlestir(ilk: Tur, ikinci: Tur) -> Tur:
    """İki yürütme yolundan gelen türü tek türde birleştirir."""
    if ilk == ikinci:
        return ilk
    if isinstance(ilk, BilinmeyenTur):
        return ikinci
    if isinstance(ikinci, BilinmeyenTur):
        return ilk
    if isinstance(ilk, YokTur):
        return birlik(ikinci, ilk)
    if isinstance(ikinci, YokTur):
        return birlik(ilk, ikinci)
    if isinstance(ilk, HerhangiTur) or isinstance(ikinci, HerhangiTur):
        return birlik(ilk, ikinci)
    return birlik(ilk, ikinci)


__all__ = ['SinifHiyerarsisi', 'uyumlu_mu', 'birlestir']
