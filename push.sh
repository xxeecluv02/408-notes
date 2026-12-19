#!/bin/bash
# 同步 408 笔记 → 网站仓库并推送 GitHub Pages
set -e
cd "$(dirname "$0")"
NOTES="/Users/susu/Documents/408笔记"
python3 build_site.py
rsync -a --delete "$NOTES/素材/" "素材/"
git add -A
git commit -m "sync $(date '+%Y-%m-%d %H:%M')" || true
git push
