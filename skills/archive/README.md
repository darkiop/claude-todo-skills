# todo:archive

Verschiebt alle Einträge mit Status 🟢 Erledigt oder ⚪ Zurückgestellt aus `TODO.md` nach `TODO-done.md` (gleiches Verzeichnis).

**Aufruf:** `/todo:archive [pfad] [--dry]` · Auslöser: „todo aufräumen“, „erledigte TODOs archivieren“

## Ablauf

1. Datei lesen (fehlt sie: Hinweis auf `todo:init`).
2. Immer zuerst `--dry`: Anzahl und IDs nennen. Keine passenden Einträge: melden und enden.
3. Ohne `--dry` im Aufruf: echter Lauf.
4. Prüfen: `check_todo.py` auf beide Dateien; `TODO.md` schrumpft, `TODO-done.md` wächst um dieselbe Zeilenzahl, keine ID doppelt oder verloren.
5. Nicht committen, nicht pushen.

## Verhalten

- **Auswahl:** Zeilen, deren letzte Zelle `🟢` oder `⚪` enthält. Titel, Legenden und `## Gruppen` bleiben unverändert.
- **`TODO-done.md`:** wird bei Bedarf angelegt (`# TODOs (erledigt)`, Legenden, Kopf, Gruppen aus `TODO.md`); Sortierung wie `todo:sort` (Gruppen in Legendenreihenfolge, Nummer absteigend).
- **Doppelte ID** in `TODO-done.md`: Zeile bleibt in `TODO.md`, wird gemeldet.
- **Zeilentext** byte-genau, auch die Commit-Spalte.
- **Verweise** offener Einträge auf verschobene IDs bleiben stehen und werden im Bericht erwähnt.

## Skript

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/archive/archive_todo.py <Datei> [--dry]
```

Gibt verschobene und übersprungene IDs aus. Regex und Sortierschlüssel aus [`init/todo_common.py`](../init/todo_common.py).
