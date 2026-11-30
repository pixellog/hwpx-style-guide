# 보고서 공통 디자인 설정 (Apple 스타일 · 관공서 제출용 HWPX)

이 파일은 관공서에 제출하는 보고서의 **모든 HWPX 파일**(표지, 목차, 장 표지, 각 장 본문, 부록)에 공통으로 적용한다.
Apple 웹사이트의 디자인 원칙(넓은 여백, 크기·굵기로만 만드는 위계, 최소한의 색, 머리글 행만 옅은 회색인 표, 가는 회색 선)을 문서형으로 옮기되, 관공서 제출 문서의 출력·복사·스캔 가독성을 우선한다.

## 0. 적용 우선순위

1. **발주처(관공서)가 지정한 서식·양식이 있으면 그것을 우선**한다. 이 파일은 지정 서식이 없는 부분에만 적용한다.
2. 이 `design.md`의 설정.
3. 원본 문서의 기존 설정. 이 파일에 없는 항목은 원본을 유지한다.

내용(문장, 숫자, 표 값, 그림)은 바꾸지 않는다. 표의 행·열 구조와 셀 병합, 그림 배치용 표의 레이아웃도 유지하고, 서식만 바꾼다.

## 1. Apple 스타일 원칙 (문서용)

- **위계는 크기와 굵기로만** 만든다. 색, 밑줄, 테두리 상자, 음영으로 제목을 꾸미지 않는다.
- **여백으로 구분**한다. 빈 줄(Enter)을 넣지 않고 문단 위·아래 간격으로 띄운다.
- **색은 최소한**으로 쓴다. 글자는 검정이고, 강조색은 장 표지에만 쓴다.
- **면색(배경색)과 무늬는 쓰지 않는다.** 예외: 표 머리글 행만 옅은 회색(`#F5F5F7`) 면색과 굵은 글씨로 구분한다.
- **선은 가는 회색 한 종류**만 쓴다(표 테두리).
- **글꼴은 하나**(맑은 고딕)로 통일한다. 굵기는 보통/진하게 두 가지만 쓴다.

## 2. 용지와 여백

```yaml
page:
  size: A4            # 210 × 297 mm (HWPUNIT 59528 × 84190)
  orientation: portrait
  margins_mm:
    top: 16           # 4535 — 20 mm에서 20% 줄임 (표가 많아 쪽 수가 늘어나는 것을 줄이기 위해)
    bottom: 16        # 4535
    left: 22          # 6236
    right: 22         # 6236
    header: 9         # 2551
    footer: 9         # 2551
    gutter: 0
  body_width_mm: 166  # 47056 — 표·그림 최대 폭의 기준
```

가로 방향 쪽이 필요한 큰 도면·표는 해당 구역만 가로로 바꾸고 여백 값은 그대로 둔다(위·아래 ↔ 좌·우 회전하지 않음).

## 3. 글꼴과 문자 공통값

```yaml
font:
  face: 맑은 고딕       # 한글·영문·한자·일어·외국어·기호·사용자 모두 같은 글꼴
  scale_width_percent: 100   # 장평
  char_spacing_percent: 0    # 자간
  relative_size_percent: 100
  min_size_pt: 11            # 문서 전체 최소 글자 크기 (각주·출처·쪽 번호 포함)
  weights: [보통, 진하게]     # 기울임·밑줄·외곽선·그림자 사용 안 함
  embed_font: false          # 맑은 고딕은 Windows 기본 글꼴이라 포함 저장하지 않음
  pua_symbol_exception:      # 사용자 영역 문자(U+E000–F8FF, 예: 소제목 앞 U+F06D)는 맑은 고딕에 글자가 없음
    font: Wingdings          # 해당 글자만 별도 run으로 분리해 기호·사용자 글꼴을 Wingdings로 지정 (U+F06D → ❍)
```

## 4. 색상

