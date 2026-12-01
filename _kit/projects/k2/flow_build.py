"""หน้า Flow ของ ก-2 ระบบลงนามเอกสารดิจิทัล: มุมมองนำเสนอ + มุมมองเทคนิค + หน้าจอ"""
import html
from diagrams import ALL

E = html.escape
D = {k: f() for k, f in ALL.items()}


def fig(k, cap, how=''):
    h = f'<p class="how"><b>อ่านภาพนี้:</b> {how}</p>' if how else ''
    return f'{h}<figure class="sheet" id="fig-{k}"><div class="scroll">{D[k]}</div><figcaption>{cap}</figcaption></figure>'


def sec(id, title, lead, inner, view, white=False):
    return (f'<section class="band{" white" if white else ""}" id="{id}" data-view="{view}"><div class="wrap"><h2>{title}</h2>'
            f'<p class="lead">{lead}</p>{inner}</div></section>')


ARROW = '<svg class="arr" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
FP = '<svg viewBox="0 0 24 24" class="fp" aria-hidden="true"><path d="M12 11v4m-4-3a4 4 0 0 1 8 0v2m-11-2a7 7 0 0 1 14 0v3M9 18c.6-1 1-2.3 1-4m5 5c.4-1.3.6-2.6.6-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'
QR = ('<svg viewBox="0 0 21 21" class="qr" aria-hidden="true">' +
      ''.join(f'<rect x="{x}" y="{y}" width="1" height="1"/>' for x in range(21) for y in range(21)
              if (x < 7 and y < 7 and (x in (0, 6) or y in (0, 6) or (1 < x < 5 and 1 < y < 5))) or
              (x > 13 and y < 7 and (x in (14, 20) or y in (0, 6) or (15 < x < 19 and 1 < y < 5))) or
              (x < 7 and y > 13 and (x in (0, 6) or y in (14, 20) or (1 < x < 5 and 15 < y < 19))) or
              (x > 7 and y > 7 and (x * 7 + y * 3) % 5 < 2)) + '</svg>')

# ---------- มุมมองนำเสนอ ----------
ROUTE = [('ก-8', 'เปิดลิงก์ใน LINE', 'LINE ส่งแค่ลิงก์ ไม่มีเนื้อหาหนังสือ', 'ch'),
         ('ก-10', 'ตรวจรหัสในลิงก์', 'ด่านแรก ลิงก์ปลอมหรือหมดอายุผ่านไม่ได้', 'bs'),
         ('ก-7', 'ตรวจสิทธิ์', 'คนนี้ต้องลงนามหนังสือฉบับนี้จริงไหม', 'bs'),
         ('ก-2', 'ลงนาม', 'PIN + สแกนนิ้วหรือใบหน้า แล้วฝังลายมือชื่อใน PDF', 'k2'),
         ('ก-1', 'ออกเลขและเก็บ', 'ลงนามครบแล้วส่งกลับ ออกเลข เก็บไฟล์ใน ก-10', 'k1')]
route = '<ol class="route">' + ARROW.join(f'<li class="r-{c}"><span class="code">{a}</span><b>{b}</b><small>{d}</small></li>' for a, b, d, c in ROUTE) + '</ol>'

PH = {
    1: '<div class="ph"><div class="ph-top">LINE · สมาคม อสม.</div><div class="bub">มีหนังสือรอลงนาม 1 ฉบับ<br><u>เปิดดู ›</u></div><div class="bub dim">ลิงก์ใช้ได้ 24 ชม. ไม่มีข้อมูลส่วนบุคคล</div></div>',
    2: '<div class="ph"><div class="ph-top">ระบบลงนาม สมาคม</div><div class="doc"><b>ประกาศ เรื่อง อัตราเงินสงเคราะห์ 2570</b><i></i><i></i><i class="s"></i><i></i><i class="s"></i></div><div class="mean">ความหมาย: <b>ลงนามในนามสมาคม</b></div><span class="pbtn">ลงนาม</span></div>',
    3: f'<div class="ph"><div class="ph-top">ยืนยันการลงนาม</div><div class="pin"><span>ใส่ PIN 6 หลัก</span><div><i class="f"></i><i class="f"></i><i class="f"></i><i class="f"></i><i></i><i></i></div></div><div class="scan">{FP}<span>แตะเพื่อสแกนนิ้วหรือใบหน้า</span></div><small class="ok2">ใช้ได้กับหนังสือฉบับนี้เท่านั้น</small></div>',
    4: f'<div class="ph"><div class="ph-top">ลงนามสำเร็จ</div><div class="sig"><div><b>นายสมชาย ใจดี</b><span>นายกสมาคม</span><span>ลงนามในนามสมาคม</span><span>12 ก.พ. 2570 10:42:15</span></div>{QR}</div><small class="ok2">ส่งต่อเหรัญญิกลงนามร่วมแล้ว</small></div>',
}
journey = '<div class="journey">' + ''.join(
    f'<div class="jstep"><span class="n">{i}</span><b>{t}</b><p>{d}</p>{PH[i]}</div>' for i, t, d in (
        (1, 'ได้ลิงก์ใน LINE', 'แจ้งเตือนมีแค่ลิงก์ เปิดได้จากมือถือที่ไหนก็ได้'),
        (2, 'อ่านหนังสือฉบับเต็ม', 'ต้องเห็นทุกหน้าและความหมายของการลงนามก่อนกด'),
        (3, 'ยืนยัน 2 ชั้น', 'PIN ที่ตั้งเอง และสแกนนิ้วหรือใบหน้าบนมือถือที่ผูกไว้'),
        (4, 'ได้ PDF ที่มีลายมือชื่อ', 'ชื่อ ตำแหน่ง เวลา และ QR สำหรับตรวจ ส่งต่อคนถัดไปเอง'))) + '</div>'

