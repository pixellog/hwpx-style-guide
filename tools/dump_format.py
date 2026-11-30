"""HWPX -> 읽을 수 있는 서식 덤프(.txt). 원본과 결과를 에디터 diff로 비교하기 위한 용도.
한 줄 = 문단 하나:  <글자> ‖ <글자 모양> ‖ <문단 모양>
Usage: python dump_format.py <file.hwpx> <out.txt>
"""
import sys, zipfile, re
from lxml import etree

NS = {'hp': 'http://www.hancom.co.kr/hwpml/2011/paragraph', 'hh': 'http://www.hancom.co.kr/hwpml/2011/head',
      'hc': 'http://www.hancom.co.kr/hwpml/2011/core'}
HP = '{%s}' % NS['hp']
MM = 283.465
src, out = sys.argv[1:3]
z = zipfile.ZipFile(src)
H = etree.fromstring(z.read('Contents/header.xml'))
S = etree.fromstring(z.read('Contents/section0.xml'))

fonts = {f.getparent().get('lang'): {} for f in H.iter('{%s}font' % NS['hh'])}
for f in H.iter('{%s}font' % NS['hh']): fonts[f.getparent().get('lang')][f.get('id')] = f.get('face')
CP = {c.get('id'): c for c in H.iter('{%s}charPr' % NS['hh'])}
PP = {p.get('id'): p for p in H.iter('{%s}paraPr' % NS['hh'])}
BF = {b.get('id'): b for b in H.iter('{%s}borderFill' % NS['hh'])}

def cstyle(cid):
    c = CP[cid]
    face = fonts['HANGUL'][c.find('hh:fontRef', NS).get('hangul')]
    s = f"{face} {int(c.get('height')) / 100:g}pt"
    if c.find('hh:bold', NS) is not None: s += ' 굵게'
    if c.find('hh:italic', NS) is not None: s += ' 기울임'
    if c.get('textColor') != '#000000': s += ' ' + c.get('textColor')
    r = c.find('hh:ratio', NS).get('hangul'); sp = c.find('hh:spacing', NS).get('hangul')
    if r != '100': s += f' 장평{r}'
    if sp != '0': s += f' 자간{sp}'
    if c.find('hh:supscript', NS) is not None: s += ' 위첨자'
    if c.find('hh:subscript', NS) is not None: s += ' 아래첨자'
    return s

def pstyle(pid):
    p = PP[pid]
    m = p.find('hp:switch/hp:case/hh:margin', NS)
    if m is None: m = p.find('hh:margin', NS)
    ls = p.find('hp:switch/hp:case/hh:lineSpacing', NS)
    if ls is None: ls = p.find('hh:lineSpacing', NS)
    v = lambda k: int(m.find('hc:' + k, NS).get('value'))
    s = f"{p.find('hh:align', NS).get('horizontal')} 줄{ls.get('value')}%"
    if v('prev') or v('next'): s += f" 위{v('prev') / 100:g}/아래{v('next') / 100:g}pt"
    if v('left'): s += f" 왼쪽{v('left') / MM:.1f}mm"
    if v('intent'): s += f" 첫줄{v('intent') / MM:+.1f}mm"
    return s

def fill(bid):
    w = BF[bid].find('hc:fillBrush/hc:winBrush', NS)
    return w.get('faceColor') if w is not None and w.get('faceColor') not in ('none',) else '없음'

lines = []
pg = S.find('.//hp:pagePr', NS); mg = pg.find('hp:margin', NS)
lines.append('[용지] ' + ' '.join(f"{k}={int(mg.get(k)) / MM:.0f}mm" for k in ('top', 'bottom', 'left', 'right', 'header', 'footer')))

def para(p, ind):
    runs = p.findall('hp:run', NS)
    text = ''.join(t.xpath('string()') for r in runs for t in r.findall('hp:t', NS))
    styles = list(dict.fromkeys(cstyle(r.get('charPrIDRef')) for r in runs if ''.join(t.xpath('string()') for t in r.findall('hp:t', NS)).strip()))
    objs = []
    for r in runs:
        for c in r:
            tag = c.tag.replace(HP, '')
            if tag == 'tbl': objs.append(c)
            elif tag == 'pic':
                sz = c.find('hp:sz', NS); objs.append(f"[그림 {int(sz.get('width')) / MM:.0f}×{int(sz.get('height')) / MM:.0f}mm]")
            elif tag in ('rect', 'equation'): objs.append({'rect': '[■]', 'equation': '[수식]'}[tag])
    marks = ' '.join(o for o in objs if isinstance(o, str))
    if text.strip() or marks:
        brk = '⏎쪽 ' if p.get('pageBreak') == '1' else ''
        lines.append(f"{ind}{brk}{marks + ' ' if marks else ''}{text.strip()}  ‖ {' / '.join(styles) or '-'}  ‖ {pstyle(p.get('paraPrIDRef'))}")
    else:
        lines.append(f"{ind}(빈 문단)  ‖ {pstyle(p.get('paraPrIDRef'))}")
    for t in objs:
        if isinstance(t, str): continue
        sz = t.find('hp:sz', NS)
        lines.append(f"{ind}[표 {t.get('rowCnt')}×{t.get('colCnt')} 폭{int(sz.get('width')) / MM:.0f}mm 글자처럼={t.find('hp:pos', NS).get('treatAsChar')}]")
        for tc in t.iter(HP + 'tc'):
            if tc.getparent().getparent() is not t: continue
            a = tc.find('hp:cellAddr', NS)
            lines.append(f"{ind}  ({a.get('rowAddr')},{a.get('colAddr')}) 머리글={tc.get('header')} 면색={fill(tc.get('borderFillIDRef'))}")
            for cp in tc.find('hp:subList', NS).findall('hp:p', NS): para(cp, ind + '    ')
        lines.append(f"{ind}[표 끝]")

for p in S.findall('hp:p', NS): para(p, '')
open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(out, len(lines), 'lines')
