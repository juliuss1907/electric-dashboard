import fcntl
import math
import os
import subprocess
import time
from pathlib import Path

from dashboard import store


def interval(a, b, base):
    if not a or not b:
        return None
    seconds = b[0] - a[0]
    delta = b[2] - a[2]
    if not 0 < seconds <= 25 or abs(seconds - (b[1] - a[1])) > 1.5:
        return None
    if delta < 0:
        # A wrap is plausible only near the hardware limit, not after a reset.
        try:
            limit = int(CPU.with_name('max_energy_range_uj').read_text())
        except (OSError, ValueError):
            return None
        if not 0 <= b[2] < a[2] <= limit:
            return None
        delta += limit
    if not 0 <= delta <= seconds * 400_000_000:
        return None
    watts = base + (a[3] + b[3]) / 2
    return delta + round(watts * seconds * 1_000_000), seconds


CPU = Path('/sys/class/powercap/intel-rapl:0/energy_uj')
GPU = Path('/sys/bus/pci/devices/0000:01:00.0/power/runtime_status')


def draw():
    return subprocess.check_output([
        'nvidia-smi', '-i', '0', '--query-gpu=power.draw',
        '--format=csv,noheader,nounits'], text=True, timeout=2).strip()


def sample(cpu=CPU, state=GPU, read=draw):
    try:
        mode = state.read_text().strip()
        if mode not in ('active', 'suspended'):
            return None
        gpu = 0 if mode == 'suspended' else float(read())
        energy = int(cpu.read_text())
        if energy < 0 or not 0 <= gpu <= 300:
            return None
        return int(time.time()), time.monotonic(), energy, gpu
    except (OSError, ValueError, subprocess.SubprocessError):
        return None




def collect(db, stream, base):
    prev = None
    for point in stream:
        pair = interval(prev, point, base)
        if point is None and prev is not None:
            print('Thiếu mẫu CPU/GPU', flush=True)
        store.record(db, point[0] if point else int(time.time()), pair, base)
        prev = point


def samples():
    while True:
        yield sample()
        time.sleep(10)


if __name__ == '__main__':
    base = float(os.getenv('OTHER_W', '10'))
    if not math.isfinite(base) or not 0 <= base <= 100:
        raise SystemExit('OTHER_W phải từ 0 đến 100')
    db = store.open_db()
    with store.DB.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(db, samples(), base)
