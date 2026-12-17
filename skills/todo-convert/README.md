# todo-convert

Wandelt eine anders aufgebaute TODO-Datei (Checkboxen, Listen, Überschriften, fremde Tabellen) in das Format von [`todo-init`](../todo-init/README.md) um.

**Aufruf:** `/todo-convert <pfad>` · Auslöser: „todo convert“, „alte TODO.md umwandeln“

Ohne Pfad sucht der Skill im Projektstamm nach `TODO*`, `TASKS*`, `ROADMAP*`, `BACKLOG*` und fragt nach.

## Ablauf

1. **Quelle lesen:** Format erkennen, alle Einträge samt Kontext erfassen (Abschnitt → Gruppe, Einrückung → Description, `[x]` → erledigt, Hashes, bestehende IDs). Nichts erfinden.
2. **Zuordnung:** Zeilentitel → Summary, Unterpunkte → Description, Erledigt-/Prio-Hinweise → Status/Prio. Erledigte Einträge ohne Hash: Commit per `git log --grep`/`-S` suchen, nur bei eindeutigem Treffer eintragen.
3. **Fragerunde (kurz):** Gruppen-Buchstaben, Standard-Prio (🔸 Mittel), Reihenfolge, Zieldatei.
4. **Schreiben:** IDs je Gruppe aufsteigend, eine Zeile je Eintrag, kein `|` und keine Umbrüche in Zellen. Wird die Quelle ersetzt, entsteht vorher `<Name>.old.md`.
5. **Prüfen:** Anzahl Quelle gegen Ziel, `check_todo.py`, Kurzbericht mit Annahmen und Unklarem.

## Regeln

- Quelle bleibt unverändert, sofern der Nutzer nichts anderes entscheidet; nie ohne Sicherung überschreiben.
- Committet nicht.
- Rückfragen immer per `AskUserQuestion`.
