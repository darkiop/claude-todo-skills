---
name: convert
description: Liest eine bestehende, anders aufgebaute TODO-Datei (Checkboxen, Listen, Überschriften, andere Tabellen) und konvertiert sie in das Format von todo:init (Tabelle ID/Erstellt/Summary/Description/Prio/Commit/Status mit Legenden und Gruppen). Verwenden bei "todo convert", "alte TODO.md umwandeln", "TODO-Liste ins neue Format" oder /todo:convert <Pfad>.
---

# todo convert `<Pfad>`

> **Ohne Claude Code (z. B. GitHub Copilot):** `AskUserQuestion` = Frage als nummerierte Optionen im Chat, Empfehlung zuerst, Antwort per Nummer oder Freitext; nie raten, bis geantwortet ist.

Argument: Pfad zur alten Datei (`TODO.md`, `docs/todo.txt` …). Ohne Argument: im Projektstamm nach `TODO*`, `TASKS*`, `ROADMAP*`, `BACKLOG*` suchen und per `AskUserQuestion` nachfragen.

Zielformat ist das von `todo:init` (Vorlage dort). Die alte Datei bleibt unverändert, solange der Nutzer nichts anderes entscheidet.

## 1. Quelle lesen

1. Datei vollständig lesen. Format erkennen: Checkbox-Listen (`- [ ]`, `- [x]`), Überschriften mit Unterpunkten, Tabellen mit anderen Spalten, Freitext, Prosa mit Datumsangaben.
2. Alle Einträge samt Kontext erfassen: Überschrift/Abschnitt als mögliche Gruppe, Einrückung als Unterpunkt oder Beschreibung, Hinweise auf Erledigung (`[x]`, durchgestrichen, „erledigt“, „done“), Priorität (`!`, „wichtig“, Abschnitt „Später“), Commit-Hashes, Issue- oder PR-Links, bestehende IDs.
3. Nichts erfinden: Was die Quelle nicht hergibt, bleibt leer oder bekommt den Standard (Prio 🔸 Mittel, Status 🔵 Offen).

## 2. Zuordnung

| Quelle | Ziel |
|---|---|
| Zeilentitel / erster Satz | Summary (kurz, ein Satz) |
| Unterpunkte, Folgezeilen, Notizen | Description (sachlich, Dateipfade in Backticks, Sprache der Quelle beibehalten) |
| `[ ]` / offen | 🔵 Offen |
| `[x]` / erledigt / durchgestrichen | 🟢 Erledigt |
| „in Arbeit“, „WIP“ | 🟡 In Arbeit |
| „später“, „Idee“, „vielleicht“, Abschnitt Backlog | ⚪ Zurückgestellt |
| „blockiert“, „wartet auf …“ | 🔴 Blockiert |
| „dringend“, „kritisch“, `!!` | 🔥 Hoch |
| „nice to have“, „klein“ | 🔹 Niedrig |
| Hash (7 bis 40 Hex-Zeichen), Commit-Link | Commit (auf Kurz-Hash kürzen) |
| Datumsangabe zum Eintrag (angelegt am) | Erstellt (`YYYY-MM-DD`) |
| Abschnittsüberschrift | Gruppe |
| vorhandene ID (`#12`, `T-3`) | ID beibehalten, wenn eindeutig; Original-ID sonst in Description nennen |

Einträge ohne Datum: ältesten Commit der Zeile in der Quelldatei suchen (`git log --format=%as -S"<Zeilentext>" -- <Quelle>`), sonst `Erstellt` leer lassen. Nie das Konvertierungsdatum einsetzen.

Erledigte Einträge ohne Hash: mit `git log --grep` oder `git log -S` nach einem passenden Commit suchen. Nur eintragen, wenn die Zuordnung eindeutig ist, sonst Commit leer lassen.

## 3. Fragerunde (kurz)

Eine Runde `AskUserQuestion`, höchstens 4 Fragen, nur was aus der Quelle nicht folgt:

- **Gruppen:** vorgeschlagene Buchstaben und Namen per Dialog bestätigen lassen (aus Abschnitten abgeleitet). Ein Buchstabe je Gruppe, eindeutig.
- **Prio-Standard:** wenn die Quelle keine Priorität hat (🔸 Mittel vorbelegt).
- **Reihenfolge:** neueste zuerst, nach Status gruppiert oder Quellreihenfolge beibehalten.
- **Zieldatei:** neben die Quelle als `TODO.new.md`, Quelle ersetzen (Sicherung `TODO.old.md`) oder anderer Pfad.

Ist alles eindeutig, ohne Fragen weitermachen.

## 4. Schreiben

1. IDs vergeben: Gruppenbuchstabe plus laufende Nummer, zweistellig (`T-01`), je Gruppe aufsteigend in Quellreihenfolge. Nummern nie doppelt.
2. Datei nach Vorlage von `todo:init` schreiben: Titel, Status- und Prio-Legende, Tabelle mit den Spalten `ID | Erstellt | Summary | Description | Prio | Commit | Status`, Abschnitt `## Gruppen`.
3. Eine Tabellenzeile je Eintrag. Kein `|` und keine Zeilenumbrüche in Zellen (`|` ersetzen, Umbrüche durch Leerzeichen oder „; “). Unterpunkte zu einem Satzfluss in der Description verbinden.
4. Ersetzt der Nutzer die Quelle: erst Sicherung `<Name>.old.md` anlegen, dann überschreiben. Nie ohne Sicherung überschreiben.
5. Nicht committen.

## 5. Prüfen und berichten

1. Zählen: Anzahl Einträge in der Quelle gegen Zeilen im Ziel. Abweichungen nennen (zusammengelegte, verworfene, nicht erkannte Einträge).
2. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py <Zieldatei>` ausführen; Fehler beheben. Stichprobe: Tabelle hat überall 7 Spalten, keine doppelten IDs, Status- und Prio-Werte stammen aus den Legenden.
3. Kurzbericht: Zieldatei, Anzahl Einträge je Status, Gruppen mit Buchstaben, Annahmen (Standard-Prio, geratene Zuordnungen), Unklares zur manuellen Durchsicht.

## Regeln

- **Rückfragen:** Jede Rückfrage an den Nutzer (Bestätigung, „Passt das so?“, Auswahl) per `AskUserQuestion`, nie als Freitext. Ja/Nein-Frage: „Ja“ zuerst mit „(Empfohlen)“, dann „Nein“; sonst die konkreten Alternativen, Empfehlung zuerst. „Other“ für eine eigene Antwort ergänzt die UI.
