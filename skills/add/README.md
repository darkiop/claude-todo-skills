# todo:add

Fügt einen neuen Eintrag in `TODO.md` ein, aus der übergebenen Beschreibung plus kurzer Fragerunde.

**Aufruf:** `/todo:add <beschreibung>` · Auslöser: „todo add“, „neues TODO“, „trag ein, dass …“

Gibt es noch keine `TODO.md`, bietet der Skill zuerst [`todo:init`](../init/README.md) an.

## Ablauf

1. **Vorbereiten:** `TODO.md` lesen (Gruppen, höchste Nummern, Stil), Entwürfe für Summary/Description/Gruppe/Prio ableiten, Dubletten prüfen, bei Bedarf kurz im Code nachsehen (nur lesen), damit der Eintrag konkret wird (Fundstelle, Ursache, Pfade).
2. **Fragerunde:** höchstens eine Runde (bis 4 Fragen) per `AskUserQuestion`: Gruppe, Prio, fehlende Kerninfo, optional ein Brainstorming.
3. **Brainstorming (nur bei „Ja“):** `superpowers:brainstorming` schärft den Eintrag, legt aber keine Dateien an. Ergebnis wandert in die Description, am Ende steht der Marker `Weg: Superpowers (Brainstorming erfolgt).`, den `todo:start` erkennt.
4. **Eintragen:**
   - Zielbranch ist immer der Hauptbranch (`origin/HEAD`, sonst `main` oder `master`), auch wenn ein anderer Branch ausgecheckt ist (dann über temporären Worktree, ohne Checkout oder Stash).
   - ID = Gruppenbuchstabe + nächste freie Nummer, höchste Nummer über **alle** Branches ermittelt.
   - Zeile an den Anfang des Gruppenblocks, Status `🔵 Offen`, Commit leer.
   - Prüfen mit `check_todo.py`, dann nur die TODO-Datei committen (Nachricht via `caveman-commit`).
5. **Rückmeldung:** ID, Summary, Prio, Gruppe, Kurz-Hash, Branch.
6. **Direktstart:** Dialog „Direkt mit `todo:start <ID>` starten?“ (bei Marker mit „Ja“ als Empfehlung). Ist nicht der Hauptbranch ausgecheckt, nur ein Hinweis.

## Regeln

- Struktur der Datei bleibt unverändert; Zellen ohne `|` und ohne Umbrüche.
- Rückfragen immer per `AskUserQuestion`.
