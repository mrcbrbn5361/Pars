"""PARS otopilot: 9-devri sürümleme, kalıcı durum ve çalışma zamanı envanteri.

Yalnızca Python standart kütüphanesini kullanır; ``python -m tools.pars_autopilot``
ile komut satırından yönetilir. Alt modüller isteğe bağlı (tembel) yüklenir;
böylece ``python -m tools.pars_autopilot.versioning`` çalıştırıldığında
``runpy`` uyarısı oluşmaz.
"""

from __future__ import annotations

import importlib
from typing import Any

__all__ = [
    'cli',
    'cpython_tarayici',
    'inventory',
    'state',
    'versioning',
    'envanter_uret',
    'envanter_yaz',
    'sonraki_surum_metni',
    'durum_ozeti',
]

_YENIDEN_AKTARIMLAR: dict[str, str] = {
    'envanter_uret': 'inventory',
    'envanter_yaz': 'inventory',
    'sonraki_surum_metni': 'versioning',
    'durum_ozeti': 'state',
}


def __getattr__(ad: str) -> Any:
    """Alt modülleri ve temel işlevleri ilk erişimde yükler."""
    if ad in _YENIDEN_AKTARIMLAR:
        modul = importlib.import_module(f'{__name__}.{_YENIDEN_AKTARIMLAR[ad]}')
        return getattr(modul, ad)
    if ad in ('cli', 'cpython_tarayici', 'inventory', 'state', 'versioning'):
        return importlib.import_module(f'{__name__}.{ad}')
    raise AttributeError(f'modül {__name__!r} içinde {ad!r} bulunamadı')
