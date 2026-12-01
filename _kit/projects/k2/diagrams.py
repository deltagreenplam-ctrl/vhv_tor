"""ผังเทคนิคของ ก-2 (ยึดผังหลัก vhv-master-flow)"""
from dia import *


def d_position():
    o = []
    o.append(f'<rect x="8" y="18" width="1184" height="494" rx="10" fill="rgba(220,38,38,.02)" stroke="{ACC}" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="4,4"/>')
    o.append(f'<rect x="24" y="10" width="300" height="17" fill="{PAPER}"/>' + t(174, 23, 'ก-11 · ป้องกัน · สำรอง · กู้คืน ครอบทุกระบบ', 12.5, ACC, 600))
    o.append(zone(24, 50, 200, 260, 'ช่องทางผู้ลงนาม', CH))
    o.append(zone(1004, 50, 182, 340, 'เรียกผ่าน API กลาง', SOFT))
    o.append(arrow('M 208,115 H 266'))
    o.append(arrow('M 208,233 H 266'))
    o.append(lab(237, 103, 'ลิงก์'))
    o.append(lab(237, 221, 'เข้าใช้'))
    o.append(arrow('M 430,200 H 476', 'h'))
    o.append(lab(453, 188, 'ผ่าน', HUB))
    o.append(arrow('M 640,150 H 696', 'h'))
    o.append(lab(668, 138, 'คำขอ', HUB))
    o.append(arrow('M 560,410 V 364', 'a'))
    o.append(lab(568, 392, 'ขอลงนาม', MUTED, 'start'))
    o.append(arrow('M 815,360 V 445 H 644', 't', True))
    o.append(lab(735, 445, 'ไฟล์ลงนามครบ', WK))
    for y, s in ((108, 'พิสูจน์ตัวตน'), (218, 'ส่งลิงก์'), (328, 'event')):
        o.append(arrow(f'M 930,{y} H 1016', 't'))
        o.append(lab(973, y - 12, s, WK))
    o.append(node(40, 78, 168, 74, 'ก-8', 'LINE OA', ('ผู้ลงนามเปิดลิงก์',), cat='ch'))
    o.append(node(40, 196, 168, 74, '', 'เว็บผู้ใช้', ('เจ้าหน้าที่ · กรรมการ',), cat='ch'))
    o.append(node(270, 60, 160, 300, 'ก-10', 'สารบัญไฟล์', ('ด่านก่อนเข้า ก-7', 'ตรวจรหัสในลิงก์', 'เก็บไฟล์ที่ลงนาม'), 'focal', 'bs'))
    o.append(node(480, 60, 160, 300, 'ก-7', 'ศูนย์กลางข้อมูล', ('API กลาง', 'ตรวจสิทธิ์', 'ทะเบียนกรรมการ', 'และเจ้าหน้าที่'), 'focal', 'bs'))
    o.append(node(700, 60, 230, 300, 'ก-2', 'ลงนามดิจิทัล', ('ลงทะเบียน PIN + Passkey', 'กล่องงานลงนาม', 'ตรวจครบแล้วสั่ง HSM', 'ลงนาม PDF + ประทับเวลา', 'หน้าตรวจเอกสาร QR'), 'k1', 'wk'))
    o.append(node(480, 410, 160, 74, 'ก-1', 'เอกสารดิจิทัล', ('ออกเลข · ส่งออก',), cat='wk'))
    o.append(node(1020, 72, 156, 72, 'ก-5', 'ยืนยันตัวตน', ('ตอนลงทะเบียน',), 'deep', 'tr'))
    o.append(node(1020, 182, 156, 72, 'ก-8', 'แจ้งเตือน', ('ลิงก์เท่านั้น',), cat='ch'))
    o.append(node(1020, 292, 156, 72, 'ก-6', 'ติดตามสถานะ', ('ทุกครั้งที่ลงนาม',), cat='wk'))
    return svg(1200, 520, ''.join(o), 'ตำแหน่งของ ก-2 ในผังหลัก')