ROUTES2 = '''<div class="two-routes">
<div class="rcard"><h3>กรรมการสมาคม</h3><p>ลงนามในนามสมาคม: หนังสือออก ประกาศ คำสั่ง ระเบียบ สัญญา รายงานการประชุม มติ</p>
<ol class="chain"><li>เจ้าหน้าที่จัดทำ</li><li>ตรวจทาน</li><li>นายกสมาคม</li><li>[เลขาธิการ / เหรัญญิก] ลงนามร่วม</li></ol>
<ul><li>ตามลำดับ พร้อมกัน หรือครบ n ใน m คน (รายงานการประชุม)</li><li>ระบบตรวจว่าครบตามข้อบังคับก่อนถือว่าสมบูรณ์</li><li>ลงนามทีละฉบับเท่านั้น</li></ul></div>
<div class="rcard"><h3>เจ้าหน้าที่</h3><p>งานประจำวัน: บันทึกข้อความ ขออนุมัติ เบิกจ่าย ตรวจทานคำขอของสมาชิก</p>
<ol class="chain"><li>ผู้จัดทำ</li><li>หัวหน้างานตรวจทาน</li><li>ผู้อนุมัติตามวงเงิน</li><li>ผู้ปฏิบัติลงนามรับทราบ</li></ol>
<ul><li>ผู้อนุมัติตามประเภทเอกสารและวงเงิน [ผังอำนาจอนุมัติ]</li><li>สั่งการพร้อมกำหนดเวลา และบันทึกผลการปฏิบัติ</li><li>ลงนามหลายฉบับพร้อมกันได้ (เสนอเพิ่ม)</li></ul></div></div>'''

LAW = [('เชื่อมโยงกับเจ้าของแต่ผู้เดียว', 'กุญแจแยกรายคนใน HSM และพิสูจน์ตัวตนกับ ก-5 ตอนลงทะเบียน'),
       ('อยู่ในการควบคุมของเจ้าของ', 'PIN ที่ไม่มีใครรู้ + มือถือที่ผูกไว้ ผู้ดูแลระบบลงนามแทนไม่ได้'),
       ('ตรวจพบการแก้ลายมือชื่อ', 'ลายมือชื่อดิจิทัลฝังใน PDF ตรวจด้วยโปรแกรมอ่าน PDF ทั่วไปได้'),
       ('ตรวจพบการแก้ข้อความ', 'ค่าแฮชในลายมือชื่อ + ประทับเวลา + หน้าตรวจผ่าน QR')]
law = '<div class="law">' + ''.join(f'<div><span class="n">{i + 1}</span><b>{a}</b><p>{b}</p></div>' for i, (a, b) in enumerate(LAW)) + '</div>'

FACTS = '''<div class="facts2"><div><b>300,000</b><span>บาท วงเงิน TOR</span></div><div><b>[180]</b><span>วัน แบ่ง 2 งวด</span></div>
<div><b>2</b><span>ชุดอุปกรณ์เก็บกุญแจ (หลัก + สำรอง) ราว 70,000 บาท</span></div><div><b>9</b><span>กรณีทดสอบตรวจรับใน TOR</span></div></div>
<p class="small">ดูการเทียบราคากับ TOR ตัวอย่าง 3 ฉบับในหน้า <a href="compare.html">เปรียบเทียบ TOR</a></p>'''

