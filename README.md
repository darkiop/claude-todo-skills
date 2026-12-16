# TODO-Skills (`todo-*`)

Sieben Skills, die eine `TODO.md` im Projektstamm anlegen, pflegen und Einträge daraus umsetzen. Jeder Skill hat im eigenen Ordner eine `README.md` mit Details, die Definition steht in der jeweiligen `SKILL.md`.

## Überblick

| Skill | Aufruf | Zweck |
|---|---|---|
| [`todo-init`](todo-init/README.md) | `/todo-init` | Legt `TODO.md` in fester Struktur an. Enthält auch die gemeinsamen Hilfsdateien. |
| [`todo-convert`](todo-convert/README.md) | `/todo-convert <pfad>` | Wandelt eine fremd aufgebaute TODO-Datei in das Format um. |
| [`todo-add`](todo-add/README.md) | `/todo-add <beschreibung>` | Trägt einen neuen Eintrag ein (Fragerunde, optional Brainstorming, Commit). |
| [`todo-list`](todo-list/README.md) | `/todo-list [all]` | Listet Einträge und bietet an, einen umzusetzen. |
| [`todo-sort`](todo-sort/README.md) | `/todo-sort [pfad] [strikt]` | Sortiert die Tabelle absteigend nach ID. |
| [`todo-archive`](todo-archive/README.md) | `/todo-archive [pfad] [--dry]` | Verschiebt 🟢 Erledigte nach `TODO-done.md`. |
| [`todo-start`](todo-start/README.md) | `/todo-start <ID> [plan\|superpowers]` | Setzt einen Eintrag um: Plan, eigener Branch, Merge nach Freigabe. |

## Dateiformat

```markdown
# TODOs

**Status:** 🔵 Offen · 🟡 In Arbeit · 🟢 Erledigt · ⚪ Zurückgestellt · 🔴 Blockiert
**Prio:** 🔥 Hoch · 🔸 Mittel · 🔹 Niedrig

| ID | Summary | Description | Prio | Commit | Status |
|----|---------|-------------|------|--------|--------|
| T-01 | Kurztitel | Ist-Zustand, Ursache, Umsetzung mit `Pfaden`. | 🔸 Mittel | abc1234 | 🔵 Offen |

## Gruppen
- **T** Theme · **A** Barrierefreiheit
```

- **ID:** Gruppenbuchstabe + zweistellige Nummer (`T-01`), nie wiederverwendet.
- **Commit:** nur Kurz-Hashes, kommagetrennt, sonst leer.
- Zellen enthalten nie `|` und keine Zeilenumbrüche; Zeilen werden zellweise geändert.
- Erledigte Einträge wandern per `todo-archive` nach `TODO-done.md` (gleiches Format).

## Typischer Ablauf

```
todo-init ──► todo-add ──► todo-list ──► todo-start ──► todo-archive
 (anlegen)    (eintragen)   (auswählen)   (umsetzen)     (aufräumen)
```

`todo-convert` ersetzt `todo-init`, wenn schon eine andere TODO-Liste existiert. `todo-sort` hält die Tabelle zwischendurch geordnet.

- `todo-add` committet nur `TODO.md`, immer auf dem Ausgangsbranch, und bietet danach den Direktstart an.
- `todo-start` arbeitet in `todo/<ID>-<slug>`, plant vorher (normaler Planmodus oder Superpowers), grillt den Plan per `grill-dialog`, führt `TODO.md` nach und merged nur nach Freigabe (`--no-ff`). Danach Aufräum-Dialog, der `todo-archive` anbietet.

## Ablauf: wo was wann passiert

Wege von `todo-start`: **A** normaler Planmodus, **B** Superpowers. Der Weg kommt als Argument,
aus dem Marker `Weg: Superpowers` in der Description (setzt `todo-add` nach einem Brainstorming)
oder aus einer Rückfrage; Argument vor Marker vor Rückfrage.

