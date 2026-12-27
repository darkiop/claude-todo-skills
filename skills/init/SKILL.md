---
name: init
description: Legt eine TODO.md im Projektstamm an, in fester Struktur (Status- und Prio-Legende, Tabelle ID/Erstellt/Summary/Description/Prio/Commit/Status, Gruppen-Legende). Verwenden bei "todo init", "TODO.md anlegen", "TODO.md erstellen" oder /todo:init.
---

# todo init

> **Ohne Claude Code (z. B. GitHub Copilot):** `AskUserQuestion` = Frage als nummerierte Optionen im Chat, Empfehlung zuerst, Antwort per Nummer oder Freitext; nie raten, bis geantwortet ist.

Erzeugt eine `TODO.md` in genau dieser Struktur. Pflegeregeln stehen unten.

## Ablauf

1. Prüfen, ob im Projektstamm schon eine `TODO.md` existiert. Wenn ja: nicht überschreiben, Nutzer per `AskUserQuestion` fragen (ergänzen, ersetzen oder abbrechen).
2. Gruppen festlegen: aus Argumenten, sonst aus dem Projekt ableiten (Verzeichnisse, `AGENTS.md`/`CLAUDE.md`) und kurz mit dem Nutzer abstimmen. Jede Gruppe hat einen Buchstaben (T Theme, A Barrierefreiheit, P Plugin, B Betrieb sind nur Beispiele).
3. Falls der Nutzer erste Aufgaben nennt: als Zeilen eintragen, sonst die Tabelle ohne Zeilen anlegen.
4. Datei schreiben. Sprache: Deutsch, außer das Projekt nutzt eine andere.

## Vorlage (unverändert übernehmen, Gruppen anpassen)

```markdown
# TODOs

**Status:** 🔵 Offen · 🟡 In Arbeit · 🟢 Erledigt · ⚪ Zurückgestellt · 🔴 Blockiert
**Prio:** 🔥 Hoch · 🔸 Mittel · 🔹 Niedrig

| ID | Erstellt | Summary | Description | Prio | Commit | Status |
|----|----------|---------|-------------|------|--------|--------|

## Gruppen
- **T** Theme · **A** Barrierefreiheit · **P** Plugin/CF7 · **B** Betrieb
```

Zeilenformat (eine Zeile je Eintrag, Spalte Commit leer, solange es keinen Commit gibt):

```markdown
| T-01 | 2026-01-31 | Kurztitel | Beschreibung: Ist-Zustand, Ursache, Umsetzung mit Dateipfaden, offene Fragen. | 🔸 Mittel | `abc1234` | 🔵 Offen |
```

## Pflegeregeln

- **ID:** Gruppenbuchstabe, Bindestrich, laufende Nummer (`T-01`). Nummern nie wiederverwenden. Neue Einträge oben in die Tabelle einfügen (neueste zuerst) oder nach Absprache nach Status gruppieren.
- **Erstellt:** Anlagedatum des Eintrags (`YYYY-MM-DD`, `date +%F`), wird nie geändert. Leer nur bei Altbestand ohne ermittelbares Datum.
- **Altes Format (ohne `Erstellt`):** Jeder `todo:*`-Skill, der die Datei schreibt, führt zuerst `python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/migrate_todo.py <TODO-Datei>` aus (auch `TODO-done.md`, Datum aus der Git-Historie) und committet die Migration wie seine übrigen TODO-Änderungen. Vorher offene `todo/*`-Branches mergen, sonst Konflikte: bei offenen Branches per `AskUserQuestion` nachfragen.
- **Summary:** kurzer Titel, ein Satz.
- **Description:** Problem, Ursache, Umsetzung (Dateipfade in Backticks), offene Punkte. Nach Erledigung steht hier, was umgesetzt wurde.
- **Prio:** `🔥 Hoch`, `🔸 Mittel`, `🔹 Niedrig`.
- **Commit:** Kurz-Hash (`git log --format=%h`), bei mehreren durch Komma getrennt. Leer, wenn es keinen gibt (offen, zurückgestellt oder noch nicht committet). Hash über `git log -S` oder `git log --grep` der ID ermitteln, nicht raten.
- **Status:** `🔵 Offen`, `🟡 In Arbeit`, `🟢 Erledigt`, `⚪ Zurückgestellt`, `🔴 Blockiert`.
- Neue Gruppe: Buchstabe in die Zeile unter `## Gruppen` aufnehmen.
- Zellen enthalten **nie** einen senkrechten Strich `|` (auch nicht in Backticks, Selektoren, Regex oder Pfad-Alternativen wie `specs|plans`; stattdessen „oder“, „und“ oder `/` verwenden) und keine Zeilenumbrüche. Ein `|` verschiebt alle folgenden Spalten.
- **Commit** enthält ausschließlich Kurz-Hashes (7 Zeichen, kommagetrennt, ohne Backticks) oder bleibt leer. Hashes gehören nicht in die Description; in der Description höchstens Hashes fremder Repos mit Hinweis (z. B. „Plugin-Commit d270e23“).
- **Prio** und **Status** nur mit den Werten aus den Legenden, jeweils mit Emoji.
- Eine Änderung an einer Zeile immer **zellweise** vornehmen (Zeile an `|` zerlegen, eine Zelle ersetzen, wieder zusammensetzen), nie per Textersetzung über Zellgrenzen.

## Prüfskript (nach jedem Schreiben ausführen)

`python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py [TODO.md ...]` prüft: 7 Zellen je Zeile, Erstellt als Datum oder leer, gültige und eindeutige IDs, Prio und Status aus den Legenden, Commit-Zelle nur Hashes, Gruppe in der Legende, Hinweise auf Hashes in der Description und erledigte Einträge ohne Commit. Exit 1 bei Fehlern. Jeder Skill, der eine TODO-Datei schreibt (`todo:init`, `todo:add`, `todo:start`, `todo:sort`, `todo:convert`, `todo:archive`), führt es danach aus und behebt Fehler, bevor er committet oder Erfolg meldet. Fehler nie durchreichen.

## Regeln

- **Rückfragen:** Jede Rückfrage an den Nutzer (Bestätigung, „Passt das so?“, Auswahl) per `AskUserQuestion`, nie als Freitext. Ja/Nein-Frage: „Ja“ zuerst mit „(Empfohlen)“, dann „Nein“; sonst die konkreten Alternativen, Empfehlung zuerst. „Other“ für eine eigene Antwort ergänzt die UI.
