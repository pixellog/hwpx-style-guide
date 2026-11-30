#!/bin/zsh
# design.md 서식을 HWPX에 적용: 원본은 그대로 두고 작업 폴더의 output/ 에 같은 파일명으로 저장한다.
# 사용법: tools/convert.sh "/경로/원본.hwpx"
set -e
SRC="$1"
[[ -f "$SRC" ]] || { echo "원본 HWPX 경로를 지정하세요"; exit 1; }
ROOT="${0:A:h:h}"
mkdir -p "$ROOT/output"
OUT="$ROOT/output/$(basename "$SRC")"
VENV="$ROOT/.venv"
[[ -x "$VENV/bin/python" ]] || { python3 -m venv "$VENV" && "$VENV/bin/pip" install -q lxml; }
WORK=$(mktemp -d)
unzip -q "$SRC" -d "$WORK"
"$VENV/bin/python" "$ROOT/tools/apply_design.py" "$WORK"
python3 "$ROOT/tools/repack.py" "$SRC" "$WORK" "$OUT"
unzip -tq "$OUT"
rm -rf "$WORK"
echo "저장: $OUT"