# ---------- มุมมองเทคนิค ----------
MECH = [
    ('SAM ตรวจ 4 ข้อก่อนสั่ง HSM', '6.2.6 (3) · ทดสอบ 3, 7', ['Passkey ถูกต้อง origin ตรง สแกนนิ้ว/ใบหน้าจริง', 'challenge ตรงคำขอที่ยังไม่ถูกใช้ และ doc_hash ตรงไฟล์ในคลัง', 'PIN ถูก ผู้ใช้ไม่ถูกระงับ ใบรับรองยังใช้ได้ (OCSP)', 'ผู้ใช้มีสิทธิ์ลงนามขั้นนี้ตามกฎผู้มีอำนาจ'],
     'SAM เป็นบัญชีเดียวใน HSM ที่ใช้กุญแจผู้ใช้ได้ รับ key_id จาก user_id ที่ผ่าน Passkey เท่านั้น'),
    ('PIN', '6.2.2 (3)', ['6 หลัก ห้ามเรียง ห้ามซ้ำ ห้ามตรงวันเกิด', 'เก็บ Argon2id + salt รายคน + pepper ใน HSM', 'ผิด 5 ครั้งระงับ ต้องลงทะเบียนใหม่'],
     'ไม่มีปุ่มลืม PIN ทาง LINE การตั้งใหม่ต้องพิสูจน์ตัวตนเสมอ'),
    ('Passkey', '6.2.2 (4)', ['ผูกกับโดเมน sign.<โดเมนสมาคม> ห้ามเปลี่ยนภายหลัง', 'userVerification = required ทุกครั้ง', 'ผูกได้ไม่เกิน 2 เครื่องต่อคน'],
     'ระบบเก็บแค่กุญแจสาธารณะ ไม่เก็บลายนิ้วมือหรือใบหน้า'),
    ('ลายมือชื่อ PDF', '6.2.6 (4)–(5)', ['แปลงเป็น PDF/A ฝังฟอนต์ TH Sarabun ก่อนคำนวณค่าแฮช', 'PAdES B-LT (เก็บยาว B-LTA) · SHA-256 · RSA 3072 หรือ ECDSA P-256', 'ผู้ลงนามถัดไปเพิ่มต่อท้าย ไม่ทำลายลายมือชื่อเดิม'],
     'ความหมาย: ตรวจทาน · เห็นชอบ · อนุมัติ · ลงนามในนามสมาคม · รับทราบ'),
    ('ใบรับรองและเวลา', '6.2.7–6.2.8', ['Root CA ออฟไลน์ · Issuing CA กุญแจใน HSM', 'โปรไฟล์: กรรมการ เจ้าหน้าที่ อายุ 2 ปี · TSA 5 ปี', 'CRL และ OCSP เปิดให้ภายนอกตรวจ', 'NTP ไปเวลามาตรฐานไทย เตือนเมื่อคลาดเกิน 1 วินาที'],
     'ทางเลือก: กรรมการบางคนใช้ใบรับรองจากผู้ให้บริการที่ได้รับอนุญาต'),
    ('พิธีสร้างกุญแจ', '6.3.3', ['ต่อหน้าผู้แทนสมาคมอย่างน้อย 2 คน มีแบบบันทึกทุกขั้น', 'บัญชีใน HSM แยกหน้าที่: ผู้ดูแล CA SAM TSA ตรวจสอบ', 'สำรองกุญแจไป HSM สำรอง กู้คืนต้องใช้ 2 ใน 3 คน'],
     'ผู้รับจ้างไม่เก็บสำเนากุญแจหรือรหัสของหน่วยออกใบรับรอง'),
    ('ประวัติแก้ไม่ได้', '6.2.9 · ทดสอบ 5', ['row_hash = SHA-256(prev_hash + แถว)', 'แอปเขียนเพิ่มได้อย่างเดียว ไม่มีสิทธิ์แก้หรือลบ', 'ทุกวัน 00:05 ส่ง row_hash ล่าสุดไปประทับเวลา'],
     'ห้ามเก็บ PIN หรือเนื้อหาหนังสือในประวัติ'),
]
mech = ''.join(f'<div class="mc"><div class="mch"><h3>{a}</h3><small>{b}</small></div><ol>' + ''.join(f'<li>{E(x)}</li>' for x in s) + f'</ol><p>{n}</p></div>' for a, b, s, n in MECH)

API = [('ก-1 → ก-7 → ก-2', 'POST /api/sign-requests', 'ส่งหนังสือ + เส้นทางลงนาม'),
       ('ก-1 → ก-7 → ก-2', 'GET /api/sign-requests/{id}', 'ดูสถานะ'),
       ('ก-2 → ก-7 → ก-1', 'webhook signing.completed', 'ส่งไฟล์ที่ลงนามครบ ให้ออกเลขและเก็บใน ก-10'),
       ('ก-2 → ก-7 → ก-5', 'POST /verify-face', 'ตรวจใบหน้าตอนลงทะเบียน'),
       ('ก-2 → ก-7 → ก-8', 'POST /notify', 'ส่งข้อความ LINE ลิงก์อย่างเดียว'),
       ('ก-8 → ก-10 → ก-7 → ก-2', 'GET /enroll/{token} · /sign/{req}', 'ผู้ใช้เปิดลิงก์ลงทะเบียนหรือลงนาม'),
       ('สาธารณะ', 'GET /verify/{doc} · POST /verify', 'หน้าตรวจเอกสาร จำกัดอัตรา และบันทึกทุกครั้ง')]
api = ''.join(f'<tr><td class="rt">{a}</td><td><code>{E(b)}</code></td><td>{c}</td></tr>' for a, b, c in API)

