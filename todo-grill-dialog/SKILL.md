---
name: todo-grill-dialog
description: Wie mattpocock-skills:grilling, aber jede Fragerunde erscheint als Auswahldialog (AskUserQuestion) mit Empfehlung zuerst statt als Freitext. Verwenden bei "grill mich per Dialog", "todo-grill-dialog", "befrage mich mit Auswahldialog" oder /todo-grill-dialog <Thema>.
---

# todo-grill-dialog `<Thema>`

> **Ohne Claude Code (z. B. GitHub Copilot):** `AskUserQuestion` = Frage als nummerierte Optionen im Chat, Empfehlung zuerst, Antwort per Nummer oder Freitext; nie raten, bis geantwortet ist. Skill-Aufruf (`Skill`-Tool) = Skill-Datei lesen und seine Schritte inline ausführen. `Agent`/Subagent = inline arbeiten. Fehlt ein Plugin-Skill (`superpowers:*`, `mattpocock-skills:*`), ohne ihn weiterarbeiten: bei `todo-start` Weg A (normaler Plan als Text), bei `todo-add` ohne Brainstorming, bei `todo-grill-dialog` die Fragen direkt im Chat stellen.

Dünner Wrapper um `mattpocock-skills:grilling`. Das Plugin bleibt unverändert; dieser Skill ändert nur, wie eine Runde gestellt und beantwortet wird.

## Ablauf

1. Skill `mattpocock-skills:grilling` aufrufen und seine Regeln befolgen: Design-Tree, Frontier je Runde, Fakten selbst per Sub-Agent suchen, Entscheidungen beim Nutzer. Thema = Argument.
2. **Abweichung: Dialog statt Freitext, Rest wie Original.** Eine Runde nicht als nummerierte ❓/➡️-Liste ausgeben, sondern jede Frage Q1..Qn per `AskUserQuestion` stellen.
   - Bis zu 4 Fragen je Aufruf; hat die Runde mehr, mehrere Aufrufe nacheinander, bevor die nächste Runde beginnt.
   - `header` = Kurztitel der Frage (höchstens 12 Zeichen), `question` = Fragetext mit dem nötigen Kontext.
   - Optionen = die sinnvollen Antworten (2 bis 4). Die eigene Empfehlung (➡️) steht zuerst, Label endet auf „(Empfohlen)“, die Begründung in der Beschreibung. Eigene Antworten deckt „Other“ ab.
   - Offene Fragen ohne feste Auswahl: trotzdem 2 bis 3 Beispielantworten plus „Other“.
3. Antworten der Runde einarbeiten, Frontier neu berechnen, nächste Runde. Bringt „Other“ neue Fakten, den Baum entsprechend anpassen.
4. Ende wie im Original: Frontier leer, dann Zusammenfassung des gemeinsamen Verständnisses, Bestätigung abwarten, nichts umsetzen.
