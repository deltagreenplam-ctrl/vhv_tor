import pathlib, html
from diagrams import ALL
from screens import S, ORDER, MENU, ACTIVE

D = {k: f() for k, f in ALL.items()}
E = html.escape


def fig(k, cap):
    return f'<figure class="sheet" id="fig-{k}"><div class="scroll">{D[k]}</div><figcaption>{cap}</figcaption></figure>'


ROUTES = [
    ('เจ้าหน้าที่สมาคม ใช้เว็บ ก-1', 'ล็อกอิน ก-5 → เว็บ ก-1 (เครือข่ายภายใน)', 'ทุกหน้าจอ', 'หน้าจอหลังบ้านของ ก-1 เอง'),
    ('ก-8 ยื่นเอกสาร / อนุมัติ', 'ก-8 → ก-10 → ก-7 → ก-1', 'POST /documents · /submit · /actions', 'ธุรกรรม ไม่ผ่าน AI'),
    ('ก-8 ขอวิเคราะห์ / ค้นเรื่อง', 'ก-8 → ก-3 → ก-10 → ก-7 → ก-1', 'GET /search', 'AI ได้เฉพาะผลตามสิทธิ์'),
    ('ก-9 ผู้บริหารขอรายงาน', 'ก-9 → ก-3 → ก-10 → ก-7 → ก-1', 'GET /search · /reports', 'ก-9 ไม่เรียก ก-1 ตรง'),
    ('ก-4 Call Center ถามสถานะ', 'ก-4 → ก-3 → ก-10 → ก-7 → ก-1', 'GET /documents/{no}/status · /trail', 'ถามตอบทั่วไปตอบที่ ก-4 ได้เลย'),
    ('ขอข้อมูลลึก (เนื้อหาเอกสารลับ)', '… → ก-3 → ก-5 → ก-10 → ก-7 → ก-1', 'GET /documents/{no}', 'สิทธิ์ชั่วคราว บันทึกทุกครั้ง'),
    ('ก-5 สร้างเอกสารลงทะเบียน (LNR)', 'ก-5 → ก-7 → ก-1', 'POST /documents', 'บริการต่อบริการผ่าน API กลาง'),
    ('ก-1 เรียกใช้บริการอื่น', 'ก-1 → ก-10 (ไฟล์) · ก-7 (ทะเบียน) · ก-2 (ลงนาม)', 'Files / Member / Sign API', 'ขาออกเฉพาะปลายทางที่อนุญาต'),
    ('ก-1 แจ้งความเปลี่ยนแปลง', 'ก-1 → ก-6 และระบบที่สมัคร · ก-8 ส่งลิงก์', 'webhook HMAC', 'ไม่มีข้อมูลส่วนบุคคลในข้อความ'),
]

