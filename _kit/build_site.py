"""สร้างเว็บโครงการ (NN_web) จากชุดข้อมูลในโฟลเดอร์ projects/<slug>
ใช้:  python build_site.py projects/k1 <โฟลเดอร์โครงการ> <โฟลเดอร์ปลายทาง NN_web>
ต้องมี: pandoc (แปลง compare.md) · ไฟล์ TOR .docx ในโฟลเดอร์โครงการ
ผลลัพธ์: index.html (ภาพรวม) · flow.html · compare.html (ถ้าไม่ตั้ง no_compare) · tor.html (+ tor_tech.py ถ้ามี) · assets/ · files/
"""
import html, json, pathlib, re, shutil, subprocess, sys, importlib.util
from urllib.parse import quote

KIT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
from tor2html import convert

E = html.escape


def q(href):
    return quote(href, safe='/.:#?=&-_')


ICON = {
    'doc': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/></svg>',
    'arrow': '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>',
}

PAGES = [('index.html', 'ภาพรวม'), ('flow.html', 'Flow และหน้าเว็บ'), ('compare.html', 'เปรียบเทียบ TOR'), ('tor.html', 'TOR ฉบับจริง')]


def shell(cfg, page, title, body, extra_css=(), extra_js=(), head_extra='', body_attrs=''):
    pages = [x for x in PAGES if not (cfg.get('no_compare') and x[0] == 'compare.html')]
    nav = ''.join(f'<a href="{f}"{" aria-current=page" if f == page else ""}><span>{n}</span></a>' for f, n in pages)
    docs = [dict(d, href=q(d['href'])) for d in cfg['docs']]
    css = ''.join(f'<link rel="stylesheet" href="assets/css/{c}">' for c in ('site.css',) + tuple(extra_css))
    js = ''.join(f'<script src="assets/js/{j}"></script>' for j in extra_js)
    return f'''<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · {cfg["code"]}</title>{css}{head_extra}</head>
<body{body_attrs}><a class="skip" href="#main">ข้ามไปเนื้อหา</a>
<header class="top"><div class="wrap"><a class="brand" href="index.html"><span class="code">{cfg["code"]}</span><span><b>{E(cfg["name"])}</b><small>สมาคมฌาปนกิจสงเคราะห์ อสม. · TOR 11 โครงการ</small></span></a>
<nav class="nav" aria-label="หน้าในโครงการ">{nav}<button type="button" class="pdfbtn" data-open-docs>{ICON["doc"]}<span>เอกสาร PDF</span></button></nav></div></header>
<main id="main">{body}</main>
<footer class="foot"><div class="wrap"><span>{cfg["code"]} {E(cfg["name"])} · ปรับล่าสุด {cfg["updated"]}</span><span>ไฟล์ทั้งหมดอยู่ในเครื่องของสมาคม ไม่ต้องต่ออินเทอร์เน็ต</span></div></footer>
<script>window.SITE={{docs:{json.dumps(docs, ensure_ascii=False)}}};</script>
<script src="assets/js/site.js"></script>{js}
</body></html>'''


def head_block(crumb, h1, lead, meta=''):
    return (f'<div class="head"><div class="wrap"><div class="crumb">TOR 11 โครงการ › {crumb}</div><h1>{h1}</h1>'
            f'<p class="lead">{lead}</p>{meta}</div></div>')


def cost_chart(cfg):
    mx = max(c['value'] for c in cfg['cost'])
    rows = ''
    for c in cfg['cost']:
        w = c['value'] / mx * 78
        lab = f'<button type="button" class="linkish" data-pdf="{E(q(c["pdf"]))}" data-title="{E(c["label"])}">{E(c["label"])}</button>' if c.get('pdf') else f'<b>{E(c["label"])}</b>'
        rows += (f'<div class="crow{" ours" if c.get("ours") else ""}"><div class="clab">{lab}<small>{E(c["note"])}</small></div>'
                 f'<div class="cbar"><i style="width:{w:.1f}%"></i><span>{c["value"]:,}</span></div></div>')
    return rows