TESTS = [('1', 'แก้ PDF หลังลงนาม 1 ตัวอักษร ต้องแสดงว่าไม่สมบูรณ์', 'T1', 'หน้าตรวจเอกสาร'),
         ('2', 'ใบรับรองถูกเพิกถอนหรือหมดอายุ ลงนามไม่ได้', 'T7', 'ใบรับรองและ HSM'),
         ('3', 'ไม่มี PIN หรือไม่มีมือถือ หรือผู้ดูแลลงนามแทน ต้องไม่สำเร็จ', 'T2, T3, T6', 'ยืนยันการลงนาม'),
         ('4', 'กฎ 2 คน ลงนาม 1 คน ยังไม่สมบูรณ์', 'T8', 'กฎผู้มีอำนาจลงนาม'),
         ('5', 'แก้ประวัติในฐานข้อมูลตรง ต้องตรวจพบ', 'T9', 'ประวัติและหลักฐาน'),
         ('6', 'ตรวจผ่านทั้งหน้า QR และโปรแกรมอ่าน PDF', 'T13', 'หน้าตรวจเอกสาร'),
         ('7', 'การยืนยันของฉบับหนึ่ง ใช้กับอีกฉบับหรือใช้ซ้ำไม่ได้', 'T4, T5', 'ยืนยันการลงนาม'),
         ('8', 'เปิดลิงก์ LINE บน iOS และ Android แล้วทำได้ครบทุกขั้น', 'T10', 'ตั้ง PIN · ผูก Passkey'),
         ('9', 'HSM หลักเสีย ลงนามต่อด้วยเครื่องสำรองได้', 'T11', 'ใบรับรองและ HSM')]
