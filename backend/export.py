"""Export current catalog and rating data to stdout without modifying labels."""
import json
from .db import connect

if __name__ == '__main__':
    with connect() as db:
        # One read transaction provides a consistent snapshot across both tables.
        db.execute('BEGIN')
        result = {'schema_version': db.execute('PRAGMA user_version').fetchone()[0]}
        for table in ('items', 'profiles', 'ratings'):
            result[table] = [dict(row) for row in db.execute(f'SELECT * FROM {table}')]
        for item in result['items']:
            item['metadata'] = json.loads(item['metadata'])
    print(json.dumps(result, ensure_ascii=False, indent=2))
