import json
import re
from pathlib import Path
from collections import defaultdict

SOURCE = Path("videos.json")
DOSSIER = Path("catalog/video")

REGLES = {
    "baabel": [r"\bBAABEL\b"],
    "tuumaal": [r"\bTUUMAAL\b"],
    "on-se-dit-les-gbe": [
        r"ON\s*SE\s*DIT\s*LES\s*GB[EÊ]",
        r"\bOSDLG\b",
        r"WE\s*SAY\s*THE\s*GB[EÊ]",
        r"ONSEDITLESGBE"
    ],
    "cdjinzin": [r"C['’]?DJINZIN"],
    "dimanche-garba": [r"DIMANCHE\s*GARBA"],
    "confidences": [r"\bCONFIDENCES\b"],
    "viens-chez-moi": [r"VIENS\s*CHEZ\s*MOI"]
}

NOMS = {
    "baabel": "BAABEL",
    "tuumaal": "TUUMAAL",
    "on-se-dit-les-gbe": "ON SE DIT LES GBÊ",
    "cdjinzin": "C'DJINZIN",
    "dimanche-garba": "DIMANCHE GARBA",
    "confidences": "CONFIDENCES",
    "viens-chez-moi": "VIENS CHEZ MOI"
}

with SOURCE.open(encoding="utf-8") as f:
    donnees = json.load(f)

catalogues = defaultdict(dict)

for video in donnees.get("entries") or []:
    titre = (video.get("title") or "").strip()
    identifiant = video.get("id")

    if not titre or not identifiant:
        continue

    for catalogue, motifs in REGLES.items():
        if any(re.search(m, titre, re.IGNORECASE) for m in motifs):
            item = {
                "id": identifiant,
                "name": titre,
                "type": "video",
                "sources": [{
                    "url": f"https://www.youtube.com/watch?v={identifiant}",
                    "name": "YouTube"
                }]
            }

            miniatures = video.get("thumbnails") or []
            if miniatures:
                item["images"] = {
                    "thumbnail": miniatures[-1].get("url")
                }

            duree = video.get("duration")
            if duree is not None:
                item["runtime"] = int(duree)

            catalogues[catalogue][identifiant] = item

DOSSIER.mkdir(parents=True, exist_ok=True)

for catalogue, videos in catalogues.items():
    contenu = {
        "items": list(videos.values()),
        "nextCursor": None,
        "directory": {
            "name": NOMS[catalogue],
            "description":
                f"Vidéos de l'émission {NOMS[catalogue]} sur A+ Ivoire."
        }
    }

    chemin = DOSSIER / f"{catalogue}.json"
    chemin.write_text(
        json.dumps(contenu, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"{NOMS[catalogue]} : {len(videos)} vidéos")

print("\nCatalogues régénérés.")
