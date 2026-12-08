# Annotations

One file per system and release group, named like the clone lists:
`<System> (<Group>).json`, as
`Panasonic - 3DO Interactive Multiplayer (Redump).json`.

Each file holds per-release facts the DAT names don't carry: the languages a release
ships, verified in the game, and its refresh rate on systems with a video standard.
[oxyromon](https://github.com/alucryd/oxyromon) reads them with
[`import-metadata`](https://alucryd.github.io/oxyromon/commands/import-metadata.html).

## Rules

- Entries are keyed by SHA1, not name: DATs rename games, the dumps' hashes don't
  change. The name is for humans. List the SHA1s of all the release's ROMs: a release
  matches a game holding every one of them, so a track two regions share may appear
  in both releases.
- `languages` means verified in the game, not read off the name. That is the point: a
  name that says `(En,Fr)` needs no annotation. A release annotated only for its
  refresh rate leaves `languages` out, and ranks by its name's tags.
- `refresh_rate` is `50`, `60` or `50/60` (selectable, the PAL60 case), and only
  meaningful when the system's `video_standard` is true.
- Bump `version`, a `YYYY-MM-DD` date, with every change: oxyromon skips the version it
  already has unless the import is forced.
- Say how you checked in `source`, as `tested on hardware`.

The shape is [schema/annotations.schema.json](../schema/annotations.schema.json); CI
checks every pull request against it, the file name, and the SHA1s. Run the same check
locally:

```sh
uv run --python 3.14 scripts/annotation_validate.py
```

## Example

```json
{
  "version": "2026-12-07",
  "system": "Panasonic - 3DO Interactive Multiplayer",
  "group": "Redump",
  "video_standard": true,
  "releases": [
    {
      "name": "Theme Park (USA)",
      "sha1": ["<the dump's SHA1>"],
      "languages": ["En", "Fr"],
      "refresh_rate": "60",
      "source": "tested on hardware"
    }
  ]
}
```
