"""PARS anlambilim (semantic analyzer) altyapısı (1.0.5).

Gölge AST üzerinde kapsam ve sembol çözümlemesi yapar; kod yürütmez.

Kullanım::

    from pars.cekirdek.sozdizimi import parse_ast
    from pars.cekirdek.anlambilim import analiz_et

    sonuc = analiz_et(parse_ast('x = 1\\nyaz(x)\\n'))
    assert sonuc.basarili
"""

from .cozumleyici import AnalizSonucu, Cozumleyici, analiz_et
from .hatalar import AnlambilimHatasi
from .kapsam import Kapsam
from .semboller import Sembol, SembolTuru, yerlesik_adlari

__all__ = [
    'analiz_et',
    'AnalizSonucu',
    'Cozumleyici',
    'AnlambilimHatasi',
    'Kapsam',
    'Sembol',
    'SembolTuru',
    'yerlesik_adlari',
]
