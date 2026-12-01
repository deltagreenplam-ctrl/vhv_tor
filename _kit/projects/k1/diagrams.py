from dia import *


def d_position():
    o = []
    o.append(f'<rect x="8" y="18" width="1184" height="492" rx="10" fill="rgba(220,38,38,.02)" stroke="{ACC}" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="4,4"/>')
    o.append(f'<rect x="24" y="10" width="300" height="17" fill="{PAPER}"/>' + t(174, 23, 'ก-11 · ป้องกัน · สำรอง · กู้คืน ครอบทุกระบบ', 12.5, ACC, 600))
    o.append(zone(24, 50, 200, 400, 'ทางเข้าตามผังหลัก', CH))
    o.append(zone(990, 50, 196, 400, 'ก-1 เรียกใช้ / แจ้ง', SOFT))
    o.append(arrow('M 208,108 H 256'))
    o.append(lab(234, 96, 'ยื่น', MUTED))
    o.append(arrow('M 208,232 H 256', 'h'))
    o.append(lab(234, 220, 'ค้น', HUB))
    o.append(arrow('M 124,270 V 330', 'r'))
    o.append(lab(124, 304, 'ต้องการลึก', ACC))
    o.append(arrow('M 208,376 H 256', 'r'))
    o.append(lab(234, 364, 'ผ่าน', ACC))
    o.append(arrow('M 420,150 H 466', 'h'))
    o.append(lab(443, 138, 'ผ่าน', HUB))
    o.append(arrow('M 420,380 H 466', 'r'))
    o.append(lab(443, 368, 'ลึก', ACC))
    o.append(arrow('M 630,170 H 716', 'h'))
    o.append(lab(673, 158, 'API กลาง', HUB))
    o.append(arrow('M 720,300 H 634'))
    o.append(lab(677, 288, 'ตรวจสมาชิก', MUTED))
    for y, s in ((108, 'ขอลงนาม'), (218, 'event'), (328, 'ส่งลิงก์')):
        o.append(arrow(f'M 940,{y} H 1002', 't'))
        o.append(lab(971, y - 12, s, WK))
    o.append(arrow('M 830,444 V 480 H 340 V 448', 't', True))
    o.append(lab(585, 480, 'เก็บ/อ่านไฟล์ด้วย file_id', WK))
    o.append(node(40, 72, 168, 72, 'ก-8', 'LINE OA เจ้าหน้าที่', ('ธุรกรรม · ยื่นเอกสาร',), cat='ch'))
    o.append(node(40, 196, 168, 74, 'ก-3', 'AI ในเครื่อง', ('รับเรื่องจาก ก-4 ก-8 ก-9',), cat='wk'))
    o.append(node(40, 332, 168, 76, 'ก-5', 'ยืนยันตัวตน', ('ก่อนเปิดข้อมูลลึก',), 'deep', 'tr'))
    o.append(node(260, 60, 160, 384, 'ก-10', 'สารบัญไฟล์', ('ด่านก่อนเข้า ก-7', 'ค้นไฟล์ตามสิทธิ์', 'ตรวจรหัสอ้างอิง', 'คลังไฟล์ของ ก-1'), 'focal', 'bs'))
    o.append(node(470, 60, 160, 384, 'ก-7', 'ศูนย์กลางข้อมูล', ('API กลาง', 'ตรวจสิทธิ์ทุกคำขอ', 'ทะเบียนสมาชิก', 'เครื่องแม่ข่าย'), 'focal', 'bs'))
    o.append(node(720, 60, 220, 384, 'ก-1', 'เอกสารดิจิทัล', ('มาตรฐาน · ประเภทเอกสาร', 'แม่แบบ + เก็บรุ่น', 'เลขที่กลาง ไม่ซ้ำ', 'OCR ในเครื่อง', 'ตรวจถูกต้อง · ตรวจซ้ำ', 'เส้นทางอนุมัติ', 'ประวัติแก้ไม่ได้'), 'k1', 'wk'))
    o.append(node(1006, 72, 168, 72, 'ก-2', 'ลงนามดิจิทัล', ('ลงนามแล้วแก้ไม่ได้',), cat='tr'))
    o.append(node(1006, 182, 168, 72, 'ก-6', 'ติดตามสถานะ', ('รับทุกการเปลี่ยนสถานะ',), cat='wk'))
    o.append(node(1006, 292, 168, 72, 'ก-8', 'แจ้งเตือน', ('LINE · อีเมล · SMS',), cat='ch'))
    o.append(t(1090, 398, 'ส่งเฉพาะลิงก์', 12, SOFT))
    o.append(t(1090, 416, 'ไม่ส่งข้อมูลส่วนบุคคล', 12, SOFT))
    return svg(1200, 520, ''.join(o), 'ตำแหน่งของ ก-1 ในผังหลัก')


