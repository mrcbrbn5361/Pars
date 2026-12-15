"""Kapsam (scope) ağacı ve sembol arama.

PARS/Python davranışı izlenir: yalnızca modül ve fonksiyonlar kapsam
oluşturur; `eğer`, `iken`, `için` blokları yeni kapsam açmaz.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator, List, Optional

from .semboller import Sembol


@dataclass
class Kapsam:
    """Bir modül veya fonksiyon kapsamı."""

    tur: str  # 'modül' | 'fonksiyon'
    ad: str
    ust: Optional['Kapsam'] = None
    semboller: dict[str, Sembol] = field(default_factory=dict)
    cocuklar: List['Kapsam'] = field(default_factory=list)
    genel_adlar: set[str] = field(default_factory=set)
    yerel_degil_adlar: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        if self.ust is not None:
            self.ust.cocuklar.append(self)

    def tanimla(self, sembol: Sembol) -> Sembol:
        """Sembolü bu kapsama yaz ve kapsam bağını kur."""
        sembol.kapsam = self
        self.semboller[sembol.ad] = sembol
        return sembol

    def ara(self, ad: str) -> Sembol | None:
        """Yalnızca bu kapsamda arar."""
        return self.semboller.get(ad)

    def zincir(self) -> Iterator['Kapsam']:
        """Bu kapsamdan köke doğru üst kapsamları üretir."""
        kapsam: Kapsam | None = self
        while kapsam is not None:
            yield kapsam
            kapsam = kapsam.ust

    def zincirde_ara(self, ad: str) -> Sembol | None:
        """Adı bu kapsam ve tüm üst kapsamlarda arar (yerleşikler hariç)."""
        for kapsam in self.zincir():
            sembol = kapsam.ara(ad)
            if sembol is not None:
                return sembol
        return None

    @property
    def kok(self) -> 'Kapsam':
        kapsam: Kapsam = self
        while kapsam.ust is not None:
            kapsam = kapsam.ust
        return kapsam

    def yol(self) -> str:
        """Kapsamın okunur yolu, ör. 'modül > topla'."""
        return ' > '.join(kapsam.ad for kapsam in reversed(list(self.zincir())))


__all__ = ['Kapsam']
