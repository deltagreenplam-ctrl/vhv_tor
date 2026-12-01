# โครงการ ก-9 ระบบ LINE OA ประธาน อสม. และกรรมการศูนย์ (LINE OA EXECUTIVE) — เอกสารเตรียมสร้างโปรเจกต์

> ใช้คู่กับ `TOR_ระบบ_LINE_OA_ประธาน_อสม_และกรรมการศูนย์_EXECUTIVE.docx` (เลขข้อในวงเล็บ = TOR)
> และ `ขั้นตอนการพัฒนาระบบ_LINE_OA_STAFF.md` (ก-8) — ก-9 เป็น **โมดูลเพิ่มบนแพลตฟอร์ม ก-8**
> งบ 200,000 บาท รวม VAT · 2 งวด [40]/[60] · ค่า LINE OA สมาคมจ่ายเอง

---

## 0. สรุปโจทย์และข้อสรุปที่ยืนยันแล้ว

| ประเด็น | ข้อสรุป |
| --- | --- |
| ผู้ใช้ | ประธาน อสม. ระดับประเทศ / ภาค / จังหวัด / อำเภอ + กรรมการศูนย์ประสานงาน (~[150] คน) |
| ตารางสิทธิ์ | ตามรายงานข้อ 5.2 (ยืนยันแล้ว) |
| Dashboard | **ทุกตำแหน่งเห็นเฉพาะพื้นที่ตน** — สมาชิก, การหักเงิน, ผู้เสียชีวิต, รายการมีปัญหา; ไม่เห็นพื้นที่อื่น |
| LINE OA | **แยก** จาก OA เจ้าหน้าที่ (ก-8) และ OA สมาชิก |
| Biometric ระยะ 1 | ประธาน อสม. **ช่วยเก็บข้อมูลสมาชิกได้** (เปิดสิทธิ์รายคน) งานเข้าคิวให้ จนท.จังหวัดตรวจ |
| รพ.สต. | **สมุดรายชื่อ + กดโทรเท่านั้น** ไม่มีบัญชีในระบบ |
| ไม่อยู่ในขอบเขต | ยื่นคำขอรับเงิน, แจ้งตาย, e-Filing → ส่งต่อให้ จนท.จังหวัดผ่านกล่องสอบถาม ก-8 |

## 1. แผนงาน (TOR 6.3)

| ระยะ | งาน | ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 ศึกษา/ออกแบบ | ยืนยันตารางสิทธิ์, รายการตัวชี้วัด, รูปแบบสมุดรายชื่อ, mockup | Project Plan (15 วัน), ตารางสิทธิ์, KPI list, mockup, test plan | 1 |
| 2 พัฒนา | §3–§6 ด้านล่าง; สร้าง OA/LIFF ผู้บริหารในนามสมาคม | staging | 2 |
| 3 ทดสอบ/นำร่อง | UAT + ผู้บริหารนำร่อง [10] คน | รายงานทดสอบ | 2 |
| 4 ติดตั้ง/อบรม | production, อบรมออนไลน์ 1 รุ่น, admin [3] คน | คู่มือย่อ/วิดีโอ, source | 2 |

**เงื่อนไขก่อนเริ่ม**: ก-8 ส่งมอบงวด 1 แล้ว (Tech Spec + OpenAPI + repo) — ถ้ายังไม่เสร็จ ใช้เอกสารออกแบบ ก-8 ที่สมาคมเห็นชอบ (TOR 6.1 วรรคท้าย)

## 2. สถาปัตยกรรม (ต่อยอด ก-8)

```
 LINE (OA ผู้บริหาร) ──LIFF app #2──┐
 Browser ───────────────────────────┼──> BFF เดิมของ ก-8  ──> ก-7 / ก-6 / ก-5 / ก-3 / ก-10
 LINE webhook (channel #2) ─────────┘      + โมดูล exec/*
                                     PostgreSQL เดิม (+ ตาราง exec_*)
```

- **ใช้ร่วม**: server, DB, BFF, auth (ID token verify, PIN, session), connectors, inquiry, broadcast engine, issue rules, audit
- **แยก**: LINE OA channel + Messaging API token, LINE Login channel/LIFF ID, Rich Menu ชุดผู้บริหาร
- BFF รู้จัก channel จาก `aud` ของ ID token → map เป็น `app = staff | exec`
- **ไม่ต้องจัดเครื่องเพิ่ม** โดยทั่วไป (ผู้ใช้ ~150) — เพิ่มแค่ disk สำหรับ snapshot สถิติ