```yaml
colors:
  text: "#000000"            # 제목·본문·표·캡션·쪽 번호 등 모든 글자
  check_required: "#FF0000"  # 작성자가 확인해야 하는 글자 (제출 전 검정으로 되돌림)
  accent: "#0071E3"          # 장 표지의 장 번호·절 번호에만 사용
  hairline: "#D2D2D7"        # 표 테두리
  fill: none                 # 표 셀·문단 배경색 사용 안 함 (표 머리글 행만 예외)
  table_header_fill: "#F5F5F7"  # 표 머리글 행 면색 — 테두리 #D2D2D7과 같은 톤의 옅은 회색

apple_reference:             # 참고용 Apple 토큰 (기본값으로는 사용하지 않음)
  ink: "#1D1D1F"
  body: "#424245"
  secondary: "#6E6E73"
  surface_soft: "#F5F5F7"
```

- 흑백 출력·복사 시 흐려지지 않도록 글자는 회색 대신 검정을 쓴다.
- 빨간 글자(`check_required`)는 작업 중 표시용이다. **제출본에는 남기지 않는다.**

## 5. 문단 공통 설정

```yaml
paragraph_common:
  line_break_korean: 글자     # 문단 모양 > 기본 > 줄 나눔 기준 > 한글 단위 (HWPX: breakNonLatinWord="BREAK_WORD")
  line_break_latin: 글자      # 영어 단위 (HWPX: breakLatinWord="BREAK_WORD")
  paragraph_border: none     # 문단 모양 > 테두리/배경 > 선 사용 안 함
  paragraph_fill: none
  empty_lines_for_spacing: false   # 빈 줄로 간격 만들지 않음
```

- 글자·개체·컨트롤이 없는 빈 문단(공백만 있는 문단 포함)은 지운다. 지운 문단에 쪽 나누기가 있었으면 다음 문단으로 옮긴다.
- 개체·컨트롤만 있는 빈 문단(예: 쪽 감추기만 있는 문단)은 지우지 않는다.

## 6. 제목 체계

번호는 `제 1 장` → `1.1` → `1.1.1` → `1)` 순서로 쓴다. 제목 문단은 모두 들여쓰기 0, 양쪽 정렬, 줄간격 160%, **다음 문단과 함께**를 켠다.

```yaml
chapter_title:            # 장 제목 (장 표지 또는 장 첫 쪽)
  size_pt: 24
  bold: false
  color: "#000000"
  line_spacing_percent: 160
  spacing_before_pt: 0
  spacing_after_pt: 24
  page_break_before: true

section_heading:          # 절 제목 — 1.1
  size_pt: 18
  bold: false
  color: "#000000"
  line_spacing_percent: 160
  spacing_before_pt: 18
  spacing_after_pt: 8
  keep_with_next: true

subsection_heading:       # 항 제목 — 1.1.1
  size_pt: 14
  bold: true
  color: "#000000"
  line_spacing_percent: 160
  spacing_before_pt: 12
  spacing_after_pt: 6
  keep_with_next: true

topic_heading:            # 목 제목 — 1)
  size_pt: 12
  bold: true
  color: "#000000"
  line_spacing_percent: 160
  spacing_before_pt: 8
  spacing_after_pt: 4
  keep_with_next: true

heading_common:
  alignment: JUSTIFY
  indent_left_mm: 0
```

## 7. 본문

```yaml
body:
  size_pt: 11
  bold: false
  color: "#000000"
  alignment: JUSTIFY
  line_spacing_percent: 200
  spacing_before_pt: 0
  spacing_after_pt: 8
  indent_left_mm: 3          # 850 HWPUNIT
  first_line_indent_mm: 0
```

### 본문 글머리 "∙"

- 문단이 `∙`로 시작하면 `∙` 뒤에 **한 칸 띄운다**: `∙조사 결과는…` → `∙ 조사 결과는…` (본문·표 안 모두)
- 가운뎃점 `·`(U+00B7)으로 시작하는 문단도 같이 띄운다: `·Zone Ⅰ` → `· Zone Ⅰ`
- 이미 띄어 쓴 문단은 그대로 둔다. `∙` 문단은 본문 단계이므로 본문 모양(왼쪽 3 mm, 첫 줄 0)을 쓴다.

