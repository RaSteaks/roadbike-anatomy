#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
if [[ "$root" == *[[:cntrl:]]* || "$root" == *'"'* || "$root" == *'\'* || "$root" == *' ' ]]; then
  echo '请使用不含控制字符、双引号、反斜线或尾随空格的安装路径。' >&2
  exit 1
fi

# systemd expands percent specifiers even in quoted paths.
render_unit() {
  local unit_root
  unit_root=$(printf '%s' "$root" | sed 's/%/%%/g; s/[&|]/\\&/g')
  sed "s|@ROOT@|$unit_root|g" "$root/deploy/roadbike.service"
}

if [[ ${1:-} == --print ]]; then
  render_unit
  exit 0
fi

if [[ ! -f "$root/dist/index.html" || ! -f "$root/node_modules/vite/bin/vite.js" ]]; then
  echo '请先安装生产依赖并准备 dist 目录。' >&2
  exit 1
fi
if [[ -L "$root/data" ]]; then
  echo 'data 必须是项目下的实际目录。' >&2
  exit 1
fi
if ! id -u roadbike >/dev/null 2>&1; then
  sudo useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin roadbike
fi
if ! sudo -u roadbike test -r "$root/dist/index.html" ||
   ! sudo -u roadbike test -r "$root/scripts/manager.mjs" ||
   ! sudo -u roadbike test -r "$root/node_modules/vite/bin/vite.js"; then
  echo '请检查 roadbike 用户对父目录的通行权限和对项目文件的读取权限。' >&2
  exit 1
fi
sudo install -d -m 0700 -o roadbike -g "$(id -gn roadbike)" "$root/data"

# Keep the system unit root-owned, independent of write access to the checkout.
unit=$(mktemp)
trap 'rm -f -- "$unit"' EXIT
render_unit > "$unit"
sudo install -m 0644 "$unit" /etc/systemd/system/roadbike.service
sudo systemctl daemon-reload