def d_lifecycle():
    W = 1500
    lanes = [('ผู้ยื่น / เจ้าหน้าที่', CH), ('ระบบ ก-1', WK), ('ผู้อนุมัติ', HUB), ('ระบบอื่น', SOFT)]
    LY = [20 + i * 140 for i in range(4)]
    o = []
    for i, (n, c) in enumerate(lanes):
        y = LY[i]
        o.append(f'<rect x="10" y="{y}" width="{W-20}" height="136" rx="6" fill="{"#f8fafc" if i % 2 else PAPER}" stroke="#e2e8f0"/>')
        o.append(f'<rect x="10" y="{y}" width="112" height="136" rx="6" fill="{c}" fill-opacity=".08"/>')
        o.append(t(66, y + 72, n, 13.5, c, 600))
    X = lambda k: 150 + k * 150
    B = lambda k, l: (X(k), LY[l] + 38)
    bw, bh = 128, 60

    def box(k, l, name, sub='', kind='plain', cat='ink'):
        x, y = B(k, l)
        return node(x, y, bw, bh, '', name, (sub,) if sub else (), kind, cat)
    cx = lambda k: X(k) + bw / 2
    mid = lambda l: LY[l] + 68
    top = lambda l: LY[l] + 38
    bot = lambda l: LY[l] + 98
    # arrows first
    o.append(arrow(f'M {X(0)+bw},{mid(0)} H {X(1)-4}'))
    o.append(arrow(f'M {X(1)+bw},{mid(0)} H {cx(2)} V {top(1)-4}'))
    o.append(arrow(f'M {cx(2)},{bot(1)} V {top(3)-4}', 't', True))
    o.append(lab(cx(2), mid(2), 'อ่านไฟล์ file_id', WK))
    o.append(arrow(f'M {X(2)+bw},{mid(1)} H {X(3)-4}'))
    o.append(arrow(f'M {cx(3)},{bot(1)} V {top(3)-4}', 't', True))
    o.append(lab(cx(3), mid(2) + 22, 'เทียบชื่อ เลขบัตร สถานะ', WK))
    o.append(arrow(f'M {X(3)+bw},{mid(1)} H {cx(4)-34}'))
    o.append(arrow(f'M {cx(4)+34},{mid(1)} H {X(5)-4}', 't'))
    o.append(lab(cx(4) + 62, mid(1) - 12, 'ผ่าน', WK))
    o.append(arrow(f'M {cx(4)},{mid(1)-34} V {bot(0)+2}', 'r'))
    o.append(lab(cx(4) + 36, mid(1) - 54, 'ไม่ผ่าน', ACC))
    o.append(arrow(f'M {X(4)},{mid(0)} H {cx(3)} V {top(1)-4}', 'r', True))
    o.append(lab(cx(3) + 6, mid(0) - 12, 'แก้แล้วตรวจใหม่', ACC))
    o.append(arrow(f'M {X(5)+bw},{mid(1)} H {cx(6)} V {top(2)-4}', 'h'))
    o.append(arrow(f'M {cx(6)},{top(2)} V {LY[2]+18} H {X(6)+bw+10} V {LY[0]+20} H {cx(1)} V {top(0)-4}', 'r', True))
    o.append(lab(cx(4), LY[0] + 20, 'ส่งกลับแก้ไข / ดึงกลับ', ACC))
    o.append(arrow(f'M {X(6)+bw},{mid(2)} H {cx(7)-24} V {top(3)-4}', 'h'))
    o.append(lab(cx(7) - 24, mid(2) - 12, 'อนุมัติครบ', HUB))
    o.append(arrow(f'M {cx(7)+30},{top(3)} V {mid(1)} H {X(8)-4}', 't'))
    o.append(lab(cx(7) + 30, mid(2) + 24, 'ไฟล์ลงนาม', WK))
    o.append(arrow(f'M {X(8)+bw-20},{bot(1)} V {top(3)-4}', 't', True))
    # boxes
    o.append(box(0, 0, 'เลือกประเภท', 'และแม่แบบ'))
    o.append(box(1, 0, 'กรอกแบบฟอร์ม', 'แนบไฟล์'))
    o.append(box(2, 1, 'OCR ในเครื่อง', 'ช่วยกรอก ต้องยืนยัน', 'k1', 'wk'))
    o.append(box(2, 3, 'ก-10 คลังไฟล์', 'ได้ file_id', 'store'))
    o.append(box(3, 1, 'ตรวจ 5 ขั้น', 'กฎ · ซ้ำ · ก-7', 'k1', 'wk'))
    o.append(box(3, 3, 'ก-7 ทะเบียน', 'สมาชิกกลาง', 'store'))
    dx, dy = cx(4), mid(1)
    o.append(f'<polygon points="{dx},{dy-34} {dx+34},{dy} {dx},{dy+34} {dx-34},{dy}" fill="{PAPER}" stroke="{WK}" stroke-width="1.4"/>')
    o.append(t(dx, dy + 5, 'ผ่าน?', 13, INK, 600))
    o.append(box(4, 0, 'คิวตรวจ', 'เจ้าหน้าที่แก้ไข', 'deep', 'acc'))
    o.append(box(5, 1, 'ออกเลขที่ + PDF', 'สอสม.CLM-2570-…', 'k1', 'wk'))
    o.append(box(6, 2, 'อนุมัติตามขั้น', 'SLA เหลือง / แดง', 'focal', 'bs'))
    o.append(box(7, 3, 'ก-2 ลงนาม', 'แก้ไม่ได้', 'store'))
    o.append(box(8, 1, 'ล็อก · จัดเก็บ', 'สถานะ approved', 'k1', 'wk'))
    o.append(box(8, 3, 'ก-6 รับ event', 'document.approved', 'store'))
    o.append(t(W - 24, LY[3] + 130, 'ทุกขั้นบันทึกประวัติที่แก้ไม่ได้ และส่ง event ให้ ก-6 เมื่อสถานะเปลี่ยน', 12, SOFT, 400, 'end'))
    return svg(W, 584, ''.join(o), 'วงจรชีวิตเอกสารใน ก-1')


