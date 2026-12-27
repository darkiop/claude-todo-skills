#!/usr/bin/env python3
"""Prueft eine TODO-Datei im Format von todo:init. Exit 1 bei Fehlern.

Aufruf: python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py [TODO.md ...]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from todo_common import ID_RE, ROW_RE, hat_erstellt, zellen  # noqa: E402

STATUS = {"🔵 Offen", "🟡 In Arbeit", "🟢 Erledigt", "⚪ Zurückgestellt", "🔴 Blockiert"}
PRIO = {"🔥 Hoch", "🔸 Mittel", "🔹 Niedrig"}
DATUM = re.compile(r"^(\d{4}-\d{2}-\d{2})?$")
HASHES = re.compile(r"^[0-9a-f]{7,40}(, [0-9a-f]{7,40})*$")
# Hash in Text: mind. eine Ziffer und ein Buchstabe a-f, damit Woerter wie "deadbeef" nicht zaehlen
HASH_IM_TEXT = re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")


def pruefe(pfad):
    fehler, warnungen, ids = [], [], {}
    text = open(pfad, encoding="utf-8").read()
    zeilen = text.split("\n")
    if "## Gruppen" not in text:
        fehler.append(f"{pfad}: Abschnitt '## Gruppen' fehlt")
    gruppen = set(re.findall(r"\*\*([A-Z])\*\*", text.split("## Gruppen")[-1]))
    tabelle = [(n, z) for n, z in enumerate(zeilen, 1) if z.startswith("|")]
    if not tabelle or not tabelle[0][1].startswith("| ID") or len(tabelle) < 2 or not tabelle[1][1].startswith("|--"):
        fehler.append(f"{pfad}: Tabellenkopf '| ID | ...' mit Trennzeile fehlt")
    if tabelle and not hat_erstellt(zeilen):
        skript = os.path.join(os.path.dirname(os.path.abspath(__file__)), "migrate_todo.py")
        fehler.append(f"{pfad}: Spalte 'Erstellt' fehlt, migrieren mit: python3 {skript} {pfad}")
        return fehler, warnungen
    for n, z in tabelle[2:]:
        if not ROW_RE.match(z):
            fehler.append(f"{pfad}:{n}: Tabellenzeile ohne gueltige ID (Format X-01)")
            continue
        c = zellen(z)
        if len(c) != 7:
            fehler.append(f"{pfad}:{n}: {len(c)} Zellen statt 7 (ein `|` im Text? Escapen oder umschreiben)")
            continue
        i, erstellt, summary, desc, prio, commit, status = c
        if not ID_RE.match(i):
            fehler.append(f"{pfad}:{n}: ungueltige ID {i!r}")
        if i in ids:
            fehler.append(f"{pfad}:{n}: ID {i} doppelt (erste in Zeile {ids[i]})")
        ids[i] = n
        if gruppen and i[:1] not in gruppen:
            warnungen.append(f"{pfad}:{n}: Gruppe {i[:1]} fehlt unter '## Gruppen'")
        if not summary or not desc:
            fehler.append(f"{pfad}:{n}: {i} Summary oder Description leer")
        if not DATUM.match(erstellt):
            fehler.append(f"{pfad}:{n}: {i} Erstellt {erstellt!r}: YYYY-MM-DD oder leer")
        if prio not in PRIO:
            fehler.append(f"{pfad}:{n}: {i} Prio {prio!r} nicht in der Legende")
        if status not in STATUS:
            fehler.append(f"{pfad}:{n}: {i} Status {status!r} nicht in der Legende")
        if commit and not HASHES.match(commit):
            fehler.append(f"{pfad}:{n}: {i} Commit-Zelle {commit!r}: nur Kurz-Hashes, kommagetrennt, ohne Backticks")
        if HASH_IM_TEXT.search(desc):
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


if __name__ == "__main__":
    main()
