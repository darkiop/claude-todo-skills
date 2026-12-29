---
name: add
description: Fügt einen neuen Eintrag in TODO.md ein, aus den übergebenen Informationen plus kurzer Fragerunde (Gruppe, Prio, fehlende Details). Verwenden bei "todo add", "neues TODO", "trag ein, dass …", "füge ein TODO hinzu" oder /todo:add <Beschreibung>.
---

# todo add `<Beschreibung>`

> **Ohne Claude Code (z. B. GitHub Copilot):** `AskUserQuestion` = Frage als nummerierte Optionen im Chat, Empfehlung zuerst, Antwort per Nummer oder Freitext; nie raten, bis geantwortet ist. Skill-Aufruf (`Skill`-Tool) = Skill-Datei lesen und seine Schritte inline ausführen. Fehlt ein Plugin-Skill (`superpowers:*`, `mattpocock-skills:*`), ohne ihn weiterarbeiten: bei `todo:start` Weg A (normaler Plan als Text), bei `todo:add` ohne Brainstorming, bei `todo:grill-dialog` die Fragen direkt im Chat stellen.

Argument: freier Text zum neuen Eintrag (Problem, Idee, Fundstelle). Gibt es noch keine `TODO.md`, zuerst `todo:init` anbieten.

## 1. Vorbereiten

1. `TODO.md` in der Fassung des Hauptbranches lesen (Bestimmung und Ausnahmen siehe 4.0; ist er nicht ausgecheckt: `git show <Hauptbranch>:<TODO-Datei>`) (fehlt die Spalte `Erstellt`: nach den Pflegeregeln in `todo:init` migrieren, im Arbeitsbaum aus 4.0 und vor dem Schreiben): Gruppen (Abschnitt `## Gruppen`), höchste vergebene Nummer je Gruppe, Stil der vorhandenen Descriptions.
2. Übergebenen Text auswerten und daraus Entwürfe ableiten: Summary, Description, Gruppe, Prio. Dubletten prüfen: ähnlicher offener Eintrag vorhanden? Dann nennen und per `AskUserQuestion` fragen, ob ergänzen statt neu anlegen.
3. Kurz im Code prüfen (nur lesen), wenn Dateipfade, Ursache oder Ist-Zustand schnell feststellbar sind. Der Eintrag soll konkret sein: Fundstelle, Ursache, Lösungsansatz mit Dateipfaden in Backticks.

## 2. Fragerunde (kurz)

Mit `AskUserQuestion`, maximal eine Runde mit bis zu 4 Fragen. Nur fragen, was nicht aus dem Text oder Code folgt:

- **Gruppe:** nur wenn nicht eindeutig. Mit Empfehlung als erste Option.
- **Prio:** 🔥 Hoch · 🔸 Mittel · 🔹 Niedrig, Empfehlung vorbelegen.
- **Fehlende Kerninformation:** z. B. Soll-Zustand, betroffene Seiten, Reproduktion, Abhängigkeit zu anderen IDs.
- **Brainstorming:** immer anbieten: „Vorher mit `superpowers:brainstorming` klären?“ Optionen „Nein, direkt eintragen“ und „Ja, brainstormen“; „Ja“ als Empfehlung (zuerst), wenn der Eintrag unklar, gestalterisch oder groß wirkt (mehrere Lösungswege, offene Fragen), sonst „Nein“ zuerst.
- **Status:** nur fragen, wenn nicht 🔵 Offen zu erwarten ist (etwa schon in Arbeit oder zurückgestellt).

Ist sonst alles klar, nur die Brainstorming-Frage stellen (sie entfällt nie). Keine Fragen zu Dingen, die du selbst nachlesen kannst.

## 3. Brainstorming (nur bei „Ja“)