def page_index(cfg):
    f = ''.join(f'<div class="fd"><b>{a}</b><span>{E(b)}</span><small>{E(c)}</small></div>' for a, b, c in cfg['findings'])
    cards = [
        ('flow.html', 'Flow และหน้าเว็บ', cfg.get('flow_for', 'สำหรับทีมเทคนิคและผู้ตรวจสอบระบบ'), cfg['flow_card']),
        ('compare.html', 'เปรียบเทียบ TOR', 'สำหรับคณะกรรมการและผู้บริหาร', cfg.get('compare_card', '')),
        ('tor.html', 'TOR ฉบับจริง', 'สำหรับฝ่ายกฎหมายและเจ้าหน้าที่พัสดุ', cfg.get('tor_card', 'อ่าน TOR แบบหน้ากระดาษ Word แก้ข้อความ เน้นสีเหลือง แล้วส่งออกเป็นไฟล์ Word')),
    ]
    if cfg.get('no_compare'):
        cards = [c for c in cards if c[0] != 'compare.html']
    cc = ''.join(f'<a class="pcard" href="{h}"><small>{E(w)}</small><b>{E(t)}</b><span>{E(d)}</span><i>เปิดหน้า {ICON["arrow"]}</i></a>' for h, t, w, d in cards)
    meta = (f'<div class="meta"><span>วงเงิน <b>{cfg["budget"]}</b> {E(cfg["budget_note"])}</span><span>สถานะ <b>{E(cfg["status"])}</b></span>'
            f'<span>ปรับล่าสุด <b>{cfg["updated"]}</b></span></div>')
    body = head_block(cfg['code'], f'{cfg["code"]} {E(cfg["name"])}', E(cfg['summary']), meta)
    if cfg.get('cost'):
        ours = next(c for c in cfg['cost'] if c.get('ours'))['value']
        ref = cfg['cost'][cfg.get('cost_ref', 0)]['value']
        more = '' if cfg.get('no_compare') else ' <a href="compare.html#3-เปรียบเทียบราคาและสัดส่วนราคา">ดูรายละเอียดราคา</a>'
        left = (f'''<div class="card chart"><h2>ใช้งบ <span class="mk">{ours / ref * 100:.0f}%</span> ของ{E(cfg.get('cost_ref_label', 'ระบบตัวอย่างที่ใกล้เคียงที่สุด'))}</h2>
<p class="small">บาท ตามวงเงินที่ระบุใน TOR แต่ละฉบับ กดชื่อเพื่อเปิด PDF ต้นฉบับ</p>{cost_chart(cfg)}
<p class="small" style="margin-top:12px">{E(cfg['cost_note'])}{more}</p></div>''')
    else:
        kf = ''.join(f'<div><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in cfg['facts'])
        left = (f'<div class="card chart"><h2>{E(cfg.get("facts_title", "ข้อมูลโครงการ"))}</h2><div class="kfacts">{kf}</div>'
                f'<p class="small" style="margin-top:12px">{E(cfg.get("facts_note", ""))}</p></div>')
    body += f'''<section class="band"><div class="wrap"><div class="hero2">
{left}
<div class="finds">{f}</div></div></div></section>
<section class="band white"><div class="wrap"><h2>อ่าน {len(cards)} หน้านี้ตามบทบาทของคุณ</h2><p class="lead">ทุกหน้าใช้ข้อมูลชุดเดียวกัน เปิดบนมือถือหรือคอมพิวเตอร์ได้</p><div class="grid3">{cc}</div></div></section>
<section class="band"><div class="wrap"><h2>เอกสารอ้างอิง</h2><p class="lead">เปิดดู PDF ในหน้านี้ หรือเปิดในแท็บใหม่ ไฟล์ Word ดาวน์โหลดได้</p><div class="docs" data-docs-list></div></div></section>'''
    return shell(cfg, 'index.html', 'ภาพรวม', body, extra_css=('pages.css',))


def page_flow(cfg, proj):
    spec = importlib.util.spec_from_file_location('flow_build', proj / 'flow_build.py')
    sys.path.insert(0, str(proj))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    frag, side, js = m.fragment()
    vof = getattr(m, 'VIEW_OF', {})
    toc = ''.join(f'<a href="#{a}"' + (f' data-view="{vof[a]}"' if a in vof else '') + f'>{b}</a>' for a, b in m.TOC)
    body = head_block(f'{cfg["code"]} › Flow และหน้าเว็บ', f'Flow การทำงานและหน้าเว็บของ {cfg["code"]}',
                      E(cfg.get('flow_lead', f'อธิบายทั้งด้านการทำงานและด้านเทคนิค โดยยึดผังหลัก vhv-master-flow: ทุกคำขอจากช่องทางผู้ใช้และ AI ผ่าน ก-10 และ ก-7 ก่อนถึง {cfg["code"]}')),
                      f'<nav class="pagetoc" aria-label="ส่วนในหน้านี้">{toc}</nav>')
    return shell(cfg, 'flow.html', 'Flow และหน้าเว็บ', body + frag + js, extra_css=('pages.css', 'flow.css'))


def page_compare(cfg, proj):
    md = (proj / 'compare.md').read_text(encoding='utf-8')
    md = re.sub(r'^Nov 30, 2026 · @\w+\s*$', '', md, flags=re.M)
    h = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html5', '--section-divs', '--wrap=none'], input=md, capture_output=True, text=True, check=True).stdout
    h = re.sub(r'<h1[^>]*>.*?</h1>', '', h, count=1, flags=re.S)
    imgs = iter(cfg['compare_images'])

    def img(m):
        n = next(imgs, None)
        alt = html.unescape(m.group(1))
        return f'<figure class="sheet"><img src="assets/img/{n}.webp" alt="{E(alt)}" loading="lazy" width="1600"></figure>' if n else ''
    h = re.sub(r'<p>&amp;#91;image: (.*?)\\?\]</p>', img, h)
    h = re.sub(r'<p>&#91;image: (.*?)\\?\]</p>', img, h)
    h = re.sub(r'<p>\[image: (.*?)\\?\]</p>', img, h)
    # figure captions: italic paragraph right after figure
    h = re.sub(r'(</figure>)\s*<p><em>(.*?)</em></p>', lambda m: m.group(1)[:-9] + f'<figcaption>{m.group(2)}</figcaption></figure>', h)
    # embedded linkage widget -> master-flow position diagram
    sys.path.insert(0, str(proj))
    from diagrams import d_position
    h = re.sub(r'<p>(?:&amp;#91;|&#91;|\[)embedded content:.*?</p>',
               '<figure class="sheet"><div class="scroll">' + d_position() + '</div><figcaption>' + E(cfg.get('pos_caption', 'ผังการเชื่อมโยงของ ' + cfg['code'] + ' ตามผังหลัก: ช่องทางผู้ใช้และ AI ผ่าน ก-10 และ ก-7 ก่อนถึง ' + cfg['code'])) + '</figcaption></figure>', h)
    # tables
    h = h.replace('<table>', '<div class="tbl wide"><table>').replace('</table>', '</table></div>')
    # verdict tags
    def verdict(t):
        k = ('good' if t.startswith('ดีกว่า') or t.startswith('เหมาะกับ') else 'cut' if 'ตั้งใจ' in t else
             'less' if t.startswith('น้อยกว่า') else 'same' if t.startswith(('เท่ากัน', 'ใกล้เคียง')) else None)
        return f'<td><span class="tag {k}">{t}</span></td>' if k else None
    VERD = r'((?:ดีกว่า|น้อยกว่า|เท่ากัน|ใกล้เคียง|ตั้งใจตัดออก|เหมาะกับสมาคม)[^<]{0,40})'
    h = re.sub(r'<td><strong>' + VERD + r'</strong>([^<]{0,40})</td>', lambda m: verdict(m.group(1) + m.group(2)) or m.group(0), h)
    h = re.sub(r'<td>' + VERD + r'</td>', lambda m: verdict(m.group(1)) or m.group(0), h)
    # link PDF-1 / PDF-2 names in the source table
    for code, href in cfg['pdf_codes'].items():
        h = h.replace(f'<td>{code}</td>', f'<td><button type="button" class="linkish" data-pdf="{E(q(href))}" data-title="{code}">{code} เปิด PDF</button></td>', 1)
    # numbers right-aligned
    h = re.sub(r'<td>([\d,]{5,}(?: \([^)]*\))?)</td>', r'<td class="num">\1</td>', h)
    heads = re.findall(r'<section id="([^"]+)" class="level2">\s*<h2>(.*?)</h2>', h)
    side = '<b>ในหน้านี้</b>' + ''.join(f'<a href="#{i}">{re.sub("<.*?>", "", t)}</a>' for i, t in heads)
    links = ''.join(f'<span><button type="button" class="linkish" data-pdf="{E(q(c["pdf"]))}" data-title="{E(c["label"])}">{E(c["label"])}</button></span>' for c in cfg['cost'] if c.get('pdf'))
    meta = f'<div class="meta"><span>เทียบกับ</span>{links}<span>ที่มา: {E(cfg.get("compare_source", "รายงานเปรียบเทียบ ฉบับแก้ล่าสุด"))}</span></div>'
    body = head_block(f'{cfg["code"]} › เปรียบเทียบ TOR', f'{cfg["code"]} {E(cfg["name"].split(" (")[0])}: เปรียบเทียบ TOR ตัวอย่างกับ TOR ของสมาคม',
                      E(cfg['compare_lead']), meta)
    body += f'<div class="wrap"><div class="withside" style="padding:28px 0 48px"><nav class="side" aria-label="ส่วนในหน้านี้">{side}</nav><article class="prose">{h}</article></div></div>'
    return shell(cfg, 'compare.html', 'เปรียบเทียบ TOR', body, extra_css=('pages.css',))


def page_tor(cfg, docx_path, proj=None):
    paras, data = convert(str(docx_path))
    data_js = 'window.TOR=' + json.dumps(data, ensure_ascii=False) + ';'
    tools = '''<div class="ttools noprint"><div class="wrap">
<div class="grp"><button class="btn" id="bEdit" type="button" aria-pressed="false"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16v4z"/></svg><span>เปิดแก้ไข</span></button></div><span class="sep"></span>
<div class="grp"><button class="btn" id="bHl" type="button" data-keepsel title="เน้นสีเหลือง"><i class="sw"></i><span class="l">เน้นสีเหลือง</span></button>
<button class="btn" id="bUnhl" type="button" data-keepsel title="ล้างสีเน้น"><span>ล้างสี</span></button>
<button class="btn" id="bBold" type="button" data-keepsel title="ตัวหนา"><b>ตัวหนา</b></button>
<button class="btn" id="bUndo" type="button" title="เลิกทำ (Ctrl+Z)"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/></svg><span class="l">เลิกทำ</span></button>
<button class="btn" id="bRedo" type="button" title="ทำซ้ำ (Ctrl+Y)"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m15 14 5-5-5-5"/><path d="M20 9H9a5 5 0 0 0 0 10h3"/></svg><span class="l">ทำซ้ำ</span></button></div><span class="sep"></span>
<div class="grp"><button class="btn" type="button" data-mode="paper">หน้ากระดาษ</button><button class="btn" type="button" data-mode="fit">พอดีจอ</button></div><span class="sep"></span>
<div class="grp"><button class="btn pri" id="bExport" type="button"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v12m0 0 5-5m-5 5-5-5M4 21h16"/></svg><span>ส่งออก Word</span></button>
<label class="chk"><input type="checkbox" id="tkeephl" checked>รวมสีเน้นในไฟล์</label>
<button class="btn" id="bPrint" type="button"><span>พิมพ์</span></button><button class="btn" id="bReset" type="button"><span>กลับต้นฉบับ</span></button></div>
<div class="tstat"><span id="tpages">0</span> หน้า · <span id="tstatus">ต้นฉบับ</span></div></div></div>'''
    howto = ('<div class="howto"><div><b>1 อ่าน</b>เลื่อนอ่านแบบหน้ากระดาษ หรือกด "พอดีจอ" บนมือถือ</div><div><b>2 แก้ไข</b>กด "เปิดแก้ไข" แล้วพิมพ์ในหน้ากระดาษได้เลย</div>'
             '<div><b>3 เน้นสี</b>เลือกข้อความแล้วกด "เน้นสีเหลือง" รายการจะขึ้นที่แถบซ้าย</div><div><b>4 ส่งออก</b>กด "ส่งออก Word" ได้ไฟล์ .docx ฟอนต์และหน้ากระดาษเดิม</div></div>')
    techlink = ' · <a href="#tech">ดูรายละเอียดทางเทคนิคท้ายหน้า</a>' if proj is not None and (proj / 'tor_tech.py').exists() else ''
    meta = (f'<div class="meta"><span>จากไฟล์ <b>{E(cfg["tor_docx"])}</b>{techlink}</span><span>ปรับล่าสุด <b>{cfg["updated"]}</b></span>'
            f'<span><button type="button" class="linkish" data-pdf="{E(cfg["tor_pdf"])}" data-title="TOR {cfg["code"]} ฉบับ PDF">เปิด PDF</button> · <a href="{E(q("../" + cfg["tor_docx"]))}" download>ดาวน์โหลด Word ต้นฉบับ</a></span></div>'
            '<div class="draftbar" id="draftbar" hidden role="status"><span>มีฉบับร่างที่แก้ไว้ในเบราว์เซอร์นี้เมื่อ <b id="draftwhen"></b></span><button class="btn pri" id="dUse" type="button">เปิดฉบับร่าง</button><button class="btn" id="dSkip" type="button">ใช้ต้นฉบับ</button></div>'
            '<div class="confirm" id="confirm" hidden role="alertdialog"><span>ล้างการแก้ไขและฉบับร่างทั้งหมด แล้วกลับไปใช้ต้นฉบับ?</span><button class="btn pri" id="cYes" type="button">ล้างและใช้ต้นฉบับ</button><button class="btn" id="cNo" type="button">ยกเลิก</button></div>' + howto)
    body = head_block(f'{cfg["code"]} › TOR ฉบับจริง', f'TOR ฉบับจริง {cfg["code"]}',
                      'แสดงจากไฟล์ Word จริงด้วยฟอนต์ TH SarabunPSK 16 และขนาดหน้า A4 ตามต้นฉบับ แก้ข้อความ เน้นสีเหลือง และส่งออกกลับเป็นไฟล์ Word ได้ การแก้ในหน้านี้ไม่แก้ไฟล์ต้นฉบับ', meta)
    body += tools
    body += f'''<div class="wrap"><div class="tlayout"><details class="tside" id="tside" open><summary>สารบัญ · ค้นหา · ข้อความที่เน้น <span class="cnt" id="tmarkn">0</span></summary><div class="in">
<h4>ค้นหาใน TOR</h4><input type="search" id="tsearch" placeholder="เช่น OCR, ค่าปรับ, 6.2.9" aria-label="ค้นหาใน TOR"><div id="tresults"></div>
<h4>ข้อความที่เน้นสีเหลือง</h4><div id="tmarks"></div><h4>สารบัญ</h4><nav id="ttoc"></nav></div></details>
<div class="paperwrap"><div id="doc" lang="th" spellcheck="false" aria-label="TOR ฉบับจริง"></div></div></div></div>
<div id="src" hidden>{paras}</div><div class="tflash" id="tflash" hidden role="status"></div>'''
    if proj is not None and (proj / 'tor_tech.py').exists():
        spec = importlib.util.spec_from_file_location('tor_tech', proj / 'tor_tech.py')
        sys.path.insert(0, str(proj))
        tm = importlib.util.module_from_spec(spec); spec.loader.exec_module(tm)
        body += tm.fragment()
    attrs = f' data-project="{cfg["slug"]}" data-torname="{E(cfg["tor_name"])}"'
    return shell(cfg, 'tor.html', 'TOR ฉบับจริง', body, extra_css=('pages.css', 'tor.css'),
                 extra_js=('vendor/jszip.min.js', 'tor-data.js', 'tor-editor.js'), body_attrs=attrs), data_js


def build(proj, project_dir, out):
    proj = pathlib.Path(proj).resolve(); project_dir = pathlib.Path(project_dir); out = pathlib.Path(out)
    cfg = json.loads((proj / 'project.json').read_text(encoding='utf-8'))
    if out.exists():
        for p in ('assets',):
            shutil.rmtree(out / p, ignore_errors=True)
    shutil.copytree(KIT / 'template' / 'assets', out / 'assets', dirs_exist_ok=True)
    (out / 'files').mkdir(parents=True, exist_ok=True)
    for f in ('flow.css',):
        if (proj / f).exists():
            shutil.copy(proj / f, out / 'assets' / 'css' / f)
    if (proj / 'img').exists():
        shutil.copytree(proj / 'img', out / 'assets' / 'img', dirs_exist_ok=True)
    (out / 'index.html').write_text(page_index(cfg), encoding='utf-8')
    (out / 'flow.html').write_text(page_flow(cfg, proj), encoding='utf-8')
    if cfg.get('no_compare'):
        (out / 'compare.html').unlink(missing_ok=True)
    else:
        (out / 'compare.html').write_text(page_compare(cfg, proj), encoding='utf-8')
    tor_html, data_js = page_tor(cfg, project_dir / cfg['tor_docx'], proj)
    (out / 'tor.html').write_text(tor_html, encoding='utf-8')
    (out / 'assets' / 'js' / 'tor-data.js').write_text(data_js, encoding='utf-8')
    print('built', out)


if __name__ == '__main__':
    build(*sys.argv[1:4])
