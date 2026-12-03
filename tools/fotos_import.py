"""Offizielle Produktfotos aus dem ARGE-Stammdatenexport (Speicher.xlsx + Ordner Bilder/) übernehmen.

Aufruf:
    python tools/fotos_import.py <Ordner mit Speicher.xlsx und Bilder/>

Je Speicher-TTNr wird das „Hauptbild Web“ aus dem Blatt „Artikel“ genommen, auf 480 px Höhe verkleinert und als
speicher/daten/speicher/fotos/<Bildname>.jpg abgelegt. Die Zuordnung TTNr → Bild steht in
speicher/daten/speicher_fotos.json. Danach `python tools/speicher_import.py` (ohne Excel) ausführen, damit
speicher.json und speicher.html die Fotos übernehmen. Das Excel selbst wird nicht eingecheckt.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import openpyxl
from PIL import Image

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))
from speicher.logik import DATEN  # noqa: E402

FOTOS = DATEN.parent / "speicher" / "fotos"
ZUORDNUNG = DATEN.parent / "speicher_fotos.json"
HOEHE = 480


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ordner", type=Path)
    a = ap.parse_args()
    wb = openpyxl.load_workbook(a.ordner / "Speicher.xlsx", read_only=True)
    zeilen = list(wb["Artikel"].iter_rows(values_only=True))
    kopf = zeilen[0]
    artikel = {str(z["Artikelnummer"]): z for z in (dict(zip(kopf, r)) for r in zeilen[1:]) if z["Artikelnummer"]}
    daten = json.loads(DATEN.read_text(encoding="utf-8"))
    zuordnung, fehlt = {}, []
    for s in daten["speicher"]:
        for t in s["ttnr"]:
            datei = (artikel.get(t) or {}).get("Hauptbild Web (abgeleitet)")
            quelle = a.ordner / "Bilder" / datei if datei else None
            if quelle and quelle.exists():
                name = Path(datei).stem.removesuffix("_web")
                ziel = FOTOS / f"{name}.jpg"
                if not ziel.exists():
                    im = Image.open(quelle).convert("RGB")
                    if im.height > HOEHE:
                        im = im.resize((round(im.width * HOEHE / im.height), HOEHE), Image.LANCZOS)
                    im.save(ziel, "JPEG", quality=85, optimize=True)
                zuordnung[t] = name
                break
        else:
            fehlt.append(s["name"])
    info = wb["Info"]
    ZUORDNUNG.write_text(json.dumps({"quelle": "ARGE-Stammdaten Speicher (Hauptbild Web)",
                                     "stand": next((str(r[1]) for r in info.iter_rows(values_only=True)
                                                    if r[0] == "Datenlieferung" and r[1]), ""),
                                     "fotos": dict(sorted(zuordnung.items()))}, ensure_ascii=False, indent=1) + "\n",
                         encoding="utf-8")
    print(f"{len(zuordnung)} Speicher mit Foto, {len(set(zuordnung.values()))} Bilder → {FOTOS}")
    if fehlt:
        print("ohne Foto:", ", ".join(fehlt))


if __name__ == "__main__":
    main()