def d_states():
    o = []
    S = {'draft': (60, 150, 'ร่าง', 'draft'), 'review': (300, 40, 'รอตรวจ', 'review'),
         'pending': (420, 150, 'รออนุมัติ', 'pending'), 'returned': (420, 262, 'ส่งกลับ', 'returned'),
         'approved': (780, 150, 'อนุมัติแล้ว', 'approved'), 'cancelled': (780, 40, 'ยกเลิก', 'cancelled'),
         'archived': (1040, 150, 'จัดเก็บ', 'archived')}
    w, h = 140, 54
    c = lambda k: (S[k][0] + w / 2, S[k][1] + h / 2)
    o.append(arrow(f'M {S["draft"][0]+w/2},{S["draft"][1]} V {c("review")[1]} H {S["review"][0]-4}', 'r'))
    o.append(lab(140, 60, 'ตรวจไม่ผ่าน', ACC))
    o.append(arrow(f'M {c("review")[0]},{S["review"][1]+h} V {c("draft")[1]-10} H {S["draft"][0]+w+4}', 'a', True))
    o.append(lab(300, 150, 'แก้แล้ว', MUTED))
    o.append(arrow(f'M {S["draft"][0]+w},{c("draft")[1]+12} H {S["pending"][0]-4}', 't'))
    o.append(lab(290, 190, 'ผ่านตรวจ · ออกเลข · ส่ง', WK))
    o.append(arrow(f'M {S["pending"][0]+w},{c("pending")[1]} H {S["approved"][0]-4}', 'h'))
    o.append(lab(670, 165, 'อนุมัติครบ + ลงนาม', HUB))
    o.append(arrow('M 460,204 V 258', 'r'))
    o.append(lab(420, 236, 'ส่งกลับ', ACC))
    o.append(arrow('M 520,262 V 208', 'a', True))
    o.append(lab(580, 240, 'แก้แล้วส่งใหม่', MUTED))
    o.append(arrow(f'M {c("pending")[0]},{S["pending"][1]} V {c("cancelled")[1]} H {S["cancelled"][0]-4}', 'a'))
    o.append(lab(640, 54, 'ยกเลิก · เลขนี้ไม่ใช้ซ้ำ', MUTED))
    o.append(arrow(f'M {S["approved"][0]+w},{c("approved")[1]} H {S["archived"][0]-4}', 't'))
    o.append(lab(990, 165, 'ปิดเรื่อง', WK))
    for k, (x, y, n, e) in S.items():
        kind = {'approved': 'focal', 'archived': 'k1', 'review': 'deep', 'returned': 'deep', 'cancelled': 'store'}.get(k, 'plain')
        o.append(node(x, y, w, h, '', n, (e,), kind))
    o.append(t(640, 300, 'ดึงกลับ (recall) ได้ตามสิทธิ์ขณะรออนุมัติ · ทุกการเปลี่ยนสถานะส่ง event และบันทึกประวัติ', 12, SOFT, 400, 'start'))
    return svg(1200, 340, ''.join(o), 'สถานะเอกสาร')


