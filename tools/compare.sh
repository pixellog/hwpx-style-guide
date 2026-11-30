#!/bin/zsh
# 원본 HWPX와 output/ 결과를 서식 덤프(.txt)로 만들어 Cursor diff 화면으로 연다.
# 사용법: tools/compare.sh "/경로/원본.hwpx"   (결과는 output/<같은 이름>.hwpx 로 찾음)
set -e
SRC="$1"
[[ -f "$SRC" ]] || { echo "원본 HWPX 경로를 지정하세요"; exit 1; }
ROOT="${0:A:h:h}"
NAME="$(basename "${SRC%.hwpx}")"
OUT="$ROOT/output/$NAME.hwpx"
[[ -f "$OUT" ]] || { echo "결과 파일이 없습니다: $OUT (먼저 tools/convert.sh 실행)"; exit 1; }
DIR="$ROOT/output/compare"; mkdir -p "$DIR"
"$ROOT/.venv/bin/python" "$ROOT/tools/dump_format.py" "$SRC" "$DIR/$NAME.원본.txt"
"$ROOT/.venv/bin/python" "$ROOT/tools/dump_format.py" "$OUT" "$DIR/$NAME.결과.txt"
CURSOR=/Applications/Cursor.app/Contents/Resources/app/bin/cursor
if [[ -x "$CURSOR" ]]; then
  "$CURSOR" --diff "$DIR/$NAME.원본.txt" "$DIR/$NAME.결과.txt"
else
  echo "Cursor가 없어 diff 창을 열지 못했습니다. 두 파일을 에디터에서 비교하세요: $DIR"
fi
