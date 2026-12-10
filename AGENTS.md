# Development

- Build one working increment at a time. Do not scaffold ML, hardware or hosting ahead of implemented requirements.
- Preserve source catalog/images and user ratings. Never recreate the database on startup or run destructive tests against it.
- Use stable item IDs and profile-scoped explicit yes/no ratings. Unknown is not negative.
- Keep persistence and rating behavior in Python; keep frontend HTTP calls in `frontend/src/api.ts`.
- Add numbered SQLite migrations when changing the schema; reject newer schemas and preserve existing data.
- Verify relevant backend behavior with temporary databases, then type-check/build the frontend and check the UI flow.
- Do not overwrite unrelated working-tree changes.