### 본문 항목 번호 (내어쓰기)

본문보다 낮은 단계의 나열은 아래 기호와 위치를 쓴다. 글꼴·크기·줄간격은 본문과 같다.

```yaml
list_levels:
  - marker: "(1)"            # 기호 위치 3 mm, 둘째 줄부터 9 mm
    left_margin_mm: 9        # 2551
    hanging_indent_mm: 6     # 내어쓰기 1701 (HWPX intent = -1701)
  - marker: "①"              # 기호 위치 9 mm, 둘째 줄부터 14 mm
    left_margin_mm: 14       # 3969
    hanging_indent_mm: 5     # 1417
  - marker: "-"              # 기호 위치 14 mm, 둘째 줄부터 18 mm
    left_margin_mm: 18       # 5102
    hanging_indent_mm: 4     # 1134
```

`a.` `b.` `c.`처럼 영문 소문자로 매긴 항목은 셋째 단계(`-`) 위치를 쓴다.

## 8. 표

```yaml
table:
  treat_as_char: true              # 글자처럼 취급
  paragraph_alignment: CENTER      # 표가 들어 있는 문단
  width_percent: 100               # 본문 폭 166 mm 기준
  column_width_rule: preserve_existing_ratio   # 열 비율·병합 구조 유지
  row_height: uniform              # 행 높이는 가능한 한 같게
  font_size_pt: 11
  line_spacing_percent: 160
  text_color: "#000000"
  cell_padding_mm: {left: 1, right: 1, top: 0.5, bottom: 0.5}
  cell_fill: none                  # 본문 셀 면색·무늬색 없음
  border:
    type: SOLID
    color: "#D2D2D7"
    width_mm: 0.25
    apply_to: all                  # 바깥 위·아래·좌·우와 안쪽 선 모두
  header_row:
    bold: true
    alignment: CENTER
    fill: "#F5F5F7"                # 머리글 행(thead)만 옅은 회색
    repeat_on_split: true          # 표 > 표 머리글 행 반복
  body_cells:
    text_alignment: LEFT           # 서술형 글
    number_alignment: CENTER       # 숫자·기호·짧은 항목
    vertical_alignment: CENTER
  page_split: 셀 단위로 나눔         # 한 쪽에 안 들어가면 나누고 머리글 반복
  image_cell:
    padding_mm: {left: 0, right: 0, top: 0, bottom: 0}
    image_fit: cell_width          # 그림을 셀 너비에 맞춤
    paragraph_line_spacing_percent: 100   # 그림만 있는 문단
  table_paragraph_line_spacing_percent: 100   # 표만 들어 있는 본문 문단 (가운데, 뒤 8pt)
  out_margin_mm: 0                 # 바깥 여백 0 — 폭 166 mm를 넘지 않게
```

적용 규칙 (실제 작업에서 정한 기준):

- **테두리**: 원본에서 선이 있던 쪽만 `#D2D2D7 0.25 mm`로 바꾸고, 원래 선이 없던 쪽(출처 행, `※` 주석 행 등)은 계속 없음으로 둔다.
- **머리글 행**: 표 맨 위에서부터 이어지는, 모든 셀에 면색이 있던 행을 머리글 행으로 보고 `표 머리글 행 반복`을 켠다.
- **진하게·면색**: 원본에서 면색이 있던 셀은 진하게로 구분한다. 그중 머리글 행 셀에만 `#F5F5F7` 면색을 넣고, 행 제목 열 등 나머지는 면색 없이 진하게만 둔다. 나머지 셀은 보통.
- **셀 정렬**: 셀 글이 25자를 넘거나 `∙`·`- `로 시작하면 왼쪽, 그 밖(숫자·짧은 항목)은 가운데. `※`로 시작하는 주석·출처 셀은 왼쪽, 보통 굵기.
- **열 너비**: 열 경계 위치를 같은 비율로 늘이거나 줄여 표 폭을 166 mm에 맞춘다.
- **행 높이**: 그림 셀은 그림 높이에 맞추고(여러 행에 걸치면 그 행들을 비율대로 조정), 글자 셀은 11pt·160% 줄 수만큼의 최소 높이를 보장한다.
- **그림 크기**: 가로세로 비율을 유지하고, 너무 높으면 쪽 높이를 넘지 않게 높이 기준으로 줄인다.

