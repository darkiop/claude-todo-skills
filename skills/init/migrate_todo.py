#!/usr/bin/env python3
"""Ergaenzt die Spalte 'Erstellt' in TODO.md und TODO-done.md daneben. Committet nicht.

Aufruf: python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/migrate_todo.py [TODO.md] [--dry]
Datum: aeltester Commit, der die Zeile der ID in einer der beiden Dateien angefasst hat,
ohne Treffer bleibt die Zelle leer.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from todo_common import ROW_RE, hat_erstellt, zellen  # noqa: E402


def erstellt_am(ordner, namen, todo_id):
    r = subprocess.run(
        ["git", "-C", ordner, "log", "--format=%as", f"-G^\\|[[:space:]]*{todo_id}[[:space:]]*\\|", "--", *namen],
        capture_output=True, text=True)
    return min(r.stdout.split(), default="")


def einfuegen(zeile, zelle):
    """Zelle hinter der ID einsetzen, Rest der Zeile bleibt byte-genau."""
    vor, erste, rest = zeile.split("|", 2)
    return f"{vor}|{erste}|{zelle}|{rest}"


def main():
    dry = "--dry" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--dry"]
    pfad = os.path.abspath(args[0] if args else "TODO.md")
    ordner = os.path.dirname(pfad)
    pfade = list(dict.fromkeys([pfad, os.path.join(ordner, "TODO-done.md")]))
    namen = [os.path.basename(p) for p in pfade]
    for p in pfade:
        if p != pfad and not os.path.exists(p):
            continue
        zeilen = open(p, encoding="utf-8", newline="").read().split("\n")
        if hat_erstellt(zeilen):
            print(f"{p}: Spalte vorhanden, nichts zu tun")
            continue
        kopf = next((i for i, z in enumerate(zeilen) if z.startswith("| ID")), None)
        if kopf is None:
            sys.exit(f"{p}: kein Tabellenkopf '| ID | ...' (andere Formate: todo:convert)")
        zeilen[kopf] = einfuegen(zeilen[kopf], " Erstellt ")
        zeilen[kopf + 1] = einfuegen(zeilen[kopf + 1], "----------")
        anzahl = leer = 0
        for i, z in enumerate(zeilen):
            if ROW_RE.match(z):
                datum = erstellt_am(ordner, namen, zellen(z)[0])
                zeilen[i] = einfuegen(z, f" {datum} " if datum else " ")
                anzahl += 1
                leer += not datum
        if not dry:
            open(p, "w", encoding="utf-8", newline="").write("\n".join(zeilen))
        print(f"{p}: {anzahl} Zeilen {'wuerden ergaenzt' if dry else 'ergaenzt'}, {leer} ohne Datum")


if __name__ == "__main__":
    main()
