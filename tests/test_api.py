from fastapi import FastAPI
from fastapi.testclient import TestClient
from dashboard import plugin_api as api

def test_routes(tmp_path, monkeypatch):
    monkeypatch.setattr(api, 'DB', tmp_path/'x.db')
    app = FastAPI()
    app.include_router(api.router)
    with TestClient(app) as c:
        assert c.get('/summary').json()['rate'] is None
        for x in [0, -1, '3500', True, 2.5, 1000001]:
            assert c.post('/rate', json={'rate': x}).status_code == 422
        assert c.post('/rate', json={'rate': 3500}).json()['rate'] == 3500
        assert c.get('/summary').json()['rate'] == 3500


def test_package():
    import json
    from pathlib import Path
    meta = json.loads(Path('dashboard/manifest.json').read_text())
    assert meta['name'] == 'electric-dashboard'
    assert (Path('dashboard')/meta['api']).is_file()
    assert 'name: electric-dashboard' in Path('plugin.yaml').read_text()
    assert 'meter.py' in Path('electric-meter.service').read_text()
