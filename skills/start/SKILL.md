---
name: start
description: Startet die Umsetzung eines Eintrags aus TODO.md anhand der ID (z. B. T-35, A-06). Liest den Eintrag, wechselt in den Planmodus, plant (wählbar: normaler Planmodus oder Superpowers), setzt nach Freigabe in einem eigenen Branch um (todo/<ID>-<slug>), pflegt TODO.md und merged erst nach Freigabe zurück. Verwenden bei "todo start T-35", "setze A-06 um", "arbeite T-12 ab" oder /todo:start <ID> [plan|superpowers].
---

# todo start `<ID>`

> **Ohne Claude Code (z. B. GitHub Copilot):** `AskUserQuestion` = Frage als nummerierte Optionen im Chat, Empfehlung zuerst, Antwort per Nummer oder Freitext; nie raten, bis geantwortet ist. Skill-Aufruf (`Skill`-Tool) = Skill-Datei lesen und seine Schritte inline ausführen. `Agent`/Subagent = inline arbeiten. `EnterPlanMode`/`ExitPlanMode` = Plan als Text ausgeben, Freigabe per Antwort abwarten, bis dahin nichts ändern. Hooks (z. B. Caveman-Hinweis) = Schritt manuell ausführen. Fehlt ein Plugin-Skill (`superpowers:*`, `mattpocock-skills:*`), ohne ihn weiterarbeiten: bei `todo:start` Weg A (normaler Plan als Text), bei `todo:add` ohne Brainstorming, bei `todo:grill-dialog` die Fragen direkt im Chat stellen.

Argumente: eine TODO-ID (`T-35`) und optional der Weg (`plan` oder `superpowers`). Ohne Argument: Skill `todo:list` ausführen (offene Einträge auflisten, Auswahl anbieten). `/todo:list` ist der Alias dafür, `/todo:list all` zeigt auch erledigte.

## 1. Eintrag laden

1. `TODO.md` im Projektstamm lesen, Zeile mit der ID suchen. Nicht gefunden: in `TODO-done.md` (gleiches Verzeichnis) suchen. Dort vorhanden: melden, dass der Eintrag archiviert ist (mit Status: 🟢 Erledigt oder ⚪ Zurückgestellt), und per `AskUserQuestion` nachfragen, ob er erneut bearbeitet werden soll (Zeile dann zurück nach `TODO.md` verschieben). Sonst abbrechen und ähnliche IDs nennen.
2. Status prüfen. Jeweils per `AskUserQuestion` nachfragen: 🟢 Erledigt: ob wirklich erneut bearbeitet werden soll. 🔴 Blockiert: Grund aus der Description nennen. ⚪ Zurückgestellt: ob fortgefahren werden soll.
3. Projektregeln lesen, soweit vorhanden (`AGENTS.md`, `CLAUDE.md`, `migration/README.md` o. Ä.). Dort genannte Verträge und „Nicht ändern“-Listen gelten.
4. Summary, Description, Prio und Verweise (andere IDs, Links, Dateipfade) zusammenfassen. Verwiesene Einträge ebenfalls lesen.

## 2. Branch-Regeln (gelten für beide Wege)

Jede Umsetzung läuft in einem **eigenen Branch**, nie direkt auf dem Ausgangsbranch.