## 9. 그림

```yaml
figure:
  treat_as_char: true              # 글자처럼 취급
  paragraph_alignment: CENTER
  max_width_mm: 166                # 본문 폭을 넘지 않게, 가로세로 비율 유지
  border: none
  spacing_before_pt: 6
  spacing_after_pt: 4
```

## 10. 캡션·출처

```yaml
table_caption:                     # 표 위
  format: "표 {장}.{번호} 제목"      # 예: 표 1.1 조사 결과 요약
  size_pt: 11
  bold: true
  color: "#000000"
  alignment: LEFT                  # 표 위 제목은 왼쪽 정렬 (표 왼쪽 끝에 맞춤)
  indent_left_mm: 0
  line_spacing_percent: 160
  spacing_before_pt: 8
  spacing_after_pt: 4
  keep_with_next: true

figure_caption:                    # 그림 아래
  format: "그림 {장}.{번호} 제목"
  size_pt: 11
  bold: true
  color: "#000000"
  alignment: CENTER
  line_spacing_percent: 160
  spacing_before_pt: 4
  spacing_after_pt: 8

source_note:                       # 표·그림 바로 아래의 "주)", "자료:"
  size_pt: 11
  bold: false
  color: "#000000"
  alignment: LEFT
  line_spacing_percent: 160
  spacing_after_pt: 8
```

기존 캡션 방식(개체 캡션이든 별도 문단이든)은 유지하고 글자·문단 모양만 위 값으로 맞춘다. 번호는 장마다 1부터 다시 매긴다.

- 원본의 표 제목 문단(앞에 작은 검은 네모 개체가 있는 문단)은 개체와 앞 공백을 그대로 두고 `table_caption` 모양만 적용한다.
- 원본에 `표 1.1` 같은 번호가 없으면 **임의로 붙이지 않는다**(내용 변경). 표·그림 구분 기준을 작성자에게 확인한 뒤 붙인다.
- 표 안 첫 행에 있는 제목(예: "위치도", "검토 위치")은 캡션이 아니라 표 머리글로 보고 가운데 정렬·진하게로 둔다.

## 11. 장 표지

각 장 첫 쪽에 장 표지를 둘 때의 배치다.

```yaml
chapter_cover:
  chapter_label:                   # "제 1 장"
    size_pt: 14
    bold: true
    color: "#0071E3"
    spacing_before_pt: 175         # 본문 시작선에서 약 62 mm 아래 (화면 위쪽 1/3 지점)
    spacing_after_pt: 5
    line_spacing_percent: 160
  chapter_title:                   # "장 제목"
    size_pt: 24
    bold: false
    color: "#000000"
    spacing_after_pt: 24
    line_spacing_percent: 160
  section_list:                    # "1.1 절 제목"
    size_pt: 18
    bold: false
    number_color: "#0071E3"        # "1.1"
    text_color: "#000000"
    spacing_before_pt: 11
    spacing_after_pt: 5
    line_spacing_percent: 160
  separators: none                 # 구분선 없음 (문단 테두리 사용 안 함) — 여백으로 구분
  header_footer: hidden            # 머리말·꼬리말·쪽 번호 감추기
```

원본 장 표지가 배치용 표(예: 6×3, 회색 면색 장식 셀)로 되어 있을 때:

