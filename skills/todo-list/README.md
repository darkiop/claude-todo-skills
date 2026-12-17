# todo-list

Listet Einträge aus `TODO.md` und bietet an, einen davon mit [`todo-start`](../todo-start/README.md) umzusetzen. Entspricht `/todo-start` ohne Argument.

**Aufruf:** `/todo-list [all]` · Auslöser: „todo list“, „offene TODOs“, „zeig die TODOs“

## Verhalten

- **Standard:** Status 🔵 Offen, 🟡 In Arbeit, 🔴 Blockiert. **`all`:** zusätzlich ⚪ Zurückgestellt und 🟢 Erledigt.
- **Sortierung:** Status (🟡, 🔵, 🔴, ⚪, 🟢), dann Prio (🔥, 🔸, 🔹), dann ID absteigend.
- **Ausgabe:** Tabelle `ID | Summary | Prio | Status` (bei `all` + `Commit`), darunter Anzahl je Status. Descriptions werden nicht ausgegeben.
- **Danach:** Dialog mit den obersten bis zu 3 Einträgen plus „Keinen“; Auswahl startet `todo-start <ID>`.

## Regeln

- Nur lesen, `TODO.md` wird nie geändert.
- Erledigte Einträge werden nur auf Wunsch (ID genannt) zur Umsetzung angeboten.
- Fehlt `TODO.md`: Hinweis auf `todo-init`.