| Schritt | `todo-add` | `todo-start` Weg A | `todo-start` Weg B | B mit Marker |
|---|---|---|---|---|
| Brainstorming (`superpowers:brainstorming`) | nur bei „Ja“, ohne Dateien, Ergebnis in die Description | nein | ja, schreibt die Spec nach `docs/superpowers/specs/` | nur offene Punkte klären |
| Spec-Datei | nein | nein | ja (vom Brainstorming) | ja, aus der Description geschrieben und freigegeben |
| Plan | nein | Plan im Planmodus (`EnterPlanMode`), danach als Datei nach `docs/superpowers/plans/` | `superpowers:writing-plans`, Datei nach `docs/superpowers/plans/` | wie B |
| Plan grillen (`grill-dialog`) | nein | ja, vor `ExitPlanMode` | ja, nach dem Plan | wie B |
| Freigabe | nein | `ExitPlanMode` | Freigabe des Plans | wie B |
| Branch `todo/<ID>-<slug>` | nein | nach Freigabe, vor der ersten Änderung | wie A | wie A |
| Commits | ja: nur `TODO.md`, auf dem Ausgangsbranch (nie auf `todo/*`; bei laufender Umsetzung über Worktree) | im Branch: zuerst Plan-Datei, dann Umsetzung in Schritten | im Branch: zuerst Spec und Plan, dann Umsetzung in Schritten | wie B |
| Umsetzung | nein | Plan abarbeiten | `subagent-driven-development` oder `executing-plans` | wie B |
| Prüfen | nein | Befehle aus dem Plan | `verification-before-completion` | wie B |
| `TODO.md` nachführen | neuer Eintrag | Description, Status, Commit-Hash, im Branch | wie A | wie A |
| Merge | nein | nach Freigabe, `--no-ff` in den Ausgangsbranch | wie A | wie A |
| Aufräumen (Branch, Worktree, Archiv) | nein | Dialog nach Merge | wie A | wie A |
| Push | nein | nur auf Nachfrage | nur auf Nachfrage | nur auf Nachfrage |

Vor der Umsetzung stellt `todo-start` sicher, dass Caveman aktiv ist (sonst ruft er `caveman` auf,
Subagenten bekommen den Hinweis mit). Alle Commit-Nachrichten von `todo-add` und `todo-start`
entstehen mit `caveman-commit` (Conventional Commits, Betreff höchstens 50 Zeichen).

Weg B nutzt kein `EnterPlanMode`, weil der Planmodus das Schreiben der Spec- und Plandateien
sperrt. Projektregeln gehen vor: Gilt für ein Repo „kein Merge“, übergibt `todo-start` nur den
Branch.

## Gemeinsamer Code

| Datei | Genutzt von |
|---|---|
| `todo-init/todo_common.py` | Zeilen-Regex, ID-Regex, Zellzerlegung, Sortierschlüssel |
| `todo-init/check_todo.py` | Prüfung nach jedem Schreiben (alle Skills, die `TODO.md` ändern) |
| `todo-sort/sort_todo.py` | `todo-sort` |
| `todo-archive/archive_todo.py` | `todo-archive`, Aufräum-Dialog von `todo-start` |

```bash
python3 ~/.claude/skills/todo-init/check_todo.py [TODO.md ...]   # Exit 1 bei Fehlern
python3 ~/.claude/skills/todo-sort/sort_todo.py <Datei> [strikt]
python3 ~/.claude/skills/todo-archive/archive_todo.py <Datei> [--dry]
```

## Regeln für alle Skills

- Rückfragen per `AskUserQuestion` (Empfehlung zuerst); ohne Claude Code als nummerierte Optionen im Chat.
- Commit-Nachrichten via `caveman-commit` (Conventional Commits, Betreff höchstens 50 Zeichen).
- Kein Push, Merge oder Löschen ohne ausdrückliche Freigabe; Projektregeln (`AGENTS.md`, `CLAUDE.md`) gehen vor.
- `todo-sort` und `todo-archive` committen nicht.
