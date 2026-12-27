---
name: archive
description: Räumt TODO.md auf, indem alle Einträge mit Status 🟢 Erledigt oder ⚪ Zurückgestellt in TODO-done.md verschoben werden (gleiches Tabellenformat, Legenden und Gruppen). Verwenden bei "todo aufräumen", "erledigte TODOs archivieren", "todo archive" oder /todo:archive [Pfad] [--dry].
---

# todo archive `[Pfad] [--dry]`

Verschiebt alle Zeilen mit Status 🟢 Erledigt oder ⚪ Zurückgestellt aus der TODO-Datei in `TODO-done.md` im selben Verzeichnis. Pfad optional, Standard `TODO.md` im Projektstamm. `--dry`: nur anzeigen, was verschoben würde, nichts schreiben.

## Ablauf

1. Datei lesen. Fehlt sie: abbrechen und `todo:init` nennen.
2. Mit dem Skript (Abschnitt „Skript“) verschieben, nicht von Hand. Zuerst immer `--dry` laufen lassen und das Ergebnis dem Nutzer nennen (Anzahl, IDs). Keine passenden Einträge: das melden und enden.
3. Ohne `--dry` im Aufruf: danach den echten Lauf ausführen. Bei `--dry` hier enden.
4. Prüfen: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py <TODO.md> <TODO-done.md>` ausführen (Fehler beheben bzw. melden). Dann (`git diff --stat`): Zeilenzahl in `TODO.md` sank genau um die Zahl der verschobenen Einträge, `TODO-done.md` stieg um dieselbe Zahl, keine ID doppelt oder verloren.
5. Nicht committen und nicht pushen. Im Bericht nennen, dass beide Dateien geändert sind.

## Verhalten

- **Auswahl:** Zeilen, deren Status-Zelle (letzte Zelle) `🟢` oder `⚪` enthält. Alles andere, auch Titel, Legenden und `## Gruppen`, bleibt in `TODO.md` unverändert.
- **`TODO-done.md`:** Fehlt sie, wird sie angelegt: Titel `# TODOs (erledigt)`, Legenden, Tabellenkopf und Gruppen-Legende aus `TODO.md` übernommen. Existiert sie, werden die Zeilen in die Tabelle eingefügt.
- **Sortierung in `TODO-done.md`:** Gruppen in der Reihenfolge der Legende, innerhalb der Gruppe Nummer absteigend (wie `todo:sort`).
- **Doppelte ID** in `TODO-done.md`: nicht verschieben, die Zeile bleibt in `TODO.md`, im Bericht nennen.
- **Zeilentext** wird byte-genau übernommen, auch die Commit-Spalte.
- **Verweise:** Offene Einträge, die auf verschobene IDs verweisen, bleiben unverändert; ihre Beschreibung nennt weiter die ID, die nun in `TODO-done.md` steht. Das im Bericht erwähnen, falls es solche Verweise gibt (`grep` nach den IDs in `TODO.md`).

## Skript

`python3 ${CLAUDE_PLUGIN_ROOT}/skills/archive/archive_todo.py <Datei> [--dry]`. Regex und Sortierschlüssel kommen aus `init/todo_common.py`. Ausgabe: verschobene und übersprungene IDs.

## Rückmeldung

Eine Zeile: Anzahl verschoben, IDs, ggf. übersprungene IDs und Verweise aus offenen Einträgen auf verschobene IDs.
