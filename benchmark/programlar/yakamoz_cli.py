"""Dosyayı Yakamoz'un resmi yorumlayıcı girişine verir."""

import sys
from pathlib import Path

from Lib.Lexer import runLexer

dosya = Path(sys.argv[1])
_, hata = runLexer(str(dosya), dosya.read_text(encoding="utf-8"))
if hata:
    raise SystemExit(hata.toStr())
