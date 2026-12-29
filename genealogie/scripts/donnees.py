"""Entrées locales pour les deux vues d’ascendance."""
import csv
import re
from collections import defaultdict
from pathlib import Path


def read_csv(path, required, optional=()):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=";")
        missing = set(required) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path.name} — colonnes manquantes : {', '.join(sorted(missing))}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}, ligne {reader.line_num} — nombre de champs incorrect")
            yield {key: row.get(key, "").strip() for key in (*required, *optional)}


def tables(folder):
    people, links, events = {}, [], []
    for row in read_csv(folder / "personnes.csv", ("id", "prenoms", "nom_naissance"), ("sexe", "vivant", "metier")):
        key = row["id"]
        if not key or key in people:
            raise ValueError(f"Identifiant vide ou en double dans personnes.csv : {key}")
        people[key] = row
    for link in read_csv(folder / "liens.csv", ("personne_a", "personne_b", "type"), ("niveau",)):
        if link["type"] == "parent de":
            links.append(link)
    path = folder / "evenements.csv"
    if path.exists():
        for event in read_csv(path, ("personne", "type", "date"), ("lieu", "niveau", "precision")):
            if event["type"] in ("naissance", "décès"):
                events.append(event)
    return people, links, events


def gedcom(path):
    """Lire les individus, familles et événements principaux d’un GEDCOM UTF-8."""
    people, families, events = {}, defaultdict(list), []
    person = family = event = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        parts = line.split(maxsplit=2)
        if len(parts) < 2 or not parts[0].isdigit():
            raise ValueError("Ligne GEDCOM incorrecte")
        level, tag = int(parts[0]), parts[1]
        value = parts[2] if len(parts) == 3 else ""
        if level == 0:
            person = family = event = None
            if value == "INDI":
                key = tag.strip("@")
                if key in people:
                    raise ValueError(f"Identifiant GEDCOM en double : {key}")
                person = people[key] = dict(id=key, prenoms="", nom_naissance="", sexe="", vivant="", metier="")
            elif value == "FAM":
                family = tag
        elif level == 1:
            event = None
            if family and tag in ("HUSB", "WIFE", "CHIL"):
                families[family].append((tag, value.strip("@")))
            if not person:
                continue
            if tag == "NAME" and not person["prenoms"] and not person["nom_naissance"]:
                given, _, rest = value.partition("/")
                person.update(prenoms=given.strip(), nom_naissance=rest.split("/")[0].strip())
            elif tag == "SEX":
                person["sexe"] = value
            elif tag == "OCCU":
                person["metier"] = value
            elif tag in ("BIRT", "DEAT"):
                kind = "naissance" if tag == "BIRT" else "décès"
                event = dict(personne=person["id"], type=kind, date="", lieu="", niveau="", precision="")
                events.append(event)
                if tag == "DEAT" and value != "N":
                    person["vivant"] = "non"
        elif level == 2 and event and tag in ("DATE", "PLAC"):
            event["date" if tag == "DATE" else "lieu"] = value
    links = []
    for members in families.values():
        for role, child in members:
            if role == "CHIL":
                for parent_role, parent in members:
                    if parent_role in ("HUSB", "WIFE"):
                        links.append(dict(personne_a=parent, personne_b=child, niveau=""))
    return people, links, events


def load(path):
    if path.is_dir():
        return tables(path)
    if path.suffix.lower() in (".ged", ".gedcom"):
        return gedcom(path)
    raise ValueError("Indiquer un dossier de tableaux CSV ou un fichier GEDCOM UTF-8")


def year(value):
    found = re.search(r"\b\d{4}\b", value)
    return found.group() if found else ""