tests = ''.join(f'<tr><td class="num">{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in TESTS)

# ---------- หน้าจอ ----------
SCREENS = [
    ('enroll', 'ผู้ลงนาม', 'ลงทะเบียน · ตั้ง PIN', 'กรรมการและเจ้าหน้าที่', '6.2.2 (2)–(3), (5)', 'GET /enroll/{token}', '8',
     ['เปิดจากลิงก์ LINE ใช้ครั้งเดียว อายุ 24 ชม.', 'ตรวจใบหน้ากับ ก-5 ก่อน', 'ยอมรับข้อตกลงการใช้ลายมือชื่อ', 'ตั้ง PIN 2 ครั้ง ระบบไม่รับรหัสที่เดาง่าย'],
     '<div class="ph"><div class="ph-top">ลงทะเบียนผู้ลงนาม</div><div class="stepsm"><span class="d">ตัวตน</span><span class="d">ข้อตกลง</span><span class="on">PIN</span><span>มือถือ</span></div><div class="pin"><span>ตั้ง PIN 6 หลัก</span><div><i class="f"></i><i class="f"></i><i class="f"></i><i></i><i></i><i></i></div></div><small class="warn2">ห้ามเลขเรียง เลขซ้ำ หรือวันเกิด</small><span class="pbtn">ถัดไป</span></div>'),
    ('passkey', 'ผู้ลงนาม', 'ผูกมือถือ (Passkey)', 'กรรมการและเจ้าหน้าที่', '6.2.2 (4)', 'WebAuthn registration', '8',
     ['ผูกด้วยการสแกนนิ้วหรือใบหน้าของมือถือเอง', 'ไม่ต้องติดตั้งแอป', 'ไม่เกิน 2 เครื่องต่อคน', 'ระบบไม่เก็บลายนิ้วมือหรือใบหน้า'],
     f'<div class="ph"><div class="ph-top">ผูกมือถือเครื่องนี้</div><div class="scan">{FP}<span>สแกนเพื่อผูกมือถือกับระบบลงนาม</span></div><small class="ok2">ข้อมูลชีวมิติอยู่ในมือถือของคุณเท่านั้น</small><span class="pbtn">ผูกมือถือ</span></div>'),
    ('inbox', 'ผู้ลงนาม', 'กล่องงานลงนาม', 'ผู้ตรวจทาน ผู้ลงนาม', '6.2.4', 'GET /api/sign-requests?me', '—',
     ['แยกรอลงนาม รอตรวจทาน ส่งคืนแก้ไข ลงนามแล้ว', 'เตือนงานค้างเกิน [3] วันทาง LINE', 'ค้นตามเลขที่ ชื่อเรื่อง ผู้ลงนาม สถานะ วันที่'],
     None),
    ('read', 'ผู้ลงนาม', 'อ่านและลงนาม', 'ผู้ลงนาม', '6.2.6 (1), (5)', 'GET /sign/{req}', '—',
     ['แสดงหนังสือฉบับเต็มก่อนเสมอ', 'แสดงความหมายของการลงนาม', 'ตีกลับพร้อมเหตุผลได้'], PH[2]),
    ('confirm', 'ผู้ลงนาม', 'ยืนยันการลงนาม', 'ผู้ลงนาม', '6.2.6 (3)', 'POST /sign/{req}/confirm', '3, 7',
     ['PIN + สแกนบนมือถือที่ผูกไว้พร้อมกัน', 'challenge ผูกกับค่าแฮชของหนังสือฉบับนี้ อายุ 2 นาที', 'ไม่ผ่านถูกปฏิเสธและบันทึก'], PH[3]),
    ('route', 'ผู้จัดทำ', 'ตั้งเส้นทางลงนาม', 'เจ้าหน้าที่ผู้จัดทำ', '6.2.5 (2)–(4)', 'POST /api/sign-requests', '4',
     ['ตามลำดับ พร้อมกัน หรือครบ n ใน m', 'ระบุตำแหน่งลายมือชื่อเอง', 'รักษาการแทนตามช่วงเวลา'], None),
    ('rules', 'ผู้ดูแลระบบ', 'กฎผู้มีอำนาจลงนาม', 'ผู้ดูแลระบบ', '6.5.1 (2)', 'หน้าจอผู้ดูแล', '4',
     ['ตั้งตามข้อบังคับสมาคม', 'แก้กฎต้องมีผู้ยืนยัน 2 คน', 'ทุกการแก้ลงประวัติ'], None),
    ('certs', 'ผู้ดูแลระบบ', 'ใบรับรองและ HSM', 'ผู้ดูแลระบบ', '6.2.7', 'หน้าจอผู้ดูแล', '2, 9',
     ['สถานะใบรับรองรายคน หมดอายุใน 60 วัน', 'เพิกถอนภายใน 1 วันทำการเมื่อพ้นวาระ', 'สถานะ HSM หลักและสำรอง'], None),
    ('verify', 'สาธารณะ', 'หน้าตรวจเอกสาร', 'บุคคลภายนอก', '6.2.8 (2)', 'GET /verify/{doc}', '1, 6',
     ['เข้าจาก QR หรืออัปโหลดไฟล์', 'บอกว่าถูกแก้ไขหรือไม่ ใครลงนาม เมื่อไร', 'ไม่แสดงเนื้อหาหนังสือ'],
     '<div class="ph"><div class="ph-top">ตรวจเอกสาร · สมาคม อสม.</div><div class="vres"><b>เอกสารไม่ถูกแก้ไขหลังลงนาม</b><span>ลงนามครบ 2 จาก 2 คน</span></div><div class="vlist"><div><b>นายสมชาย ใจดี</b><span>นายกสมาคม · 12 ก.พ. 2570 10:42</span></div><div><b>นางสาวพรทิพย์ มั่นคง</b><span>เหรัญญิก · 12 ก.พ. 2570 14:05</span></div></div><small>ไม่แสดงเนื้อหาเอกสาร</small></div>'),
    ('audit', 'ผู้ดูแลระบบ', 'ประวัติและหลักฐาน', 'ผู้ดูแลระบบ ผู้ตรวจสอบ DPO', '6.2.8 (3), 6.2.9', 'หน้าจอผู้ดูแล', '5',
     ['ค้นตามผู้ใช้ เหตุการณ์ ช่วงเวลา', 'ตรวจสายแฮชทั้งหมด', 'ใบสรุปหลักฐานการลงนามรายเอกสาร'], None),
]


def desk(title, body, active):
    menu = ''.join(f'<span class="{"on" if n == active else ""}">{n}</span>' for n in ('กล่องงาน', 'สร้างคำขอลงนาม', 'ค้นหา', 'กฎผู้มีอำนาจ', 'ใบรับรอง', 'ประวัติ'))
    return f'<div class="mock"><div class="app"><div class="ab"><b>ก-2 ระบบลงนาม</b><span>ค้นหาเลขที่หรือชื่อเรื่อง</span><i>สมศรี · เจ้าหน้าที่</i></div><div class="ap"><nav class="mside">{menu}</nav><div class="main"><h4>{title}</h4>{body}</div></div></div></div>'


def pl(s, k):
    return f'<span class="pl {k}">{s}</span>'


DESK = {
    'inbox': desk('กล่องงานลงนาม', '<div class="kpis">' + ''.join(f'<div class="kp {c}"><b>{n}</b><span>{l}</span></div>' for n, l, c in (('3', 'รอลงนาม', ''), ('2', 'รอตรวจทาน', ''), ('1', 'ค้างเกิน 3 วัน', 'r'), ('1', 'ส่งคืนแก้ไข', 'y'))) +
                  '</div><table class="mt"><thead><tr><th>เรื่อง</th><th>ความหมาย</th><th>ขั้น</th><th>ส่งมา</th></tr></thead><tbody>' +
                  ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in (
                      ('ประกาศ อัตราเงินสงเคราะห์ 2570', 'ลงนามในนามสมาคม', pl('1 จาก 2', 'y'), '12 ก.พ.'),
                      ('รายงานการประชุมกรรมการ 1/2570', 'รับรองรายงาน', pl('5 จาก 9 คน', 'y'), '10 ก.พ.'),
                      ('ขออนุมัติเบิกค่าจัดอบรม', 'อนุมัติ', pl('ค้าง 4 วัน', 'r'), '8 ก.พ.'))) + '</tbody></table>', 'กล่องงาน'),
    'route': desk('ตั้งเส้นทางลงนาม', '<div class="wfl">' + ''.join(f'<div class="ws"><b>{a}</b><span>{b}</span><small>{c}</small></div><i>→</i>' for a, b, c in (
        ('ตรวจทาน', 'หัวหน้างานธุรการ', 'ตามลำดับ'), ('ลงนาม', 'นายกสมาคม', 'ในนามสมาคม'))) +
        '<div class="ws sig"><b>ลงนามร่วม</b><span>เหรัญญิก</span><small>ตามข้อบังคับข้อ [ ]</small></div></div><table class="mt" style="margin-top:12px"><tbody><tr><td>รูปแบบ</td><td>' + pl('ตามลำดับ', 'g') + ' พร้อมกัน · ครบ n ใน m</td></tr><tr><td>ตำแหน่งลายมือชื่อ</td><td>หน้า 2 ล่างขวา (ลากวางได้)</td></tr><tr><td>รักษาการแทน</td><td>นายก → อุปนายก 15–20 ก.พ. ' + pl('แสดง "ลงนามแทน"', 'n') + '</td></tr></tbody></table>', 'สร้างคำขอลงนาม'),
    'rules': desk('กฎผู้มีอำนาจลงนาม', '<table class="mt"><thead><tr><th>ประเภทหนังสือ</th><th>ผู้ลงนามที่ต้องมี</th><th>รูปแบบ</th></tr></thead><tbody>' +
                  ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in (
                      ('หนังสือออก · ประกาศ', 'นายกสมาคม + [เลขาธิการ/เหรัญญิก]', 'ครบ 2 คน'), ('รายงานการประชุม', 'กรรมการที่เข้าประชุม', 'ครบ [ ] ใน [ ] คน'),
                      ('ขออนุมัติเบิกจ่าย ≤ [ ] บาท', 'ผู้จัดการ', '1 คน'), ('ขออนุมัติเบิกจ่าย > [ ] บาท', 'ผู้จัดการ + นายกสมาคม', 'ตามลำดับ'))) +
                  '</tbody></table><div class="mh"><span class="tag">แก้กฎต้องมีผู้ยืนยัน 2 คน</span><span class="btn pri">เสนอแก้กฎ</span></div>', 'กฎผู้มีอำนาจ'),
    'certs': desk('ใบรับรองและ HSM', '<div class="kpis">' + ''.join(f'<div class="kp {c}"><b>{n}</b><span>{l}</span></div>' for n, l, c in (('24', 'ใบรับรองใช้งาน', ''), ('2', 'หมดอายุใน 60 วัน', 'y'), ('1', 'เพิกถอนแล้ว', ''), ('ปกติ', 'HSM หลัก · สำรอง', ''))) +
                  '</div><table class="mt"><thead><tr><th>ผู้ถือ</th><th>โปรไฟล์</th><th>หมดอายุ</th><th>สถานะ</th></tr></thead><tbody>' +
                  ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in (
                      ('นายสมชาย ใจดี', 'กรรมการ', '12 ก.พ. 2572', pl('ใช้งาน', 'g')), ('นางสาวพรทิพย์ มั่นคง', 'กรรมการ', '3 มี.ค. 2570', pl('ใกล้หมดอายุ', 'y')),
                      ('นายวิชัย ทองดี', 'เจ้าหน้าที่', '—', pl('เพิกถอน · ลาออก', 'n')))) + '</tbody></table>', 'ใบรับรอง'),
    'audit': desk('ประวัติและหลักฐาน', '<div class="mh"><span class="ok big">ตรวจสายประวัติ 48,210 รายการ ไม่พบการแก้ไข · ประทับเวลาล่าสุด 00:05 น.</span></div><table class="mt"><thead><tr><th>เวลา</th><th>ผู้ใช้</th><th>เหตุการณ์</th><th>ผล</th></tr></thead><tbody>' +
                  ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in (
                      ('12 ก.พ. 10:42', 'นายสมชาย', 'sign_ok · ประกาศ 2570', pl('สำเร็จ', 'g')), ('12 ก.พ. 10:41', 'นายสมชาย', 'pin_fail', pl('ผิด 1/5', 'y')),
                      ('11 ก.พ. 16:20', 'admin01', 'พยายามลงนามแทน', pl('ปฏิเสธ', 'r')))) + '</tbody></table>', 'ประวัติ'),
}

