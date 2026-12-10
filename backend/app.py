from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, StrictBool, Field
from .db import connect, IMAGE_ROOT
from .catalog import image_file
from .ratings import save_rating, undo_rating, profile_exists

app = FastAPI(title='Taste')


@app.get('/api/state')
def state(profile: str = 'local'):
    with connect() as db:
        try:
            profile_exists(db, profile)
        except ValueError as exc:
            raise HTTPException(404, str(exc))
        rows = db.execute('''SELECT i.id,i.image_path,r.liked FROM items i LEFT JOIN ratings r
          ON r.item_id=i.id AND r.profile_id=? ORDER BY i.id''', (profile,)).fetchall()
        eligible, unavailable = [], 0
        for row in rows:
            try:
                image_file(IMAGE_ROOT, row['image_path'])
                eligible.append(row)
            except (ValueError, OSError):
                unavailable += 1
        pending = next((r for r in eligible if r['liked'] is None), None)
        return {'total': len(eligible), 'rated': sum(r['liked'] is not None for r in eligible),
                'unavailable': unavailable, 'item': {'id': pending['id'], 'image_url': f"/api/images/{pending['id']}"} if pending else None}


@app.get('/api/images/{item}')
def image(item: str):
    with connect() as db:
        row = db.execute('SELECT image_path FROM items WHERE id=?', (item,)).fetchone()
    if not row:
        raise HTTPException(404, 'Unknown item')
    try:
        return FileResponse(image_file(IMAGE_ROOT, row['image_path']))
    except (ValueError, OSError):
        raise HTTPException(404, 'Image missing or unreadable')


class Rating(BaseModel):
    item_id: str
    liked: StrictBool
    operation_id: str = Field(min_length=1, max_length=100)
    profile_id: str = 'local'


@app.post('/api/ratings')
def rate(body: Rating):
    with connect() as db:
        try:
            return save_rating(db, body.profile_id, body.item_id, body.liked, body.operation_id)
        except ValueError as exc:
            raise HTTPException(409, str(exc))


class Undo(BaseModel):
    operation_id: str
    profile_id: str = 'local'


@app.post('/api/undo')
def undo(body: Undo):
    with connect() as db:
        try:
            return undo_rating(db, body.profile_id, body.operation_id)
        except ValueError as exc:
            raise HTTPException(409, str(exc))
