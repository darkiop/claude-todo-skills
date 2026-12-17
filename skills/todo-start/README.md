# todo-start

Setzt einen Eintrag aus `TODO.md` um: lesen, planen, in eigenem Branch umsetzen, `TODO.md` nachführen, nach Freigabe mergen.

**Aufruf:** `/todo-start <ID> [plan|superpowers]` · Auslöser: „todo start T-35“, „setze A-06 um“

Ohne Argument läuft [`todo-list`](../todo-list/README.md).

## Ablauf

1. **Eintrag laden:** aus `TODO.md` (sonst `TODO-done.md`, dann Rückfrage), Status prüfen (🟢/🔴/⚪ nur nach Rückfrage), Projektregeln (`AGENTS.md`, `CLAUDE.md`) lesen.
2. **Caveman sicherstellen:** aktiv halten, Subagenten bekommen den Hinweis mit.
3. **Weg wählen:** Argument vor Marker `Weg: Superpowers` (von `todo-add`) vor Rückfrage.
   - **A, normaler Planmodus:** `EnterPlanMode`, Plan schreiben, grillen, Freigabe. Für kleine, klare Einträge.
   - **B, Superpowers:** Brainstorming, `writing-plans`, grillen, Freigabe, `subagent-driven-development` oder `executing-plans`, `verification-before-completion`. Für unklare oder große Einträge.
4. **Plan-Grillen (Pflicht):** vor jeder Umsetzung per `todo-grill-dialog`.
5. **Branch:** erst nach Planfreigabe `todo/<ID>-<slug>` vom Ausgangsbranch, Ausgangsbranch in `branch.<name>.todo-base` festgehalten. Erster Commit: Spec und Plan, zweiter: Status 🟡 In Arbeit.
6. **Umsetzen** in sinnvollen Commits (`caveman-commit`, TODO-ID im Betreff), nur Gefordertes ändern, weitere Funde als neuen Eintrag vorschlagen.
7. **Abschluss:** prüfen, `TODO.md` zellweise aktualisieren (Description, 🟢, Commit-Hash), `check_todo.py`, letzter Commit `Mark <ID> done`. Freigabe-Dialog, dann `git merge --no-ff`. Aufräum-Dialog: Worktree, Branch (`-d`), Archivierung via `todo-archive`. Kurzbericht.

## Regeln

- Nie ohne Planfreigabe ändern, nie ohne Plan-Grillen.
- Nie auf dem Ausgangsbranch committen; Merge, Push und Löschen nur mit ausdrücklicher Freigabe. Projektregeln wie „kein Merge nach main“ gehen vor.
- Struktur von `TODO.md` unverändert, IDs nie umbenennen oder wiederverwenden.
- Rückfragen immer per `AskUserQuestion`.

Die Tabelle „wo was wann passiert“ steht im [Skills-README](../../README.md#ablauf-wo-was-wann-passiert).