- **Ausgangsbranch** = der beim Start ausgecheckte Branch (`git branch --show-current`), nicht zwingend `main` oder `master`. Dorthin wird am Ende zurückgemergt. Detached HEAD: abbrechen und per `AskUserQuestion` nachfragen. Beginnt der aktuelle Branch mit `todo/` (eine Umsetzung läuft): nicht stillschweigend davon abzweigen, sondern mit `AskUserQuestion` fragen: „Abbrechen“ oder „Erst auf den Ausgangsbranch wechseln“ (`git config --get branch.<aktueller-branch>.todo-base`); gewechselt wird nur ohne uncommittete Änderungen.
- **Branch-Name:** `todo/<ID>-<kurzer-slug>` aus der Summary (Kleinbuchstaben, ASCII, Bindestriche, höchstens 40 Zeichen), z. B. `todo/t-35-startseiten-hero`. Existiert er schon: per `AskUserQuestion` fragen (fortsetzen oder neuer Name).
- **Zeitpunkt:** Der Branch entsteht erst **nach Planfreigabe** und vor der ersten Änderung (Planmodus und Brainstorming sind schreibfrei bzw. schreiben nur Entwurfsdateien). Mit `git switch -c todo/<ID>-<slug>`, danach den Ausgangsbranch festhalten: `git config branch.todo/<ID>-<slug>.todo-base <Ausgangsbranch>` (damit `todo:start` bei laufender Umsetzung dorthin zurückfindet), ohne Worktree, außer der Nutzer verlangt es.
- **Saubere Basis:** Vor dem Anlegen `git status --short` prüfen. Uncommittete Änderungen vorhanden: dem Nutzer nennen und per `AskUserQuestion` fragen (mitnehmen, stashen oder abbrechen); nie stillschweigend mitcommitten oder verwerfen.
- **Spec und Plan:** gehören zum TODO und werden **immer** committet, als erster Commit im Branch (`Add spec and plan for <ID>`, nur diese Dateien, gezielt `git add`). Sie entstehen vor dem Branch als untracked Dateien unter `docs/superpowers/specs/` und `docs/superpowers/plans/` und wandern beim `git switch -c` unverändert mit. Weg A schreibt den freigegebenen Plan ebenfalls dorthin (`docs/superpowers/plans/YYYY-MM-DD-<ID>-<slug>.md`), damit er im Branch liegt; eine Spec gibt es dort nicht. Ändern sich Spec oder Plan später (Abweichung bei der Umsetzung), die Datei nachziehen und mit dem passenden Commit einchecken. Der Abschlussbericht nennt die Pfade.
- **Commit-Nachrichten:** immer mit dem Skill `caveman-commit` erzeugen (Conventional Commits, Betreff höchstens 50 Zeichen, Body nur wenn das Warum nicht offensichtlich ist), mit der TODO-ID im Betreff oder Scope (`fix(header): tighten spacing (T-35)`) und der Co-Author-Zeile aus dem Systemhinweis. Gilt für alle Commits dieses Skills (Spec und Plan, Status, Umsetzung, `Mark <ID> done`); Merge-Commit `Merge todo/<ID>-<slug>` bleibt wie er ist.
- **Commits im Branch:** in sinnvollen Schritten. Keine fremden Änderungen mitcommitten (gezielt `git add <Dateien>`).
- **Kein Merge, kein Push, kein Löschen** ohne ausdrückliche Freigabe des Nutzers am Ende (siehe Abschluss). Projektregeln gehen vor (z. B. „Kein Merge nach main/live“: dann nur Branch übergeben).

## 3. Caveman sicherstellen

Vor jeder Umsetzung (vor dem ersten Schreiben, Branch-Anlegen und vor Subagenten) prüfen, ob Caveman aktiv ist: Hinweis „CAVEMAN MODE ACTIVE“ im Kontext dieser Sitzung (Hook) oder der Nutzer hat ihn nicht mit „stop caveman“/„normal mode“ beendet.

- **Aktiv:** weiter, nichts tun.
- **Nicht aktiv:** Skill `caveman` aufrufen (Stufe `full`, außer der Nutzer nennt eine andere) und das dem Nutzer in einer Zeile sagen.
- **Während der Umsetzung:** aktiv halten. Subagenten (`subagent-driven-development`, Reviewer u. a.) bekommen im Prompt die Zeile „Caveman full: knappe Antworten, Code und Commits normal“.
- Auto-Clarity gilt weiter: Sicherheitswarnungen, Merge-Freigaben und Rückfragen mit Risiko in normalem, klarem Deutsch.

## 4. Weg wählen

Argumente: `/todo:start <ID> [plan|superpowers]`. Reihenfolge der Entscheidung:

1. Weg als Argument übergeben: nehmen, nicht fragen.
2. Description enthält den Marker `Weg: Superpowers` (von `todo:add` nach einem Brainstorming gesetzt): Weg B ohne Nachfrage nehmen und dem Nutzer in einer Zeile sagen. Das Brainstorming wurde bei der Anlage schon gemacht: in Weg B `superpowers:brainstorming` nicht wiederholen, sondern nur offene Punkte klären und danach aus der Description die Spec-Datei schreiben (siehe Weg B, Schritt 1a), dann weiter mit `superpowers:writing-plans`. Der Argument-Weg `plan` überstimmt den Marker.
3. Sonst: **immer** mit `AskUserQuestion` fragen und nie selbst entscheiden, auch nicht bei offensichtlich kleinen Einträgen. Eine Frage mit den zwei Optionen unten; die empfohlene Option steht zuerst und trägt „(Empfohlen)“ im Label, die Begründung kurz aus dem Eintrag (Umfang, offene Fragen) in der Beschreibung. Erst nach der Antwort weitermachen (`EnterPlanMode` erst danach). Ist `plan` oder `superpowers` übergeben, nicht fragen:

- **Normaler Planmodus:** Code lesen, Plan schreiben, Freigabe, umsetzen. Ohne Superpowers-Skills. Für kleine, klare Einträge.
- **Superpowers:** Brainstorming, ausgearbeiteter Plan, strukturierte Umsetzung und Verifikation. Für unklare, gestalterische oder große Einträge.

Empfehlung: Normal bei einer bis wenigen Dateien und klarer Lösung, sonst Superpowers.

## 5. Planen und umsetzen

### Weg A: Normaler Planmodus

1. `EnterPlanMode` aufrufen, bevor etwas geändert wird.
2. Betroffene Dateien lesen, Ist-Zustand prüfen. Weicht die Description vom Code ab, im Plan benennen.
3. Plan schreiben: Ziel, betroffene Dateien, Schritte, Prüfung (Befehle aus den Projektregeln), Risiken, offene Fragen. Offene Punkte mit `AskUserQuestion` klären. Dann Plan-Grillen (Abschnitt „Beide Wege“), Plan anpassen, `ExitPlanMode`, auf Freigabe warten.
4. Nach Freigabe: Plan als Datei schreiben, Branch anlegen (Abschnitt 2), Plan-Datei committen, Status in `TODO.md` auf 🟡 In Arbeit setzen und committen, Plan abarbeiten (Commits im Branch), Prüfung ausführen und Ergebnis belegen.

### Weg B: Superpowers

Kein `EnterPlanMode`: Die Superpowers-Skills schreiben Entwurf und Plan als Dateien (`docs/superpowers/…`), das ist im Planmodus gesperrt. Freigaben holen die Skills selbst ein.

1. `superpowers:brainstorming`: Absicht, Varianten und offene Punkte klären, Entwurf freigeben lassen. Den TODO-Eintrag (Summary, Description, Projektregeln) als Ausgangslage übergeben.
1a. **Nur bei Marker `Weg: Superpowers`** (Brainstorming schon bei der Anlage erfolgt, es gibt keine Spec-Datei): Spec aus der Description schreiben, im selben Format und am selben Ort wie `superpowers:brainstorming` sie sonst ablegt (`docs/superpowers/specs/YYYY-MM-DD-<ID>-<slug>-design.md`, Vorgaben des Skills beachten). Inhalt: Ziel, gewählter Ansatz, Abgrenzung, offene Punkte, Bezug auf die TODO-ID, aus der Description übernommen und um die jetzt geklärten Punkte ergänzt; nichts dazuerfinden. Dem Nutzer die Spec kurz zeigen und freigeben lassen, dann erst weiter. Spec wird mit dem Plan nach dem Branch-Anlegen committet (Schritt 3 und 5).
2. `superpowers:writing-plans`: immer, auch bei kleinen Einträgen. Ausgearbeiteten Schritt-für-Schritt-Plan schreiben. Dann Plan-Grillen (Abschnitt „Beide Wege“), Plan anpassen, freigeben lassen.
3. Nach Planfreigabe: Branch anlegen (Abschnitt 2), Spec und Plan committen, Status in `TODO.md` auf 🟡 In Arbeit setzen und committen. Umsetzung so, wie `writing-plans` sie am Ende vorschlägt: `superpowers:subagent-driven-development` (Standard in dieser Sitzung) oder `superpowers:executing-plans` (eigene Sitzung); Wahl dem Nutzer überlassen. Bei Fehlern `superpowers:systematic-debugging`.
4. Vor der Erfolgsmeldung `superpowers:verification-before-completion`, vor dem Zusammenführen ggf. `superpowers:requesting-code-review`. `superpowers:finishing-a-development-branch` erst im Abschluss (Abschnitt 6) und nur im Rahmen der dortigen Merge-Regeln.
5. Spec- und Plandateien (`docs/superpowers/…`) in den Branch committen (siehe „Spec und Plan“ in Abschnitt 2); im Abschlussbericht ihre Pfade nennen. Sie liegen vor dem Branch-Anlegen untracked: beim `git switch -c` bleiben sie unberührt.

### Beide Wege

- **Plan-Grillen (Pflicht, vor jeder Umsetzung):** Ist der Plan geschrieben, aber noch nicht freigegeben, den Skill `todo:grill-dialog` aufrufen (Wrapper um `mattpocock-skills:grilling`, Runden als Auswahldialog) und den Nutzer zum Plan befragen (Annahmen, Randfälle, Abgrenzung, Risiken, Prüfung, Rückfall). Nicht überspringen, auch nicht bei kleinen Einträgen oder wenn der Nutzer den Plan schon gelobt hat. Antworten in den Plan einarbeiten; ändert sich der Umfang spürbar, den geänderten Plan kurz zusammenfassen. Erst danach Freigabe einholen, Branch anlegen (Abschnitt 2) und umsetzen.
- Nur ändern, was der Eintrag verlangt. Weitere Funde als neuen TODO-Eintrag vorschlagen (nächste freie ID der Gruppe, siehe `todo:add`), nicht mitmachen.
- Nichts als erledigt melden, was nicht geprüft ist.

