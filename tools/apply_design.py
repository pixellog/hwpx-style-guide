"""Apply design.md (Apple style) formatting to an unpacked HWPX directory in place.
Usage: python apply_design.py <unpacked_dir>
"""
import sys, re, copy
from lxml import etree

D = sys.argv[1]
NS = {
    'hp': 'http://www.hancom.co.kr/hwpml/2011/paragraph',
    'hh': 'http://www.hancom.co.kr/hwpml/2011/head',
    'hc': 'http://www.hancom.co.kr/hwpml/2011/core',
    'hs': 'http://www.hancom.co.kr/hwpml/2011/section',
}
HP = '{%s}' % NS['hp']; HH = '{%s}' % NS['hh']; HC = '{%s}' % NS['hc']
MM = 283.465
BODY_W = 47056
MARGIN_TB = 4535  # top/bottom 16 mm (20 mm reduced by 20% to cut page count)
BODY_H = 84190 - MARGIN_TB * 2 - 2551 * 2  # 70018
HEAD_FILL = '#F5F5F7'  # table header rows: light grey in the #D2D2D7 hairline tone
BLACK = '#000000'; ACCENT = '#0071E3'; HAIR = '#D2D2D7'
PUA = re.compile('[-]')
LOG = []

def mm(v): return int(round(v * MM))

def parse(path):
    return etree.parse(path, etree.XMLParser(remove_blank_text=False, huge_tree=True))

def write(tree, path):
    body = etree.tostring(tree.getroot(), encoding='UTF-8')
    with open(path, 'wb') as fh:
        fh.write(b'<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>' + body)

# ---------------------------------------------------------------- header
htree = parse(D + '/Contents/header.xml'); H = htree.getroot()
ref = H.find('hh:refList', NS)

# fonts: 맑은 고딕 id per language, plus Wingdings in SYMBOL/USER for PUA bullets
MALGUN = {}; WING = {}
for ff in ref.find('hh:fontfaces', NS):
    lang = ff.get('lang')
    for f in ff.findall('hh:font', NS):
        if f.get('face') == '맑은 고딕': MALGUN[lang] = f.get('id')
    assert lang in MALGUN, lang
    if lang in ('SYMBOL', 'USER'):
        nid = str(len(ff.findall('hh:font', NS)))
        e = etree.SubElement(ff, HH + 'font'); e.set('id', nid); e.set('face', 'Wingdings'); e.set('type', 'TTF'); e.set('isEmbedded', '0')
        ff.set('fontCnt', str(int(ff.get('fontCnt')) + 1)); WING[lang] = nid
LANGS = ['hangul', 'latin', 'hanja', 'japanese', 'other', 'symbol', 'user']

# border fills
bfs = ref.find('hh:borderFills', NS)
BF = {b.get('id'): b for b in bfs.findall('hh:borderFill', NS)}
bf_cache = {}
def bf_filled(bid):
    b = BF[bid]; w = b.find('hc:fillBrush/hc:winBrush', NS)
    return w is not None and w.get('faceColor', 'none').lower() not in ('none', '#ffffff')
def new_bf(sides, fill=None):  # sides: tuple of 4 bools (left,right,top,bottom)
    key = (sides, fill)
    if key in bf_cache: return bf_cache[key]
    nid = str(max(int(k) for k in BF) + 1)
    e = etree.SubElement(bfs, HH + 'borderFill', id=nid, threeD='0', shadow='0', centerLine='NONE', breakCellSeparateLine='0')
    etree.SubElement(e, HH + 'slash', type='NONE', Crooked='0', isCounter='0')
    etree.SubElement(e, HH + 'backSlash', type='NONE', Crooked='0', isCounter='0')
    for name, on in zip(('leftBorder', 'rightBorder', 'topBorder', 'bottomBorder'), sides):
        etree.SubElement(e, HH + name, type='SOLID' if on else 'NONE', width='0.25 mm', color=HAIR)
    etree.SubElement(e, HH + 'diagonal', type='NONE', width='0.1 mm', color=BLACK)
    if fill:
        fb = etree.SubElement(e, HC + 'fillBrush')
        etree.SubElement(fb, HC + 'winBrush', faceColor=fill, hatchColor='#999999', alpha='0')
    BF[nid] = e; bf_cache[key] = nid
    return nid
