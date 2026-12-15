import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from runpy import run_path


def _money(value):
    return f'{value:,}'.replace(',', '.') + ' đ'


def _line(label, row):
    if not row['sec']:
        return f'{label}: Chưa có dữ liệu'
    kwh = f"{row['kwh']:.5f}".rstrip('0').rstrip('.').replace('.', ',')
    if kwh == '0' and row['kwh'] > 0:
        kwh = '<0,00001'
    cost = '' if row['vnd'] is None else ' · ' + _money(row['vnd'])
    hours, rest = divmod(row['sec'], 3600)
    return f'{label}: {kwh} kWh{cost} · {hours:02}:{rest//60:02}:{rest%60:02}'


def electric_bill(raw_args=''):
    # Hermes loads the entry point independently of the dashboard router.
    store = run_path(str(Path(__file__).with_name('dashboard') / 'store.py'))
    path = store['DB']
    if not path.is_file():
        return 'Chưa có dữ liệu điện năng. Kiểm tra electric-meter.service.'
    try:
        with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=2)) as db:
            db.execute('BEGIN')
            data = store['report'](db)
    except sqlite3.Error:
        return 'Không đọc được dữ liệu điện năng. Kiểm tra electric-meter.service và thử lại.'

    watts, rate = data['watts'], data['rate']
    power = 'Chưa có mẫu mới' if watts is None else f'{watts:.1f} W'.replace('.', ',')
    price = ('Chưa đặt đơn giá. Mở Điện năng → Lưu giá để tính tiền.'
             if rate is None else f'Đơn giá: {_money(rate)}/kWh')
    stamp = datetime.fromtimestamp(data['ts'], store['TZ']) if data['ts'] else None
    lines = ['Điện năng laptop và hóa đơn tạm tính', f'Công suất: {power}', price]
    if stamp:
        lines.append(f'Cập nhật: {stamp:%d/%m/%Y %H:%M:%S} (giờ Việt Nam)')
    lines.extend(['', _line('Hôm nay', data['today']), _line('7 ngày qua', data['week_total']),
                  _line('Tháng này', data['current']), '',
                  'Ước tính theo thời gian có mẫu (giờ:phút:giây). Các kỳ có phần trùng nhau.'])
    return '\n'.join(lines)


def register(ctx):
    ctx.register_command('electric-bill', electric_bill,
                         description='Xem điện năng và tiền điện hôm nay, 7 ngày qua và tháng này')