## 3. Data Model (เพิ่มจาก ก-8)

```sql
exec_user(exec_id PK, full_name, position,            -- national|region|province|district|center_committee
      area_type, area_codes text[],                   -- region/province/district/center codes
      term_start, term_end, status,
      bio_collector boolean DEFAULT false,            -- เปิดสิทธิ์เก็บ biometric รายคน (TOR 6.2.7)
      l3_enabled boolean)                             -- override ระดับรายละเอียด (เช่น ประธานประเทศ)

exec_binding(id, exec_id FK, line_user_id UNIQUE, bound_at, invite_id, bio_verify_ref, revoked_at)
exec_consent(id, exec_id, terms_version, accepted_at, ip)

role_policy(position, data_level_max,                 -- 1 ภาพรวม | 2 รายชื่อ | 3 รายละเอียด
      can_export_l1 boolean)                          -- ค่าตั้งต้นตามตาราง 5.2 แก้ได้ใน admin

area_snapshot(snap_date, area_type, area_code,
      members_active, members_new, members_terminated, deaths,
      deduct_due, deduct_ok, deduct_rate, arrears, near_terminate,
      claims_open, claims_paid, claims_avg_days, issues_count,
      PRIMARY KEY(snap_date, area_type, area_code))

contact_directory(id, org_type,                       -- association|center|province_staff|rpst
      org_name, contact_name, phone, email,
      province_code, district_code, subdistrict_code, active)

bio_task(id, member_ref, task_type, collected_by_exec, collected_at,
      bio_ref, status, reviewed_by_staff, reviewed_at) -- คิวให้ จนท.จังหวัดตรวจ
```

ตารางสิทธิ์เริ่มต้น (`role_policy`, ยืนยันแล้ว):

| position | ขอบเขต | data_level_max |
| --- | --- | --- |
| national | ทั้งประเทศ | 2 (3 เมื่อ `l3_enabled`) |
| region | จังหวัดในภาค | 2 |
| province | จังหวัด | 3 |
| district | อำเภอ | 3 |
| center_committee | เขตศูนย์ | 2 |

## 4. ตรรกะสำคัญ

### 4.1 Area guard (ทุก request) — "เห็นเฉพาะพื้นที่ตน" (TOR 6.2.3 (3))

```ts
function allowedArea(u: ExecUser, target: {type: AreaType, code: string}): boolean {
  // target ต้องอยู่ "ภายใน" area ของ u (เท่ากันหรือลูก) — ไม่มี sibling, ไม่มี parent
  return u.area_codes.some(a => isWithin(target, {type: u.area_type, code: a}));
}
function maxLevel(u: ExecUser) {
  const p = rolePolicy[u.position];
  return u.l3_enabled ? 3 : p.data_level_max;
}
```

- Dashboard endpoint รับ `area` → ถ้าไม่ใช่พื้นที่ตนหรือลูก → 403 (test 6.6.2 (2))
- ค้นหาสมาชิก: ส่ง `X-Scope` ไป ก-7 + กรองผลซ้ำ
- L2: mask เลขบัตร `1-xxxx-xxxxx-23-4`; L3: ต้อง `pin_verified_until > now` + watermark ชื่อผู้ดู + audit `member.view.l3`
- Export: อนุญาตเฉพาะ endpoint ภาพรวม (`/exec/dashboard/export`) ไม่มี export ระดับรายชื่อในโค้ดเลย (test 6.6.2 (5))

### 4.2 Dashboard (TOR 6.2.5)

- Job รายวัน 02:00: ดึงสถิติจาก ก-7 `GET /stats/{area_type}/{code}` และ ก-6 `GET /stats/...` สำหรับทุกพื้นที่ทุกระดับ → upsert `area_snapshot`
- หน้าจอ: การ์ด 4 ตัวหลัก (สมาชิก / หักเงิน % / เสียชีวิตเดือนนี้ / รายการมีปัญหา) + ลูกศรเทียบเดือนก่อน + กราฟ 12 เดือน
- Drill-down ภายในพื้นที่ตน: ประเทศ → ภาค → จังหวัด → อำเภอ → ตำบล → รายชื่อ (หยุดตาม `maxLevel`)
- "รายการมีปัญหา": ใช้ `issue_rule` ของ ก-8 ประเมินต่อสมาชิก (ผลเก็บใน ก-8 job เดิม) แล้วนับ/แสดงรายการตามพื้นที่
- สรุปปัญหาพื้นที่ (TOR 6.2.6 (2)): rule เทียบเกณฑ์ เช่น `arrears > prev*1.3` → "ค้างชำระเพิ่ม 30%"; ก-3 เรียบเรียงจากตัวเลขรวมเท่านั้น
- ตรวจรับ 6.6.2 (6): script เทียบ snapshot กับ query ตรงใน ก-7 วันทดสอบ

