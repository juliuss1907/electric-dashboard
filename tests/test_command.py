from contextlib import closing
from datetime import datetime
from unittest.mock import Mock

import __init__ as entry
from dashboard import store


def test_registered_report(tmp_path, monkeypatch):
    monkeypatch.setattr(entry.Path, 'home', lambda: tmp_path)
    ctx = Mock()
    entry.register(ctx)
    name, command = ctx.register_command.call_args.args
    assert name == 'electric-bill'
    path = tmp_path/'.local/state/hermes-electric/usage.db'
    assert 'Chưa có dữ liệu' in command('') and not path.exists()
    now = int(datetime(2026, 2, 1, 12, tzinfo=store.TZ).timestamp())
    monkeypatch.setattr(store.time, 'time', lambda: now)
    with closing(store.open_db(path)) as db, db:
        db.executemany('INSERT INTO hours VALUES(?,?,?)', [
            ('2026-02-01 10', 2_880_000_000_000, 3600),
            ('2026-01-31 23', store.UNIT, 3600),
            ('2026-01-25 12', store.UNIT, 3600),
        ])
        db.execute('INSERT INTO live VALUES(1,?,?,10)', (now, 42.5))
        db.execute('INSERT INTO price VALUES(1,3500)')
    result = command('')
    assert '42,5 W' in result and '3.500 đ/kWh' in result
    assert 'Hôm nay: 0,8 kWh · 2.800 đ' in result
    assert '7 ngày qua: 1,8 kWh · 6.300 đ' in result
    assert 'Tháng này: 0,8 kWh · 2.800 đ' in result


def test_unpriced_and_stale(tmp_path, monkeypatch):
    monkeypatch.setattr(entry.Path, 'home', lambda: tmp_path)
    with closing(store.open_db(tmp_path/'.local/state/hermes-electric/usage.db')) as db:
        store.record(db, 100, (1_000_000, 1), 10)
    monkeypatch.setattr(store.time, 'time', lambda: 140)
    result = entry.electric_bill('')
    assert 'Chưa đặt đơn giá' in result and '0 đ' not in result
    assert 'Chưa có mẫu mới' in result and '1,0 W' not in result
