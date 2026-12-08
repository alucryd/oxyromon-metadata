#!/usr/bin/env python

import json
import sys
from pathlib import Path
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
ANNOTATIONS_DIR = ROOT / 'annotations'
SCHEMA_PATH = ROOT / 'schema' / 'annotations.schema.json'

# The release groups an annotation file name may end with, as oxyromon's
# `import-metadata` splits them
GROUPS = ('MAME Redump', 'No-Intro', 'Redump', 'TOSEC')


def split_release_group(stem: str) -> tuple[str, str | None]:
    """
    Split an annotation file name into the system and the release group.

    Args:
        stem (str): The file name without its extension.

    Returns:
        tuple[str, str | None]: The system name, and the release group when the
            name ends with one.
    """
    for group in GROUPS:
        suffix = f' ({group})'
        if stem.endswith(suffix):
            return stem[: -len(suffix)], group

    return stem, None


def check_file(path: Path, validator: jsonschema.Draft202012Validator) -> list[str]:
    """
    Check one annotation file against the schema and the file name.

    Args:
        path (Path): The annotation file to check.
        validator (jsonschema.Draft202012Validator): The validator built from the
            annotation schema.

    Returns:
        list[str]: The problems found, empty when the file passes.
    """
    problems: list[str] = []

    try:
        annotations: Any = json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as error:
        return [f'invalid JSON on line {error.lineno}: {error.msg}']

    for schema_error in validator.iter_errors(annotations):
        location = '/'.join(str(part) for part in schema_error.absolute_path) or '$'
        problems.append(f'{location}: {schema_error.message}')

    if not isinstance(annotations, dict):
        return problems

    # the file name picks the system and the group the import sends it to:
    # say when the data repeats them differently
    system_name, group = split_release_group(path.stem)

    if annotations.get('system') != system_name:
        problems.append(
            f'the file names the system "{system_name}", the data names '
            f'"{annotations.get("system")}"'
        )

    data_group = annotations.get('group')

    if data_group is not None and data_group != group:
        problems.append(
            f'the file names {group if group else "no release group"}, the data names {data_group}'
        )

    # a release matches a game holding all of its SHA1s, so a SHA1 may be
    # shared, as an audio track two regions ship, but two releases with the
    # same SHA1s annotate the same game twice
    seen: dict[frozenset[str], str] = {}
    releases = annotations.get('releases', [])

    if isinstance(releases, list):
        for release in releases:
            if not isinstance(release, dict):
                continue

            name = str(release.get('name', ''))
            sha1s = release.get('sha1', [])

            if not isinstance(sha1s, list) or not sha1s:
                continue

            key = frozenset(sha1 for sha1 in sha1s if isinstance(sha1, str))

            if key in seen:
                problems.append(f'"{seen[key]}" and "{name}" list the same SHA1s')
            else:
                seen[key] = name

    return problems


def main() -> int:
    """
    Check every annotation file, or the ones named on the command line.

    Returns:
        int: 0 when every file passes, 1 when one doesn't.
    """
    schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
    validator = jsonschema.Draft202012Validator(schema)

    if len(sys.argv) > 1:
        paths = [Path(argument) for argument in sys.argv[1:]]
    else:
        paths = sorted(ANNOTATIONS_DIR.glob('*.json'))

    if not paths:
        print('No annotation files to check.')
        return 0

    failed = False

    for path in paths:
        problems = check_file(path, validator)

        if problems:
            failed = True
            print(f'{path.name}:')

            for problem in problems:
                print(f'  - {problem}')
        else:
            print(f'{path.name}: OK')

    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
