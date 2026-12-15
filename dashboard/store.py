import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo('Asia/Ho_Chi_Minh')
DB = Path.home()/'.local/state/hermes-electric/usage.db'
UNIT = 3_600_000_000_000  # µJ per kWh


def open_db(path=DB):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=3)
    db.executescript('''
        CREATE TABLE IF NOT EXISTS hours(h TEXT PRIMARY KEY, uj INTEGER, sec INTEGER);
        CREATE TABLE IF NOT EXISTS live(id INTEGER PRIMARY KEY, ts INTEGER, w REAL, base REAL);
        CREATE TABLE IF NOT EXISTS price(id INTEGER PRIMARY KEY, rate INTEGER);
    ''')
    return db


def record(db, end, pair, base):
    with db:
        watts = pair[0]/pair[1]/1e6 if pair else None
        db.execute('REPLACE INTO live VALUES(1,?,?,?)', (end, watts, base))
        if not pair:
            return
        energy, duration = pair
        start = end - duration
        while start < end:
            n = min(end-start, 3600-start%3600)
            part = energy*n//(end-start)
            hour = datetime.fromtimestamp(start, TZ).strftime('%Y-%m-%d %H')
            db.execute('''INSERT INTO hours VALUES(?,?,?) ON CONFLICT(h)
                DO UPDATE SET uj=uj+excluded.uj, sec=sec+excluded.sec''', (hour, part, n))
            start += n
            energy -= part


def total(uj, sec, rate):
    cost = None if not sec or rate is None else (uj*rate + UNIT//2)//UNIT
    return dict(kwh=uj/UNIT if sec else None, sec=sec, vnd=cost)


def report(db, now=None):
    now = int(time.time()) if now is None else now
    date = datetime.fromtimestamp(now, TZ).date()
    d = date.isoformat()
    rate = (db.execute('SELECT rate FROM price').fetchone() or (None,))[0]
    live = db.execute('SELECT ts,w,base FROM live').fetchone()
    ts, w, base = live or (None, None, None)
    if ts is None or not 0 <= now-ts <= 30:
        w = None
    data = {}
    for h, energy, sec in db.execute('SELECT h,uj,sec FROM hours'):
        for key in (h, h[:10], h[:7]):
            e, n = data.get(key, (0, 0))
            data[key] = e+energy, n+sec

    def row(key):
        energy, seconds = data.get(key, (0, 0))
        return dict(label=key, **total(energy, seconds, rate))

    days = [(date-timedelta(days=i)).isoformat() for i in range(6,-1,-1)]
    # Round the charge once for the period, never per day.
    energy, seconds = zip(*(data.get(key, (0, 0)) for key in days))
    return dict(ts=ts, watts=w, base=base, rate=rate, today=row(d), current=row(d[:7]),
                day=[row(f'{d} {i:02}') for i in range(24)],
                week=[row(key) for key in days], week_total=total(sum(energy), sum(seconds), rate),
                month=[row(date.replace(day=i).isoformat()) for i in range(1,date.day+1)],
                months=[row(k) for k in sorted(data, reverse=True) if len(k)==7])
