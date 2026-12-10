# Catalog and images

The supplied source is `taste_handbags_50_specs.csv`: a title line (`taste_handbags_50`), then the real CSV header and 50 records. Original metadata and source URLs are retained in SQLite. The source file is never rewritten. Blank preference labels remain unknown; import does not import labels.

Importer requirements: `bag_id` (stable, unique, nonempty) and `image_path` columns. Other columns are preserved as metadata. A nonempty image path is relative to the image root. With a blank path, the importer matches `<bag_id>.jpg` case-insensitively. Supply explicit relative paths for other file types. Paths cannot escape the image root. Never use a different photo as a new item ID just to add a view.

Run from the repository root:

```sh
.venv/bin/python -m backend.catalog data/taste_handbags_50_specs.csv
```

Missing/unreadable images, duplicate IDs and malformed rows cancel the whole import with row diagnostics. Fix the source or images and rerun. Existing IDs are updated without deleting ratings; absent rows are retained. No synthetic collection is generated.

Defaults: images in `data/images`, database in `data/taste.sqlite3`. Set `TASTE_IMAGES` and `TASTE_DB` consistently for both importer and server to use other locations. Relative configuration paths are relative to the command's working directory. Keep images as files, not frontend imports or SQLite blobs. SQLite files are gitignored. Stop the server before copying the database as a backup.

Export current catalog and ratings (including profile IDs, timestamps and source metadata) as JSON:

```sh
.venv/bin/python -m backend.export > taste-export.json
```

Exports contain personal preferences; choose their destination deliberately. Source metadata may include prices, but the rating screen does not show it.