def d_seq_submit():
    L = [('ก-8', 'LINE OA เจ้าหน้าที่', 'ch'), ('ก-10', 'สารบัญไฟล์', 'bs'), ('ก-7', 'ศูนย์กลางข้อมูล', 'bs'),
         ('ก-1', 'เอกสารดิจิทัล', 'wk'), ('ก-6', 'ติดตามสถานะ', 'wk')]
    M = [(0, 1, 'ยื่นแบบฟอร์ม + ไฟล์แนบ', 'a', False),
         (1, 1, 'เก็บไฟล์ ได้ file_id · ตรวจรหัสอ้างอิง', 'h', False),
         (1, 2, 'ส่งต่อเฉพาะคำขอที่ผ่าน', 'h', False),
         (2, 2, 'ตรวจ token บริการ + สิทธิ์ผู้ใช้', 'h', False),
         (2, 3, 'POST /documents', 'h', False),
         (3, 3, 'OCR · ตรวจ 5 ขั้น · ออกเลข · PDF', 't', False),
         (3, 4, 'event document.created', 't', False),
         (3, 2, 'doc_no + สถานะ', 'a', True),
         (2, 1, 'ผลลัพธ์', 'a', True),
         (1, 0, 'ลิงก์ติดตามเอกสาร (ไม่มีข้อมูลส่วนบุคคล)', 'a', True)]
    return seq(L, M, title='ลำดับการยื่นเอกสารผ่าน ก-8')


def d_seq_ai():
    L = [('ก-9', 'LINE OA ผู้บริหาร', 'ch'), ('ก-3', 'AI ในเครื่อง', 'wk'), ('ก-5', 'ยืนยันตัวตน', 'tr'),
         ('ก-10', 'สารบัญไฟล์', 'bs'), ('ก-7', 'ศูนย์กลางข้อมูล', 'bs'), ('ก-1', 'เอกสารดิจิทัล', 'wk')]
    M = [(0, 1, 'ขอสรุปคำขอรับเงินเดือนนี้', 'a', False),
         (1, 3, 'ค้นเอกสาร (สิทธิ์ของผู้ถาม)', 'h', False),
         (3, 4, 'ส่งต่อเฉพาะที่ผ่าน', 'h', False),
         (4, 5, 'GET /search + X-On-Behalf-Of', 'h', False),
         (5, 4, 'ผลค้น ปิดข้อมูลส่วนบุคคล', 'a', True),
         (4, 3, 'ผลลัพธ์', 'a', True),
         (3, 1, 'รายการเอกสารตามสิทธิ์', 'a', True),
         ('sp',),
         (1, 2, 'ขอยืนยันตัวตนผู้ถาม', 'r', False),
         (2, 3, 'ผ่าน (สิทธิ์ชั่วคราว)', 'r', False),
         (3, 4, 'ข้อมูลลึก', 'r', False),
         (4, 5, 'GET /documents/{no}', 'r', False),
         (1, 0, 'สรุป + เลขที่เอกสารอ้างอิง (ลิงก์)', 'a', True)]
    return seq(L, M, frags=[(8, 12, 1, 5, 'OPT ต้องการข้อมูลลึก', ACC)], title='ลำดับการค้นเอกสารผ่าน AI')