def d_arch():
    o = []
    o.append(zone(250, 40, 330, 420, 'VM-แอป (รับคำขอจาก ก-7)', WK))
    o.append(zone(620, 40, 330, 420, 'VM-ลงนาม (เครือข่ายภายในเท่านั้น)', ACC, True))
    o.append(zone(980, 40, 200, 420, 'ฮาร์ดแวร์กุญแจ', TR))
    o.append(arrow('M 210,120 H 266', 'h'))
    o.append(arrow('M 560,115 H 636', 't'))
    o.append(lab(598, 103, 'คำขอ', WK))
    o.append(arrow('M 930,115 H 996', 'r'))
    o.append(lab(963, 103, 'ลงนาม', ACC))
    o.append(arrow('M 1080,160 V 196', 'a', True))
    o.append(lab(1110, 182, 'สำรอง', MUTED))
    o.append(f'<path d="M 415,460 V 484 M 345,484 H 945" fill="none" stroke="{MUTED}" stroke-width="1.3"/>')
    for x in (345, 545, 745, 945):
        o.append(arrow(f'M {x},484 V 506'))
    o.append(node(30, 80, 180, 80, '', 'ก-10 → ก-7', ('คำขอที่ผ่านด่านแล้ว',), 'focal', 'bs'))
    o.append(node(270, 80, 290, 70, '', 'พอร์ทัลมือถือ', ('ลงทะเบียน · กล่องงาน · อ่าน · กดลงนาม',), 'k1', 'wk'))
    o.append(node(270, 170, 290, 70, '', 'ยืนยันตัวตน', ('PIN (Argon2id) · Passkey (WebAuthn)',)))
    o.append(node(270, 260, 290, 70, '', 'หน้าตรวจเอกสาร', ('QR หรืออัปโหลด · ไม่แสดงเนื้อหา',)))
    o.append(node(270, 350, 290, 80, '', 'ฐานข้อมูล', ('PostgreSQL + Audit Log เชื่อมแฮช',), 'store'))
    o.append(node(640, 80, 290, 70, '', 'SAM โมดูลเปิดใช้ลายมือชื่อ', ('ตรวจครบ 4 ข้อ แล้วจึงสั่ง HSM',), 'k1', 'wk'))
    o.append(node(640, 170, 290, 70, '', 'บริการลงนาม PDF', ('PAdES B-LT / B-LTA · PDF/A',)))
    o.append(node(640, 260, 290, 70, '', 'หน่วยออกใบรับรอง (CA)', ('Issuing CA · CRL · OCSP',)))
    o.append(node(640, 350, 290, 80, '', 'บริการประทับเวลา (TSA)', ('RFC 3161 · เวลามาตรฐานไทย',)))
    o.append(node(996, 72, 168, 88, '', 'HSM หลัก', ('กุญแจผู้ใช้ · CA · TSA', 'นำออกไม่ได้'), 'deep', 'acc'))
    o.append(node(996, 200, 168, 74, '', 'HSM สำรอง', ('กู้คืนต้องใช้ 2 ใน 3 คน',), 'store'))
    o.append(node(996, 300, 168, 80, '', 'Root CA ออฟไลน์', ('ไม่ต่อเครือข่าย', 'ใช้เฉพาะพิธีออกใบรับรอง'), 'store'))
    for x, c, n, s in ((270, 'ก-1', 'เอกสารดิจิทัล', 'รับไฟล์ลงนามครบ'), (470, 'ก-5', 'ยืนยันตัวตน', 'ตรวจใบหน้า'),
                       (670, 'ก-8', 'LINE OA', 'ส่งลิงก์เท่านั้น'), (870, 'ก-6', 'ติดตามสถานะ', 'รับ event')):
        o.append(node(x, 508, 150, 70, c, n, (s,), cat='bs' if c == 'ก-1' else 'tr' if c == 'ก-5' else 'ch' if c == 'ก-8' else 'wk'))
    o.append(t(170, 540, 'ผ่าน API กลาง ก-7', 12, SOFT))
    o.append(f'<rect x="20" y="596" width="1160" height="36" rx="6" fill="#fef2f2" stroke="{ACC}" stroke-opacity=".6"/>')
    o.append(t(600, 619, 'เอกสาร ค่าแฮช และกุญแจไม่ออกนอกเครื่องสมาคม · CRL/OCSP และหน้าตรวจเอกสารเปิดให้ภายนอกตรวจได้', 13, ACC, 600))
    return svg(1200, 644, ''.join(o), 'สถาปัตยกรรมของ ก-2')


def d_seq_sign():
    L = [('', 'ผู้ลงนาม (มือถือ)', 'ch'), ('ก-10·ก-7', 'ด่าน + API กลาง', 'bs', 'focal'), ('ก-2', 'พอร์ทัล', 'wk', 'k1'),
         ('ก-2', 'SAM', 'wk', 'k1'), ('', 'HSM', 'acc', 'deep'), ('ก-2', 'ลงนาม PDF · TSA', 'wk', 'k1')]
    M = [(0, 1, 'เปิดลิงก์จาก LINE', 'a', False),
         (1, 1, 'ตรวจรหัสอ้างอิง + สิทธิ์', 'h', False),
         (1, 2, 'ส่งต่อคำขอที่ผ่าน', 'h', False),
         (2, 0, 'แสดง PDF ฉบับเต็ม', 'a', True),
         (2, 2, 'doc_hash + challenge (ใช้ครั้งเดียว 2 นาที)', 't', False),
         (0, 2, 'ใส่ PIN + สแกนนิ้ว/ใบหน้า', 'a', False),
         (2, 3, 'ผล Passkey + PIN + คำขอลงนาม', 't', False),
         (3, 3, 'ตรวจ 4 ข้อ (ดูกลไกด้านล่าง)', 't', False),
         ('note', 3, 'ไม่ผ่านข้อใด = ปฏิเสธ + บันทึก'),
         (3, 4, 'ลงนามด้วยกุญแจของผู้ใช้', 'r', False),
         (4, 5, 'ค่าลายมือชื่อ', 'a', True),
         (5, 5, 'ฝัง PAdES + ประทับเวลา', 't', False),
         (5, 2, 'PDF ที่ลงนามแล้ว', 'a', True),
         (2, 0, 'สำเร็จ · ส่งต่อผู้ลงนามคนถัดไป', 'a', True)]
    return seq(L, M, title='ลำดับการลงนาม 1 ครั้ง')