## 6. Abschluss

1. **Prüfen:** Prüfung aus dem Plan im Branch ausführen, Ergebnis belegen.
2. **`TODO.md` aktualisieren** (im Branch):
   - Description: Ist-Zustand ersetzen durch das Umgesetzte (Dateipfade, Wirkung, Prüfergebnis, offene Reste), im Stil der bereits erledigten Einträge.
   - Status: 🟢 Erledigt, bei Resten 🟡 In Arbeit mit Nennung der Reste.
   - Commit: Kurz-Hash des Umsetzungs-Commits (`git log --format=%h`), bei mehreren kommagetrennt. Der Hash bleibt nur gültig, wenn nicht squashed oder rebased wird: deshalb unten `--no-ff`.
   Die Zeile **zellweise** ändern (an `|` zerlegen, Zellen ersetzen, zusammensetzen), Description ohne `|` und ohne Hashes, Commit-Zelle nur Kurz-Hashes ohne Backticks. Danach `python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py <TODO-Datei>` ausführen und Fehler beheben, bevor committet wird. Beim Setzen von 🟡 In Arbeit gilt dasselbe.
   Diese Änderung als letzten Commit im Branch (`Mark <ID> done`).
3. **Freigabe einholen** mit `AskUserQuestion`, bevor irgendetwas gemergt wird. Vorher kurz zeigen: Branch, Commit-Liste (`git log --oneline <Ausgangsbranch>..HEAD`), geänderte Dateien (`git diff --stat`), Prüfergebnis. Optionen: „Mergen nach `<Ausgangsbranch>`“, „Branch behalten, noch nicht mergen“, „Änderungen nötig“. Ohne Zustimmung bleibt alles im Branch.
4. **Nach Freigabe mergen:** `git switch <Ausgangsbranch>`, dann `git merge --no-ff todo/<ID>-<slug>` (Merge-Commit `Merge todo/<ID>-<slug>`). Bei Konflikten nicht eigenmächtig lösen, sondern dem Nutzer zeigen. Danach `git status` prüfen.
5. **Aufräumen (Dialog):** direkt nach erfolgreichem Merge (Schritt 4, `git status` sauber) mit `AskUserQuestion` (Multi-Select) fragen, was aufgeräumt wird. Optionen:
   - „Branch lokal löschen“ (Empfohlen): `git branch -d todo/<ID>-<slug>`, nie `-D`; schlägt es fehl, melden und stehen lassen.
   - „Worktree entfernen“: `git worktree remove`, nur anbieten, wenn `git worktree list` einen Worktree für den Branch zeigt; läuft vor dem Branch-Löschen.
   - „Erledigte und zurückgestellte Einträge archivieren“: Skill `todo:archive` (`TODO.md` nach `TODO-done.md`). Ändert beide Dateien im Ausgangsbranch, ohne Commit (Regel: nie auf dem Ausgangsbranch committen); im Bericht nennen.
   - „Nichts aufräumen“: schließt die übrigen aus. Ohne Zustimmung bleibt alles stehen.
   Reihenfolge der Ausführung: Worktree, Branch, Archiv. Nie pushen, außer der Nutzer verlangt es.
6. **Kurzbericht:** was geändert, wie geprüft, Branch und Merge-Stand, was aufgeräumt wurde (bei Archivierung: uncommittete Änderungen in `TODO.md` und `TODO-done.md`), was offen.

## Regeln

- Nie ohne Planfreigabe ändern, und nie ohne vorheriges Plan-Grillen.
- Nie auf dem Ausgangsbranch committen; nie mergen, pushen oder Branches löschen ohne Freigabe.
- Struktur von `TODO.md` unverändert lassen (Spalten, Legenden, Gruppen).
- IDs nie umbenennen oder wiederverwenden.
- **Rückfragen:** Jede Rückfrage an den Nutzer (Bestätigung, „Passt das so?“, Auswahl) per `AskUserQuestion`, nie als Freitext. Ja/Nein-Frage: „Ja“ zuerst mit „(Empfohlen)“, dann „Nein“; sonst die konkreten Alternativen, Empfehlung zuerst. „Other“ für eine eigene Antwort ergänzt die UI.
