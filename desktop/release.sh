#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "用法: ./desktop/release.sh <版本号, 如 1.0.1> [更新说明]"
  exit 1
fi

VER="${1#v}"
NOTES="${2:-功能优化与问题修复}"
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

if ! echo "$VER" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+$'; then
  echo "❌ 版本号格式应为 x.y.z（例如 1.0.1）"
  exit 1
fi

# 1. 同步更新 4 处版本号
python3 - "$VER" <<'PY'
import json, re, sys
from pathlib import Path

ver = sys.argv[1]

# server.py
srv = Path("server.py")
txt = srv.read_text(encoding="utf-8")
txt_new = re.sub(r'APP_VERSION\s*=\s*"[^"]+"', f'APP_VERSION = "{ver}"', txt, count=1)
srv.write_text(txt_new, encoding="utf-8")

# desktop/package.json
pkg = Path("desktop/package.json")
p_obj = json.loads(pkg.read_text(encoding="utf-8"))
p_obj["version"] = ver
pkg.write_text(json.dumps(p_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# desktop/src-tauri/tauri.conf.json
tc = Path("desktop/src-tauri/tauri.conf.json")
t_obj = json.loads(tc.read_text(encoding="utf-8"))
t_obj["version"] = ver
tc.write_text(json.dumps(t_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# desktop/src-tauri/Cargo.toml
cg = Path("desktop/src-tauri/Cargo.toml")
c_txt = cg.read_text(encoding="utf-8")
c_new = re.sub(r'^version\s*=\s*"[^"]+"', f'version = "{ver}"', c_txt, count=1, flags=re.M)
cg.write_text(c_new, encoding="utf-8")
print(f"已同步更新 4 处版本号为 {ver}")
PY

# 2. 语法与安全审计
node --check static/app.js
python3 -m py_compile server.py desktop/build_sidecar.py

git add -A
if git diff --cached --name-only | grep -qE '^(data|models)/|config\.json|\.key$'; then
  echo "❌ 检测到敏感文件或用户数据被暂存，已中止提交！"
  git reset
  exit 1
fi

git commit -m "release: v${VER} - ${NOTES}"
git tag -a "v${VER}" -m "${NOTES}"
git push origin main --tags

echo "✅ 已推送 v${VER} 至 GitHub！Actions 将在约 5-8 分钟内自动编出 Mac + Windows 安装包并推送给同事。"
