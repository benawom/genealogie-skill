"""Vérifier les dates, les références et les pièces locales d’une généalogie CSV."""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from donnees import read_csv


# La référence doit être celle de l’acte qui nomme ce parent.
DEATH_BEFORE = re.compile(
    r"\b(?:mort|décédé)e?(?: à [^.;,()]+?)? avant (?:le )?"
    r"(?:\d{1,2}/\d{1,2}/|[a-zéû]+ )?(\d{4})\s*\((S\d+)\)", re.I
)
DATE = re.compile(r"\d{4}(?:-\d{2}(?:-\d{2})?)?")


def later_than(proposed, act):
    """Comparer seulement les composantes communes, sans inventer de jour ou de mois."""
    if not DATE.fullmatch(proposed) or not DATE.fullmatch(act):
        return False
    length = min(len(proposed), len(act))
    return proposed[:length] > act[:length]


def missing_documents(folder, sources):
    """Les chemins de pièces sont relatifs au dossier qui contient les tableaux."""
    root = folder.parent.resolve()
    for row in sources:
        # Une adresse peut contenir plusieurs chemins complets et des commentaires.
        for item in re.split(r"\s+et\s+|;|,\s+", row["adresse"]):
            address = item.strip()
            if not address.startswith(("actes/", "documents/")):
                continue
            path = (root / address).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                yield f"DOCUMENT {row['id']} : pièce locale introuvable ({address})"


def verify(folder):
    people = {}
    for row in read_csv(folder / "personnes.csv", ("id", "note"), ("prenoms", "nom_naissance", "sexe")):
        key = row["id"]
        if not key or key in people:
            raise ValueError(f"Identifiant vide ou en double dans personnes.csv : {key}")
        people[key] = row
    records = list(read_csv(folder / "sources.csv", ("id",), ("adresse",)))
    sources = {row["id"] for row in records}
    warnings = set(missing_documents(folder, records))
    acts, deaths, births = defaultdict(list), defaultdict(list), defaultdict(list)
    for event in read_csv(folder / "evenements.csv", ("personne", "type", "date", "source", "niveau"),
                          ("avec", "precision")):
        if event["type"] == "décès" and event["precision"] != "avant":
            deaths[event["personne"]].append(event)
        if event["type"] == "naissance" and not event["precision"]:
            births[event["personne"]].append(event)
        if event["niveau"] == "prouvé" and DATE.fullmatch(event["date"]):
            for person in {event["personne"], event["avec"]} - {""}:
                acts[person, event["source"], event["date"][:4]].append(event)

    def name(key):
        person = people[key]
        return f"{person['prenoms']} {person['nom_naissance']}".strip() or key

    checked, conflicts = set(), set()
    for link in read_csv(folder / "liens.csv", ("personne_a", "personne_b", "type", "source", "niveau")):
        if link["type"] != "parent de" or link["niveau"] == "écarté":
            continue
        parent, child, source = link["personne_a"], link["personne_b"], link["source"]
        if parent not in people or child not in people:
            raise ValueError(f"Personne absente des tableaux : {parent} ou {child}")
        if link["niveau"] == "prouvé" and source not in sources:
            warnings.add(f"SOURCE {parent} → {child} : référence absente ou inconnue ({source or 'vide'})")
        if people[parent]["sexe"].upper() == "F":
            for birth in births[child]:
                for death in deaths[parent]:
                    if not death["precision"] and later_than(birth["date"], death["date"]):
                        warnings.add(
                            f"CHRONOLOGIE {name(child)} ({child}) : naissance {birth['date']} "
                            f"({birth['source']}) après le décès de {name(parent)} ({parent}) "
                            f"le {death['date']} ({death['source']})"
                        )
        if link["niveau"] != "prouvé" or source not in sources:
            continue
        for year, ref in DEATH_BEFORE.findall(people[parent]["note"]):
            candidates = acts[child, ref, year]
            if ref != source or len(candidates) != 1:
                continue
            act = candidates[0]
            for death in deaths[parent]:
                proposed = death["date"]
                if not DATE.fullmatch(proposed):
                    continue
                checked.add((parent, child, ref, proposed, death["source"]))
                if later_than(proposed, act["date"]):
                    label = "vers " if death["precision"] == "vers" else ""
                    conflicts.add(
                        f"CONFLICT {name(parent)} ({parent}) : décès {label}{proposed} "
                        f"({death['source']}, {death['niveau']}) ; décès antérieur à l’acte "
                        f"de {act['type']} de {name(child)} du {act['date']} ({ref})"
                    )
    return len(checked), sorted(conflicts), sorted(warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tables", type=Path, help="Dossier contenant les quatre tableaux CSV")
    args = parser.parse_args()
    try:
        checked, conflicts, warnings = verify(args.tables)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    for message in conflicts:
        print(message)
    print(f"Comparaisons effectuées : {checked} | Conflits à vérifier : {len(conflicts)}")
    for message in warnings:
        print(message)
    print(f"Autres signalements : {len(warnings)}")


if __name__ == "__main__":
    main()
