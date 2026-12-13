---
name: todo-archive
description: Räumt TODO.md auf, indem alle Einträge mit Status 🟢 Erledigt in TODO-done.md verschoben werden (gleiches Tabellenformat, Legenden und Gruppen). Verwenden bei "todo aufräumen", "erledigte TODOs archivieren", "todo archive" oder /todo-archive [Pfad] [--dry].
---

# todo archive `[Pfad] [--dry]`

Verschiebt alle Zeilen mit Status 🟢 Erledigt aus der TODO-Datei in `TODO-done.md` im selben Verzeichnis. Pfad optional, Standard `TODO.md` im Projektstamm. `--dry`: nur anzeigen, was verschoben würde, nichts schreiben.

## Ablauf

1. Datei lesen. Fehlt sie: abbrechen und `todo-init` nennen.
2. Mit dem Skript unten verschieben, nicht von Hand. Zuerst immer `--dry` laufen lassen und das Ergebnis dem Nutzer nennen (Anzahl, IDs). Keine erledigten Einträge: das melden und enden.
3. Ohne `--dry` im Aufruf: danach den echten Lauf ausführen. Bei `--dry` hier enden.
4. Prüfen: `python3 ~/.claude/skills/todo-init/check_todo.py <TODO.md> <TODO-done.md>` ausführen (Fehler beheben bzw. melden). Dann (`git diff --stat`): Zeilenzahl in `TODO.md` sank genau um die Zahl der verschobenen Einträge, `TODO-done.md` stieg um dieselbe Zahl, keine ID doppelt oder verloren.
5. Nicht committen und nicht pushen. Im Bericht nennen, dass beide Dateien geändert sind.

## Verhalten

- **Auswahl:** Zeilen, deren Status-Zelle (letzte Zelle) `🟢` enthält. Alles andere, auch Titel, Legenden und `## Gruppen`, bleibt in `TODO.md` unverändert.
- **`TODO-done.md`:** Fehlt sie, wird sie angelegt: Titel `# TODOs (erledigt)`, Legenden, Tabellenkopf und Gruppen-Legende aus `TODO.md` übernommen. Existiert sie, werden die Zeilen in die Tabelle eingefügt.
- **Sortierung in `TODO-done.md`:** Gruppen in der Reihenfolge der Legende, innerhalb der Gruppe Nummer absteigend (wie `todo-sort`).
- **Doppelte ID** in `TODO-done.md`: nicht verschieben, die Zeile bleibt in `TODO.md`, im Bericht nennen.
- **Zeilentext** wird byte-genau übernommen, auch die Commit-Spalte.
- **Verweise:** Offene Einträge, die auf verschobene IDs verweisen, bleiben unverändert; ihre Beschreibung nennt weiter die ID, die nun in `TODO-done.md` steht. Das im Bericht erwähnen, falls es solche Verweise gibt (`grep` nach den IDs in `TODO.md`).

## Skript

```bash
python3 - "$DATEI" "$MODUS" <<'PY'
import re, sys, os
pfad = sys.argv[1]
dry = len(sys.argv) > 2 and sys.argv[2] == "--dry"
text = open(pfad, encoding="utf-8").read()
zeilen = text.split("\n")
row = re.compile(r"^\|\s*([A-Z])-(\d+)([a-z]*)\s*\|")
fertig = [i for i, z in enumerate(zeilen) if row.match(z) and "🟢" in z.rstrip().rstrip("|").split("|")[-1]]
if not fertig:
    print("keine erledigten Eintraege"); sys.exit(0)
ziel = os.path.join(os.path.dirname(os.path.abspath(pfad)), "TODO-done.md")
if os.path.exists(ziel):
    dt = open(ziel, encoding="utf-8").read().split("\n")
else:
    kopf_ende = next(i for i, z in enumerate(zeilen) if z.startswith("|--"))
    dt = list(zeilen[:kopf_ende + 1])
    dt[0] = "# TODOs (erledigt)"
    gi = next((i for i, z in enumerate(zeilen) if z.startswith("## Gruppen")), None)
    dt += [""] + (zeilen[gi:] if gi is not None else [])
vorhandene = {m.group(0) for z in dt if (m := re.match(r"^\|\s*[A-Z]-\d+[a-z]*\s*\|", z))}
neu = [zeilen[i] for i in fertig if row.match(zeilen[i]).group(0) not in vorhandene]
uebersprungen = [zeilen[i].split("|")[1].strip() for i in fertig if row.match(zeilen[i]).group(0) in vorhandene]
verschoben = {i for i in fertig if zeilen[i] in neu}
print("verschoben:", ", ".join(z.split("|")[1].strip() for z in neu) or "-")
if uebersprungen:
    print("uebersprungen (ID schon in TODO-done.md):", ", ".join(uebersprungen))
if dry:
    sys.exit(0)
gruppen = re.findall(r"\*\*([A-Z])\*\*", "\n".join(dt).split("## Gruppen")[-1])
rang = {g: i for i, g in enumerate(gruppen)}
idx = [i for i, z in enumerate(dt) if row.match(z)]
start = idx[0] if idx else next(i for i, z in enumerate(dt) if z.startswith("|--")) + 1
ende = idx[-1] + 1 if idx else start
if idx and idx != list(range(idx[0], idx[0] + len(idx))):
    sys.exit("Tabelle in TODO-done.md nicht zusammenhaengend, Abbruch")
def schl(z):
    g, n, s = row.match(z).groups()
    return (rang.get(g, len(rang)), -int(n), [-ord(c) for c in s])
dt[start:ende] = sorted(dt[start:ende] + neu, key=schl)
open(ziel, "w", encoding="utf-8").write("\n".join(dt) if dt[-1] == "" else "\n".join(dt) + "\n")
open(pfad, "w", encoding="utf-8").write("\n".join(z for i, z in enumerate(zeilen) if i not in verschoben))
PY
```

`$DATEI` ist der Pfad, `$MODUS` ist `--dry` oder leer.

## Rückmeldung

Eine Zeile: Anzahl verschoben, IDs, ggf. übersprungene IDs und Verweise aus offenen Einträgen auf verschobene IDs.
