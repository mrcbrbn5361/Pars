"""Konsol kodlaması yardımcıları.

Windows konsolu varsayılan olarak yerel kodlamayı (Türkçe makinelerde
cp1254) kullanır. PARS çıktıları ve kaynak dosyaları UTF-8 olduğundan,
süreç giriş/çıkış akışları mümkünse UTF-8'e geçirilir.
"""

import sys

__all__ = ["ortami_utf8_yap"]


def ortami_utf8_yap() -> None:
    """stdin/stdout/stderr akışlarını UTF-8'e geçir.

    Girdi bozulmasın diye stdin katı (strict) çözülür; çıktı akışlarında
    yazılamayan karakterler konsolu çökertmesin diye 'replace' kullanılır.
    Gerçek bir akış olmayan (reconfigure içermeyen) nesneler sessizce
    atlanır; kapanmış akışlarda oluşan hata da yutulur.
    """
    ayarlar = (
        ("stdin", {"encoding": "utf-8", "errors": "strict"}),
        ("stdout", {"encoding": "utf-8", "errors": "replace"}),
        ("stderr", {"encoding": "utf-8", "errors": "replace"}),
    )
    for ad, secenekler in ayarlar:
        akis = getattr(sys, ad, None)
        yeniden_yapilandir = getattr(akis, "reconfigure", None)
        if yeniden_yapilandir is None:
            continue
        try:
            yeniden_yapilandir(**secenekler)
        except (AttributeError, ValueError):
            pass