MECH = [
    ('เลขที่ไม่ซ้ำ', '6.2.4 · ทดสอบ 2', ['ล็อกแถวชุดเลข (SELECT … FOR UPDATE)', 'ปีเปลี่ยน → เริ่มนับใหม่', 'เลข +1', 'บันทึกเอกสารใน transaction เดียวกัน'],
     'รูปแบบ สอสม.{TYPE}-{ปี พ.ศ.}-{6 หลัก} · เลขที่ยกเลิกไม่นำกลับมาใช้ · ทดสอบยิงขอเลขพร้อมกัน 500 ครั้งต้องไม่ซ้ำ'),
    ('ตรวจ 5 ขั้น', '6.2.6 · ทดสอบ 4', ['ตรวจตามกฎของแม่แบบ (JSON Schema)', 'ไฟล์ซ้ำ (SHA-256)', 'เรื่องซ้ำ: สมาชิก + ประเภท ใน [30] วัน', 'เทียบชื่อ เลขบัตร สถานะกับ ก-7', 'ไม่ผ่าน → สถานะ review เข้าคิวตรวจ'],
     'เลขบัตร 13 หลักตรวจ checksum · วันที่ใช้ พ.ศ.'),
    ('OCR ในเครื่อง', '6.2.5 (3) · ทดสอบ 3, 9', ['รับ file_id จาก ก-10', 'เข้าคิว OCR worker', 'OpenThai 2.1 อ่านเป็น Markdown', 'สร้าง PDF ที่ค้นข้อความได้', 'ส่งข้อความเข้าดัชนีค้นหา + เสนอค่าช่วยกรอก'],
     'interface เดียว ocr(file) → {text, pages, searchable_pdf} เปลี่ยนโมเดลได้ไม่แก้โปรแกรม · ค่าที่เสนอต้องให้ผู้ใช้ยืนยัน · บน CPU ล้วนราว 2–3 นาทีต่อหน้า ควรมี GPU'),
    ('เส้นทางอนุมัติ', '6.2.7 · ทดสอบ 5', ['ขั้นตามลำดับหรือพร้อมกัน', 'SLA ต่อขั้น: เหลือง 80% แดงเมื่อเกิน', 'อนุมัติ ส่งกลับ ส่งต่อ ดึงกลับ ยกเลิก', 'ขั้นสุดท้ายเรียก ก-2 ลงนาม', 'ได้ไฟล์ลงนาม → เก็บ ก-10 → ล็อก'],
     'ผู้ปฏิบัติแทนบันทึกช่อง acting_for · โน้ตแยกสาธารณะ / ส่วนตัว · บันทึกว่าใครเปิดอ่าน'),
    ('event ให้ระบบอื่น', '6.2.9 (2) · ทดสอบ 6', ['สถานะเปลี่ยน → สร้าง event', 'เข้าคิว webhook worker', 'POST พร้อม X-Signature HMAC-SHA256', 'ไม่สำเร็จ ลองใหม่ 1 น. / 5 น. / 30 น. / 2 ชม.'],
     'document.created · submitted · approved · returned · cancelled · ocr.completed'),
    ('ประวัติแก้ไม่ได้', '6.2.10 · ทดสอบ 8', ['ทุกคำขอบันทึกผู้ใช้ ระบบ ช่องทาง session IP', 'hash = sha256(prev_hash + แถว)', 'เขียนเพิ่มอย่างเดียว', 'งานตรวจทั้งสายทุกคืน'],
     'ช่องทาง: web · line · callcenter · api · ai'),
    ('AI อ่านเอกสาร', '6.2.9 (6) เสนอเพิ่ม', ['ก-3 ใช้บัญชีบริการอ่านอย่างเดียว', 'มาทาง ก-10 → ก-7 เท่านั้น', 'X-On-Behalf-Of = สิทธิ์ผู้ถาม', 'ปิดข้อมูลส่วนบุคคลก่อนส่ง', 'ข้อมูลลึกต้องผ่าน ก-5'],
     'จำกัดจำนวนคำขอ · บันทึกช่องทาง ai ทุกครั้ง · AI อนุมัติหรือลงนามแทนคนไม่ได้'),
]

API = [
    ('GET', '/doc-types · /templates/{id}', 'เว็บ ก-1, ระบบอื่นผ่าน ก-7', 'สร้างเอกสาร, ตั้งค่า'),
    ('POST', '/numbers/{doc_type} · /reserve', 'ก-7 แทนระบบที่ต้องขอเลข', 'ชุดเลขที่'),
    ('POST', '/documents', 'ก-8 → ก-10 → ก-7 · ก-5 → ก-7', 'สร้างเอกสาร'),
    ('POST', '/documents/{no}/submit · /actions', 'เว็บ ก-1 · ก-8 → ก-10 → ก-7', 'รายละเอียด, งานรออนุมัติ'),
    ('GET', '/documents/{no} · /status · /trail', 'ก-3/ก-4/ก-9 ผ่าน ก-10 → ก-7 · ก-6', 'รายละเอียด, ติดตาม, ประวัติ'),
    ('POST/GET', '/ocr · /ocr/{job}', 'ภายใน ก-1 · ระบบอื่นผ่าน ก-7', 'งาน OCR'),
    ('GET', '/search', 'ก-3 ผ่าน ก-10 → ก-7 · เว็บ ก-1', 'ค้นหา'),
    ('POST', '/webhooks', 'ก-6 และระบบที่สมัครรับ', 'ระบบเชื่อมต่อ'),
    ('GET', '/documents?assignee= · ?status= · /reports/summary', 'เว็บ ก-1 · ก-9 ผ่าน ก-3', 'หน้าหลัก, คิวตรวจ, รายงาน (เสนอเพิ่ม)'),
]