- 표의 행·열·병합은 유지하고, 표와 모든 셀의 테두리·면색을 없앤다.
- `"  제 1 장  제목"`처럼 한 문단에 있는 장 번호와 제목은 **두 문단으로 나눈다**(앞뒤 공백 제거). 장 번호는 `chapter_label`, 제목은 `chapter_title`.
- `spacing_before_pt: 175`는 첫 행 높이로 구현한다: 1·2행 높이 합 = 62 mm(17575), 장 번호 행 9300, 표 바깥 여백 0. 표 전체 높이는 본문 높이(247 mm = 70018)보다 0.5 pt 이상 작게 한다.
- 절 목록 문단은 번호(`1.1`)와 제목을 run으로 나눠 번호만 `#0071E3`. 장 번호·절 목록 셀은 위쪽 정렬.
- 글자 없는 장식 셀의 빈 문단은 원래 크기를 두고 글꼴만 맑은 고딕으로 바꾼다.

## 12. 머리말·꼬리말·쪽 번호

```yaml
header:
  use: true                        # 원본 바탕쪽의 쪽 위 제목을 유지
  source: masterpage               # 짝수 쪽: 과업명, 홀수 쪽: 장 제목(상단 우측)
  size_pt: 11
  color: "#000000"
  font: 맑은 고딕
  fill: none

footer:
  content: page_number_only
  page_number_format: "- {n} -"
  size_pt: 11
  color: "#000000"
  alignment: CENTER

page_numbering:
  hide_on: [보고서 표지, 장 표지]
  continuous_across_files: true    # 파일이 나뉘어 있어도 시작 번호를 이어서 지정
```

- 원본 쪽 번호가 `1-{n}` 형식이면 앞뒤 글자만 `- `, ` -`로 바꾸고 쪽 번호 컨트롤은 그대로 둔다.
- 시작 번호(`newNum`)는 앞 파일의 마지막 쪽을 알기 전에는 원본대로 둔다.
- **바탕쪽(masterpage)** 의 쪽 위 제목(짝수 쪽 과업명, 홀수 쪽 상단 우측 장 제목)은 **지우지 않는다**. 배치 표와 정렬은 그대로 두고, 글자만 맑은 고딕·11pt 이상·검정으로, 셀 면색은 없음으로 맞춘다.
- 바탕쪽 subList의 textWidth·textHeight는 새 본문 크기로 고친다. 장 표지에서는 쪽 감추기(바탕쪽 감춤)로 보이지 않는다.

## 13. 표기 규칙

- 날짜는 `2026. 11. 30.`처럼 연·월·일 글자 대신 온점으로 쓴다. 시각은 `14:30`처럼 24시각제로 쓴다.
- 숫자는 천 단위마다 쉼표를 찍는다(예: `12,500`). 같은 항목의 소수 자릿수는 통일한다.
- 숫자와 단위 사이는 한 칸 띄운다(예: `25 kN/m²`, `3.5 m`). `%`와 `°`는 붙인다.
- 단위는 SI 단위와 위·아래 첨자를 쓴다(`m²`, `m³/s`, `kN/m³`).
- 영문 약어는 처음 나올 때 풀어 쓴다. 예: 지표투과레이더(GPR)

## 14. HWPX 적용 메모 (자동 적용 시)

