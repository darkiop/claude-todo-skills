# todo-sort

Sortiert die Tabelle in `TODO.md` absteigend nach ID, ohne Inhalt zu ändern.

**Aufruf:** `/todo-sort [pfad] [strikt]` · Auslöser: „todo sort“, „TODO.md sortieren“

## Modi

| Modus | Reihenfolge |
|---|---|
| Standard | Gruppen in der Reihenfolge von `## Gruppen`, darin Nummer numerisch absteigend (`T-35` … `T-01`, dann `A-06` …) |
| `strikt` | reine ID-Folge über alle Gruppen: Buchstabe Z→A, dann Nummer absteigend |

Nummern werden numerisch verglichen (`T-10` vor `T-9`), Suffixe wie `P-15b` sortieren nach der Nummer. Zeilen ohne ID bleiben am Tabellenende und werden gemeldet.

## Skript

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/todo-sort/sort_todo.py <Datei> [strikt]
```

Fasst nur Tabellenzeilen an (Text byte-genau), bricht bei nicht zusammenhängender Tabelle ab, meldet doppelte IDs (ändert sie nicht). Regex und Sortierschlüssel kommen aus [`todo-init/todo_common.py`](../todo-init/todo_common.py).

## Ablauf

1. Datei lesen, Tabelle erkennen.
2. Mit dem Skript sortieren (nie von Hand).
3. Prüfen: `check_todo.py`, Zeilenzahl vorher/nachher gleich, `git diff` zeigt nur verschobene Zeilen.
4. Nicht committen.
