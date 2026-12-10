import json
from datetime import datetime, timezone
from uuid import uuid4


def profile_exists(db, profile):
    if not db.execute('SELECT 1 FROM profiles WHERE id=?', (profile,)).fetchone():
        raise ValueError('Unknown profile')


def save_rating(db, profile, item, liked, operation):
    # Serialize writers so retries and corrections have a single durable ordering.
    db.execute('BEGIN IMMEDIATE')
    profile_exists(db, profile)
    previous_op = db.execute('SELECT * FROM operations WHERE id=?', (operation,)).fetchone()
    if previous_op:
        if (previous_op['profile_id'], previous_op['item_id'], previous_op['liked']) != (profile, item, int(liked)):
            raise ValueError('Operation ID already used for another response')
        return {'operation_id': operation, 'undone': bool(previous_op['undone'])}
    if not db.execute('SELECT 1 FROM items WHERE id=?', (item,)).fetchone():
        raise ValueError('Unknown item')
    before = db.execute('SELECT * FROM ratings WHERE profile_id=? AND item_id=?', (profile, item)).fetchone()
    now, revision = datetime.now(timezone.utc).isoformat(), str(uuid4())
    db.execute('''INSERT INTO ratings VALUES (?,?,?,?,?,?) ON CONFLICT(profile_id,item_id)
      DO UPDATE SET liked=excluded.liked, updated_at=excluded.updated_at, revision=excluded.revision''',
      (profile, item, int(liked), now, now, revision))
    db.execute('INSERT INTO operations(id,profile_id,item_id,liked,before_state,after_revision) VALUES (?,?,?,?,?,?)',
               (operation, profile, item, int(liked), json.dumps(dict(before)) if before else None, revision))
    return {'operation_id': operation, 'undone': False}


def undo_rating(db, profile, operation):
    db.execute('BEGIN IMMEDIATE')
    op = db.execute('SELECT * FROM operations WHERE id=? AND profile_id=?', (operation, profile)).fetchone()
    if not op:
        raise ValueError('Unknown rating operation')
    if op['undone']:
        return {'item_id': op['item_id']}
    current = db.execute('SELECT revision FROM ratings WHERE profile_id=? AND item_id=?', (profile, op['item_id'])).fetchone()
    if not current or current['revision'] != op['after_revision']:
        raise ValueError('Rating changed since this operation; undo would overwrite newer feedback')
    db.execute('DELETE FROM ratings WHERE profile_id=? AND item_id=?', (profile, op['item_id']))
    if op['before_state']:
        r = json.loads(op['before_state'])
        db.execute('INSERT INTO ratings VALUES (?,?,?,?,?,?)', tuple(r[k] for k in ('profile_id','item_id','liked','created_at','updated_at','revision')))
    db.execute('UPDATE operations SET undone=1 WHERE id=?', (operation,))
    return {'item_id': op['item_id']}