TOC = [('present', 'มุมมองนำเสนอ'), ('route', 'เส้นทางคำขอ'), ('journey', 'ลงนามใน 4 ขั้น'), ('who', 'ใครลงนาม'), ('law', 'ทำไมเชื่อถือได้'),
       ('tech', 'มุมมองเทคนิค'), ('t-pos', 'ผังหลัก'), ('t-arch', 'สถาปัตยกรรม'), ('t-seq', 'ลำดับการทำงาน'), ('t-state', 'สถานะหนังสือ'),
       ('t-mech', 'กลไก'), ('screens', 'หน้าจอ 10 หน้า'), ('t-api', 'API และการทดสอบ')]


def fragment():
    groups = {}
    for s in SCREENS:
        groups.setdefault(s[1], []).append(s)
    picker = ''.join(f'<div class="pg"><b>{g}</b>' + ''.join(f'<button type="button" data-s="{s[0]}" id="b-{s[0]}">{s[2]}</button>' for s in L) + '</div>' for g, L in groups.items())
    opts = ''.join(f'<optgroup label="{g}">' + ''.join(f'<option value="{s[0]}">{s[2]}</option>' for s in L) + '</optgroup>' for g, L in groups.items())
    panels = ''
    for i, (sid, g, name, who, tor, api_, test, funcs, body) in enumerate(SCREENS):
        shot = f'<div class="mock"><div class="bare">{body}</div></div>' if body else DESK[sid]
        panels += (f'<article class="scr" id="s-{sid}"{" hidden" if i else ""}><div class="shot">{shot}</div><aside class="spec"><h3>{name}</h3>'
                   f'<dl><dt>ผู้ใช้</dt><dd>{who}</dd><dt>TOR</dt><dd>ข้อ {tor}</dd><dt>API</dt><dd><code>{E(api_)}</code></dd><dt>ทดสอบ</dt><dd>กรณี {test}</dd></dl>'
                   f'<div><b>ทำอะไรได้</b><ul>' + ''.join(f'<li>{f}</li>' for f in funcs) + '</ul></div></aside></article>')
    sw = ('<div class="viewsw" role="tablist" aria-label="เลือกมุมมอง"><button type="button" role="tab" data-v="present">มุมมองนำเสนอ <small>สำหรับคณะกรรมการ</small></button>'
          '<button type="button" role="tab" data-v="tech">มุมมองเทคนิค <small>สำหรับทีมตรวจสอบ</small></button><button type="button" role="tab" data-v="all">แสดงทั้งหมด</button></div>')
    P = []
    P.append(f'<div class="wrap">{sw}</div>')
    P.append(sec('present', 'ก-2 ทำให้กรรมการลงนามหนังสือจากมือถือได้ โดยมีผลตามกฎหมาย และตรวจย้อนหลังได้ทุกครั้ง',
                 'มุมมองนี้ใช้คำทั่วไป อธิบายในเวลาประชุมไม่เกิน 10 นาที ถ้าต้องการรายละเอียดระบบ เลือก "มุมมองเทคนิค"', FACTS, 'present', True))
    P.append(sec('route', 'คำขอลงนามผ่าน 2 ด่านก่อนถึงระบบลงนามเสมอ',
                 'ไม่ว่าเปิดจาก LINE หรือจากเว็บ คำขอต้องผ่าน ก-10 และ ก-7 ตามผังหลักของสมาคม ระบบลงนามจึงไม่เปิดรับคำขอจากภายนอกโดยตรง', route, 'present'))
    P.append(sec('journey', 'ผู้ลงนามทำ 4 ขั้น ใช้เวลาไม่ถึง 1 นาที',
                 'ทุกขั้นทำบนมือถือ ไม่ต้องติดตั้งแอป ไม่ต้องพกอุปกรณ์เสริม', journey, 'present', True))
    P.append(sec('who', 'มีเส้นทางลงนาม 2 แบบ ตามประเภทหนังสือ',
                 'หนังสือในนามสมาคมใช้กฎตามข้อบังคับ งานประจำวันใช้ผังอำนาจอนุมัติ ระบบไม่ถือว่าหนังสือสมบูรณ์จนกว่าจะลงนามครบตามกฎ', ROUTES2, 'present'))
    P.append(sec('law', 'ลายมือชื่อเชื่อถือได้ตามมาตรา 26 เพราะครบ 4 เงื่อนไข',
                 'พ.ร.บ.ว่าด้วยธุรกรรมทางอิเล็กทรอนิกส์ มาตรา 26 วางเงื่อนไขไว้ 4 ข้อ แต่ละข้อมีกลไกในระบบรองรับ', law, 'present', True))
    legend = ('<div class="legend"><span><i class="lg bs"></i>ด่านและศูนย์กลาง (ก-10, ก-7)</span><span><i class="lg k2"></i>ส่วนของ ก-2</span>'
              '<span><i class="lg acc"></i>กุญแจและข้อมูลลึก</span><span><i class="lg ln"></i>เส้นประ = ตอบกลับ</span></div>')
    P.append(sec('tech', 'มุมมองเทคนิค: 5 ผัง 7 กลไก 10 หน้าจอ',
                 'ทุกผังใช้สีชุดเดียวกัน ผังลำดับการทำงานอ่านจากบนลงล่าง เลขในวงกลมคือลำดับข้อความ', legend, 'tech', True))
    P.append(sec('t-pos', 'ก-2 รับคำขอจาก ก-7 เท่านั้น และเรียกระบบอื่นผ่าน API กลาง', '',
                 fig('pos', 'ผัง 1 ตำแหน่งของ ก-2 ในผังหลัก', 'ซ้ายไปขวาคือทางเข้า ด่าน ศูนย์กลาง และระบบลงนาม ด้านขวาคือบริการที่ ก-2 เรียกใช้ ด้านล่างคือ ก-1 ที่ส่งหนังสือเข้ามาและรับไฟล์กลับ'), 'tech'))
    P.append(sec('t-arch', 'แยกเครื่องเป็น 2 ส่วน ส่วนที่แตะกุญแจไม่เปิดสู่ภายนอก', '',
                 fig('arch', 'ผัง 2 สถาปัตยกรรมบนเครื่องของสมาคม ชื่อซอฟต์แวร์ใส่ได้ในหน้านี้เท่านั้น TOR เขียนเป็นคุณสมบัติ', 'กล่องเขียวคือส่วนที่ผู้ใช้เห็น กรอบประแดงคือส่วนลงนามที่รับคำสั่งจากเครือข่ายภายในเท่านั้น ด้านขวาคือฮาร์ดแวร์เก็บกุญแจ'), 'tech', True))
    P.append(sec('t-seq', 'ลงทะเบียนครั้งเดียว แล้วลงนามได้ทุกครั้งด้วย PIN และมือถือ', '',
                 fig('enroll', 'ผัง 3 ลงทะเบียนผู้ลงนาม', 'เส้นแดงคือการแตะข้อมูลตัวตนหรือกุญแจ ทำครั้งเดียวต่อคน') +
                 fig('sign', 'ผัง 4 ลงนาม 1 ครั้ง', 'ข้อ 5–8 คือหัวใจของระบบ: พอร์ทัลสร้าง challenge จากค่าแฮชของหนังสือ SAM ตรวจครบแล้วจึงให้ HSM ลงนาม'), 'tech'))
    P.append(sec('t-state', 'หนังสือมี 8 สถานะ และล็อกทันทีที่มีผู้ลงนามคนแรก', '',
                 fig('state', 'ผัง 5 สถานะของหนังสือ', 'เส้นน้ำเงินคือทางหลัก เส้นแดงคือการตีกลับ ซึ่งต้องเริ่มรอบใหม่เป็นฉบับใหม่'), 'tech', True))
    P.append(sec('t-mech', 'กลไกสำคัญ 7 อย่าง', 'แต่ละกลไกระบุข้อใน TOR และกรณีทดสอบที่ใช้ตรวจรับ', f'<div class="mechs">{mech}</div>', 'tech'))
    P.append(sec('screens', 'หน้าจอ 10 หน้า แบ่งตามผู้ใช้ 4 กลุ่ม',
                 'หน้าที่ผู้ลงนามใช้ออกแบบสำหรับมือถือก่อน หน้าผู้ดูแลใช้บนคอมพิวเตอร์',
                 f'<label class="pick-m"><span>เลือกหน้าจอ</span><select id="pickm">{opts}</select></label><div class="viewer"><div class="picker">{picker}</div><div class="panels">{panels}</div></div><p class="small">ชื่อบุคคลและข้อมูลในภาพจำลองเป็นตัวอย่างสมมติ</p>', 'tech', True))
    P.append(sec('t-api', 'API ผ่านศูนย์กลางทุกเส้น และทดสอบตรวจรับ 9 กรณี', 'ระหว่างระบบยืนยันกันด้วย mTLS หรือ OAuth2 client credentials และมีเอกสาร OpenAPI ทุก endpoint',
                 f'<div class="tbl wide"><table><thead><tr><th>เส้นทาง</th><th>Endpoint</th><th>ใช้ทำอะไร</th></tr></thead><tbody>{api}</tbody></table></div>'
                 f'<h3>กรณีทดสอบตรวจรับ (TOR 6.7.2) กับชุดทดสอบในไฟล์ .md</h3><div class="tbl wide"><table><thead><tr><th class="num">#</th><th>กรณีใน TOR</th><th>.md</th><th>หน้าจอ</th></tr></thead><tbody>{tests}</tbody></table></div>', 'tech'))
    side = ''
    js = """<script>{
const btns=[...document.querySelectorAll('.picker button')],sel=document.getElementById('pickm');
const show=id=>{for(const a of document.querySelectorAll('.scr'))a.hidden=a.id!=='s-'+id;for(const b of btns)b.setAttribute('aria-pressed',b.dataset.s===id);sel.value=id};
for(const b of btns)b.addEventListener('click',()=>show(b.dataset.s));sel.addEventListener('change',()=>show(sel.value));show('enroll');
const vb=[...document.querySelectorAll('.viewsw button')];
const view=v=>{for(const s of document.querySelectorAll('section[data-view]'))s.hidden=v!=='all'&&s.dataset.view!==v;for(const b of vb)b.setAttribute('aria-selected',b.dataset.v===v);
for(const a of document.querySelectorAll('.pagetoc a'))a.hidden=v!=='all'&&a.dataset.view&&a.dataset.view!==v;try{localStorage.setItem('k2view',v)}catch(e){}};
for(const b of vb)b.addEventListener('click',()=>view(b.dataset.v));
let v='present';try{v=localStorage.getItem('k2view')||v}catch(e){}
const h=location.hash.slice(1);const t=h&&document.getElementById(h);if(t&&t.closest('section[data-view]'))v=t.closest('section[data-view]').dataset.view;
view(v);
}</script>"""
    return ''.join(P), side, js


VIEW_OF = {k: ('present' if k in ('present', 'route', 'journey', 'who', 'law') else 'tech') for k, _ in TOC}
