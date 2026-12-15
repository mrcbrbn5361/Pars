"""Anlamsal çözümleme hataları (Türkçe, kaynak konumlu)."""

from __future__ import annotations

from ..sozdizimi.ast_dugumleri import Konum


class AnlambilimHatasi(Exception):
    """AST üzerinde yakalanan anlamsal hata.

    Mesaj her zaman Türkçedir; konum bilinirse mesaja satır/sütun eklenir.
    """

    def __init__(self, mesaj: str, konum: Konum | None = None) -> None:
        self.mesaj = mesaj
        self.konum = konum
        yer = ''
        if konum is not None:
            yer = f'satır {konum.satir}, sütun {konum.sutun}: '
        super().__init__(yer + mesaj)


__all__ = ['AnlambilimHatasi']