def hair_of(bid, fill=None):
    b = BF[bid]
    sides = tuple(b.find('hh:' + n, NS).get('type') != 'NONE' for n in ('leftBorder', 'rightBorder', 'topBorder', 'bottomBorder'))
    return new_bf(sides, fill)
BF_NONE = new_bf((False,) * 4)

# char properties
cps = ref.find('hh:charProperties', NS)
CP = {c.get('id'): c for c in cps.findall('hh:charPr', NS)}
cp_cache = {}
def charpr(src_id, height, bold, color=BLACK, wing=False):
    src = CP[src_id]
    script = 'sup' if src.find('hh:supscript', NS) is not None else ('sub' if src.find('hh:subscript', NS) is not None else '')
    key = (height, bold, color, script, wing)
    if key in cp_cache: return cp_cache[key]
    nid = str(max(int(k) for k in CP) + 1)
    e = etree.SubElement(cps, HH + 'charPr', id=nid, height=str(height), textColor=color, shadeColor='none',
                         useFontSpace='0', useKerning='0', symMark='NONE', borderFillIDRef='2')
    fr = etree.SubElement(e, HH + 'fontRef')
    for l in LANGS:
        fid = MALGUN[l.upper()]
        if wing and l in ('symbol', 'user'): fid = WING[l.upper()]
        fr.set(l, fid)
    for tag, val in (('ratio', '100'), ('spacing', '0'), ('relSz', '100'), ('offset', '0')):
        x = etree.SubElement(e, HH + tag)
        for l in LANGS: x.set(l, val)
    if bold: etree.SubElement(e, HH + 'bold')
    etree.SubElement(e, HH + 'underline', type='NONE', shape='SOLID', color=BLACK)
    etree.SubElement(e, HH + 'strikeout', shape='NONE', color=BLACK)
    etree.SubElement(e, HH + 'outline', type='NONE')
    etree.SubElement(e, HH + 'shadow', type='NONE', color='#B2B2B2', offsetX='10', offsetY='10')
    if script == 'sup': etree.SubElement(e, HH + 'supscript')
    if script == 'sub': etree.SubElement(e, HH + 'subscript')
    CP[nid] = e; cp_cache[key] = nid
    return nid

# paragraph properties
pps = ref.find('hh:paraProperties', NS)
PP = {p.get('id'): p for p in pps.findall('hh:paraPr', NS)}
pp_cache = {}
def parapr(align='JUSTIFY', ls=160, before=0, after=0, left=0, intent=0, keep=False):
    """before/after in pt, left/intent in HWPUNIT (intent negative = hanging)."""
    key = (align, ls, before, after, left, intent, keep)
    if key in pp_cache: return pp_cache[key]
    nid = str(max(int(k) for k in PP) + 1)
    e = etree.SubElement(pps, HH + 'paraPr', id=nid, tabPrIDRef='0', condense='0', fontLineHeight='0', snapToGrid='0',
                         suppressLineNumbers='0', checked='0')
    etree.SubElement(e, HH + 'align', horizontal=align, vertical='BASELINE')
    etree.SubElement(e, HH + 'heading', type='NONE', idRef='0', level='0')
    etree.SubElement(e, HH + 'breakSetting', breakLatinWord='BREAK_WORD', breakNonLatinWord='BREAK_WORD', widowOrphan='0',
                     keepWithNext='1' if keep else '0', keepLines='0', pageBreakBefore='0', lineWrap='BREAK')
    etree.SubElement(e, HH + 'autoSpacing', eAsianEng='0', eAsianNum='0')
    sw = etree.SubElement(e, HP + 'switch')
    case = etree.SubElement(sw, HP + 'case'); case.set(HP + 'required-namespace', 'http://www.hancom.co.kr/hwpml/2016/HwpUnitChar')
    dflt = etree.SubElement(sw, HP + 'default')
    for parent, k in ((case, 1), (dflt, 2)):
        m = etree.SubElement(parent, HH + 'margin')
        for tag, v in (('intent', intent), ('left', left), ('right', 0), ('prev', before * 100), ('next', after * 100)):
            etree.SubElement(m, HC + tag, value=str(v * k), unit='HWPUNIT')
        etree.SubElement(parent, HH + 'lineSpacing', type='PERCENT', value=str(ls), unit='HWPUNIT')
    etree.SubElement(e, HH + 'border', borderFillIDRef='2', offsetLeft='0', offsetRight='0', offsetTop='0', offsetBottom='0', connect='0', ignoreMargin='0')
    PP[nid] = e; pp_cache[key] = nid
    return nid

