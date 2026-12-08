# -*- coding: utf-8 -*-
"""
Iki projeyi (4 ve 5 sinifli) sirayla calistiran yonetici betik.

Kullanim (BASLAT_*.bat dosyalari bunu sizin yerinize cagirir):
    python calistir.py --proje4 C:\\...\\pediatrik_kirik --proje5 C:\\...\\bes_sinif --mod sinama
    python calistir.py --proje4 ... --proje5 ... --mod tam [--opsiyonel]

Ne yapar:
  1) Paketteki src\\revizyon*.py dosyalarini her iki projenin src klasorune kopyalar
     (yalnizca bu bes yeni dosya; projedeki baska hicbir dosyaya dokunmaz).
  2) Her proje icin kendi sanal ortamindaki python'u (.venv\\Scripts\\python.exe) kullanir.
  3) mod=sinama : kontrol + kisa deneme (outputs\\REVIZYON_DENEME, gercek sonuclara karismaz)
     mod=tam    : A evresi (egitimsiz analizler, iki proje) -> ilk zip'ler
                  B evresi (GPU deneyleri, iki proje)       -> son zip'ler
  4) Bir asama hata verirse ayni projenin ona bagli olmayan asamalarina ve diger projeye devam eder;
     sonunda her asamanin durumunu tablo halinde yazar.
  5) Ekrana yazilan her sey ayrica  REVIZYON_KAYIT_<tarih>.txt  dosyasina kaydedilir.
Yarida kalirsa ayni .bat dosyasini yeniden calistirin; tamamlanan egitimler atlanir.
"""
import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

PAKET = Path(__file__).resolve().parent
DOSYALAR = ["revizyon.py", "revizyon_egit.py", "revizyon_analiz.py", "revizyon_istatistik.py", "revizyon_hoca.py"]
KAYIT = None


def yaz(s=""):
    print(s, flush=True)
    if KAYIT:
        with open(KAYIT, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def python_bul(proje: Path) -> str:
    for aday in (proje / ".venv" / "Scripts" / "python.exe", proje / "venv" / "Scripts" / "python.exe",
                 proje / ".venv" / "bin" / "python", proje / "venv" / "bin" / "python"):
        if aday.exists():
            return str(aday)
    yaz(f"  [i] {proje} icinde .venv bulunamadi; bu betigi calistiran python kullanilacak: {sys.executable}")
    return sys.executable


def hazirla(proje: Path, etiket: str) -> bool:
    if not (proje / "src").is_dir():
        yaz(f"[HATA] {etiket}: '{proje}\\src' klasoru yok. .bat dosyasindaki yolu kontrol edin.")
        return False
    if not (proje / "src" / "train_stage1.py").exists():
        yaz(f"[HATA] {etiket}: src\\train_stage1.py yok; bu klasor dogru proje degil gibi gorunuyor.")
        return False
    for ad in DOSYALAR:
        shutil.copy2(PAKET / "src" / ad, proje / "src" / ad)
    yaz(f"  {etiket}: 5 revizyon dosyasi src klasorune kopyalandi.")
    return True


def asama(proje: Path, py: str, ad: str, ekler=()) -> bool:
    komut = [py, "-u", "-m", "src.revizyon", "--asama", ad, *ekler]
    yaz(f"\n>>> [{proje.name}] python -m src.revizyon --asama {ad} {' '.join(ekler)}")
    t0 = time.time()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    p = subprocess.Popen(komut, cwd=proje, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace", bufsize=1, env=env)
    for satir in p.stdout:
        yaz(satir.rstrip("\n"))
    p.wait()
    ok = p.returncode == 0
    yaz(f"<<< [{proje.name}] {ad}: {'TAMAM' if ok else 'HATA/DURDU'} ({(time.time() - t0) / 60:.1f} dk)")
    return ok


def main() -> int:
    global KAYIT
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--proje4", required=True)
    ap.add_argument("--proje5", required=True)
    ap.add_argument("--mod", choices=["sinama", "tam"], required=True)
    ap.add_argument("--opsiyonel", action="store_true", help="kat ve gurultu asamalarini da calistir")
    ap.add_argument("--ek", default="", help="her asamaya eklenecek ek argumanlar (ornek: \"--batch-size 16\")")
    a = ap.parse_args()
    KAYIT = PAKET / f"REVIZYON_KAYIT_{a.mod}_{dt.datetime.now():%Y%m%d_%H%M}.txt"

    projeler = []
    for etiket, yol in (("4 sinifli", a.proje4), ("5 sinifli", a.proje5)):
        p = Path(yol.strip().strip('"'))
        if hazirla(p, etiket):
            projeler.append((etiket, p, python_bul(p)))
    if not projeler:
        return 1
    durum = []

    ortak = a.ek.split()

    def calis(etiket, p, py, ad, ekler=()):
        ok = asama(p, py, ad, list(ekler) + ortak)
        durum.append((etiket, ad, "TAMAM" if ok else "HATA"))
        return ok

    if a.mod == "sinama":
        for etiket, p, py in projeler:
            if calis(etiket, p, py, "kontrol"):
                calis(etiket, p, py, "hepsi", ["--deneme", "--opsiyonel"])
    else:
        # A evresi: egitim gerektirmeyen asamalar (1-2 saat/proje), ilk zip'ler
        tamam = {}
        for etiket, p, py in projeler:
            tamam[etiket] = calis(etiket, p, py, "kontrol")
            if not tamam[etiket]:
                continue
            liste = ["tahmin", "kalibrasyon", "dondurme"] + (["e7"] if etiket.startswith("4") else []) + ["analiz"]
            for s in liste:
                calis(etiket, p, py, s)
            calis(etiket, p, py, "paket")
        yaz("\n" + "=" * 70 + "\nA EVRESI BITTI. outputs\\REVIZYON_SONUC_*.zip dosyalarini simdi gonderebilirsiniz;"
            "\nB evresi (GPU deneyleri) kendiliginden basliyor.\n" + "=" * 70)
        # B evresi: GPU deneyleri
        gpu = ["tohum", "nadir", "adim", "pilot", "egri"] + (["kat", "gurultu"] if a.opsiyonel else [])
        for etiket, p, py in projeler:
            if not tamam.get(etiket):
                continue
            for s in gpu:
                calis(etiket, p, py, s)
            calis(etiket, p, py, "analiz")
            calis(etiket, p, py, "paket")

    yaz("\n" + "=" * 70 + "\nOZET")
    for etiket, ad, d in durum:
        yaz(f"  {etiket:<10} {ad:<12} {d}")
    hatali = [x for x in durum if x[2] != "TAMAM"]
    if a.mod == "sinama":
        yaz("\nSinama zip'lerini (_DENEME) gondermenize gerek yok; OZET'te hepsi TAMAM ise 2_TAM_CALISTIR.bat'a gecin."
            "\nHATA varsa yalnizca asagidaki kayit dosyasini gonderin.")
    yaz("\nBana gonderilecekler:" if a.mod == "tam" else "\nOlusan dosyalar:")
    for etiket, p, _ in projeler:
        for z in sorted((p / "outputs").glob("REVIZYON_SONUC_*.zip")):
            yaz(f"  {z}")
    yaz(f"  {KAYIT}")
    if hatali:
        yaz("\n[!] Hata veren asamalar var. Kayit dosyasini da gonderin; ayni .bat dosyasini yeniden "
            "calistirdiginizda tamamlananlar atlanir.")
    else:
        yaz("\n[BITTI] Butun asamalar tamamlandi.")
    return 1 if hatali else 0


if __name__ == "__main__":
    sys.exit(main())
