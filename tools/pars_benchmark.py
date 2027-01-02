"""Ortak dil benchmark'ını çalıştırır ve sürüm kaydını denetler."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from pars import __version__


KOK = Path(__file__).resolve().parents[1]
KUME = KOK / "benchmark"
PLAN = KOK / "dokuman" / "TEST_VE_SURUM_PLANI.md"


def ozet(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def girdi_ozeti() -> str:
    dosyalar = [
        Path(__file__), KUME / "olc.py", KUME / "hedefler.json",
        KUME / "requirements.txt", KUME / "calisma-bagimliliklari.txt",
        *sorted((KUME / "programlar").iterdir()),
        *sorted((KOK / "pars").rglob("*.py")),
    ]
    girdi = {yol.relative_to(KOK).as_posix(): ozet(yol) for yol in dosyalar}
    return hashlib.sha256(json.dumps(girdi, sort_keys=True).encode()).hexdigest()


def calistir(komut: list[str], *, timeout: int = 90) -> subprocess.CompletedProcess:
    return subprocess.run(
        komut, check=True, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout,
    )


def kaynagi_hazirla(hedef: dict, dizin: Path) -> Path:
    kaynak = dizin / "kaynak"
    kaynak.mkdir()
    if "depo" in hedef:
        depo = dizin / "git"
        depo.mkdir()
        calistir(["git", "-C", str(depo), "init", "--quiet"])
        calistir([
            "git", "-C", str(depo), "fetch", "--quiet", "--depth=1",
            f"https://github.com/{hedef['depo']}.git", hedef["commit"],
        ])
        sha = calistir(["git", "-C", str(depo), "rev-parse", "FETCH_HEAD"]).stdout.strip()
        if sha != hedef["commit"]:
            raise ValueError(f"Kaynak commit'i uyuşmuyor: {hedef['ad']}")
        arsiv = dizin / "kaynak.tar"
        calistir(["git", "-C", str(depo), "archive", "--output", str(arsiv), sha])
        with tarfile.open(arsiv) as tar:
            tar.extractall(kaynak, filter="data")
    elif hedef["ad"] == "PARS":
        shutil.copytree(KOK / "pars", kaynak / "pars", ignore=shutil.ignore_patterns("__pycache__"))
    herkes_okusun(kaynak)
    return kaynak


def herkes_okusun(yol: Path) -> None:
    for girdi in [yol, *yol.rglob("*")]:
        if not girdi.is_symlink():
            girdi.chmod(0o755 if girdi.is_dir() else 0o644)


def hedef_olc(hedef: dict, ayar: dict, tekrar: int, dizin: Path, kume: Path) -> dict:
    kayit = {alan: hedef[alan] for alan in ("ad", "depo", "commit") if alan in hedef}
    ad = f"pars-benchmark-{uuid4().hex}"
    try:
        kaynak = kaynagi_hazirla(hedef, dizin)
        dosya = f"/suite/programlar/{hedef['dosya']}"
        komut = [dosya if parca == "{dosya}" else parca for parca in hedef["komut"]]
        if "{dosya}" not in hedef["komut"]:
            komut.append(dosya)
        docker = [
            "docker", "run", "--rm", "--name", ad, "--pull", "never", "--network", "none",
            "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--user", "65534:65534", "--cpus", "1", "--memory", "256m", "--pids-limit", "32",
            "--workdir", "/tmp",
            "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=32m",
            "--mount", f"type=bind,src={kaynak},dst=/project,readonly",
            "--mount", f"type=bind,src={kume},dst=/suite,readonly",
            "--env", "HOME=/tmp", "--env", f"PYTHONPATH={hedef['pythonpath']}",
            "--env", "PYTHONHASHSEED=0", "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--env", "XDG_CACHE_HOME=/tmp",
        ]
        for degisken in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"):
            docker.extend(["--env", f"{degisken}=", "--env", f"{degisken.lower()}="])
        docker.extend([
            ayar["imaj"], "python", "/suite/olc.py", ayar["beklenen"],
            str(tekrar), json.dumps(komut, ensure_ascii=False),
            hedef.get("cikti_bicimi", "sayı"),
        ])
        sonuc = json.loads(calistir(docker, timeout=(tekrar + 1) * 8 + 30).stdout)
        kayit.update(sonuc)
        if sonuc["durum"] == "geçti":
            kayit["medyan_ms"] = round(statistics.median(sonuc["örnekler_ms"]), 3)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", ad], capture_output=True, timeout=15, check=False)
        kayit.update(durum="altyapı_hatası", ayrıntı="Kaynak veya konteyner süre sınırını aştı.")
    except (OSError, subprocess.CalledProcessError, ValueError) as hata:
        ayrinti = getattr(hata, "stderr", None) or str(hata)
        kayit.update(durum="altyapı_hatası", ayrıntı=ayrinti.strip()[:400])
    return kayit


def grafik_yaz(rapor: dict, yol: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sirali = sorted(
        (hedef for hedef in rapor["hedefler"] if hedef["durum"] == "geçti"),
        key=lambda hedef: hedef["medyan_ms"],
    )
    sekil, eksen = plt.subplots(figsize=(9, 2.65 + .37 * len(sirali)))
    sekil.patch.set_facecolor("#f6f8fb")
    eksen.set_facecolor("#f6f8fb")
    ms = [hedef["medyan_ms"] for hedef in sirali]
    cubuklar = eksen.barh(
        [hedef["ad"] for hedef in sirali], ms,
        color=["#155d86" if hedef["ad"] == "PARS" else "#687c98" for hedef in sirali],
    )
    eksen.invert_yaxis()
    eksen.set_xlim(0, max(ms) * 1.3)
    eksen.bar_label(cubuklar, labels=[f"{sure:.1f} ms" for sure in ms], padding=5)
    eksen.set_xlabel("Medyan süreç süresi · milisaniye · daha düşük süre daha hızlı")
    eksen.grid(axis="x", alpha=.2)
    eksen.set_axisbelow(True)
    for kenar in eksen.spines.values():
        kenar.set_visible(False)
    sekil.suptitle(f"PARS {rapor['sürüm']} · Türkçe dil benchmark’ı", fontweight="bold")
    eksen.set_title("0–9.999 kareler toplamı · süreç başlatma ve program yürütme", fontsize=10)
    sayi = len(rapor["hedefler"]) - len(sirali)
    sekil.text(.08, .015, f"1 ısınma + {rapor['tekrar']} ölçüm · grafiğe alınmayan hedef: {sayi}")
    sekil.tight_layout(rect=(0, .055, 1, 1))
    sekil.savefig(yol, dpi=160)
    plt.close(sekil)


def rapor_uret(ayar: dict, cikti: Path, tekrar: int) -> None:
    calistir(["docker", "pull", ayar["imaj"]], timeout=180)
    with tempfile.TemporaryDirectory(prefix="pars-benchmark-") as gecici:
        gecici_yol = Path(gecici)
        kume = gecici_yol / "suite"
        shutil.copytree(KUME / "programlar", kume / "programlar")
        shutil.copy2(KUME / "olc.py", kume)
        calistir([
            sys.executable, "-m", "pip", "download", "--disable-pip-version-check",
            "--only-binary=:all:", "--no-deps", "--require-hashes",
            "-r", str(KUME / "calisma-bagimliliklari.txt"), "--dest", str(kume / "deps"),
        ])
        herkes_okusun(kume)
        sonuclar = []
        for sira, hedef in enumerate(ayar["hedefler"]):
            dizin = gecici_yol / str(sira)
            dizin.mkdir()
            sonuc = hedef_olc(hedef, ayar, tekrar, dizin, kume)
            print(f"{sonuc['ad']}: {sonuc['durum']}", flush=True)
            sonuclar.append(sonuc)
    zorunlu = {"CPython", "PARS"}
    if any(h["durum"] != "geçti" for h in sonuclar if h["ad"] in zorunlu):
        raise ValueError(f"Temel hedefler çalışmadı: {sonuclar[:2]}")
    rapor = {
        "sürüm": __version__, "iş_yükü": ayar["is_yuku"], "beklenen": ayar["beklenen"],
        "imaj": ayar["imaj"], "mimari": platform.machine(), "sistem": platform.platform(),
        "zaman_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tekrar": tekrar, "girdi_sha256": girdi_ozeti(), "hedefler": sonuclar,
    }
    cikti.mkdir(parents=True, exist_ok=True)
    grafik_yaz(rapor, cikti / "benchmark.png")
    rapor["grafik_sha256"] = ozet(cikti / "benchmark.png")
    (cikti / "sonuclar.json").write_text(
        json.dumps(rapor, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )
    if any(hedef["durum"] == "altyapı_hatası" for hedef in sonuclar):
        raise ValueError("Benchmark altyapı hatası var. Ayrıntılar sonuclar.json dosyasında.")


def surum_kaydini_dogrula(ayar: dict, cikti: Path) -> None:
    rapor = json.loads((cikti / "sonuclar.json").read_text(encoding="utf-8"))
    if rapor["sürüm"] != __version__ or rapor["girdi_sha256"] != girdi_ozeti():
        raise ValueError(f"PARS {__version__} için benchmark raporunu güncelleyin.")
    if rapor["grafik_sha256"] != ozet(cikti / "benchmark.png"):
        raise ValueError("Benchmark görseli raporla uyuşmuyor.")
    adlar = [hedef["ad"] for hedef in ayar["hedefler"]]
    if adlar != [hedef["ad"] for hedef in rapor["hedefler"]] or rapor["tekrar"] < 5:
        raise ValueError("Sürüm benchmark'ı tüm hedefleri ve en az beş ölçümü içermeli.")
    for hedef in rapor["hedefler"]:
        if hedef["durum"] == "altyapı_hatası":
            raise ValueError(f"Benchmark altyapı hatası: {hedef['ad']}")
        if hedef["ad"] in {"CPython", "PARS"} and hedef["durum"] != "geçti":
            raise ValueError(f"Temel hedef geçmedi: {hedef['ad']}")
        if hedef["durum"] == "geçti" and len(hedef["örnekler_ms"]) != rapor["tekrar"]:
            raise ValueError(f"Ölçüm sayısı uyuşmuyor: {hedef['ad']}")
    plan = PLAN.read_text(encoding="utf-8")
    bolum = re.search(rf"^## {re.escape(__version__)}\s*$\n(.*?)(?=^## |\Z)", plan, re.M | re.S)
    if not bolum or not all(baslik in bolum[1] for baslik in ("Doğrulama", "Sonraki sürüm")):
        raise ValueError(f"TEST_VE_SURUM_PLANI.md içinde {__version__} kaydını güncelleyin.")
    print(f"PARS {__version__} test planı, benchmark sonuçları ve görseli doğrulandı.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tekrar", type=int, default=7)
    parser.add_argument("--çıktı", "--cikti", type=Path, default=KUME / "sonuclar" / __version__)
    parser.add_argument("--doğrula", "--dogrula", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.tekrar <= 25:
        parser.error("--tekrar 1 ile 25 arasında olmalı.")
    ayar = json.loads((KUME / "hedefler.json").read_text(encoding="utf-8"))
    try:
        if args.doğrula:
            surum_kaydini_dogrula(ayar, args.çıktı)
        else:
            rapor_uret(ayar, args.çıktı, args.tekrar)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as hata:
        parser.exit(1, f"Hata: {hata}\n")


if __name__ == "__main__":
    main()