1. Skill `superpowers:brainstorming` aufrufen, Thema: der neue Eintrag (übergebener Text, Entwürfe, Fundstellen). Zweck ist nur, den Eintrag zu schärfen, nicht ihn umzusetzen.
2. Ergebnis (Ziel, gewählter Ansatz, Abgrenzung, offene Punkte) in Summary und Description übernehmen. Keine Entwurfs- oder Plandateien anlegen und nicht in die Umsetzung übergehen; falls der Skill das vorschlägt, ablehnen und zurück zum Eintragen.
3. Am Ende der Description den Marker `Weg: Superpowers (Brainstorming erfolgt).` anhängen. `todo:start` erkennt ihn und geht ohne Nachfrage den Superpowers-Weg. Die Brainstorming-Ergebnisse stehen in der Description, damit sie dort wieder aufgegriffen werden können.
4. Danach direkt eintragen, ohne weitere Fragerunde.

## 4. Eintragen

0. **Hauptbranch und Arbeitsbaum bestimmen** (bevor etwas geschrieben wird). Der Eintrag gehört immer auf den **Hauptbranch**, egal welcher Branch gerade ausgecheckt ist (Feature-Branch, `todo/*`, Detached HEAD):
   - **Hauptbranch:** `git symbolic-ref --short refs/remotes/origin/HEAD` ohne `origin/`; fehlt der Wert, der lokale Branch `main`, sonst `master`. Gibt es den Hauptbranch lokal nicht oder keinen dieser Namen: per `AskUserQuestion` nachfragen, nicht raten.
   - **Arbeitsbaum:** Ist der Hauptbranch irgendwo ausgecheckt (`git worktree list`, auch das Projektverzeichnis selbst), dieses Verzeichnis. Sonst ein temporärer Worktree: `git worktree add <scratchpad>/todo-add <Hauptbranch>`. Der ausgecheckte Branch und sein Arbeitsverzeichnis bleiben unberührt (kein Checkout, kein Stash).
   - **Ausnahme:** Kein Git-Repo oder TODO-Datei ignoriert (`git check-ignore`): direkt im Projektverzeichnis schreiben, ohne Commit.
   - **`TODO.md` fehlt auf dem Hauptbranch**, existiert aber auf dem aktuellen Branch: per `AskUserQuestion` nachfragen (auf dem Hauptbranch neu anlegen oder abbrechen), nicht stillschweigend auf den aktuellen Branch ausweichen.
   Alle folgenden Schritte (ID bestimmen, Datei ändern, Prüfen, Committen) laufen im Arbeitsbaum. Die Datei dort ist die maßgebliche `TODO.md`. Bei Abbruch einen temporären Worktree wieder entfernen.

