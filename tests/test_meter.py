import meter as m

def test_interval():
    a = (100, 10, 0, 30)
    b = (110, 20, 200_000_000, 30)
    assert m.interval(a, b, 10) == (600_000_000, 10)
    assert m.interval(a, (999, 20, 1, 0), 10) is None
    assert m.interval(b, (120, 30, 1, 0), 10) is None
    assert m.interval(a, (150, 60, 1, 0), 10) is None
    assert m.interval(None, b, 10) is None


def test_rollover(tmp_path, monkeypatch):
    monkeypatch.setattr(m, 'CPU', tmp_path/'energy_uj')
    (tmp_path/'max_energy_range_uj').write_text('262143328850')
    a = (100, 10, 262_043_328_850, 30)
    b = (110, 20, 100_000_000, 30)
    assert m.interval(a, b, 10) == (600_000_000, 10)
    assert m.interval((100, 10, 500_000_000, 30), b, 10) is None


def test_sensors(tmp_path):
    cpu, state = tmp_path/'cpu', tmp_path/'state'
    cpu.write_text('123')
    state.write_text('suspended')
    assert m.sample(cpu, state, lambda: 1/0)[2:] == (123, 0)
    state.write_text('active')
    assert m.sample(cpu, state, lambda: '22.5')[3] == 22.5
    for bad in ('N/A', 'nan', '-1'):
        assert m.sample(cpu, state, lambda: bad) is None
    assert m.sample(tmp_path/'missing', state) is None


from dashboard import store as s
from datetime import datetime

def test_split(tmp_path):
    db = s.open_db(tmp_path/'x.db')
    t = int(datetime(2026, 2, 1, tzinfo=s.TZ).timestamp())
    s.record(db, t+5, (600_000_000, 10), 10)
    assert db.execute('select * from hours order by h').fetchall() == [
        ('2026-01-31 23', 300_000_000, 5), ('2026-02-01 00', 300_000_000, 5)]
    s.record(db, t+15, None, 10)
    assert db.execute('select sum(sec) from hours').fetchone() == (10,)


def test_collector(tmp_path):
    db = s.open_db(tmp_path/'x.db')
    a = (100, 10, 0, 30)
    b = (110, 20, 200_000_000, 30)
    m.collect(db, [a, None, b], 10)
    assert not db.execute('select * from hours').fetchall()
    m.collect(db, [a, b], 10)
    assert db.execute('select w from live').fetchone() == (60,)


def test_report(tmp_path):
    db = s.open_db(tmp_path/'x.db')
    t = int(datetime(2026, 2, 1, 1, tzinfo=s.TZ).timestamp())
    assert s.report(db, t)['today']['kwh'] is None
    db.execute("insert into hours values('2026-02-01 00',2880000000000,3600)")
    assert s.report(db, t)['today']['vnd'] is None
    db.execute('insert into price values(1,3500)')
    r = s.report(db, t)
    assert r['today']['vnd'] == r['months'][0]['vnd'] == 2800
    assert r['week'][-1]['kwh'] == 0.8
    assert len(r['week']) == 7 and len(r['day']) == 24
    assert r['month'][0]['sec'] == 3600
    assert r['day'][1]['kwh'] is None
    assert s.total(1_800_000_000, 1, 1000)['vnd'] == 1
