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

Die Standard-Sortierung passt zu `todo-add`: dort steht der neueste Eintrag am Anfang seines Gruppenblocks, also dort, wo diese Sortierung ihn ohnehin hinsetzt.

## Ablauf

1. Datei lesen. Tabellenkopf, Trennzeile, Zeilen und alles außerhalb der Tabelle (Titel, Legenden, `## Gruppen`) erkennen.
2. Mit dem Skript sortieren, nicht von Hand: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/todo-sort/sort_todo.py <Datei> [strikt]`. Es fasst nur Tabellenzeilen an (Text byte-genau), bricht bei nicht zusammenhängender Tabelle ab, nennt doppelte IDs (ändert sie nicht) und teilt Regex und Sortierschlüssel mit `todo-init/todo_common.py`.
3. Prüfen: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/todo-init/check_todo.py <Datei>` ausführen (Fehler beheben bzw. melden). Anzahl der Tabellenzeilen vorher und nachher gleich, keine ID verloren oder doppelt (`git diff --stat` und `git diff` zeigen nur verschobene Zeilen). Bei Abweichung die Datei per `git checkout -- <Datei>` nur mit Zustimmung des Nutzers zurücksetzen und den Fehler berichten.
4. Nicht committen.

## Rückmeldung

Eine Zeile: Datei, Modus, Anzahl sortierter Zeilen, ggf. Zeilen ohne ID. Doppelte IDs nennen, aber nicht ändern.
