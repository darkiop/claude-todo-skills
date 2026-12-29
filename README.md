# TODO-Skills (`todo:*`)

Sieben Skills, die eine `TODO.md` im Projektstamm anlegen, pflegen und Einträge daraus umsetzen. Jeder Skill hat im eigenen Ordner eine `README.md` mit Details, die Definition steht in der jeweiligen `SKILL.md`.

## Installation (Plugin)

Das Repo ist ein Claude-Code-Plugin (`.claude-plugin/plugin.json`, Skills unter `skills/`).

```bash
claude --plugin-dir /pfad/zu/claude-todo-skills        # lokal testen
```

Skills heißen dann `/todo:add`, `/todo:start` usw. Die Skripte werden über `${CLAUDE_PLUGIN_ROOT}` aufgerufen.

## Überblick

| Skill | Aufruf | Zweck |
|---|---|---|
| [`todo:init`](skills/init/README.md) | `/todo:init` | Legt `TODO.md` in fester Struktur an. Enthält auch die gemeinsamen Hilfsdateien. |
| [`todo:convert`](skills/convert/README.md) | `/todo:convert <pfad>` | Wandelt eine fremd aufgebaute TODO-Datei in das Format um. |
| [`todo:add`](skills/add/README.md) | `/todo:add <beschreibung>` | Trägt einen neuen Eintrag ein (Fragerunde, optional Brainstorming, Commit). |
| [`todo:list`](skills/list/README.md) | `/todo:list [all]` | Listet Einträge und bietet an, einen umzusetzen. |
| [`todo:sort`](skills/sort/README.md) | `/todo:sort [pfad] [strikt]` | Sortiert die Tabelle absteigend nach ID. |
| [`todo:archive`](skills/archive/README.md) | `/todo:archive [pfad] [--dry]` | Verschiebt 🟢 Erledigte und ⚪ Zurückgestellte nach `TODO-done.md`. |
| [`todo:start`](skills/start/README.md) | `/todo:start <ID> [plan\|superpowers]` | Setzt einen Eintrag um: Plan, eigener Branch, Merge nach Freigabe. |
| `todo:grill-dialog` | `/todo:grill-dialog <Thema>` | Wrapper um `mattpocock-skills:grilling`: jede Fragerunde als Auswahldialog (`AskUserQuestion`), Empfehlung zuerst. `todo:start` nutzt ihn zum Plan-Grillen. |

## Dateiformat

```markdown
# TODOs

**Status:** 🔵 Offen · 🟡 In Arbeit · 🟢 Erledigt · ⚪ Zurückgestellt · 🔴 Blockiert
**Prio:** 🔥 Hoch · 🔸 Mittel · 🔹 Niedrig

| ID | Erstellt | Summary | Description | Prio | Commit | Status |
|----|----------|---------|-------------|------|--------|--------|
| T-01 | 2026-01-31 | Kurztitel | Ist-Zustand, Ursache, Umsetzung mit `Pfaden`. | 🔸 Mittel | abc1234 | 🔵 Offen |

## Gruppen
- **T** Theme · **A** Barrierefreiheit
```

- **ID:** Gruppenbuchstabe + zweistellige Nummer (`T-01`), nie wiederverwendet.
- **Erstellt:** Anlagedatum `YYYY-MM-DD`; ältere Dateien ergänzt [`migrate_todo.py`](skills/init/README.md).
- **Commit:** nur Kurz-Hashes, kommagetrennt, sonst leer.
- Zellen enthalten nie `|` und keine Zeilenumbrüche; Zeilen werden zellweise geändert.
- Erledigte und zurückgestellte Einträge wandern per `todo:archive` nach `TODO-done.md` (gleiches Format).

## Typischer Ablauf

```
todo:init ──► todo:add ──► todo:list ──► todo:start ──► todo:archive
 (anlegen)    (eintragen)   (auswählen)   (umsetzen)     (aufräumen)
```

`todo:convert` ersetzt `todo:init`, wenn schon eine andere TODO-Liste existiert. `todo:sort` hält die Tabelle zwischendurch geordnet.

- `todo:add` committet nur `TODO.md`, immer auf dem Hauptbranch (`main`/`master`), auch wenn ein anderer Branch ausgecheckt ist. Den Direktstart bietet es nur an, wenn der Hauptbranch ausgecheckt ist.
- `todo:start` arbeitet in `todo/<ID>-<slug>`, plant vorher (normaler Planmodus oder Superpowers), grillt den Plan per `todo:grill-dialog`, führt `TODO.md` nach und merged nur nach Freigabe (`--no-ff`). Danach Aufräum-Dialog, der `todo:archive` anbietet.

## Flow-Diagramm