def d_seq_enroll():
    L = [('', 'ผู้ดูแลระบบ', 'ink'), ('ก-8', 'LINE OA', 'ch'), ('', 'ผู้ลงนาม', 'ch'), ('ก-5', 'ยืนยันตัวตน', 'tr', 'deep'),
         ('ก-2', 'พอร์ทัล', 'wk', 'k1'), ('', 'HSM + CA', 'acc', 'deep')]
    M = [(0, 4, 'สร้างผู้ใช้จากทะเบียน', 'a', False),
         (4, 1, 'ขอส่งลิงก์ลงทะเบียน (ใช้ครั้งเดียว)', 'a', False),
         (1, 2, 'ลิงก์ ไม่มีข้อมูลส่วนบุคคล', 'a', True),
         (2, 4, 'เปิดลิงก์ ผ่าน ก-10 → ก-7', 'h', False),
         (4, 3, 'ขอตรวจใบหน้า', 'r', False),
         (3, 4, 'ผ่าน', 'r', True),
         (2, 4, 'ยอมรับข้อตกลง · ตั้ง PIN 6 หลัก', 'a', False),
         (2, 4, 'ผูก Passkey บนมือถือ', 'a', False),
         (4, 5, 'สร้างคู่กุญแจ + ขอใบรับรอง', 'r', False),
         (5, 4, 'key id + ใบรับรอง', 'a', True),
         (4, 1, 'แจ้งผล (ลิงก์)', 'a', True)]
    return seq(L, M, title='ลำดับการลงทะเบียนผู้ลงนาม')


def d_states():
    o = []
    w, h, y, step, x0 = 132, 56, 150, 212, 16
    S = [('ร่าง', 'draft'), ('รอตรวจทาน', 'review'), ('รอลงนาม', 'pending'), ('ลงนามบางส่วน', 'partial'),
         ('สมบูรณ์', 'complete'), ('ส่งกลับ ก-1', 'delivered')]
    X = [x0 + i * step for i in range(len(S))]
    cx = lambda i: X[i] + w / 2
    for i, s in enumerate(('ส่ง', 'ตรวจแล้ว', 'ลงนาม 1 คน', 'ครบตามกฎ', 'ส่งไฟล์')):
        o.append(arrow(f'M {X[i] + w},{y + 28} H {X[i + 1] - 4}', 'h' if i < 4 else 't'))
        o.append(lab((X[i] + w + X[i + 1]) / 2, y + 16, s, HUB if i < 4 else WK))
    o.append(node(X[2] - 20, 300, 340, h, '', 'ตีกลับพร้อมเหตุผล', ('returned · แก้เป็นฉบับใหม่',), 'deep', 'acc'))
    for i in (1, 2, 3):
        o.append(arrow(f'M {cx(i)},{y + h} V 296', 'r'))
    o.append(arrow(f'M {X[2] - 20},328 H {cx(0)} V {y + h + 4}', 'a', True))
    o.append(lab((cx(0) + X[2] - 20) / 2 - 30, 328, 'เริ่มรอบใหม่ คงฉบับเดิมไว้'))
    o.append(node(X[4], 30, w, 50, '', 'ยกเลิก', ('cancelled',), 'store'))
    o.append(arrow(f'M {cx(2)},{y} V 55 H {X[4] - 4}', 'a'))
    o.append(lab((cx(2) + X[4]) / 2, 43, 'ยกเลิกก่อนมีผู้ลงนาม'))
    for i, (n, e) in enumerate(S):
        kind = 'focal' if e == 'complete' else 'k1' if e in ('partial', 'delivered') else 'plain'
        o.append(node(X[i], y, w, h, '', n, (e,), kind))
    o.append(t(16, 390, 'เมื่อมีผู้ลงนามคนแรก เนื้อหาเอกสารถูกล็อก · ทุกการเปลี่ยนสถานะลง Audit Log และส่ง event ให้ ก-6', 12.5, SOFT, 400, 'start'))
    return svg(1240, 404, ''.join(o), 'สถานะหนังสือใน ก-2')


ALL = {'pos': d_position, 'arch': d_arch, 'sign': d_seq_sign, 'enroll': d_seq_enroll, 'state': d_states}