TESTS = [('1', 'ผู้ใช้สร้างประเภทและแม่แบบใหม่เองแล้วได้ PDF', 'ประเภทเอกสาร, แม่แบบ'),
         ('2', 'ขอเลขพร้อมกัน 500 ครั้งไม่ซ้ำ เลขยกเลิกไม่ใช้ซ้ำ', 'ชุดเลขที่'),
         ('3', 'แนบภาพ/PDF → OCR → ค้นจากข้อความได้', 'สร้างเอกสาร, ค้นหา, งาน OCR'),
         ('4', 'เอกสารซ้ำ/ไม่ตรง ก-7 → เข้าคิวตรวจ', 'สร้างเอกสาร, คิวตรวจ'),
         ('5', 'อนุมัติหลายขั้น ส่งกลับ ดึงกลับ ผู้ปฏิบัติแทน', 'งานรออนุมัติ, เส้นทางอนุมัติ'),
         ('6', 'ระบบอื่นสร้าง/ขอเลข/อ่านสถานะ และได้ event', 'ระบบเชื่อมต่อ, ติดตามจากลิงก์'),
         ('7', 'ไม่มีสิทธิ์ → เปิดหรือค้นไม่ได้', 'ค้นหา, ผู้ใช้และสิทธิ์'),
         ('8', 'แก้ประวัติตรงในฐานข้อมูล → ตรวจพบ', 'ประวัติการใช้งาน'),
         ('9', 'จับ traffic ทุกส่วนรวม OCR → ไม่มีข้อมูลออก', 'งาน OCR'),
         ('10', 'สำรองแล้วกู้คืนได้ครบ', 'อยู่ใน ก-11')]


def screen_html(s):
    if not s['frame']:
        return f'<div class="mock"><div class="bare">{s["body"]}</div></div>'
    act = ACTIVE.get(s['id'], s['id'])
    menu = ''.join(f'<span class="mg">{n}</span>' if k == '-' else f'<span class="{"on" if k == act else ""}">{n}</span>' for k, n in MENU)
    return (f'<div class="mock"><div class="app"><div class="ab"><b>ก-1 ระบบเอกสารดิจิทัล</b><span>ค้นหาเลขที่หรือข้อความ…</span><i>สมศรี · เจ้าหน้าที่</i></div>'
            f'<div class="ap"><nav class="mside">{menu}</nav><div class="main"><h4>{s["name"]}</h4>{s["body"]}</div></div></div></div>')


groups = {}
for k in ORDER:
    s = next(x for x in S if x['id'] == k)
    groups.setdefault(s['group'], []).append(s)
picker = ''.join(f'<div class="pg"><b>{g}</b>' + ''.join(
    f'<button type="button" data-s="{s["id"]}" id="b-{s["id"]}">{s["name"]}</button>' for s in L) + '</div>' for g, L in groups.items())
panels = ''
for i, k in enumerate(ORDER):
    s = next(x for x in S if x['id'] == k)
    panels += (f'<article class="scr" id="s-{k}"{" hidden" if i else ""}><div class="shot">{screen_html(s)}</div><aside class="spec">'
               f'<h3>{s["name"]}</h3><p>{s["purpose"]}</p><dl><dt>ผู้ใช้</dt><dd>{s["who"]}</dd><dt>TOR</dt><dd>ข้อ {s["tor"]}</dd>'
               f'<dt>API</dt><dd><code>{E(s["api"])}</code></dd><dt>ทดสอบ</dt><dd>กรณี {s["test"]}</dd></dl>'
               f'<div><b>ทำอะไรได้</b><ul>' + ''.join(f'<li>{f}</li>' for f in s['funcs']) + '</ul></div></aside></article>')

