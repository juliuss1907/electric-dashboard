from pathlib import Path
import subprocess
import sys


def test_distribution(tmp_path):
    subprocess.run([sys.executable, 'build.py', str(tmp_path)], check=True)
    for item in ('desktop/plugin.js', 'dashboard/dist/index.js'):
        assert Path(item).read_bytes() == (tmp_path / item).read_bytes()
    assert 'electric-bill' in Path('__init__.py').read_text()
    assert '%h/.local/share/hermes-electric/plugin/meter.py' in Path('electric-meter.service').read_text()
    subprocess.run(['bash', '-n', 'install.sh'], check=True)
