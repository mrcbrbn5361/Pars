"""PARS için 9-devri sürüm hesaplama ve kontrollü sürüm eşitleme aracı."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

SURUM_DESENI = re.compile(r"^(?P<major>0|[1-9][0-9]*)\.(?P<minor>[0-9])\.(?P<patch>[0-9])$")
KOK = Path(__file__).resolve().parents[2]


def surumu_coz(surum: str) -> tuple[int, int, int]:
    """z.y.x biçimini doğrular; yalnız y ve x tek basamaklıdır."""
    eslesme = SURUM_DESENI.fullmatch(surum.strip())
    if not eslesme:
        raise ValueError(
            f"Geçersiz PARS sürümü: {surum!r}. Beklenen biçim z.y.x; "
            "y ve x 0-9 arasında olmalıdır."
        )
    return tuple(int(eslesme.group(ad)) for ad in ("major", "minor", "patch"))


def sonraki_surum(surum: str) -> str:
    """Özel 9-devri kuralına göre sonraki sürümü hesaplar."""
    major, minor, patch = surumu_coz(surum)
    if patch < 9:
        patch += 1
    elif minor < 9:
        minor += 1
        patch = 0
    else:
        major += 1
        minor = 0
        patch = 0
    return f"{major}.{minor}.{patch}"


def mevcut_surum(kok: Path = KOK) -> str:
    kaynak = (kok / "pars" / "__init__.py").read_text(encoding="utf-8")
    eslesme = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', kaynak, re.M)
    if not eslesme:
        raise RuntimeError("pars/__init__.py içinde __version__ bulunamadı.")
    surumu_coz(eslesme.group(1))
    return eslesme.group(1)


def surumu_yukselt(kok: Path = KOK, ozet: str = "Python uyumluluk geliştirmesi") -> str:
    eski = mevcut_surum(kok)
    yeni = sonraki_surum(eski)

    init_yolu = kok / "pars" / "__init__.py"
    init = init_yolu.read_text(encoding="utf-8")
    init, adet = re.subn(
        r'(?m)^(__version__\s*=\s*["\'])[^"\']+(["\'])$',
        lambda m: f"{m.group(1)}{yeni}{m.group(2)}",
        init,
        count=1,
    )
    if adet != 1:
        raise RuntimeError("__version__ güvenli biçimde güncellenemedi.")
    init_yolu.write_text(init, encoding="utf-8", newline="\n")

    uzanti_yolu = kok / "vscode-uzantisi" / "package.json"
    uzanti = json.loads(uzanti_yolu.read_text(encoding="utf-8"))
    uzanti["version"] = yeni
    uzanti_yolu.write_text(
        json.dumps(uzanti, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    gunluk_yolu = kok / "CHANGELOG.md"
    gunluk = gunluk_yolu.read_text(encoding="utf-8")
    ilk_surumu = gunluk.find("\n## [")
    if ilk_surumu < 0:
        raise RuntimeError("CHANGELOG.md içinde sürüm başlığı bulunamadı.")
    tarih = datetime.now(timezone.utc).date().isoformat()
    temiz_ozet = " ".join(ozet.split()).strip() or "Python uyumluluk geliştirmesi"
    giris = (
        f"\n## [{yeni}] - {tarih}\n\n"
        f"### Eklenen\n- {temiz_ozet}\n"
    )
    gunluk = gunluk[: ilk_surumu + 1] + giris + gunluk[ilk_surumu + 1 :]
    gunluk_yolu.write_text(gunluk, encoding="utf-8", newline="\n")
    return yeni


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--next", action="store_true", help="Sonraki sürümü yazdır.")
    parser.add_argument("--bump", action="store_true", help="Proje sürümünü ve changelog'u güncelle.")
    parser.add_argument("--summary", default="Python uyumluluk geliştirmesi")
    parser.add_argument("--summary-file", help="Özet alanı içeren AI metadata JSON dosyası.")
    args = parser.parse_args()

    ozet = args.summary
    if args.summary_file:
        metadata = json.loads(Path(args.summary_file).read_text(encoding="utf-8"))
        ozet = metadata.get("summary") or metadata.get("feature") or ozet

    if args.bump:
        print(surumu_yukselt(ozet=ozet))
    elif args.next:
        print(sonraki_surum(mevcut_surum()))
    else:
        print(f"Mevcut: {mevcut_surum()} | Sonraki: {sonraki_surum(mevcut_surum())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
