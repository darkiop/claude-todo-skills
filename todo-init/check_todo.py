#!/usr/bin/env python3
"""Prueft eine TODO-Datei im Format von todo-init. Exit 1 bei Fehlern.

Aufruf: python3 ~/.claude/skills/todo-init/check_todo.py [TODO.md ...]
"""
import re
import sys

STATUS = {"🔵 Offen", "🟡 In Arbeit", "🟢 Erledigt", "⚪ Zurückgestellt", "🔴 Blockiert"}
PRIO = {"🔥 Hoch", "🔸 Mittel", "🔹 Niedrig"}
ID = re.compile(r"^[A-Z]-\d+[a-z]?$")
HASHES = re.compile(r"^[0-9a-f]{7,40}(, [0-9a-f]{7,40})*$")
ROW = re.compile(r"^\|\s*[A-Z]-\d")


def pruefe(pfad):
    fehler, warnungen, ids = [], [], {}
    zeilen = open(pfad, encoding="utf-8").read().split("\n")
    gruppen = set(re.findall(r"\*\*([A-Z])\*\*", "\n".join(zeilen).split("## Gruppen")[-1]))
    for n, z in enumerate(zeilen, 1):
        if not ROW.match(z):
            continue
        zellen = [c.strip() for c in z.strip().strip("|").split("|")]
        if len(zellen) != 6:
            fehler.append(f"{pfad}:{n}: {len(zellen)} Zellen statt 6 (ein `|` im Text? Escapen oder umschreiben)")
            continue
        i, summary, desc, prio, commit, status = zellen
        if not ID.match(i):
            fehler.append(f"{pfad}:{n}: ungueltige ID {i!r}")
        if i in ids:
            fehler.append(f"{pfad}:{n}: ID {i} doppelt (erste in Zeile {ids[i]})")
        ids[i] = n
        if gruppen and i[:1] not in gruppen:
            warnungen.append(f"{pfad}:{n}: Gruppe {i[:1]} fehlt unter '## Gruppen'")
        if not summary or not desc:
            fehler.append(f"{pfad}:{n}: {i} Summary oder Description leer")
        if prio not in PRIO:
            fehler.append(f"{pfad}:{n}: {i} Prio {prio!r} nicht in der Legende")
        if status not in STATUS:
            fehler.append(f"{pfad}:{n}: {i} Status {status!r} nicht in der Legende")
        if commit and not HASHES.match(commit):
            fehler.append(f"{pfad}:{n}: {i} Commit-Zelle {commit!r}: nur Kurz-Hashes, kommagetrennt, ohne Backticks")
        if re.search(r"\b[0-9a-f]{7,40}\b", desc) and re.search(r"\b[0-9a-f]{7,40}\b", desc).group(0).strip("0123456789") != "":
            warnungen.append(f"{pfad}:{n}: {i} Hash in der Description (gehoert in die Spalte Commit)")
        if status == "🟢 Erledigt" and not commit:
            warnungen.append(f"{pfad}:{n}: {i} erledigt ohne Commit")
    return fehler, warnungen


def main():
    pfade = sys.argv[1:] or ["TODO.md"]
    ok = True
    for p in pfade:
        f, w = pruefe(p)
        for m in f:
            print("FEHLER:", m)
        for m in w:
            print("Hinweis:", m)
        ok = ok and not f
    print("ok" if ok else "FEHLER gefunden")
    sys.exit(0 if ok else 1)


main()
