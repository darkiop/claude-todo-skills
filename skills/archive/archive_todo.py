#!/usr/bin/env python3
"""Verschiebt Eintraege mit Status Erledigt oder Zurueckgestellt aus TODO.md nach TODO-done.md.

Aufruf: python3 ${CLAUDE_PLUGIN_ROOT}/skills/archive/archive_todo.py [TODO.md] [--dry]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "init"))
from todo_common import ROW_RE, gruppen_rang, hat_erstellt, sortschluessel, tabellenzeilen, zellen  # noqa: E402

dry = "--dry" in sys.argv[1:]
args = [a for a in sys.argv[1:] if a != "--dry"]
pfad = args[0] if args else "TODO.md"
zeilen = open(pfad, encoding="utf-8").read().split("\n")
fertig = [i for i in tabellenzeilen(zeilen) if any(s in zellen(zeilen[i])[-1] for s in ("🟢", "⚪"))]
if not fertig:
    print("keine erledigten oder zurueckgestellten Eintraege")
    sys.exit(0)

ziel = os.path.join(os.path.dirname(os.path.abspath(pfad)), "TODO-done.md")
if os.path.exists(ziel):
    dt = open(ziel, encoding="utf-8").read().split("\n")
else:
    kopf_ende = next(i for i, z in enumerate(zeilen) if z.startswith("|--"))
    dt = list(zeilen[:kopf_ende + 1])
    dt[0] = "# TODOs (erledigt)"
    gi = next((i for i, z in enumerate(zeilen) if z.startswith("## Gruppen")), None)
    dt += [""] + (zeilen[gi:] if gi is not None else [])

if hat_erstellt(dt) != hat_erstellt(zeilen):
    sys.exit("Spalten von TODO.md und TODO-done.md verschieden, erst migrate_todo.py ausfuehren")

vorhandene = {ROW_RE.match(z).group(0) for z in dt if ROW_RE.match(z)}
verschoben = [i for i in fertig if ROW_RE.match(zeilen[i]).group(0) not in vorhandene]
uebersprungen = [i for i in fertig if i not in verschoben]
neu = [zeilen[i] for i in verschoben]
print("verschoben:", ", ".join(zellen(z)[0] for z in neu) or "-")
if uebersprungen:
    print("uebersprungen (ID schon in TODO-done.md):", ", ".join(zellen(zeilen[i])[0] for i in uebersprungen))
if dry:
    sys.exit(0)

rang = gruppen_rang("\n".join(dt))
idx = tabellenzeilen(dt)
start = idx[0] if idx else next(i for i, z in enumerate(dt) if z.startswith("|--")) + 1
ende = idx[-1] + 1 if idx else start
if idx and idx != list(range(idx[0], idx[0] + len(idx))):
    sys.exit("Tabelle in TODO-done.md nicht zusammenhaengend, Abbruch")
dt[start:ende] = sorted(dt[start:ende] + neu, key=lambda z: sortschluessel(z, rang))
open(ziel, "w", encoding="utf-8").write("\n".join(dt) if dt[-1] == "" else "\n".join(dt) + "\n")
weg = set(verschoben)
open(pfad, "w", encoding="utf-8").write("\n".join(z for i, z in enumerate(zeilen) if i not in weg))
