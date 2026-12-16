---
name: todo-list
description: Listet die Einträge aus TODO.md auf (standardmäßig nur offene, mit "all" auch erledigte) und bietet an, einen davon mit todo-start umzusetzen. Alias für todo-start ohne Argument. Verwenden bei "todo list", "offene TODOs", "zeig die TODOs" oder /todo-list [all].
---

# todo list `[all]`

> **Ohne Claude Code (z. B. GitHub Copilot):** `AskUserQuestion` = Frage als nummerierte Optionen im Chat, Empfehlung zuerst, Antwort per Nummer oder Freitext; nie raten, bis geantwortet ist.

Gleiches Verhalten wie `/todo-start` ohne Argument. Argument `all`: auch erledigte Einträge anzeigen.

## Ablauf

1. `TODO.md` im Projektstamm lesen. Fehlt sie: `todo-init` nennen und abbrechen.
2. Tabelle auswerten (Format von `todo-init`). Auswahl:
   - Standard: Status 🔵 Offen, 🟡 In Arbeit, 🔴 Blockiert. Zurückgestellte (⚪) und erledigte (🟢) nicht.
   - `all`: alle Einträge, also auch ⚪ und 🟢.
3. Sortierung: Status (🟡, 🔵, 🔴, ⚪, 🟢), dann Prio (🔥, 🔸, 🔹), dann ID absteigend.
4. Ausgabe als kompakte Tabelle `ID | Summary | Prio | Status` (bei `all` zusätzlich `Commit`). Description nicht ausgeben. Darunter eine Zeile mit Anzahl je Status.
5. Keine Einträge in der Auswahl: das sagen und, ohne `all`, auf `/todo-list all` hinweisen.
6. Danach mit `AskUserQuestion` fragen, welcher Eintrag umgesetzt werden soll (die obersten bis zu 3 der Liste als Optionen plus „Keinen“, höchstens 4 Optionen; „Other“ für eine andere ID). Auswahl: `todo-start` mit der gewählten ID aufrufen. Bei „Keinen“ enden.

## Regeln

- Nur lesen, `TODO.md` nicht ändern.
- Erledigte Einträge (🟢) werden bei `all` angezeigt, aber nicht zur Umsetzung angeboten, außer der Nutzer nennt die ID selbst.
- **Rückfragen:** Jede Rückfrage an den Nutzer (Bestätigung, „Passt das so?“, Auswahl) per `AskUserQuestion`, nie als Freitext. Ja/Nein-Frage: „Ja“ zuerst mit „(Empfohlen)“, dann „Nein“; sonst die konkreten Alternativen, Empfehlung zuerst. „Other“ für eine eigene Antwort ergänzt die UI.
