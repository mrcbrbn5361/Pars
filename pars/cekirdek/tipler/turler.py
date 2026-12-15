"""PARS tip modeli.

Türler değişmez (frozen) dataclass'lardır; eşitlik yapısaldır. `BilinmeyenTur`
henüz belirlenemeyen ifadeleri, `HerhangiTur` bilinçli olarak her türü kabul
eden değerleri temsil eder. İkisi karıştırılmamalıdır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Tuple


class Varyans(Enum):
    """Generic parametrenin alt tür ilişkisindeki yönü."""

    DEGISMEZ = 'değişmez'
    KOVARYANT = 'kovaryant'
    KONTRAVARYANT = 'kontravaryant'


@dataclass(frozen=True)
class Tur:
    """Tüm türlerin ortak tabanı."""

    def __str__(self) -> str:
        return type(self).__name__


@dataclass(frozen=True)
class BilinmeyenTur(Tur):
    """Türü henüz belirlenemeyen ifade; denetimde hata üretmez."""

    def __str__(self) -> str:
        return 'bilinmeyen'


@dataclass(frozen=True)
class HerhangiTur(Tur):
    """Bilinçli olarak her türü kabul eden değer (Any)."""

    def __str__(self) -> str:
        return 'herhangi'


@dataclass(frozen=True)
class YokTur(Tur):
    """None türü."""

    def __str__(self) -> str:
        return 'yok'


@dataclass(frozen=True)
class TamSayiTur(Tur):
    def __str__(self) -> str:
        return 'tam sayı'


@dataclass(frozen=True)
class OndalikTur(Tur):
    def __str__(self) -> str:
        return 'ondalık'


@dataclass(frozen=True)
class MetinTur(Tur):
    def __str__(self) -> str:
        return 'metin'


@dataclass(frozen=True)
class MantiksalTur(Tur):
    def __str__(self) -> str:
        return 'mantıksal'


@dataclass(frozen=True)
class SabitTur(Tur):
    """Literal[...] : yalnızca belirli sabit değerler."""

    degerler: Tuple[object, ...] = ()

    def __str__(self) -> str:
        return 'sabit[' + ', '.join(repr(deger) for deger in self.degerler) + ']'


@dataclass(frozen=True)
class ListeTur(Tur):
    """list[T]."""

    oge: Tur = field(default_factory=BilinmeyenTur)

    def __str__(self) -> str:
        return f'liste[{self.oge}]'


@dataclass(frozen=True)
class KumeTur(Tur):
    """set[T]."""

    oge: Tur = field(default_factory=BilinmeyenTur)

    def __str__(self) -> str:
        return f'küme[{self.oge}]'


@dataclass(frozen=True)
class SozlukTur(Tur):
    """dict[K, V]."""

    anahtar: Tur = field(default_factory=BilinmeyenTur)
    deger: Tur = field(default_factory=BilinmeyenTur)

    def __str__(self) -> str:
        return f'sözlük[{self.anahtar}, {self.deger}]'


@dataclass(frozen=True)
class YaziliSozlukTur(Tur):
    """TypedDict örneği; alan bilgisi denetleyicide tutulur."""

    ad: str
    argumanlar: Tuple[Tur, ...] = ()

    def __str__(self) -> str:
        return self.ad


@dataclass(frozen=True)
class DemetTur(Tur):
    """tuple[T1, T2, ...]."""

    ogeler: Tuple[Tur, ...] = ()

    def __str__(self) -> str:
        if len(self.ogeler) == 1:
            return f'demet[{self.ogeler[0]}]'
        return 'demet[' + ', '.join(str(oge) for oge in self.ogeler) + ']'


@dataclass(frozen=True)
class FonksiyonTur(Tur):
    """Fonksiyon türü: parametreler, adlar ve dönüş.

    adlar: konumsal/anahtar parametre adları (varsa)
    zorunlu: en az verilmesi gereken konumsal argüman sayısı
    yildizli / cift_yildizli: *args / **kwargs kabul ediyor mu
    """

    parametreler: Tuple[Tur, ...] = ()
    donus: Tur = field(default_factory=BilinmeyenTur)
    adlar: Tuple[str, ...] = ()
    zorunlu: Optional[int] = None
    yildizli: bool = False
    cift_yildizli: bool = False
    yildiz_tur: Optional[Tur] = None
    cift_yildiz_tur: Optional[Tur] = None

    def __str__(self) -> str:
        parametreler = ', '.join(str(p) for p in self.parametreler)
        return f'fonksiyon({parametreler}) -> {self.donus}'

    def ilk_parametresiz(self) -> 'FonksiyonTur':
        """self parametresini düşürür (metot çağrıları için)."""
        zorunlu = self.zorunlu
        if zorunlu is not None:
            zorunlu = max(0, zorunlu - 1)
        return FonksiyonTur(
            self.parametreler[1:], self.donus, self.adlar[1:],
            zorunlu, self.yildizli, self.cift_yildizli,
            self.yildiz_tur, self.cift_yildiz_tur)


@dataclass(frozen=True)
class SinifTur(Tur):
    """Sınıfın kendisi (constructor çağrılabilir)."""

    ad: str

    def __str__(self) -> str:
        return f'sınıf {self.ad}'


@dataclass(frozen=True)
class NesneTur(Tur):
    """Sınıf örneği; generic sınıflarda tip argümanlarını taşır."""

    ad: str
    argumanlar: Tuple[Tur, ...] = ()

    def __str__(self) -> str:
        if not self.argumanlar:
            return self.ad
        return f'{self.ad}[' + ', '.join(str(a) for a in self.argumanlar) + ']'


@dataclass(frozen=True)
class BirlikTur(Tur):
    """Union: T1 | T2 (normalleştirilmiş)."""

    alternatifler: Tuple[Tur, ...] = ()

    def __str__(self) -> str:
        return ' | '.join(str(alt) for alt in self.alternatifler)


@dataclass(frozen=True)
class GenelTur(Tur):
    """Tip parametresi (TypeVar benzeri).

    sinir: üst sınır (T: Sınır); kisitlar: alternatif kısıt listesi
    (T: (A, B)); varsayilan: bağlanamazsa kullanılacak tür.
    """

    ad: str
    sinir: Optional[Tur] = None
    kisitlar: Tuple[Tur, ...] = ()
    varsayilan: Optional[Tur] = None

    def __str__(self) -> str:
        return self.ad


@dataclass(frozen=True)
class ParamSpecTur(GenelTur):
    """ParamSpec: çağrılabilir parametre listesini temsil eden tip değişkeni.

    `GenelTur`'den farklı bir sınıftır; normal TypeVar ile karıştırılmaz.
    `P.args` / `P.kwargs` nitelik erişimi bu tür üzerinden tanınır.
    """

    def __str__(self) -> str:
        return self.ad


@dataclass(frozen=True)
class TypeVarTupleTur(GenelTur):
    """TypeVarTuple: değişken sayıda tip parametresi (`*Ts`, `Unpack[Ts]`)."""

    def __str__(self) -> str:
        return self.ad


@dataclass(frozen=True)
class CagrilabilirTur(Tur):
    """Callable[P, R]: parametre listesi ve dönüş türü."""

    parametreler: Tur = field(default_factory=BilinmeyenTur)
    donus: Tur = field(default_factory=BilinmeyenTur)

    def __str__(self) -> str:
        return f'çağrılabilir({self.parametreler}) -> {self.donus}'


def birlik(*turlar: Tur) -> Tur:
    """Türleri normalleştirilmiş bir birlik içinde toplar."""
    alternatifler = []
    for tur in turlar:
        if isinstance(tur, BirlikTur):
            adaylar = tur.alternatifler
        else:
            adaylar = (tur,)
        for aday in adaylar:
            if isinstance(aday, BilinmeyenTur):
                continue
            if isinstance(aday, HerhangiTur):
                return HerhangiTur()
            if aday not in alternatifler:
                alternatifler.append(aday)
    if not alternatifler:
        return BilinmeyenTur()
    if len(alternatifler) == 1:
        return alternatifler[0]
    return BirlikTur(tuple(alternatifler))


def istege_bagli(tur: Tur) -> Tur:
    """Optional[T] = T | yok."""
    return birlik(tur, YokTur())


def sabit_turu(deger: object) -> Tur:
    """Bir Python sabitinin PARS türü."""
    if isinstance(deger, bool):
        return MantiksalTur()
    if isinstance(deger, int):
        return TamSayiTur()
    if isinstance(deger, float):
        return OndalikTur()
    if isinstance(deger, str):
        return MetinTur()
    if deger is None:
        return YokTur()
    return BilinmeyenTur()


__all__ = [
    'Tur',
    'BilinmeyenTur',
    'HerhangiTur',
    'YokTur',
    'TamSayiTur',
    'OndalikTur',
    'MetinTur',
    'MantiksalTur',
    'SabitTur',
    'ListeTur',
    'KumeTur',
    'SozlukTur',
    'YaziliSozlukTur',
    'DemetTur',
    'FonksiyonTur',
    'SinifTur',
    'NesneTur',
    'BirlikTur',
    'GenelTur',
    'ParamSpecTur',
    'TypeVarTupleTur',
    'CagrilabilirTur',
    'Varyans',
    'birlik',
    'istege_bagli',
    'sabit_turu',
]
