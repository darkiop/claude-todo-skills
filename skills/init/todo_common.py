"""Gemeinsame Bausteine der todo-Skills (Regex, Zellen, Sortierung)."""
import re

ID_PATTERN = r"[A-Z]-\d+[a-z]*"
ID_RE = re.compile(rf"^{ID_PATTERN}$")
ROW_RE = re.compile(rf"^\|\s*([A-Z])-(\d+)([a-z]*)\s*\|")


def zellen(zeile):
    return [c.strip() for c in zeile.strip().strip("|").split("|")]


def hat_erstellt(zeilen):
    kopf = next((z for z in zeilen if z.startswith("| ID")), "")
    return "Erstellt" in zellen(kopf)


def gruppen_rang(text):
    """Gruppenbuchstaben in der Reihenfolge von '## Gruppen' -> Rang."""
    buchstaben = re.findall(r"\*\*([A-Z])\*\*", text.split("## Gruppen")[-1])
    return {g: i for i, g in enumerate(buchstaben)}


def sortschluessel(zeile, rang, strikt=False):
    g, n, s = ROW_RE.match(zeile).groups()
    suffix = [-ord(c) for c in s]
    if strikt:
        return (-ord(g), -int(n), suffix)
    return (rang.get(g, len(rang)), -int(n), suffix)


def tabellenzeilen(zeilen):
    """Indizes der Zeilen mit gueltiger ID am Anfang."""
    return [i for i, z in enumerate(zeilen) if ROW_RE.match(z)]