# role paragraph shapes (design.md §6–§10)
P_SECTION = parapr('JUSTIFY', 160, 18, 8, keep=True)
P_SUBSEC = parapr('JUSTIFY', 160, 12, 6, keep=True)
P_TOPIC = parapr('JUSTIFY', 160, 8, 4, keep=True)
P_BODY = parapr('JUSTIFY', 200, 0, 8, left=850)
P_LIST1 = parapr('JUSTIFY', 200, 0, 8, left=2551, intent=-1701)
P_LIST2 = parapr('JUSTIFY', 200, 0, 8, left=3969, intent=-1417)
P_LIST3 = parapr('JUSTIFY', 200, 0, 8, left=5102, intent=-1134)
P_CAPTION = parapr('LEFT', 160, 8, 4, keep=True)   # user: table titles left-aligned
P_OBJ = parapr('CENTER', 100, 0, 8)          # paragraph holding a table (글자처럼)
P_CELL_C = parapr('CENTER', 160)
P_CELL_L = parapr('LEFT', 160)
P_CELL_IMG = parapr('CENTER', 100)
P_FOOTER = parapr('CENTER', 100)
P_COVER_LABEL = parapr('LEFT', 160, 0, 5)
P_COVER_TITLE = parapr('LEFT', 160, 0, 24)
P_COVER_SECT = parapr('LEFT', 160, 11, 5)

# ---------------------------------------------------------------- section
stree = parse(D + '/Contents/section0.xml'); S = stree.getroot()

def ptext(p):
    return ''.join(t.xpath('string()') for t in p.findall('hp:run/hp:t', NS))
def has_obj(p, tags=('tbl', 'pic', 'rect', 'ctrl', 'secPr', 'line', 'ellipse', 'container', 'equation')):
    return any(c.tag.replace(HP, '') in tags for r in p.findall('hp:run', NS) for c in r)

# page setup (§2)
pagePr = S.find('.//hp:secPr/hp:pagePr', NS)
pagePr.set('width', '59528'); pagePr.set('height', '84190')
mg = pagePr.find('hp:margin', NS)
for k, v in (('top', MARGIN_TB), ('bottom', MARGIN_TB), ('left', 6236), ('right', 6236), ('header', 2551), ('footer', 2551), ('gutter', 0)):
    mg.set(k, str(v))

# footer: "- n -" 11pt centered (§12)
footer = S.find('.//hp:footer', NS)
footer.find('hp:subList', NS).set('textWidth', str(BODY_W))
for p in footer.iter(HP + 'p'):
    p.set('paraPrIDRef', P_FOOTER)
    for r in p.findall('hp:run', NS):
        r.set('charPrIDRef', charpr(r.get('charPrIDRef'), 1100, False))
        ts = r.findall('hp:t', NS)
        if r.find('.//hp:autoNum', NS) is not None and len(ts) >= 2:
            LOG.append(f"footer: '{ts[0].text}<n>{ts[-1].text or ''}' -> '- <n> -'")
            ts[0].text = '- '; ts[-1].text = ' -'

# remove blank spacer paragraphs (§5 empty_lines_for_spacing: false)
top = S.findall('hp:p', NS)
pending_break = False
for p in top:
    if not has_obj(p) and ptext(p).strip() == '':
        if p.get('pageBreak') == '1': pending_break = True
        S.remove(p); LOG.append('removed blank spacer paragraph')
        continue
    if pending_break:
        p.set('pageBreak', '1'); pending_break = False

def set_runs(p, height, bold, color=BLACK):
    for r in p.findall('hp:run', NS):
        r.set('charPrIDRef', charpr(r.get('charPrIDRef'), height, bold, color))

