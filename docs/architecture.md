# Taste: current architecture

React/TypeScript (Vite) → small API client → FastAPI → SQLite. Images remain ordinary files served by item ID. The local web servers bind to loopback; this is not a hosted or authenticated application.

`backend/catalog.py` imports the supplied CSV, validates images with Pillow, and upserts catalog metadata atomically. `backend/db.py` owns connections and schema initialization. `backend/ratings.py` owns reusable transactional save/correction/undo operations. `backend/app.py` exposes state, images, rating submission and undo. `frontend/src/main.tsx` displays one bag and waits for save confirmation before advancing.

## Data and ordering

- Item: stable source `bag_id`; one primary image path and original source metadata JSON. Image identity is the item ID plus its stored primary path for now; image replacement will require content-aware embedding identity later.
- Profile: `local` is created once. Every current rating has a `(profile_id, item_id)` primary key, explicit boolean, creation/update timestamps and revision token. No account system.
- Operations: durable request IDs retain previous rating state for idempotent retry and safe undo. Undo refuses to overwrite a later correction. Operation history is retained; the UI exposes only ratings from its current mounted session.
- Order: ascending, case-sensitive SQLite item ID, selecting the first unrated item with a readable primary image. Ratings store no order-derived labels. Missing/unreadable images are excluded from both progress counts and reported separately. File health is rechecked on state requests.
- Import never deletes absent items or overwrites labels from CSV `preference_label`. Removing catalog records is deliberately not yet supported.

`PRAGMA user_version = 1` records the schema version. Startup initializes only a new version-zero database and refuses newer versions. Future schema changes must add sequential, transactional migrations and migration tests; never drop/recreate user data.

## HTTP behavior

`GET /api/state?profile=local` returns eligible totals, rated count, unavailable count and next item. `GET /api/images/{id}` serves its validated image. `POST /api/ratings` accepts `item_id`, boolean `liked`, `operation_id` and optional `profile_id`. `POST /api/undo` accepts the operation ID and optional profile ID. Unknown profiles are rejected. Profile creation/selection UI comes later.

Saves run in a SQLite write transaction. Repeating the same request ID/payload returns the original result; reusing that ID for a different payload is rejected. A new operation on the same item updates its current label. The browser holds a synchronous input lock during requests. If the outcome is uncertain it retains the operation ID for retry. After confirmed persistence, a failed next-item fetch is retried independently. Refresh reads authoritative database progress; undo history and uncertain request context are session-only.

The eventual device will call the same save behavior and acknowledge only after commit. No device protocol exists yet.

## Later increments

Different photographs of the same bag are not separate examples. Visually distinct variants can be separate items. Source family/group identifiers belong in metadata where available; do not infer absent group labels. Evaluation must keep photos of an item together and use family grouping to test unfamiliar designs. Never treat unrated items as dislikes.

Frozen CLIP embeddings will be cached using image content, encoder and preprocessing version. Logistic regression and a small PyTorch preference network will use the same embeddings. Compare them on held-out ratings, reserve final tests from tuning, and report limitations. Model artifacts will record profile, training configuration and data/split version. These are future requirements, not current dependencies or tables.

A next increment can add explicit profile selection and creation while retaining the shared catalog and existing profile boundary. Training, recommendation ranking and the physical adapter remain separate later milestones.
