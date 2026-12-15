"""Tip denetimi hataları (Türkçe, kaynak konumlu)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from ..sozdizimi.ast_dugumleri import Konum
from .turler import Tur


class TipHatasiKategorisi(Enum):
    """Tip hatası sınıfları."""

    UYUMSUZLUK = 'TypeMismatch'
    GECERSIZ_ISLEM = 'InvalidOperation'
    GECERSIZ_ATAMA = 'InvalidAssignment'
    GECERSIZ_DONUS = 'InvalidReturn'
    GECERSIZ_ARGUMAN = 'InvalidArgument'
    GECERSIZ_INDEKS = 'InvalidIndex'
    GECERSIZ_NITELIK = 'InvalidAttribute'
    GECERSIZ_GENEL_ARGUMAN = 'InvalidGenericArgument'
    EKSIK_DONUS = 'MissingReturn'
    UYUMSUZ_DALLAR = 'IncompatibleBranches'


@dataclass(frozen=True)
class TipHatasi:
    """Tek bir tip hatası; konum ve beklenen/bulunan türleri taşır."""

    kategori: TipHatasiKategorisi
    mesaj: str
    konum: Optional[Konum] = None
    beklenen: Optional[Tur] = None
    bulunan: Optional[Tur] = None

    def __str__(self) -> str:
        yer = ''
        if self.konum is not None:
            yer = f'satır {self.konum.satir}, sütun {self.konum.sutun}: '
        govde = f'Tip Hatası ({self.kategori.value}): {yer}{self.mesaj}'
        if self.beklenen is not None and self.bulunan is not None:
            govde += f'\n  Beklenen: {self.beklenen}\n  Bulunan: {self.bulunan}'
        return govde


__all__ = ['TipHatasiKategorisi', 'TipHatasi']
