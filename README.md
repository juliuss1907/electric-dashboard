# Electric Dashboard · Hermes

## What it does

Xem điện năng laptop và tiền điện tạm tính trong Hermes Desktop, Web hoặc chat bằng `/electric-bill`. Giao diện tiếng Việt, đơn giá cố định theo đồng/kWh, thời gian theo `Asia/Ho_Chi_Minh`.

Đây là **ước tính mức tiêu thụ của máy**, không phải số đo tại ổ cắm hay hóa đơn EVN. Máy dùng pin vẫn được tính; tổn hao sạc, màn hình ngoài và khoảng mất mẫu không được tính.

## Setup

Bản 0.1.0 dành cho Linux có systemd user, `/usr/bin/python3` từ 3.10, dữ liệu múi giờ, Intel RAPL package 0 đọc được và một GPU NVIDIA số 0 tại PCI `0000:01:00.0` có `nvidia-smi`. Nếu phần cứng khác, kiểm tra `CPU`, `GPU` và `draw()` trong `meter.py` trước khi dùng. Cần Hermes hỗ trợ plugin Python, Desktop hoặc Web Dashboard. Không cần Node để sử dụng.

1. Giải nén ZIP hoặc clone repo. Chép thư mục có `plugin.yaml` vào `<Hermes home>/plugins/electric-dashboard`, không chép đè bản có sẵn. `hermes config path` cho biết nơi đặt `config.yaml`. Ví dụ khi đang ở thư mục vừa giải nén:

   ```bash
   dest="${HERMES_HOME:-$HOME/.hermes}/plugins/electric-dashboard"
   mkdir -p "${dest%/*}" && mkdir "$dest" && cp -r __init__.py plugin.yaml dashboard desktop meter.py electric-meter.service install.sh "$dest/"
   ```

2. Chỉ khi chép thành công, bật plugin rồi kiểm tra bộ thu trước khi cài. Nếu đã cài bằng `hermes plugins install juliuss1907/electric-dashboard --enable`, bỏ qua bước chép và đặt `dest` tới thư mục đã cài.

   ```bash
   hermes plugins enable electric-dashboard --no-allow-tool-override
   bash "$dest/install.sh" --dry-run
   bash "$dest/install.sh"
   ```

   Script tạo liên kết `~/.local/share/hermes-electric/plugin` tới thư mục cài và bật `electric-meter.service` cho người dùng hiện tại. Không di chuyển thư mục đó. Không chạy với sudo. Nếu đã có dịch vụ thì không cài lần hai.

3. Trong Hermes Desktop, tìm `electric-dashboard` trong Plugins và bật **Desktop** nếu cần. **Agent** phụ trách lệnh chat. Chờ hai mẫu hợp lệ rồi mở **Điện năng**.

## Usage

Nhập đơn giá nguyên từ 1 đến 1.000.000 đ/kWh và chọn **Lưu giá**. Khi chưa đặt giá, báo cáo chỉ có điện năng. Đổi đơn giá sẽ tính lại toàn bộ lịch sử. Chọn cột để xem kWh, chi phí và thời gian có dữ liệu.

Gõ `/electric-bill` trong chat để xem công suất gần nhất, hôm nay, 7 ngày gồm hôm nay và tháng hiện tại. Các kỳ chồng lấp, không cộng các dòng. Tiền được làm tròn một lần cho từng kỳ.

## Architecture

`meter.py` lấy mẫu khoảng 10 giây/lần, cộng năng lượng CPU, GPU và phần nền giả định 10 W. Có thể chỉnh `OTHER_W` trong phần `[Service]` qua `systemctl --user edit electric-meter.service`, rồi khởi động lại bộ thu. Thay đổi chỉ áp dụng cho mẫu mới.

`dashboard/store.py` lưu tổng theo giờ vào `~/.local/state/hermes-electric/usage.db`. Các profile cùng người dùng Linux dùng chung dữ liệu. `__init__.py` đọc báo cáo cục bộ; `dashboard/plugin_api.py` cung cấp báo cáo và lưu giá qua Hermes. Hai giao diện đã build sẵn từ `ui.js`.

## Status

Bản thử nghiệm 0.1.0. Nếu thiếu mẫu, chạy `journalctl --user -u electric-meter.service -n 20 --no-pager`. Dừng thu bằng `systemctl --user disable --now electric-meter.service` trước khi gỡ plugin. Dữ liệu SQLite vẫn được giữ lại.

Phát triển với Python, uv và Node 22. Từ thư mục gốc repo:

```bash
python3 -B build.py .
uv run --no-project --with-requirements requirements.txt python -B -m pytest -q -p no:cacheprovider tests
hermes plugins validate .
```
