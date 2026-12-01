"""แปลง TOR .docx เป็น HTML หน้ากระดาษ + ข้อมูลสำหรับส่งออกกลับเป็น Word
ใช้: python tor2html.py <tor.docx>  -> คืน (html_paragraphs, data_js)
รองรับเอกสารที่มีแต่ย่อหน้าและ run (ไม่มีตาราง/รูป) แบบ TOR ของสมาคม
ถ้าพบตาราง/รูป จะแสดงเป็นกล่องแจ้งเตือน และตอนส่งออกจะคงของเดิมไว้ตรงตำแหน่งนั้น
"""
import base64, json, re, sys, zipfile, html

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def attr(xml, tag, a):
    m = re.search(rf'<w:{tag}\b[^>]*\bw:{a}="([^"]*)"', xml)
    return m.group(1) if m else None


def tw2pt(v):
    return int(v) / 20


def ppr_css(ppr):
    css = []
    jc = attr(ppr, 'jc', 'val')
    if jc in ('center',):
        css.append('text-align:center')
    elif jc in ('right', 'end'):
        css.append('text-align:right')
    elif jc in ('both', 'thaiDistribute', 'distribute'):
        css.append('text-align:justify')
    fl = attr(ppr, 'ind', 'firstLine')
    if fl:
        css.append(f'text-indent:{tw2pt(fl)}pt')
    hg = attr(ppr, 'ind', 'hanging')
    if hg:
        css.append(f'text-indent:-{tw2pt(hg)}pt')
    left = attr(ppr, 'ind', 'left') or attr(ppr, 'ind', 'start')
    if left:
        css.append(f'margin-left:{tw2pt(left)}pt')
    b = attr(ppr, 'spacing', 'before')
    a = attr(ppr, 'spacing', 'after')
    css.append(f'margin-top:{tw2pt(b) if b else 0}pt')
    css.append(f'margin-bottom:{tw2pt(a) if a else 0}pt')
    return ';'.join(css)


def parse_rpr(rpr):
    d = {}
    m = re.search(r'<w:rFonts\b[^>]*/>', rpr)
    d['rFonts'] = m.group(0) if m else ''
    m = re.search(r'<w:lang\b[^>]*/>', rpr)
    d['lang'] = m.group(0) if m else ''
    d['b'] = bool(re.search(r'<w:b/>|<w:b w:val="(1|true|on)"/>', rpr))
    d['i'] = bool(re.search(r'<w:i/>', rpr))
    d['u'] = bool(re.search(r'<w:u\b', rpr))
    d['cs'] = '<w:cs/>' in rpr
    d['sz'] = attr(rpr, 'sz', 'val') or '32'
    d['szCs'] = attr(rpr, 'szCs', 'val') or d['sz']
    d['color'] = attr(rpr, 'color', 'val')
    d['hl'] = attr(rpr, 'highlight', 'val')
    return d


def convert(path):
    z = zipfile.ZipFile(path)
    doc = z.read('word/document.xml').decode('utf-8')
    body = doc[doc.index('<w:body>') + 8: doc.index('</w:body>')]
    sect = re.search(r'<w:sectPr\b.*?</w:sectPr>\s*$', body, re.S)
    sect_xml = sect.group(0) if sect else ''
    body_wo = body[:sect.start()] if sect else body
    pg = {k: int(attr(sect_xml, 'pgSz' if k in ('w', 'h') else 'pgMar', k) or 0)
          for k in ('w', 'h', 'top', 'right', 'bottom', 'left')}
    blocks = re.findall(r'<w:p\b(?:(?!<w:p\b).)*?</w:p>|<w:p\b[^>]*/>|<w:tbl\b.*?</w:tbl>', body_wo, re.S)
    pprs, rprs, rkey, opaque = [], [], {}, []
    out = []
    for blk in blocks:
        if blk.startswith('<w:tbl'):
            opaque.append(blk)
            out.append(f'<div class="opaque" contenteditable="false" data-o="{len(opaque)-1}">ตารางจากต้นฉบับ (แก้ใน Word)</div>')
            continue
        m = re.search(r'<w:pPr>.*?</w:pPr>', blk, re.S)
        ppr = m.group(0) if m else ''
        pprs.append(ppr)
        pi = len(pprs) - 1
        runs = re.findall(r'<w:r\b(?:(?!<w:r\b).)*?</w:r>', blk, re.S)
        spans = []
        first_r = None
        for r in runs:
            m = re.search(r'<w:rPr>.*?</w:rPr>', r, re.S)
            rpr = m.group(0) if m else ''
            d = parse_rpr(rpr)
            k = json.dumps(d, sort_keys=True)
            if k not in rkey:
                rkey[k] = len(rprs)
                rprs.append(d)
            ri = rkey[k]
            if first_r is None:
                first_r = ri
            text = ''
            for piece in re.findall(r'<w:t\b[^>]*>(.*?)</w:t>|<w:t\b[^>]*/>|(<w:br/>)|(<w:tab/>)', r, re.S):
                if piece[1]:
                    text += '\n'
                elif piece[2]:
                    text += '\t'
                else:
                    text += html.unescape(piece[0])
            if not text:
                continue
            st = [f'font-size:{int(d["sz"])/2}pt']
            if d['b']:
                st.append('font-weight:700')
            if d['i']:
                st.append('font-style:italic')
            if d['u']:
                st.append('text-decoration:underline')
            if d['hl']:
                st.append('background-color:#ffff00')
            t = html.escape(text).replace('\n', '<br>').replace('\t', '&emsp;')
            spans.append(f'<span data-r="{ri}" style="{";".join(st)}">{t}</span>')
        keep = ' data-keep="1"' if '<w:keepNext/>' in ppr else ''
        r0 = first_r if first_r is not None else 0
        inner = ''.join(spans) or '<br>'
        out.append(f'<p data-p="{pi}" data-r0="{r0}"{keep} style="{ppr_css(ppr)}">{inner}</p>')
    sp = 0
    try:
        st = z.read('word/styles.xml').decode('utf-8')
        dd = re.search(r'<w:rPrDefault>.*?</w:rPrDefault>', st, re.S)
        v = dd and re.search(r'<w:spacing w:val="(-?\d+)"', dd.group(0))
        sp = int(v.group(1)) / 20 if v else 0
    except KeyError:
        pass
    data = {
        'defaults': {'spacing_pt': sp},
        'ppr': pprs, 'rpr': rprs, 'opaque': opaque, 'sect': sect_xml, 'page': pg,
        'docx': base64.b64encode(open(path, 'rb').read()).decode(),
    }
    return '\n'.join(out), data


if __name__ == '__main__':
    h, d = convert(sys.argv[1])
    print(h[:2000])
    print({k: (len(v) if hasattr(v, '__len__') else v) for k, v in d.items()})