route_rows = ''.join(f'<tr><td>{a}</td><td class="rt">{b}</td><td><code>{E(c)}</code></td><td>{d}</td></tr>' for a, b, c, d in ROUTES)
mech = ''.join(f'<div class="mc"><div class="mch"><h3>{a}</h3><small>{b}</small></div><ol>' + ''.join(f'<li>{x}</li>' for x in steps) + f'</ol><p>{note}</p></div>' for a, b, steps, note in MECH)
api_rows = ''.join(f'<tr><td><code>{m}</code></td><td><code>{E(p)}</code></td><td>{w}</td><td>{sc}</td></tr>' for m, p, w, sc in API)
test_rows = ''.join(f'<tr><td class="n">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in TESTS)



def sec(id, title, lead, inner, white=False):
    return (f'<section class="band{" white" if white else ""}" id="{id}"><div class="wrap"><h2>{title}</h2>'
            f'<p class="lead">{lead}</p>{inner}</div></section>')


TOC = [('role', 'ตำแหน่งในผังหลัก'), ('life', 'วงจรเอกสาร'), ('seq', 'ลำดับการทำงาน'), ('tech', 'ด้านเทคนิค'),
       ('screens', 'หน้าเว็บ 18 หน้า'), ('api', 'API และการทดสอบ'), ('fix', 'การปรับเอกสารให้ตรงผังหลัก')]

FIX = [
    ('ระบบอื่นเรียก ก-1 ตรง', 'ไฟล์ .md ข้อ 1.1 และข้อ 6 · TOR ข้อ 6.2.9 (1) และ (6)(ก)', 'ทุกคำขอจากช่องทางผู้ใช้และ AI ผ่าน ก-10 แล้วจึงเข้า API กลางของ ก-7'),
    ('ก-4 และ ก-9 ต้องผ่าน ก-3', 'TOR ข้อ 6.2.9 (6)(ข)', 'event จาก ก-1 ไม่ส่งตรงถึงสองระบบนี้'),
    ('GPU สำหรับ OCR', 'ไฟล์ .md ข้อ 0 และ 3.1 · TOR ข้อ 6.5.2', 'หน่วยความจำ GPU ไม่น้อยกว่า [8] GB รอผู้ดูแลเครื่อง ก-7 ยืนยัน'),
    ('API ที่หน้าจอต้องใช้', 'ไฟล์ .md ข้อ 6 · TOR ข้อ 6.2.9 (1)', 'เพิ่มรายการงานของฉัน คิวตรวจ และรายงานสรุป'),
]


def fragment():
    opts = ''.join(f'<optgroup label="{g}">' + ''.join(f'<option value="{x["id"]}">{x["name"]}</option>' for x in L) + '</optgroup>' for g, L in groups.items())
    parts = []
    parts.append(sec('role', 'ก-1 เป็นงานบริการหลังศูนย์กลางข้อมูล ระบบอื่นไม่เรียก ก-1 ตรง',
                     'ตามผังหลัก ช่องทางผู้ใช้ส่งเรื่องเข้า ก-10 ก่อน ก-10 ส่งต่อเฉพาะคำขอที่ผ่านไปยัง API กลางของ ก-7 แล้ว ก-7 จึงเรียก ก-1 ฝั่งขาออก ก-1 เรียกใช้ ก-10 (เก็บไฟล์) ก-7 (ทะเบียนสมาชิก) และ ก-2 (ลงนาม) และแจ้ง ก-6 ทุกครั้งที่สถานะเปลี่ยน',
                     fig('pos', 'ภาพ 1 ตำแหน่งของ ก-1 ในผังหลัก เส้นแดงคือเส้นทางข้อมูลลึกที่ต้องยืนยันตัวตนกับ ก-5 ก่อน') +
                     f'<h3>เส้นทางของผู้เรียกแต่ละราย</h3><div class="tbl wide"><table><thead><tr><th>ผู้เรียก</th><th>เส้นทางตามผังหลัก</th><th>API ของ ก-1</th><th>หมายเหตุ</th></tr></thead><tbody>{route_rows}</tbody></table></div>'
                     '<p class="note">เว็บของ ก-1 เป็นหน้าจอหลังบ้านสำหรับเจ้าหน้าที่ในเครือข่ายสมาคม ล็อกอินผ่าน ก-5 ผังหลักไม่ได้กำหนดเส้นทางนี้ไว้ จึงเป็นข้อตีความที่ต้องยืนยัน</p>', True))
    parts.append(sec('life', 'เอกสารหนึ่งฉบับผ่าน 9 ขั้น ตั้งแต่เลือกแม่แบบจนล็อกหลังลงนาม',
                     'ผู้ยื่นทำงานแค่ 2 ขั้นแรก ระบบอ่านไฟล์ ตรวจ และออกเลขให้เอง คนจะเข้ามาอีกครั้งเฉพาะเมื่อตรวจไม่ผ่าน (คิวตรวจ) หรือเมื่อถึงขั้นอนุมัติ',
                     fig('life', 'ภาพ 2 วงจรเอกสารแยกตามผู้รับผิดชอบ (บนมือถือเลื่อนดูด้านข้าง)') + fig('state', 'ภาพ 3 สถานะของเอกสาร 7 สถานะ ตรงกับช่อง status ในตาราง document')))
    parts.append(sec('seq', 'สองเส้นทางที่ใช้บ่อยที่สุด: ยื่นเอกสารผ่าน LINE และให้ AI ค้นเอกสาร',
                     'ทั้งสองเส้นทางเข้า ก-1 ผ่าน ก-10 และ ก-7 เสมอ ฝั่ง AI ได้เฉพาะผลค้นที่ปิดข้อมูลส่วนบุคคลแล้ว ถ้าต้องอ่านเนื้อหาเต็มต้องยืนยันตัวตนกับ ก-5 ก่อน (กรอบแดง)',
                     fig('sub', 'ภาพ 4 เจ้าหน้าที่ยื่นคำขอผ่าน ก-8 จนได้เลขที่เอกสารและลิงก์ติดตาม') + fig('ai', 'ภาพ 5 ผู้บริหารขอสรุปผ่าน ก-9 โดย ก-3 ค้นเอกสารด้วยสิทธิ์ของผู้ถาม'), True))
    parts.append(sec('tech', 'ด้านเทคนิค: API เดียว ฐานข้อมูลเดียว งานหนักทำผ่านคิว',
                     'คำขอทุกช่องทางเข้า Document API ซึ่งตรวจสิทธิ์และบันทึกช่องทาง งานที่ใช้เวลานาน (OCR, สร้าง PDF, ส่ง event) เข้าคิวให้ worker ทำ ทุกส่วนอยู่บนเครื่องแม่ข่ายของสมาคม และไฟร์วอลล์ปิดขาออกทั้งหมด',
                     fig('tech', 'ภาพ 6 ส่วนประกอบของ ก-1 ชื่อซอฟต์แวร์ใส่ได้ในหน้านี้เท่านั้น TOR เขียนเป็นคุณสมบัติ') + f'<h3>กลไกสำคัญ 7 อย่าง</h3><div class="mechs">{mech}</div>'))
    parts.append(sec('screens', 'หน้าเว็บของ ก-1 มี 18 หน้า แบ่งตามผู้ใช้ 3 กลุ่ม',
                     'เลือกหน้าเพื่อดูภาพจำลองหน้าจอ พร้อมหน้าที่ของหน้านั้น ข้อใน TOR API ที่เรียก และกรณีทดสอบที่ใช้ตรวจรับ',
                     f'<label class="pick-m"><span>เลือกหน้าจอ</span><select id="pickm">{opts}</select></label><div class="viewer"><div class="picker">{picker}</div><div class="panels">{panels}</div></div><p class="small">ข้อมูลในภาพจำลองเป็นตัวอย่างสมมติ เลขบัตรและเลขสมาชิกถูกปิดบางส่วน</p>', True))
    dm = ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in (
        ('doc_type', 'ประเภท ชั้นความลับ อายุจัดเก็บ ไฟล์บังคับ เส้นทาง'), ('template', 'form_schema · layout_html · รุ่น'),
        ('number_series / number_reservation', 'รูปแบบ ปี เลขล่าสุด · จอง ใช้ ยกเลิก'), ('document', 'doc_no · status · secrecy · member_ref · file_ids'),
        ('ocr_job', 'file_id · สถานะ · ข้อความ · PDF ค้นได้'), ('workflow / wf_instance', 'ขั้น serial/parallel · SLA · acting_for'),
        ('note / read_log', 'โน้ตสาธารณะ/ส่วนตัว · ใครเปิดอ่าน'), ('dup_check', 'SHA-256 · ผลตรวจซ้ำ'),
        ('webhook_sub', 'ระบบ · URL · event · secret'), ('audit_log', 'channel · session · prev_hash · hash')))
    parts.append(sec('api', 'API ของ ก-1 กับผู้เรียกตามผังหลัก',
                     'ฐาน <code>/api/v1</code> ใช้ token ของบัญชีบริการ และส่งตัวผู้ใช้จริงใน <code>X-On-Behalf-Of</code> เอกสาร OpenAPI ส่งมอบในงวด 1 ให้ระบบอื่นใช้อ้างอิง',
                     f'<div class="tbl wide"><table><thead><tr><th>Method</th><th>Path</th><th>ผู้เรียก (ตามผังหลัก)</th><th>ใช้ในหน้า</th></tr></thead><tbody>{api_rows}</tbody></table></div>'
                     f'<h3>กรณีทดสอบตรวจรับ (TOR 6.6.2) กับหน้าที่ใช้ทดสอบ</h3><div class="tbl"><table><thead><tr><th class="num">#</th><th>กรณี</th><th>หน้าจอที่เกี่ยวข้อง</th></tr></thead><tbody>{test_rows.replace("class=\"n\"", "class=\"num\"")}</tbody></table></div>'
                     f'<h3>ตารางข้อมูลหลัก</h3><div class="dm">{dm}</div>'))
    fx = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td><span class="tag good">แก้แล้ว 1 ธ.ค. 2569</span></td></tr>' for a, b, c in FIX)
    parts.append(sec('fix', 'แก้ไฟล์ .md และ TOR ให้ตรงผังหลักครบ 4 จุดแล้ว',
                     'ฉบับก่อนแก้เก็บไว้ในโฟลเดอร์ "สำรองก่อนแก้_2569-12-01" ข้อความที่แก้ในหน้า TOR ฉบับจริงตรงกับไฟล์ Word ล่าสุดแล้ว',
                     f'<div class="tbl wide"><table><thead><tr><th>ประเด็น</th><th>แก้ที่</th><th>สาระ</th><th>สถานะ</th></tr></thead><tbody>{fx}</tbody></table></div>', True))
    side = '<b>ในหน้านี้</b>' + ''.join(f'<a href="#{a}">{b}</a>' for a, b in TOC)
    js = """<script>{const btns=[...document.querySelectorAll('.picker button')];const show=id=>{for(const a of document.querySelectorAll('.scr'))a.hidden=a.id!=='s-'+id;for(const b of btns)b.setAttribute('aria-pressed',b.dataset.s===id)};const sel=document.getElementById('pickm');for(const b of btns)b.addEventListener('click',()=>{show(b.dataset.s);sel.value=b.dataset.s});sel.addEventListener('change',()=>show(sel.value));show('login');}</script>"""
    return ''.join(parts), side, js


if __name__ == '__main__':
    f, s, j = fragment()
    print(len(f))