def d_tech():
    o = []
    o.append(zone(20, 40, 220, 230, 'ผู้เรียกใช้ ก-1', CH))
    o.append(zone(262, 30, 598, 590, 'ก-1 บนเครื่องแม่ข่ายของสมาคม', WK, True))
    o.append(zone(880, 40, 300, 250, 'บริการที่ ก-1 เรียกใช้', SOFT))
    o.append(zone(880, 500, 300, 110, 'ผู้รับ event', SOFT))
    # arrows
    o.append(arrow('M 224,105 H 296'))
    o.append(arrow('M 224,205 H 296', 'h'))
    for y, s in ((86, 'บันทึก/อ่านไฟล์'), (142, 'ขอลงนาม'), (198, 'ตรวจสมาชิก'), (254, 'ตรวจ token')):
        o.append(arrow(f'M 540,{y} H 892', 'a'))
        o.append(lab(716, y - 12, s))
    o.append(f'<path d="M 420,260 V 292 H 760" fill="none" stroke="{MUTED}" stroke-width="1.3"/>')
    for x in (385, 575, 760):
        o.append(arrow(f'M {x},292 V 318'))
    o.append(arrow('M 300,236 H 282 V 448 H 296'))
    for x in (385, 575, 760):
        o.append(arrow(f'M {x},472 V 518'))
    o.append(arrow('M 840,558 H 892', 't'))
    o.append(lab(866, 546, 'POST', WK))
    # nodes
    o.append(node(36, 70, 188, 70, '', 'เว็บเจ้าหน้าที่', ('SPA · ใช้บนมือถือได้', 'ล็อกอินผ่าน ก-5'), cat='ch'))
    o.append(node(36, 170, 188, 70, 'ก-7', 'API กลาง', ('คำขอที่ผ่าน ก-10 แล้ว',), 'focal', 'bs'))
    o.append(node(300, 60, 240, 200, '', 'Document API', ('REST /api/v1 + OpenAPI', 'ตรวจสิทธิ์ตามบทบาท', 'X-On-Behalf-Of', 'บันทึกช่องทางทุกคำขอ'), 'k1', 'wk'))
    for i, (c, n) in enumerate((('ก-10', 'Files API'), ('ก-2', 'Sign API'), ('ก-7', 'Member API'), ('ก-5', 'SSO · MFA'))):
        o.append(node(896, 62 + i * 56, 268, 48, c, n, (), 'plain', 'bs' if c in ('ก-10', 'ก-7') else 'tr'))
    o.append(node(300, 320, 170, 74, '', 'PostgreSQL', ('เอกสาร · เลขที่ · workflow',), 'store'))
    o.append(node(490, 320, 170, 74, '', 'ประวัติการใช้งาน', ('append-only · hash chain',), 'store'))
    o.append(node(680, 320, 160, 74, '', 'ดัชนีค้นหา', ('ตัดคำไทย + อังกฤษ',), 'store'))
    o.append(node(300, 426, 540, 46, '', 'คิวงาน (Redis)', (), 'store'))
    o.append(node(300, 520, 170, 84, '', 'OCR worker', ('OpenThai 2.1 ในเครื่อง', 'ได้ Markdown + PDF ค้นได้'), 'k1', 'wk'))
    o.append(node(490, 520, 170, 84, '', 'PDF worker', ('HTML เป็น PDF', 'ฝังฟอนต์ TH Sarabun'), 'k1', 'wk'))
    o.append(node(680, 520, 160, 84, '', 'Webhook worker', ('ลายเซ็น HMAC-SHA256', 'ลองใหม่ 1น./5น./30น./2ชม.'), 'k1', 'wk'))
    o.append(node(896, 528, 268, 64, 'ก-6', 'ติดตามสถานะ', ('และระบบที่สมัครรับ event',), 'plain', 'wk'))
    o.append(f'<rect x="20" y="640" width="1160" height="38" rx="6" fill="#fef2f2" stroke="{ACC}" stroke-opacity=".6"/>')
    o.append(t(600, 664, 'ไฟร์วอลล์ขาออก: ปิดทั้งหมด ยกเว้นปลายทางที่สมาคมอนุญาต · OCR และ AI ไม่ส่งข้อมูลออกนอกเครื่อง (ทดสอบข้อ 9)', 13, ACC, 600))
    return svg(1200, 692, ''.join(o), 'สถาปัตยกรรมเทคนิคของ ก-1')


ALL = {'pos': d_position, 'life': d_lifecycle, 'state': d_states, 'sub': d_seq_submit, 'ai': d_seq_ai, 'tech': d_tech}
