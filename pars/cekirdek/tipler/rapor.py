"""Tip analizi sonucu ve basit raporlama."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from .hatalar import TipHatasi
from .turler import Tur


@dataclass
class TipAnalizSonucu:
    """Tip denetiminin çıktısı.

    - `hatalar`: yakalanan tip hataları (konumlu).
    - `uyarilar`: hata olmayan bilgilendirmeler.
    - `cikarilan`: (ad, tür) çiftleri; değişken ve fonksiyon türleri.
    - `istatistikler`: denetim sayaçları.
    """

    hatalar: List[TipHatasi] = field(default_factory=list)
    uyarilar: List[str] = field(default_factory=list)
    cikarilan: List[Tuple[str, Tur]] = field(default_factory=list)
    son_tipler: Dict[str, Tur] = field(default_factory=dict)
    istatistikler: Dict[str, int] = field(default_factory=dict)

    @property
    def basarili(self) -> bool:
        return not self.hatalar

    def hata_mesajlari(self) -> List[str]:
        return [str(hata) for hata in self.hatalar]


__all__ = ['TipAnalizSonucu']
