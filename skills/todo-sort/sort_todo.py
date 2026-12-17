#!/usr/bin/env python3
"""Sortiert die TODO-Tabelle absteigend nach ID.

Aufruf: python3 ${CLAUDE_PLUGIN_ROOT}/skills/todo-sort/sort_todo.py [TODO.md] [strikt]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "todo-init"))
from todo_common import ROW_RE, gruppen_rang, sortschluessel, tabellenzeilen  # noqa: E402

args = [a for a in sys.argv[1:] if a != "strikt"]
strikt = "strikt" in sys.argv[1:]
pfad = args[0] if args else "TODO.md"
text = open(pfad, encoding="utf-8").read()
zeilen = text.split("\n")
idx = tabellenzeilen(zeilen)
if not idx:
    sys.exit("keine Tabellenzeilen mit ID gefunden")
if idx != list(range(idx[0], idx[0] + len(idx))):
    sys.exit("Tabellenzeilen nicht zusammenhaengend, Abbruch")
rang = gruppen_rang(text)
block = zeilen[idx[0]:idx[-1] + 1]
zeilen[idx[0]:idx[-1] + 1] = sorted(block, key=lambda z: sortschluessel(z, rang, strikt))
open(pfad, "w", encoding="utf-8").write("\n".join(zeilen))
print(len(block), "Zeilen sortiert")

gesehen, doppelt = set(), []
for z in block:
    g, n, suf = ROW_RE.match(z).groups()
    i = f"{g}-{n}{suf}"
    if i in gesehen:
        doppelt.append(i)
    gesehen.add(i)
if doppelt:
    print("doppelte IDs (nicht geaendert):", ", ".join(doppelt))
