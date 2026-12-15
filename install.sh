#!/usr/bin/env bash
# Run from the installed plugin directory. Never replace a running collector.
set -euo pipefail
cd -- "$(dirname -- "$0")"
link="$HOME/.local/share/hermes-electric/plugin"
unit="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/electric-meter.service"
for path in "$link" "$unit"; do
    if [[ -e "$path" || -L "$path" ]]; then
        printf 'Đã tồn tại, không ghi đè: %s\n' "$path" >&2
        exit 1
    fi
done
/usr/bin/python3 -B -c 'import meter; assert meter.sample() is not None, "Không đọc được RAPL hoặc GPU"'
systemd-analyze --user verify ./electric-meter.service
if [[ ${1:-} == --dry-run ]]; then
    printf 'Kiểm tra đạt: %s → %s\n' "$PWD" "$unit"
    exit 0
fi
[[ $# == 0 ]] || exit 2
mkdir -p "${link%/*}" "${unit%/*}"
ln -sT "$PWD" "$link"
cp -n electric-meter.service "$unit"
systemctl --user daemon-reload
systemctl --user enable --now electric-meter.service
systemctl --user is-active electric-meter.service