1. ID: Gruppenbuchstabe plus nächste freie Nummer der Gruppe, zweistellig (`T-36`). Nie eine vorhandene oder frühere Nummer verwenden. Wegen paralleler Sitzungen und Branches die höchste Nummer aus **allen** Branches bestimmen: `git grep -ohE '^\| <Buchstabe>-[0-9]+' $(git for-each-ref --format='%(refname)' refs/heads) -- <TODO-Datei>` und das Maximum plus 1 nehmen (nicht nur die Datei im Arbeitsverzeichnis). Auch `TODO-done.md` im selben Verzeichnis einbeziehen (Pfadliste `-- <TODO-Datei> <TODO-done-Datei>`): `todo:archive` verschiebt erledigte Einträge dorthin, ihre IDs dürfen nicht neu vergeben werden.
2. Neue Gruppe: Buchstabe und Name unter `## Gruppen` ergänzen.
3. Zeile im Format der Tabelle: `| ID | Erstellt | Summary | Description | Prio | Commit | Status |`. Erstellt = heutiges Datum (`date +%F`), Commit leer, Status standardmäßig `🔵 Offen`. Summary ein kurzer Titel, Description sachlich im Stil der vorhandenen Einträge. Kein `|` (auch nicht in Backticks oder Pfad-Alternativen wie `specs|plans`, stattdessen „und“ oder `/`) und keine Zeilenumbrüche in Zellen. Keine Commit-Hashes in die Description.
4. Position: ist die Tabelle nach Gruppen sortiert (Ergebnis von `todo:sort`, Standard), den Eintrag an den **Anfang seines Gruppenblocks** setzen (Nummern absteigend). Sonst oben, direkt unter der Kopfzeile (neueste zuerst), sofern die Datei nicht erkennbar anders sortiert ist.
5. Struktur der Datei sonst unverändert lassen.
6. **Prüfen:** `python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py <TODO-Datei>` ausführen; bei Fehler beheben, erst dann committen.
7. **Committen:** Nur die TODO-Datei, nichts anderes. Ist das Verzeichnis kein Git-Repo oder die Datei ignoriert, überspringen und das melden. Auf dem **Hauptbranch** (im Arbeitsbaum aus Schritt 0), nie auf einem anderen Branch. Danach einen temporär angelegten Worktree wieder entfernen (`git worktree remove`). Gezielt `git add -- <TODO-Datei>` und `git commit -m "<Nachricht>" -- <TODO-Datei>`, damit andere gestagte oder geänderte Dateien nicht mitgehen. Hatte die Datei vor dem Eintragen schon fremde uncommittete Änderungen (`git diff -- <Datei>` vorher prüfen), vorher per `AskUserQuestion` nachfragen, ob sie mitcommittet werden sollen. Nachricht mit dem Skill `caveman-commit` erzeugen (Conventional Commits, Betreff höchstens 50 Zeichen), z. B. `docs(todo): add T-36 header spacing`, mit der Co-Author-Zeile aus dem Systemhinweis. Nicht pushen.

## 5. Rückmeldung

Neue ID, Summary, Prio und Gruppe in einer Zeile nennen, dazu den Kurz-Hash des Commits und den Branch, auf dem er liegt. War ein anderer Branch ausgecheckt: erwähnen, dass der Eintrag auf dem Hauptbranch liegt und der aktuelle Branch ihn erst nach einem Merge oder Rebase sieht. Den Turn hier **nicht beenden**: Abschnitt 6 folgt zwingend im selben Turn. Den Ablauf-Hinweis `/todo:start <ID>` nur geben, wenn in Abschnitt 6 kein Dialog erscheint.

## 6. Direktstart anbieten (Pflichtschritt)

Jeder Lauf endet hier, außer bei den beiden Ausnahmen unten. Der Dialog erscheint auch, wenn Abschnitt 2 komplett übersprungen oder Brainstorming gelaufen ist. Erst nach der Rückmeldung aus Abschnitt 5 (ein temporärer Worktree aus 4.0 ist dann schon entfernt).

- **Kein Dialog**, nur Hinweis auf `/todo:start <ID>`, wenn der Eintrag nicht committet wurde (4.7 übersprungen) oder im Projektverzeichnis nicht der Hauptbranch ausgecheckt ist (dann: „nach Wechsel auf `<Hauptbranch>`“, bei `todo/*` „nach Abschluss der laufenden Umsetzung“). `todo:start` liest `TODO.md` aus dem ausgecheckten Branch und zweigt von dort ab; dort fehlt der Eintrag noch.
- Sonst `AskUserQuestion`: „Direkt mit `todo:start <ID>` starten?“ Optionen „Nein, nur eintragen“ und „Ja, mit todo:start starten“. Enthält die Description den Marker `Weg: Superpowers`: „Ja“ zuerst und mit „(Empfohlen)“, sonst „Nein“ zuerst.
- **Ja:** Skill `todo:start` mit der neuen ID aufrufen (Weg-Wahl und Marker-Auswertung macht `todo:start`). **Nein:** enden.

## Regeln

- **Rückfragen:** Jede Rückfrage an den Nutzer (Bestätigung, „Passt das so?“, Auswahl) per `AskUserQuestion`, nie als Freitext. Ja/Nein-Frage: „Ja“ zuerst mit „(Empfohlen)“, dann „Nein“; sonst die konkreten Alternativen, Empfehlung zuerst. „Other“ für eine eigene Antwort ergänzt die UI.
