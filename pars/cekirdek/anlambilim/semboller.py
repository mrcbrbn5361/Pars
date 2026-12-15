"""Sembol tablosu veri modeli ve yerleşik ad çözümlemesi.

Yerleşik adlar kapsam ağacına yazılmaz; çözümleyici bulunamayan adlarda bu
kümeye bakar. Böylece kullanıcı sembolleri temiz kalır.
"""

from __future__ import annotations

import builtins
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Optional

from ..sozdizimi.ast_dugumleri import Konum

if TYPE_CHECKING:  # pragma: no cover - yalnızca tip denetimi için
    from .kapsam import Kapsam

# Tip sisteminin tanıdığı, çalışma zamanı köprüsünden bağımsız adlar.
TIP_SISTEMI_ADLARI = frozenset({
    'Protocol', 'TypedDict', 'overload', 'Literal', 'Final', 'ClassVar',
    'Required', 'NotRequired', 'Self', 'ParamSpec', 'TypeVar', 'TypeVarTuple',
    'Callable', 'Generic', 'Unpack',
})


class SembolTuru(Enum):
    """Sembol tablosundaki tanım türleri."""

    DEGISKEN = 'değişken'
    FONKSIYON = 'fonksiyon'
    SINIF = 'sınıf'
    TIP = 'tip'
    PARAMETRE = 'parametre'
    DONGU_DEGISKENI = 'döngü değişkeni'
    YERLESIK = 'yerleşik'
    MODUL = 'modül'


@dataclass
class Sembol:
    """Bir ada bağlı tanım: türü, konumu ve bulunduğu kapsam."""

    ad: str
    tur: SembolTuru
    konum: Optional[Konum] = None
    kapsam: Optional['Kapsam'] = None
    parametreler: tuple[str, ...] = ()
    uretec: bool = False
    eszamansiz: bool = False
    asiri_yukleme: bool = False

    def __str__(self) -> str:
        return f"{self.tur.value} '{self.ad}'"


def yerlesik_adlari() -> frozenset[str]:
    """PARS çalışma zamanında hazır bulunan adlar.

    Kapsam: Python yerleşikleri (runtime `__builtins__` olarak sunulur),
    PARS yerleşik fonksiyonları, Türkçe istisna sınıfları, standart
    kütüphane modüllerinin Türkçe/ASCII adları ve tip sisteminin sözcükleri
    (`Protocol`, `TypedDict`, `Literal`, `Self`, ...).
    """
    from pars.cekirdek.esleme import PARS_BUILTINS, PARS_ISTISNALAR
    from pars.cekirdek.yurutucu import STANDART_MODULLER

    adlar = set(dir(builtins))
    adlar.update(PARS_BUILTINS)
    adlar.update(PARS_ISTISNALAR)
    for tr_ad, ascii_ad, _yol in STANDART_MODULLER:
        adlar.add(tr_ad)
        adlar.add(ascii_ad)
    adlar.update(TIP_SISTEMI_ADLARI)
    adlar.update({'__name__', '__file__', 'PARS_SURUM'})
    return frozenset(adlar)


__all__ = ['SembolTuru', 'Sembol', 'yerlesik_adlari']
