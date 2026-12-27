# todo:init

Legt eine `TODO.md` im Projektstamm an und hält die gemeinsamen Hilfsdateien für alle `todo:*`-Skills.

**Aufruf:** `/todo:init` · Auslöser: „todo init“, „TODO.md anlegen“

## Was der Skill tut

- Prüft, ob schon eine `TODO.md` existiert (nie ohne Rückfrage überschreiben).
- Stimmt die Gruppen ab (Buchstabe + Name, z. B. `T` Theme) und trägt optional erste Aufgaben ein.
- Schreibt die Vorlage: Status-Legende, Prio-Legende, Tabelle `ID | Erstellt | Summary | Description | Prio | Commit | Status`, Abschnitt `## Gruppen`.

Die Pflegeregeln (ID-Schema, Zellformat, kein `|` in Zellen, zellweise ändern) stehen in der [SKILL.md](SKILL.md) und gelten für alle anderen `todo:*`-Skills.

## Dateien

| Datei | Zweck |
|---|---|
| `SKILL.md` | Skill-Definition, Vorlage, Pflegeregeln |
| `todo_common.py` | Gemeinsamer Code: Zeilen-Regex, ID-Regex, Zellzerlegung, Sortierschlüssel. Genutzt von `check_todo.py`, `todo:sort`, `todo:archive` |
| `check_todo.py` | Prüfskript für TODO-Dateien |

## Prüfskript

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/init/check_todo.py [TODO.md ...]
```

Prüft: 7 Zellen je Zeile, Erstellt als Datum oder leer, gültige und eindeutige IDs, Prio und Status aus den Legenden, Commit-Zelle nur Kurz-Hashes, Gruppe in der Legende, Hashes in der Description (Warnung), erledigte Einträge ohne Commit (Warnung). Exit 1 bei Fehlern. Jeder Skill, der eine TODO-Datei ändert, ruft es danach auf.

## Bestehende Dateien ohne Spalte Erstellt

`python3 <Plugin>/skills/init/migrate_todo.py [TODO.md] [--dry]` ergänzt die Spalte in `TODO.md` und `TODO-done.md`. Datum aus der Git-Historie, ohne Treffer leer. Committet nicht. Vorher offene `todo/*`-Branches mergen.