```yaml
hwpx_notes:
  unit: "1 mm = 283.465 HWPUNIT, 1 pt = 100 HWPUNIT, 글자 크기 height = pt × 100"
  para_margin_switch: >
    header.xml의 문단 모양 여백·간격은 <hp:case>(HwpUnitChar)와 <hp:default>에 두 번 들어간다.
    한글에서 저장한 파일은 <hp:case>에 실제 값, <hp:default>에 2배 값이 들어 있으므로 같은 규칙으로 함께 고친다.
  font_ref: 모든 charPr의 fontRef를 맑은 고딕 글꼴 id로 바꾸고 ratio 100, spacing 0으로 맞춘다.
  line_cache: 글자 크기·줄간격·여백을 바꾼 뒤에는 section의 <hp:linesegarray>를 지워 한글이 줄 배치를 다시 계산하게 한다.
  item_count: charProperties·paraProperties·borderFills에 항목을 추가하면 itemCnt를 함께 고친다.
  packaging: mimetype을 첫 항목·무압축으로 두고, 나머지 항목의 순서·압축 방식은 원본을 따른다.
  structure: 표의 행·열 수, 셀 병합, 그림 개체, 컨트롤(머리말·꼬리말·각주)은 지우거나 새로 만들지 않는다.
  new_styles: 기존 charPr·paraPr·borderFill을 고치지 않고 역할별로 새 항목을 추가한 뒤 참조를 바꾼다.
  border_fill_none: 면색 없음 = fillBrush 없음. faceColor가 none·#FFFFFF가 아니면 "면색 있음"으로 판단.
  line_break: 문단 모양마다 breakLatinWord·breakNonLatinWord="BREAK_WORD" (글자 단위).
  picture: 그림 크기를 바꿀 때 sz·curSz, renderingInfo의 scaMatrix(e1,e5), rotationInfo의 centerX·centerY를 함께 고친다. treatAsChar="1".
  page_size: 바탕쪽(masterpage)의 subList textWidth·textHeight와 꼬리말 subList textWidth도 새 본문 크기(47056 × 70018)로 고친다.
  xml_declaration: 다시 저장할 때 원본과 같은 <?xml version="1.0" encoding="UTF-8" standalone="yes" ?> 형식을 쓴다.
  verify: 작업 후 (1) 공백을 뺀 본문 글자가 원본과 같은지, (2) 표·행·셀·병합·그림·개체 수가 같은지, (3) 글자 있는 run이 모두 11pt 이상·맑은 고딕인지, (4) zip 무결성을 확인한다.
```

### 작업 방식

- 원본 파일은 건드리지 않고, 작업 폴더의 `output/` 하위 폴더에 **원본과 같은 파일명**으로 사본을 만들어 작업한다. (`tools/convert.sh "<원본 경로>"`)
- 원본에 없는 글자를 넣거나 빼는 변경(띄어쓰기 추가, 번호 붙이기 등)은 **변경 목록을 먼저 뽑아 작성자 확인을 받은 뒤** 적용한다.

## 15. 제출 전 점검

- [ ] 모든 글자가 맑은 고딕, 장평 100%, 자간 0%인가
- [ ] 11pt보다 작은 글자가 없는가(표, 각주, 출처, 쪽 번호 포함)
- [ ] 빨간 확인용 글자가 남아 있지 않은가
- [ ] 장 표지 외에 파란 강조색이 쓰이지 않았는가
- [ ] 본문 200%, 표 안 160%, 제목·캡션 160% 줄간격인가
- [ ] 표·그림이 모두 글자처럼 취급이고 본문 폭(166 mm)을 넘지 않는가
- [ ] 쪽을 넘는 표에 머리글 행 반복이 켜져 있는가
- [ ] 표 머리글 행만 #F5F5F7 면색이고 나머지 셀은 배경색이 없으며, 테두리가 #D2D2D7 0.25 mm로 통일되었는가
- [ ] 문단 테두리·배경이 없는가
- [ ] 표·그림 번호가 장별로 빠짐없이 이어지는가
- [ ] 쪽 번호가 파일 사이에서 이어지고, 표지·장 표지에서는 감춰져 있는가
- [ ] `∙` 글머리 뒤에 한 칸 띄어 썼는가
- [ ] 표 위 제목이 왼쪽 정렬인가
- [ ] 간격용 빈 문단이 남아 있지 않은가
- [ ] 소제목 앞 기호(Wingdings)가 한글에서 제대로 보이는가
- [ ] 쪽 위 제목(짝수 쪽 과업명, 홀수 쪽 상단 우측 장 제목)이 남아 있는가
- [ ] 위·아래 여백이 16 mm인가