def isolate_pua(p, height, bold):
    """Put private-use bullet glyphs (e.g. U+F06D) in their own run with Wingdings in symbol/user slots."""
    for r in list(p.findall('hp:run', NS)):
        ts = r.findall('hp:t', NS)
        if not any(t.text and PUA.search(t.text) for t in ts): continue
        if len(list(r)) != len(ts) or any(len(t) for t in ts):  # mixed content: just set Wingdings on whole run
            r.set('charPrIDRef', charpr(r.get('charPrIDRef'), height, bold, wing=True)); continue
        text = ''.join(t.text or '' for t in ts)
        parts = re.split('([-]+)', text)
        src = r.get('charPrIDRef'); idx = list(p).index(r); p.remove(r)
        for part in parts:
            if not part: continue
            nr = etree.Element(HP + 'run'); nr.set('charPrIDRef', charpr(src, height, bold, wing=bool(PUA.fullmatch(part))))
            etree.SubElement(nr, HP + 't').text = part
            p.insert(idx, nr); idx += 1

# ---- tables
def fill_of(tc): return bf_filled(tc.get('borderFillIDRef'))

def boundaries(cells, n, addr, span, size):
    x = [None] * (n + 1); x[0] = 0
    changed = True
    while changed:
        changed = False
        for c in cells:
            a, s, w = c[addr], c[span], c[size]
            if x[a] is not None and x[a + s] is None: x[a + s] = x[a] + w; changed = True
            elif x[a + s] is not None and x[a] is None: x[a] = x[a + s] - w; changed = True
    # a boundary that is never a cell edge (hidden inside merged cells) is not used for any
    # cell size; give it an interpolated value so the scaling step can run
    for i in range(1, n):
        if x[i] is None:
            j = next(k for k in range(i + 1, n + 1) if x[k] is not None)
            x[i] = x[i - 1] + (x[j] - x[i - 1]) / (j - i + 1)
    return x

def cell_info(tbl):
    out = []
    for tr in tbl.findall('hp:tr', NS):
        for tc in tr.findall('hp:tc', NS):
            a = tc.find('hp:cellAddr', NS); sp = tc.find('hp:cellSpan', NS); sz = tc.find('hp:cellSz', NS)
            out.append(dict(tc=tc, r=int(a.get('rowAddr')), c=int(a.get('colAddr')), rs=int(sp.get('rowSpan')), cs=int(sp.get('colSpan')),
                            w=int(sz.get('width')), h=int(sz.get('height')), sz=sz))
    return out

def cell_pics(tc): return tc.findall('hp:subList/hp:p/hp:run/hp:pic', NS)

