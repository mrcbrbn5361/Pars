"""Ağsız konteynerde süreç sürelerini ve program çıktısını ölçer."""

import json
import re
import subprocess
import sys
from decimal import Decimal, InvalidOperation
from time import perf_counter_ns


def sonuc_dogru(cikti: str, beklenen: str, bicim: str = "sayı") -> bool:
    if bicim == "türkçe-python":
        eslesme = re.fullmatch(
            r"Türkçe Python v[^\n]+\n----- ÇEVRİLMİŞ PYTHON KODU -----\n"
            r".*?\n---------------------------------\n([^\n]+)\n?",
            cikti, flags=re.DOTALL,
        )
        if not eslesme:
            return False
        cikti = eslesme[1]
    try:
        return Decimal(cikti.strip()) == Decimal(beklenen)
    except InvalidOperation:
        return False


def olc(komut: list[str], beklenen: str, tekrar: int, bicim: str = "sayı") -> dict:
    sureler = []
    for sira in range(tekrar + 1):
        baslangic = perf_counter_ns()
        try:
            sonuc = subprocess.run(
                komut, stdin=subprocess.DEVNULL,
                capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=8, check=False,
            )
        except subprocess.TimeoutExpired:
            return {"durum": "zaman_aşımı", "ayrıntı": "Süre sınırı 8 saniye."}
        sure = (perf_counter_ns() - baslangic) / 1_000_000
        if sonuc.returncode or not sonuc_dogru(sonuc.stdout, beklenen, bicim):
            return {
                "durum": "başarısız",
                "ayrıntı": (sonuc.stderr or sonuc.stdout).strip()[:400],
                "çıkış_kodu": sonuc.returncode,
            }
        if sira > 0:
            sureler.append(round(sure, 3))
    return {"durum": "geçti", "örnekler_ms": sureler}


if __name__ == "__main__":
    print(json.dumps(olc(json.loads(sys.argv[3]), sys.argv[1], int(sys.argv[2]), sys.argv[4])))