### 4.3 ผูกบัญชีและวาระ (TOR 6.2.2)

ขั้นตอนเหมือน ก-8 §5.1 (invite → LIFF → verify ID token → ก-5 face → PIN) + เพิ่ม:
1. หน้า **ข้อตกลงรักษาความลับ** ก่อนเข้าระบบครั้งแรก → `exec_consent` (บังคับยอมรับใหม่เมื่อ `terms_version` เปลี่ยน)
2. Job รายวัน: `term_end - 30 วัน` → แจ้ง admin; `term_end < today` → revoke binding + ลบ session + Rich Menu "unverified" (test 6.6.2 (4))

### 4.4 Biometric ระยะ 1 (TOR 6.2.7)

- เมนูแสดงเฉพาะ `bio_collector = true` (test 6.6.2 (7))
- ใช้หน้าจอเก็บข้อมูลของ ก-8 (สมัครใหม่ / ใบเปลี่ยนแปลง / ลงทะเบียน LINE ใหม่) → ก-5 session `purpose=member_*`, `operator=exec:<id>`
- ผลลัพธ์ไม่ไปอนุมัติทันที → `bio_task(status='pending_review')` → แสดงในคิวของ จนท.จังหวัด (ก-8) → staff approve/reject

### 4.5 ติดต่อสื่อสาร (TOR 6.2.8)

- กล่องสอบถาม ก-8: เพิ่ม `from_app='exec'` และปลายทาง `association | center | province_staff | exec_peer`
- ปุ่ม "ส่งต่อให้ จนท.จังหวัด" บนหน้าสมาชิก → สร้าง inquiry พร้อม `member_ref`
- สมุดรายชื่อ: กรองตามพื้นที่ผู้ใช้; ปุ่มโทร `<a href="tel:0812345678">`; admin นำเข้า CSV (`org_type,org_name,contact_name,phone,email,province_code,district_code,subdistrict_code`)
- **รพ.สต. = รายชื่อเท่านั้น** ไม่มีบัญชี ไม่มี inquiry ปลายทาง

### 4.6 Broadcast (TOR 6.2.9)

- ใช้ engine ก-8 กับ channel token ของ OA ผู้บริหาร; audience = position / region / province / center
- ประกาศแบบ "ต้องรับทราบ": postback `ack:<broadcast_id>` → ตาราง `broadcast_ack` → รายงานผู้ยังไม่รับทราบ
- สรุปรายสัปดาห์/เดือน: Flex การ์ดตัวเลขรวมจาก `area_snapshot` ของพื้นที่ผู้รับ + ปุ่มเปิด Dashboard — ไม่มีชื่อสมาชิก
- โควตา: ~[150] คน × ~[20] ข้อความ ≈ 3,000/เดือน → แพ็กเกจ Basic (15,000) ของ OA ผู้บริหาร

### 4.7 Rich Menu ผู้บริหาร

| ชุด | ปุ่ม |
| --- | --- |
| unverified | ลงทะเบียนผู้บริหาร · ติดต่อสมาคม |
| exec | ภาพรวมพื้นที่ · ค้นหาสมาชิก · รายการมีปัญหา · ติดต่อ/สมุดรายชื่อ · ประกาศ · (เก็บ Biometric — เฉพาะผู้ได้รับมอบหมาย) |

ใช้ 2 ภาพ Rich Menu สำหรับ exec (มี/ไม่มีปุ่ม Biometric) แล้ว link ตาม `bio_collector`

## 5. API ที่เพิ่ม (`/api/v1/exec/*`)