def fit_pic(pic, w_target, h_max):
    sz = pic.find('hp:sz', NS); w0 = int(sz.get('width')); h0 = int(sz.get('height'))
    w = w_target; h = int(round(h0 * w / w0))
    if h > h_max: h = h_max; w = int(round(w0 * h / h0))
    org = pic.find('hp:orgSz', NS); ow, oh = int(org.get('width')), int(org.get('height'))
    for el in (sz, pic.find('hp:curSz', NS)): el.set('width', str(w)); el.set('height', str(h))
    sca = pic.find('hp:renderingInfo/hc:scaMatrix', NS)
    sca.set('e1', '%g' % round(w / ow, 6)); sca.set('e5', '%g' % round(h / oh, 6))
    ri = pic.find('hp:rotationInfo', NS); ri.set('centerX', str(w // 2)); ri.set('centerY', str(h // 2))
    pos = pic.find('hp:pos', NS); pos.set('treatAsChar', '1'); pos.set('vertOffset', '0'); pos.set('horzOffset', '0')
    for k in ('left', 'right', 'top', 'bottom'): pic.find('hp:outMargin', NS).set(k, '0')
    return w, h

def fit_rows(rowh, span, need):
    """Resize the rows a cell spans so together they are `need` tall (proportionally;
    evenly when the original rows have no usable height)."""
    span = list(span); cur = sum(rowh[i] for i in span)
    if cur <= 0 or any(rowh[i] <= 0 for i in span):
        for i in span: rowh[i] = int(round(need / len(span)))
    else:
        for i in span: rowh[i] = int(round(rowh[i] * need / cur))

PAD_LR, PAD_TB = mm(1), mm(0.5)
LINE = 1760  # 11pt * 160%

def style_table(tbl, tag):
    cells = cell_info(tbl)
    R, C = int(tbl.get('rowCnt')), int(tbl.get('colCnt'))
    # widths: 100% of body width, keep column ratio
    xb = boundaries(cells, C, 'c', 'cs', 'w')
    f = BODY_W / xb[-1]
    xs = [int(round(v * f)) for v in xb]; xs[-1] = BODY_W
    for c in cells:
        c['w'] = xs[c['c'] + c['cs']] - xs[c['c']]; c['sz'].set('width', str(c['w']))
    # header rows = leading rows whose cells are all filled
    hdr_rows = set()
    for r in range(R):
        rc = [c for c in cells if c['r'] == r]
        if rc and all(fill_of(c['tc']) for c in rc): hdr_rows.add(r)
        else: break
    yb = boundaries(cells, R, 'r', 'rs', 'h')
    rowh = [yb[i + 1] - yb[i] for i in range(R)]
    for c in cells:
        tc = c['tc']; filled = fill_of(tc)
        is_hdr = c['r'] in hdr_rows and c['r'] + c['rs'] - 1 in hdr_rows
        tc.set('borderFillIDRef', hair_of(tc.get('borderFillIDRef'), HEAD_FILL if is_hdr else None))
        tc.set('header', '1' if is_hdr else '0')
        sub = tc.find('hp:subList', NS); sub.set('vertAlign', 'CENTER')
        ps = sub.findall('hp:p', NS)
        pics = cell_pics(tc)
        cm = tc.find('hp:cellMargin', NS)
        if pics:
            tc.set('hasMargin', '1')
            for k in ('left', 'right', 'top', 'bottom'): cm.set(k, '0')
            hs = [fit_pic(pc, c['w'], BODY_H - 12000)[1] for pc in pics]
            need = sum(hs)
            for p in ps:
                p.set('paraPrIDRef', P_CELL_IMG)
                for r in p.findall('hp:run', NS): r.set('charPrIDRef', charpr(r.get('charPrIDRef'), 1100, False))
            # resize the rows this cell spans to the picture height
            span = range(c['r'], c['r'] + c['rs']); cur = sum(rowh[i] for i in span)
            fit_rows(rowh, span, need)
            continue
        tc.set('hasMargin', '0')
        for k, v in (('left', PAD_LR), ('right', PAD_LR), ('top', PAD_TB), ('bottom', PAD_TB)): cm.set(k, str(v))
        texts = [ptext(p) for p in ps]
        joined = ''.join(texts).strip()
        note = joined.startswith('※')
        left = note or any(len(t.strip()) > 25 or t.strip().startswith(('∙', '·', '- ')) for t in texts)
        bold = (filled or is_hdr) and not note
        for p in ps:
            p.set('paraPrIDRef', P_CELL_L if left else P_CELL_C)
            for r in p.findall('hp:run', NS): r.set('charPrIDRef', charpr(r.get('charPrIDRef'), 1100, bold))
        # minimum height for the text at 11pt/160%
        nlines = max(1, len(ps))
        need = nlines * LINE + 2 * PAD_TB
        span = range(c['r'], c['r'] + c['rs']); cur = sum(rowh[i] for i in span)
        if cur < need:
            fit_rows(rowh, span, need)
    # write row heights back
    for c in cells:
        c['sz'].set('height', str(sum(rowh[c['r']:c['r'] + c['rs']])))
    tbl.set('borderFillIDRef', hair_of(tbl.get('borderFillIDRef')))
    tbl.set('repeatHeader', '1'); tbl.set('pageBreak', 'CELL')
    sz = tbl.find('hp:sz', NS); sz.set('width', str(BODY_W)); sz.set('height', str(sum(rowh)))
    tbl.find('hp:pos', NS).set('treatAsChar', '1')
    for k in ('left', 'right', 'top', 'bottom'): tbl.find('hp:outMargin', NS).set(k, '0')
    im = tbl.find('hp:inMargin', NS)
    for k, v in (('left', PAD_LR), ('right', PAD_LR), ('top', PAD_TB), ('bottom', PAD_TB)): im.set(k, str(v))
    LOG.append(f"table {tag}: {R}x{C} width {xb[-1]}->{BODY_W}, header rows {sorted(hdr_rows)}, pics {sum(len(cell_pics(c['tc'])) for c in cells)}")

# ---- chapter cover (§11)
def style_cover(tbl):
    tbl.set('borderFillIDRef', BF_NONE)
    for k in ('left', 'right', 'top', 'bottom'): tbl.find('hp:outMargin', NS).set(k, '0')
    cells = cell_info(tbl)
    # rows: r0 pushes label ~62 mm below the top of the body area
    rows = {0: mm(62) - 880, 1: 880, 2: 9300, 3: 880, 4: 1318}
    rows[5] = BODY_H - 500 - sum(rows.values())
    for c in cells:
        c['tc'].set('borderFillIDRef', BF_NONE)
        c['sz'].set('height', str(sum(rows[i] for i in range(c['r'], c['r'] + c['rs']))))
    tbl.find('hp:sz', NS).set('height', str(sum(rows.values())))
    for c in cells:
        tc = c['tc']; sub = tc.find('hp:subList', NS)
        for p in sub.findall('hp:p', NS):
            t = ptext(p)
            if not t.strip():
                for r in p.findall('hp:run', NS):
                    r.set('charPrIDRef', charpr(r.get('charPrIDRef'), int(CP[r.get('charPrIDRef')].get('height')), False))
                continue
            m = re.match(r'\s*(제\s*\d+\s*장)\s+(.*\S)\s*$', t)
            if m:  # "제 1 장  제목" -> label paragraph + title paragraph
                sub.set('vertAlign', 'TOP')
                run = p.find('hp:run', NS); src = run.get('charPrIDRef')
                for r in p.findall('hp:run', NS): p.remove(r)
                lsa = p.find('hp:linesegarray', NS)
                if lsa is not None: p.remove(lsa)
                p.set('paraPrIDRef', P_COVER_LABEL)
                r1 = etree.SubElement(p, HP + 'run', charPrIDRef=charpr(src, 1400, True, ACCENT)); etree.SubElement(r1, HP + 't').text = m.group(1)
                p2 = copy.deepcopy(p); p2.set('paraPrIDRef', P_COVER_TITLE)
                for r in p2.findall('hp:run', NS): p2.remove(r)
                r2 = etree.SubElement(p2, HP + 'run', charPrIDRef=charpr(src, 2400, False)); etree.SubElement(r2, HP + 't').text = m.group(2)
                p.addnext(p2)
                LOG.append(f"cover: '{t}' -> label '{m.group(1)}' + title '{m.group(2)}'")
                continue
            m = re.match(r'(\s*\d+\.\d+)(\s.*)$', t, re.S)
            if m:  # section list "1.1 제목": number in accent colour
                sub.set('vertAlign', 'TOP')
                src = p.find('hp:run', NS).get('charPrIDRef')
                for r in p.findall('hp:run', NS): p.remove(r)
                lsa = p.find('hp:linesegarray', NS)
                p.set('paraPrIDRef', P_COVER_SECT)
                r1 = etree.Element(HP + 'run', charPrIDRef=charpr(src, 1800, False, ACCENT)); etree.SubElement(r1, HP + 't').text = m.group(1)
                r2 = etree.Element(HP + 'run', charPrIDRef=charpr(src, 1800, False)); etree.SubElement(r2, HP + 't').text = m.group(2)
                if lsa is not None: lsa.addprevious(r1); lsa.addprevious(r2)
                else: p.append(r1); p.append(r2)
                continue
            set_runs(p, 1100, False); LOG.append(f'cover: unclassified text {t!r}')

# ---- user rule: "∙글" -> "∙ 글", "·글" -> "· 글" (one space after the bullet)
BULLETS = ('∙', '·')
def space_after_bullet(p):
    ts = [t for t in p.findall('hp:run/hp:t', NS)]
    for i, t in enumerate(ts):
        txt = t.text or ''
        if not txt.strip():
            continue
        k = len(txt) - len(txt.lstrip())
        if txt[k] not in BULLETS: return False
        rest = txt[k + 1:]
        if rest:
            if rest[0] in ' \t': return False
            t.text = txt[:k + 1] + ' ' + rest; return True
        nxt = next((x.text for x in ts[i + 1:] if x.text), '')
        if nxt and nxt[0] not in ' \t':
            t.text = txt + ' '; return True
        return False
    return False
n_sp = sum(space_after_bullet(p) for p in S.iter(HP + 'p'))
LOG.append(f'bullet spacing added: {n_sp}')

# ---- classify body paragraphs
counts = {}
tables = 0
for p in S.findall('hp:p', NS):
    t = ptext(p); st = t.strip()
    tbls = [c for r in p.findall('hp:run', NS) for c in r if c.tag == HP + 'tbl']
    rects = [c for r in p.findall('hp:run', NS) for c in r if c.tag == HP + 'rect']
    role = None
    if p.find('.//hp:secPr', NS) is not None:
        role = 'cover'; p.set('paraPrIDRef', P_OBJ); set_runs(p, 1100, False)
        for tb in tbls: style_cover(tb)
    elif tbls:
        role = 'table'; p.set('paraPrIDRef', P_OBJ); set_runs(p, 1100, False)
        for tb in tbls: tables += 1; style_table(tb, f'#{tables}')
    elif rects:
        role = 'caption'; p.set('paraPrIDRef', P_CAPTION); set_runs(p, 1100, True)
    elif PUA.search(t):
        role = 'topic'; p.set('paraPrIDRef', P_TOPIC); set_runs(p, 1200, True); isolate_pua(p, 1200, True)
    elif re.match(r'\d+\.\d+\.\d+\s', st):
        role = 'subsection'; p.set('paraPrIDRef', P_SUBSEC); set_runs(p, 1400, True)
    elif re.match(r'\d+\.\d+\s', st):
        role = 'section'; p.set('paraPrIDRef', P_SECTION); set_runs(p, 1800, False)
    elif re.match(r'\(\d+\)', st):
        role = 'list1'; p.set('paraPrIDRef', P_LIST1); set_runs(p, 1100, False)
    elif re.match('[①-⑳]', st):
        role = 'list2'; p.set('paraPrIDRef', P_LIST2); set_runs(p, 1100, False)
    elif re.match(r'([a-z]\.|-)\s', st):
        role = 'list3'; p.set('paraPrIDRef', P_LIST3); set_runs(p, 1100, False)
    elif st:
        role = 'body'; p.set('paraPrIDRef', P_BODY); set_runs(p, 1100, False)
    else:
        role = 'control-only'; set_runs(p, 1100, False)
    counts[role] = counts.get(role, 0) + 1
LOG.append(f'roles: {counts}')

# drop cached line layout so Hangul re-flows (§14)
def strip_lineseg(root):
    for l in root.findall('.//hp:linesegarray', NS): l.getparent().remove(l)
strip_lineseg(S)
write(stree, D + '/Contents/section0.xml')

# ---- master pages: keep the running titles (even: project name, odd: chapter title at top right),
# only normalise their type to 맑은 고딕 / black and drop fills
for name in ('masterpage0', 'masterpage1'):
    mt = parse(D + f'/Contents/{name}.xml'); M = mt.getroot()
    sub = M.find('hp:subList', NS)
    texts = []
    for r in M.iter(HP + 'run'):
        t = ''.join(x.xpath('string()') for x in r.findall('hp:t', NS))
        h = int(CP[r.get('charPrIDRef')].get('height'))
        if t.strip(): texts.append(t); h = max(h, 1100)
        r.set('charPrIDRef', charpr(r.get('charPrIDRef'), h, False))
    for tc in M.iter(HP + 'tc'):
        tc.set('borderFillIDRef', hair_of(tc.get('borderFillIDRef')))
    strip_lineseg(M)
    sub.set('textWidth', str(BODY_W)); sub.set('textHeight', str(BODY_H))
    write(mt, D + f'/Contents/{name}.xml')
    LOG.append(f'{name}: running title kept {texts}')

# ---- item counts
for el in (bfs, cps, pps): el.set('itemCnt', str(len(el)))
write(htree, D + '/Contents/header.xml')
print('\n'.join(LOG))
