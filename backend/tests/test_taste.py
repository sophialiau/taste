import json
import sqlite3
import pytest
from PIL import Image
from backend.db import connect
from backend.catalog import import_catalog
from backend.ratings import save_rating, undo_rating


@pytest.fixture
def catalog(tmp_path):
    images = tmp_path / 'images'
    images.mkdir()
    for name in ('B001', 'B002'):
        Image.new('RGB', (12, 12), 'white').save(images / f'{name}.jpg')
    source = tmp_path / 'catalog.csv'
    source.write_text('bag_id,image_path,brand\nB001,B001.jpg,One\nB002,B002.jpg,Two\n')
    database = tmp_path / 'test.sqlite3'
    import_catalog(source, images, database)
    return database, source, images


def test_repeatable_import_preserves_ratings(catalog):
    path, source, images = catalog
    with connect(path) as db:
        save_rating(db, 'local', 'B001', True, 'one')
    source.write_text(source.read_text().replace('One', 'Updated'))
    assert import_catalog(source, images, path) == 2
    with connect(path) as db:
        assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 2
        assert db.execute('SELECT liked FROM ratings').fetchone()[0] == 1
        assert json.loads(db.execute("SELECT metadata FROM items WHERE id='B001'").fetchone()[0])['brand'] == 'Updated'


def test_correction_retry_and_undo(catalog):
    path, _, _ = catalog
    with connect(path) as db:
        save_rating(db, 'local', 'B001', True, 'first')
    with connect(path) as db:
        original = dict(db.execute('SELECT * FROM ratings').fetchone())
        save_rating(db, 'local', 'B001', False, 'second')
    with connect(path) as db:
        save_rating(db, 'local', 'B001', False, 'second')
    with connect(path) as db:
        assert db.execute('SELECT COUNT(*) FROM operations').fetchone()[0] == 2
        undo_rating(db, 'local', 'second')
    with connect(path) as db:
        assert dict(db.execute('SELECT * FROM ratings').fetchone()) == original
        undo_rating(db, 'local', 'first')
    with connect(path) as db:
        assert db.execute('SELECT COUNT(*) FROM ratings').fetchone()[0] == 0
        undo_rating(db, 'local', 'first')  # duplicate undo is safe


def test_profiles_and_conflicts(catalog):
    path, _, _ = catalog
    with connect(path) as db:
        db.execute("INSERT INTO profiles VALUES ('friend')")
    with connect(path) as db:
        save_rating(db, 'local', 'B001', True, 'a')
    with connect(path) as db:
        save_rating(db, 'friend', 'B001', False, 'b')
    with connect(path) as db:
        save_rating(db, 'local', 'B001', False, 'c')
    with pytest.raises(ValueError), connect(path) as db:
        undo_rating(db, 'local', 'a')
    with pytest.raises(ValueError), connect(path) as db:
        save_rating(db, 'local', 'B002', True, 'b')
    with pytest.raises(ValueError), connect(path) as db:
        save_rating(db, 'local', 'missing', True, 'd')
    with connect(path) as db:
        assert db.execute('SELECT COUNT(*) FROM ratings').fetchone()[0] == 2


def test_import_atomic_validation(catalog):
    path, source, images = catalog
    for contents in ('bag_id,image_path\nB003,missing.jpg\n', 'bag_id,image_path\nB001,B001.jpg\nB001,B001.jpg\n', 'bag_id,image_path\nB003,../outside.jpg\n'):
        source.write_text(contents)
        with pytest.raises(ValueError):
            import_catalog(source, images, path)
        with connect(path) as db:
            assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 2


def test_api_progress_and_missing_images(catalog, monkeypatch):
    import backend.app as module
    from fastapi.testclient import TestClient
    path, _, images = catalog
    monkeypatch.setattr(module, 'connect', lambda: connect(path))
    monkeypatch.setattr(module, 'IMAGE_ROOT', images)
    client = TestClient(module.app)
    assert client.get('/api/state').json()['item']['id'] == 'B001'
    assert client.post('/api/ratings', json={'item_id': 'B001', 'liked': True, 'operation_id': 'api'}).status_code == 200
    state = client.get('/api/state').json()
    assert (state['rated'], state['total'], state['item']['id']) == (1, 2, 'B002')
    assert client.post('/api/ratings', json={'item_id': 'B002', 'liked': False, 'operation_id': 'api2'}).status_code == 200
    assert client.get('/api/state').json()['item'] is None
    assert client.post('/api/undo', json={'operation_id': 'api2'}).status_code == 200
    assert client.get('/api/state').json()['item']['id'] == 'B002'
    (images / 'B002.jpg').unlink()
    assert client.get('/api/state').json()['unavailable'] == 1
    assert client.get('/api/images/B002').status_code == 404
    assert client.get('/api/state?profile=unknown').status_code == 404
    assert client.post('/api/ratings', json={'item_id':'B001','liked':'yes','operation_id':'bad'}).status_code == 422


def test_empty_catalog_and_reopen(tmp_path, monkeypatch):
    import backend.app as module
    from fastapi.testclient import TestClient
    path = tmp_path / 'empty.sqlite3'
    monkeypatch.setattr(module, 'connect', lambda: connect(path))
    monkeypatch.setattr(module, 'IMAGE_ROOT', tmp_path)
    client = TestClient(module.app)
    assert client.get('/api/state').json() == {'total': 0, 'rated': 0, 'unavailable': 0, 'item': None}
    with connect(path) as db:
        assert db.execute('PRAGMA user_version').fetchone()[0] == 1
        assert db.execute('SELECT id FROM profiles').fetchone()[0] == 'local'
    with sqlite3.connect(path) as db:
        db.execute('PRAGMA user_version = 2')
    with pytest.raises(RuntimeError, match='newer'):
        connect(path)
