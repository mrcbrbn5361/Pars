"""Tür çıkarımı yardımcıları: genel tip parametrelerini eşleme ve yerine koyma.

Bu, sınırlı ve tek geçişli bir kısıt çözümüdür: bir çağrıdaki argüman
türlerinden `GenelTur` bağları toplanır, çelişen bağlar birlik ile
birleştirilir ve bağlanmayan parametreler `BilinmeyenTur` olarak bırakılır.
Genel amaçlı bir kısıt çözücü değildir; sonlanma tek geçişle garantidir.
"""

from __future__ import annotations

from typing import Dict, List

from ..sozdizimi import Dugum, KeywordArgument
from .turler import (
    BilinmeyenTur,
    BirlikTur,
    CagrilabilirTur,
    DemetTur,
    FonksiyonTur,
    GenelTur,
    KumeTur,
    ListeTur,
    NesneTur,
    SozlukTur,
    Tur,
    TypeVarTupleTur,
    birlik,
)
from .uyumluluk import birlestir


def _demet_esle(
        beklenen: DemetTur, bulunan: DemetTur, esleme: Dict[str, Tur]) -> None:
    """Demet eşlemesi; bir TypeVarTuple varsa kalan öğeleri ona bağlar."""
    yildiz = next(
        (i for i, oge in enumerate(beklenen.ogeler)
         if isinstance(oge, TypeVarTupleTur)), None)
    if yildiz is None:
        if len(beklenen.ogeler) == len(bulunan.ogeler):
            for bekl, bul in zip(beklenen.ogeler, bulunan.ogeler):
                birlesik_esle(bekl, bul, esleme)
        return
    on = beklenen.ogeler[:yildiz]
    son = beklenen.ogeler[yildiz + 1:]
    if len(bulunan.ogeler) < len(on) + len(son):
        return
    for bekl, bul in zip(on, bulunan.ogeler):
        birlesik_esle(bekl, bul, esleme)
    if son:
        for bekl, bul in zip(reversed(son), reversed(bulunan.ogeler)):
            birlesik_esle(bekl, bul, esleme)
    orta = bulunan.ogeler[len(on):len(bulunan.ogeler) - len(son)]
    birlesik_esle(beklenen.ogeler[yildiz], DemetTur(tuple(orta)), esleme)


def birlesik_esle(
        beklenen: Tur, bulunan: Tur, esleme: Dict[str, Tur]) -> None:
    """Beklenen türdeki GenelTur'leri bulunan türe bağlar (yapısal)."""
    if isinstance(beklenen, GenelTur):
        onceki = esleme.get(beklenen.ad)
        esleme[beklenen.ad] = bulunan if onceki is None else birlestir(onceki, bulunan)
        return
    if isinstance(beklenen, ListeTur) and isinstance(bulunan, ListeTur):
        birlesik_esle(beklenen.oge, bulunan.oge, esleme)
    elif isinstance(beklenen, KumeTur) and isinstance(bulunan, KumeTur):
        birlesik_esle(beklenen.oge, bulunan.oge, esleme)
    elif isinstance(beklenen, SozlukTur) and isinstance(bulunan, SozlukTur):
        birlesik_esle(beklenen.anahtar, bulunan.anahtar, esleme)
        birlesik_esle(beklenen.deger, bulunan.deger, esleme)
    elif (isinstance(beklenen, DemetTur)
          and isinstance(bulunan, DemetTur)):
        _demet_esle(beklenen, bulunan, esleme)
    elif isinstance(beklenen, BirlikTur):
        for alternatif in beklenen.alternatifler:
            deneme: Dict[str, Tur] = {}
            birlesik_esle(alternatif, bulunan, deneme)
            for ad, tur in deneme.items():
                onceki = esleme.get(ad)
                esleme[ad] = tur if onceki is None else birlestir(onceki, tur)
    elif isinstance(beklenen, CagrilabilirTur):
        if isinstance(bulunan, FonksiyonTur):
            birlesik_esle(
                beklenen.parametreler, DemetTur(bulunan.parametreler), esleme)
            birlesik_esle(beklenen.donus, bulunan.donus, esleme)
        elif isinstance(bulunan, CagrilabilirTur):
            birlesik_esle(beklenen.parametreler, bulunan.parametreler, esleme)
            birlesik_esle(beklenen.donus, bulunan.donus, esleme)