| Method | Path | หมายเหตุ |
| --- | --- | --- |
| GET | `/exec/me` | ตำแหน่ง พื้นที่ ระดับสิทธิ์ เมนู |
| GET | `/exec/dashboard?area=province:10` | การ์ด + แนวโน้ม 12 เดือน (area guard) |
| GET | `/exec/dashboard/children?area=...` | ตัวเลขของพื้นที่ลูก (drill-down) |
| GET | `/exec/dashboard/export?area=&fmt=pdf\|xlsx` | L1 เท่านั้น |
| GET | `/exec/issues?area=` | รายการมีปัญหา (L2) |
| GET | `/exec/members?q=` · `/exec/members/{ref}` | L2 / L3 (+PIN) |
| POST | `/exec/members/{ref}/forward` | สร้าง inquiry ถึง จนท.จังหวัด |
| GET | `/exec/contacts?type=` | สมุดรายชื่อในพื้นที่ |
| POST | `/exec/consent` | ยอมรับข้อตกลง |
| Admin | `/admin/exec-users`, `/admin/role-policy`, `/admin/contacts/import`, `/admin/kpi`, `/admin/exec-audit` | |

## 6. ชุดทดสอบตรวจรับ (TOR 6.6.2)

| # | กรณี | วิธี |
| --- | --- | --- |
| 1 | invite + ก-5 + ข้อตกลง ก่อนเห็นข้อมูล | e2e |
| 2 | ทุกตำแหน่งเห็นเฉพาะพื้นที่ตน; เรียก area อื่น → 403 (ทั้ง sibling และ parent) | integration, matrix ทุก position |
| 3 | ไม่มีสิทธิ์ L3 → เปิดรายละเอียดไม่ได้; มีสิทธิ์ → ต้อง PIN | e2e |
| 4 | พ้นวาระ/ระงับ → เข้าไม่ได้ทันที | e2e + job |
| 5 | export ไม่มี PII | unit (scan ไฟล์ผลลัพธ์หาเลข 13 หลัก/ชื่อ) |
| 6 | ตัวเลข Dashboard = ก-7 ณ วันทดสอบ | script เทียบ |
| 7 | bio_collector เก็บได้ → เข้าคิว จนท.; คนอื่นไม่เห็นเมนู | e2e |
| 8 | ส่งเรื่องถึงศูนย์/สมาคมได้เลขที่; กดโทร รพ.สต. | e2e (มือถือจริง) |
| 9 | ข้อความ LINE ไม่มี PII | unit ก่อนส่ง |

## 7. ประมาณการงาน (ภายในงบ 200,000)

| ส่วน | วันคน (ประมาณ) |
| --- | --- |
| ออกแบบสิทธิ์/KPI/mockup | 4 |
| Auth exec + consent + วาระ | 3 |
| Area guard + role_policy + admin | 4 |
| Snapshot job + Dashboard + drill-down + export | 8 |
| สมุดรายชื่อ + forward + inquiry exec | 3 |
| Biometric collector + คิว | 2 |
| OA/Rich Menu/Broadcast ack | 2 |
| ทดสอบ + นำร่อง + อบรม + คู่มือ | 6 |
| **รวม** | **~32 วันคน** |

ถ้าผู้รับจ้างคนละรายกับ ก-8 ให้บวกเวลาเรียนรู้แพลตฟอร์ม ~5–8 วันคน — เสี่ยงเกินงบ

## 8. Checklist ก่อนเริ่มเขียนโค้ด

- [ ] รายชื่อผู้บริหาร + ตำแหน่ง + พื้นที่ + วาระ (ไฟล์นำเข้า)
- [ ] จำนวนผู้ใช้จริง (ตอนนี้ [150])
- [ ] สร้าง LINE OA ผู้บริหาร + LINE Login channel + LIFF app ในนามสมาคม; เลือกแพ็กเกจ
- [ ] ข้อความข้อตกลงรักษาความลับ (DPO ยืนยัน) + ฐาน PDPA
- [ ] รายการตัวชี้วัดชุดแรก + นิยามแต่ละตัว (เช่น "อัตราหักเงินสำเร็จ" นับอย่างไร)
- [ ] รายชื่อผู้ได้รับมอบหมายเก็บ Biometric
- [ ] ไฟล์สมุดรายชื่อ รพ.สต. / ศูนย์ / จังหวัด
- [ ] API สถิติรายพื้นที่ของ ก-7 และ ก-6 (เพิ่มในสเปก ก-8 ถ้ายังไม่มี)
- [ ] ผู้บริหารนำร่อง [10] คน