```mermaid
flowchart TD
    subgraph Anlegen
        direction TB
        I["todo:init<br/>TODO.md anlegen"]
        C["todo:convert<br/>fremde Liste umwandeln"]
        A["todo:add<br/>Eintrag + Commit auf Hauptbranch"]
        I --> A
        C --> A
    end

    A -->|"Direktstart: Ja"| S
    A -->|"Nein"| L
    L["todo:list<br/>offene Einträge, Auswahl"] --> S

    subgraph Umsetzen ["todo:start (Branch todo/ID-slug)"]
        direction TB
        S["Eintrag laden<br/>Status + Projektregeln prüfen"] --> W{"Weg?"}
        W -->|"A: plan"| PA["EnterPlanMode<br/>Plan schreiben"]
        W -->|"B: superpowers"| PB["Brainstorming<br/>writing-plans"]
        PA --> G["Plan grillen<br/>todo:grill-dialog"]
        PB --> G
        G --> F{"Plan frei?"}
        F -->|"nein"| W
        F -->|"ja"| BR["Branch anlegen<br/>Plan/Spec committen<br/>Status 🟡 In Arbeit"]
        BR --> U["Umsetzen<br/>Commits im Branch"]
        U --> V["Prüfen<br/>TODO.md nachführen 🟢<br/>check_todo.py"]
        V --> M{"Merge frei?"}
        M -->|"nein"| U
        M -->|"ja"| MG["merge --no-ff<br/>in Ausgangsbranch"]
        MG --> CL["Aufräum-Dialog<br/>Worktree, Branch, Archiv"]
    end

    CL -->|"Archiv gewählt"| AR["todo:archive<br/>🟢/⚪ nach TODO-done.md"]
    CL -->|"Nichts"| E(["Ende"])
    AR --> E

    SO["todo:sort<br/>Tabelle sortieren"] -.->|"jederzeit"| A
```

## Ablauf: wo was wann passiert

Wege von `todo:start`: **A** normaler Planmodus, **B** Superpowers. Der Weg kommt als Argument,
aus dem Marker `Weg: Superpowers` in der Description (setzt `todo:add` nach einem Brainstorming)
oder aus einer Rückfrage; Argument vor Marker vor Rückfrage.

| Schritt | `todo:add` | `todo:start` Weg A | `todo:start` Weg B | B mit Marker |
|---|---|---|---|---|
| Brainstorming (`superpowers:brainstorming`) | nur bei „Ja“, ohne Dateien, Ergebnis in die Description | nein | ja, schreibt die Spec nach `docs/superpowers/specs/` | nur offene Punkte klären |
| Spec-Datei | nein | nein | ja (vom Brainstorming) | ja, aus der Description geschrieben und freigegeben |
| Plan | nein | Plan im Planmodus (`EnterPlanMode`), danach als Datei nach `docs/superpowers/plans/` | `superpowers:writing-plans`, Datei nach `docs/superpowers/plans/` | wie B |
| Plan grillen (`todo:grill-dialog`) | nein | ja, vor `ExitPlanMode` | ja, nach dem Plan | wie B |
| Freigabe | nein | `ExitPlanMode` | Freigabe des Plans | wie B |
| Branch `todo/<ID>-<slug>` | nein | nach Freigabe, vor der ersten Änderung | wie A | wie A |
| Commits | ja: nur `TODO.md`, auf dem Hauptbranch (ist ein anderer Branch ausgecheckt, über Worktree) | im Branch: zuerst Plan-Datei, dann Umsetzung in Schritten | im Branch: zuerst Spec und Plan, dann Umsetzung in Schritten | wie B |
| Umsetzung | nein | Plan abarbeiten | `subagent-driven-development` oder `executing-plans` | wie B |
| Prüfen | nein | Befehle aus dem Plan | `verification-before-completion` | wie B |
| `TODO.md` nachführen | neuer Eintrag | Description, Status, Commit-Hash, im Branch | wie A | wie A |
| Merge | nein | nach Freigabe, `--no-ff` in den Ausgangsbranch | wie A | wie A |
| Aufräumen (Branch, Worktree, Archiv) | nein | Dialog nach Merge | wie A | wie A |
| Push | nein | nur auf Nachfrage | nur auf Nachfrage | nur auf Nachfrage |

Vor der Umsetzung stellt `todo:start` sicher, dass Caveman aktiv ist (sonst ruft er `caveman` auf,
Subagenten bekommen den Hinweis mit). Alle Commit-Nachrichten von `todo:add` und `todo:start`
entstehen mit `caveman-commit` (Conventional Commits, Betreff höchstens 50 Zeichen).

Weg B nutzt kein `EnterPlanMode`, weil der Planmodus das Schreiben der Spec- und Plandateien
sperrt. Projektregeln gehen vor: Gilt für ein Repo „kein Merge“, übergibt `todo:start` nur den
Branch.

## Gemeinsamer Code

| Datei | Genutzt von |
|---|---|
| `init/todo_common.py` | Zeilen-Regex, ID-Regex, Zellzerlegung, Sortierschlüssel |
| `init/check_todo.py` | Prüfung nach jedem Schreiben (alle Skills, die `TODO.md` ändern) |
| `sort/sort_todo.py` | `todo:sort` |
| `archive/archive_todo.py` | `todo:archive`, Aufräum-Dialog von `todo:start` |

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py [TODO.md ...]   # Exit 1 bei Fehlern
python3 ${CLAUDE_PLUGIN_ROOT}/skills/sort/sort_todo.py <Datei> [strikt]
python3 ${CLAUDE_PLUGIN_ROOT}/skills/archive/archive_todo.py <Datei> [--dry]
```

## Regeln für alle Skills

- Rückfragen per `AskUserQuestion` (Empfehlung zuerst); ohne Claude Code als nummerierte Optionen im Chat.
- Commit-Nachrichten via `caveman-commit` (Conventional Commits, Betreff höchstens 50 Zeichen).
- Kein Push, Merge oder Löschen ohne ausdrückliche Freigabe; Projektregeln (`AGENTS.md`, `CLAUDE.md`) gehen vor.
- `todo:sort` und `todo:archive` committen nicht.