def genel_esle(
        imza: FonksiyonTur,
        argumanlar: List[Dugum],
        turler: List[Tur]) -> Dict[str, Tur]:
    """Bir çağrının argümanlarından GenelTur bağlarını çıkarır."""
    esleme: Dict[str, Tur] = {}
    pozisyonel = [
        tur for arguman, tur in zip(argumanlar, turler)
        if not isinstance(arguman, KeywordArgument)]
    for beklenen, bulunan in zip(imza.parametreler, pozisyonel):
        birlesik_esle(beklenen, bulunan, esleme)
    for arguman, bulunan in zip(argumanlar, turler):
        if isinstance(arguman, KeywordArgument) and arguman.ad in imza.adlar:
            konum = imza.adlar.index(arguman.ad)
            if konum < len(imza.parametreler):
                birlesik_esle(imza.parametreler[konum], bulunan, esleme)
    if (isinstance(imza.yildiz_tur, TypeVarTupleTur)
            and len(pozisyonel) >= len(imza.parametreler)):
        kalan = pozisyonel[len(imza.parametreler):]
        birlesik_esle(imza.yildiz_tur, DemetTur(tuple(kalan)), esleme)
    return esleme


def yerine_koy(tur: Tur, esleme: Dict[str, Tur]) -> Tur:
    """GenelTur'leri eşlemeyle değiştirir; bağlanmayanlar bilinmeyen olur."""
    if isinstance(tur, GenelTur):
        if tur.ad in esleme:
            return esleme[tur.ad]
        if tur.varsayilan is not None:
            return tur.varsayilan
        return BilinmeyenTur()
    if isinstance(tur, ListeTur):
        return ListeTur(yerine_koy(tur.oge, esleme))
    if isinstance(tur, KumeTur):
        return KumeTur(yerine_koy(tur.oge, esleme))
    if isinstance(tur, SozlukTur):
        return SozlukTur(
            yerine_koy(tur.anahtar, esleme), yerine_koy(tur.deger, esleme))
    if isinstance(tur, DemetTur):
        parcalar: List[Tur] = []
        for oge in tur.ogeler:
            yeni = yerine_koy(oge, esleme)
            if isinstance(oge, TypeVarTupleTur):
                if isinstance(yeni, DemetTur):
                    parcalar.extend(yeni.ogeler)
                elif isinstance(yeni, BilinmeyenTur):
                    continue
                else:
                    parcalar.append(yeni)
            else:
                parcalar.append(yeni)
        return DemetTur(tuple(parcalar))
    if isinstance(tur, FonksiyonTur):
        return FonksiyonTur(
            tuple(yerine_koy(p, esleme) for p in tur.parametreler),
            yerine_koy(tur.donus, esleme),
            tur.adlar, tur.zorunlu, tur.yildizli, tur.cift_yildizli,
            yerine_koy(tur.yildiz_tur, esleme) if tur.yildiz_tur is not None else None,
            (yerine_koy(tur.cift_yildiz_tur, esleme)
             if tur.cift_yildiz_tur is not None else None))
    if isinstance(tur, CagrilabilirTur):
        return CagrilabilirTur(
            yerine_koy(tur.parametreler, esleme),
            yerine_koy(tur.donus, esleme))
    if isinstance(tur, NesneTur):
        return NesneTur(
            tur.ad, tuple(yerine_koy(a, esleme) for a in tur.argumanlar))
    if isinstance(tur, BirlikTur):
        return birlik(*(yerine_koy(alt, esleme) for alt in tur.alternatifler))
    return tur


def imza_yerine_koy(imza: FonksiyonTur, esleme: Dict[str, Tur]) -> FonksiyonTur:
    """Fonksiyon imzasındaki GenelTur'leri somutlaştırır."""
    if not esleme:
        return imza
    return FonksiyonTur(
        tuple(yerine_koy(p, esleme) for p in imza.parametreler),
        yerine_koy(imza.donus, esleme),
        imza.adlar, imza.zorunlu, imza.yildizli, imza.cift_yildizli,
        yerine_koy(imza.yildiz_tur, esleme) if imza.yildiz_tur is not None else None,
        (yerine_koy(imza.cift_yildiz_tur, esleme)
         if imza.cift_yildiz_tur is not None else None))


__all__ = ['birlesik_esle', 'genel_esle', 'yerine_koy', 'imza_yerine_koy']
