"""Import the supplied CSV without modifying its source or existing ratings."""
import argparse
import csv
import json
from pathlib import Path
from PIL import Image
from .db import connect, IMAGE_ROOT


def image_file(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Image path must stay within image directory')
    with Image.open(path) as img:
        img.verify()
    return path


def import_catalog(source, root=IMAGE_ROOT, database=None):
    root = Path(root).resolve()
    lines = Path(source).read_text(encoding='utf-8-sig').splitlines()
    # The supplied export has one title row before its real header.
    if lines and lines[0] == 'taste_handbags_50':
        lines = lines[1:]
    reader = csv.DictReader(lines)
    if not reader.fieldnames or not {'bag_id', 'image_path'} <= set(reader.fieldnames):
        raise ValueError('CSV requires bag_id and image_path columns')
    files = {p.name.lower(): p.name for p in root.iterdir() if p.is_file()}
    records, errors, seen = [], [], set()
    for line, row in enumerate(reader, 2):
        item_id = (row.get('bag_id') or '').strip()
        try:
            if not item_id or None in row or any(v is None for v in row.values()):
                raise ValueError('Invalid or incomplete row')
            if item_id in seen:
                raise ValueError(f'Duplicate ID {item_id}')
            seen.add(item_id)
            relative = row['image_path'].strip()
            if not relative:
                name = f'{item_id.lower()}.jpg'
                relative = files.get(name, name)
            image_file(root, relative)
            records.append((item_id, relative, json.dumps(row, ensure_ascii=False)))
        except (ValueError, OSError) as exc:
            errors.append(f'Row {line} ({item_id or "no ID"}): {exc}')
    if errors:
        raise ValueError('Import cancelled; no changes saved:\n' + '\n'.join(errors))
    with connect(database) as db:
        db.executemany('''INSERT INTO items VALUES (?,?,?) ON CONFLICT(id)
          DO UPDATE SET image_path=excluded.image_path, metadata=excluded.metadata''', records)
    return len(records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    args = parser.parse_args()
    try:
        print(f'Imported {import_catalog(args.csv)} items (existing ratings preserved).')
    except (ValueError, OSError) as exc:
        parser.exit(1, f'{exc}\n')
