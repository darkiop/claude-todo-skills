---
name: todo-sort
description: Sortiert die Tabelle in TODO.md absteigend nach ID (höchste Nummer zuerst), ohne Inhalt zu ändern. Verwenden bei "todo sort", "TODO.md sortieren", "nach ID absteigend sortieren" oder /todo-sort [Pfad] [strikt].
---

# todo sort `[Pfad] [strikt]`

Sortiert die Zeilen der TODO-Tabelle (Format von `todo-init`) absteigend nach ID. Pfad optional, Standard `TODO.md` im Projektstamm. Fehlt die Datei: abbrechen und `todo-init` nennen.

## Sortierung

- **Standard:** nach Gruppe in der Reihenfolge des Abschnitts `## Gruppen`, innerhalb der Gruppe die Nummer numerisch absteigend (`T-35`, `T-03`, `T-02`, `T-01`, dann `A-06`, …). So bleiben Gruppen zusammen.
- **`strikt`:** reine ID-Folge absteigend über alle Gruppen: Buchstabe absteigend (Z bis A), dann Nummer numerisch absteigend.
- Nummern numerisch vergleichen, nie als Text (`T-10` vor `T-9`). Suffixe wie `P-15b` nach der Nummer sortieren: absteigend `P-15e` vor `P-15a`, beide nach `P-16`.
- Zeilen ohne erkennbare ID bleiben am Tabellenende in Originalreihenfolge und werden im Bericht genannt.

## Ablauf

1. Datei lesen. Tabellenkopf, Trennzeile, Zeilen und alles außerhalb der Tabelle (Titel, Legenden, `## Gruppen`) erkennen.
2. Mit Python sortieren, nicht von Hand. Nur Tabellenzeilen anfassen, Text der Zeilen byte-genau übernehmen. Zeilen mit `|` in Zellen (falsch formatiert) nicht zerlegen; ID steht in der ersten Zelle:

```bash
python3 - "$DATEI" "$MODUS" <<'PY'
import re, sys
pfad, modus = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
text = open(pfad, encoding="utf-8").read()
zeilen = text.split("\n")
idre = re.compile(r"^\|\s*([A-Z])-(\d+)([a-z]*)\s*\|")
# Gruppenreihenfolge aus "## Gruppen": **T** Theme · **A** ...
gruppen = re.findall(r"\*\*([A-Z])\*\*", text.split("## Gruppen")[-1])
rang = {g: i for i, g in enumerate(gruppen)}
idx = [i for i, z in enumerate(zeilen) if idre.match(z)]
if not idx:
    sys.exit("keine Tabellenzeilen mit ID gefunden")
if idx != list(range(idx[0], idx[0] + len(idx))):
    sys.exit("Tabellenzeilen nicht zusammenhaengend, Abbruch")
def schluessel(z):
    g, n, s = idre.match(z).groups()
    suffix = [-ord(c) for c in s]
    if modus == "strikt":
        return (-ord(g), -int(n), suffix)
    return (rang.get(g, len(rang)), -int(n), suffix)
sortiert = sorted(zeilen[idx[0]:idx[-1] + 1], key=schluessel)
zeilen[idx[0]:idx[-1] + 1] = sortiert
open(pfad, "w", encoding="utf-8").write("\n".join(zeilen))
print(len(sortiert), "Zeilen sortiert")
PY
```

   `$DATEI` ist der Pfad, `$MODUS` ist `strikt` oder leer.
3. Prüfen: `python3 ~/.claude/skills/todo-init/check_todo.py <Datei>` ausführen (Fehler beheben bzw. melden). Anzahl der Tabellenzeilen vorher und nachher gleich, keine ID verloren oder doppelt (`git diff --stat` und `git diff` zeigen nur verschobene Zeilen). Bei Abweichung die Datei per `git checkout -- <Datei>` nur mit Zustimmung des Nutzers zurücksetzen und den Fehler berichten.
4. Nicht committen.

## Rückmeldung

Eine Zeile: Datei, Modus, Anzahl sortierter Zeilen, ggf. Zeilen ohne ID. Doppelte IDs nennen, aber nicht ändern.
