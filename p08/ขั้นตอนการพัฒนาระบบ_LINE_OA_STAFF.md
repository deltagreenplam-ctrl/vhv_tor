# โครงการ ก-8 ระบบปฏิบัติงานเจ้าหน้าที่ผ่าน LINE OA (LINE OA STAFF) — เอกสารเตรียมสร้างโปรเจกต์

> ใช้คู่กับ TOR `TOR_ระบบปฏิบัติงานเจ้าหน้าที่ผ่าน_LINE_OA_STAFF.docx` เลขข้อในวงเล็บอ้างถึง TOR
> ชื่อซอฟต์แวร์ในเอกสารนี้เป็นตัวอย่างประกอบการพัฒนา ไม่ได้ระบุใน TOR
> งบประมาณ 1,000,000 บาท รวม VAT · 2 งวด [40]/[60] · ค่า LINE OA สมาคมจ่ายเอง (TOR 3, 6.2.9 (7))

---

## 0. สรุปโจทย์

- หน้าจอปฏิบัติงานของ **เจ้าหน้าที่** (จังหวัด / Triple C / ส่วนกลาง) — ไม่ใช่ของสมาชิก
- **LINE OA แยก** สำหรับเจ้าหน้าที่ (ไม่ใช้ OA เดียวกับสมาชิก ก-9)
- **LIFF + Web App ชุดเดียวกัน**: เจ้าหน้าที่จังหวัดใช้บนมือถือใน LINE, ส่วนกลางใช้บนคอมพิวเตอร์
- ทุกอย่างอยู่บน **server ของสมาคม** (กล่อง "clouds" ในแผนภาพ = server สมาคม) LINE ใช้แค่ login, Rich Menu และข้อความแจ้งเตือนที่ไม่มีข้อมูลส่วนบุคคล
- ก-8 **ไม่เก็บข้อมูลซ้ำ**: สมาชิกอยู่ ก-7, เรื่องอยู่ ก-6, ไฟล์อยู่ ก-10, ใบหน้าอยู่ ก-5 — ก-8 เก็บแค่บัญชีเจ้าหน้าที่, การผูก LINE, กล่องสอบถาม, Broadcast, กฎ AI, Log
- แกนหลักตาม OAG 4.5.2 = **กล่องสอบถามและประสานงาน** (TOR 6.2.8)
- Biometric ระยะ 1: เก็บข้อมูลผ่านเจ้าหน้าที่เท่านั้น (สมัครใหม่ / ใบเปลี่ยนแปลง / ลงทะเบียน LINE ใหม่)

## 1. แผนการดำเนินงาน (ส่งภายใน 15 วันหลังลงนาม — TOR 6.3.1)

| ระยะ | งาน | ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 ศึกษา | สัมภาษณ์ จนท.จังหวัด 3 จังหวัด, Triple C, ส่วนกลาง; รวบรวมประเภทเรื่องสอบถาม; ตรวจสถานะ API ก-5/6/7/10 | Project Plan, SRS + Workflow | 1 |
| 2 ออกแบบ | Role/scope, ขั้นตอนผูกบัญชี, Rich Menu 4 ชุด, API contract, mockup | Tech Spec, API doc (OpenAPI), mockup, test plan | 1 |
| 3 พัฒนา | ตาม §3–§7 ด้านล่าง; ตั้ง LINE OA/Login/LIFF ในนามสมาคม | ระบบบน staging | 2 |
| 4 ทดสอบ/นำร่อง | UAT + load 300 + นำร่อง [3] จังหวัด | รายงานทดสอบ | 2 |
| 5 ติดตั้ง/อบรม | production, อบรม จนท. [2] รุ่น (ออนไลน์ได้) + admin [1] รุ่น | คู่มือ, source code | 2 |

**ลำดับ release ภายใน** (ใช้ feature flag, TOR 6.2.1 (6), 6.2.13 (5))
1. ลงทะเบียน จนท. + Rich Menu + กล่องสอบถาม + ประกาศ/Broadcast — ใช้ได้ทันทีแม้ระบบอื่นยังไม่เสร็จ
2. ตรวจสอบสมาชิก + Dashboard (รอ ก-7)
3. งานสมาชิก/เอกสาร + ติดตามสถานะ (รอ ก-5, ก-6, ก-10, ก-1, ก-2)
4. AI เสิร์ฟปัญหา (กฎก่อน, ต่อ ก-3 ทีหลัง)

## 2. สถาปัตยกรรม

```
 LINE app ──(LIFF)──┐                              ┌── ก-7 VHV Hub (สมาชิก)
 Browser ───────────┼─> Reverse proxy ─> BFF API ──┼── ก-5 Biometric
 LINE Platform ─────┘    (HTTPS)         │         ├── ก-6 Tracking (case)
   webhook/push                          │         ├── ก-10 File Directory
                                         │         ├── ก-1 E-Doc / ก-2 E-Sign
                      PostgreSQL  Redis/Queue      ├── ก-3 AI (on-prem)
                      (ก-8 เท่านั้น) (broadcast)     └── ก-4 Call Center (ticket)
```

- **BFF (Backend-for-Frontend)**: ตัวเดียวที่ LIFF คุยด้วย ตรวจ session + role + scope จังหวัด แล้วเรียกระบบปลายทางพร้อม header `X-On-Behalf-Of: <staff_id>` และ `X-Scope: <province codes>` ให้ปลายทางตรวจซ้ำ (TOR 6.2.13 (3))
- ออกไปภายนอกได้ **เฉพาะ** `api.line.me`, `api-data.line.me`, `access.line.me` (egress allowlist ที่ firewall)
- ไม่มี CDN ภายนอก: ฝัง LIFF SDK และ font ไว้ในเครื่องเอง (ยกเว้น SDK ที่ต้องโหลดจาก LINE ตามข้อกำหนดของ LIFF — ตรวจเวอร์ชันปัจจุบันตอนพัฒนา)

### 2.1 Stack ตัวอย่าง

| ชั้น | ตัวอย่าง |
| --- | --- |
| Frontend | React + Vite (หรือ Vue/Nuxt), Tailwind, `@line/liff` |
| BFF | Node.js (NestJS/Fastify) หรือ Python (FastAPI) |
| DB | PostgreSQL 16 |
| Queue/Cache | Redis + BullMQ / RQ |
| Proxy | Nginx (TLS, rate limit, เปิดแค่ `/liff`, `/webhook`, `/api`) |
| Monitoring | Prometheus + Grafana (on-prem) |
| Container | Docker Compose (หรือ k3s ถ้าสมาคมมี) |

### 2.2 เครื่องขั้นต่ำ (แจ้งสมาคม — TOR 6.5.2)

- App: 4 vCPU / 8 GB RAM / 100 GB SSD
- DB: 4 vCPU / 8 GB / 200 GB SSD (+ ที่เก็บ backup แยก)
- โดเมน + TLS certificate สาธารณะ (LINE เรียก webhook และ LIFF endpoint ต้องเป็น HTTPS ที่เข้าถึงจากอินเทอร์เน็ตได้)

## 3. โครงสร้าง Repository

```
line-oa-staff/
├─ apps/
│  ├─ web/            # SPA เดียว ใช้ทั้ง LIFF และ browser
│  │  ├─ src/pages/   home, member, inquiry, filing, tracking, dashboard, announce, admin
│  │  └─ src/lib/liff.ts
│  └─ bff/
│     ├─ src/auth/        # line-idtoken verify, session, pin, step-up
│     ├─ src/scope/       # RBAC + province scope guard
│     ├─ src/connectors/  # hub(ก-7) bio(ก-5) track(ก-6) files(ก-10) edoc esign ai cc
│     ├─ src/inquiry/
│     ├─ src/broadcast/   # audience, quota, scheduler, templates
│     ├─ src/webhook/     # LINE webhook + events from ก-x
│     ├─ src/issues/      # AI landing-page rules
│     └─ src/audit/
├─ richmenu/          # json + png 4 ชุด (unverified, province, triplec, central)
├─ infra/             # docker-compose, nginx, backup scripts
├─ docs/              # SRS, tech spec, openapi.yaml, manuals
└─ tests/             # unit, integration, e2e (Playwright), load (k6)
```

## 4. Data Model

```sql
staff(staff_id PK, full_name, position, role,          -- province | triplec | central | admin
      province_codes text[], district_codes text[] NULL, region_code,
      status, created_at)

line_binding(id PK, staff_id FK, line_user_id UNIQUE,
      bound_at, invite_id FK, bio_verify_ref, revoked_at, revoked_by)

invite(invite_id PK, staff_id FK, code_hash, expires_at, used_at, issued_by)

staff_pin(staff_id PK, pin_hash, failed_count, locked_until)

session(sid PK, staff_id, channel,                   -- liff | web
      created_at, last_seen, pin_verified_until, stepup_until)

inquiry(inquiry_no PK, from_staff, to_unit, assignee, category,
      province_code, member_ref NULL, case_no NULL, file_ids text[],
      status,                                         -- new|accepted|answered|forwarded|closed
      sla_due_at, source,                             -- staff | call_center
      created_at, closed_at)
inquiry_message(id, inquiry_no FK, author, body, file_ids, action, created_at)
faq(id, category, question, answer, active)

broadcast(id PK, audience jsonb,                      -- {all|province[]|region[]|role[]}
      template_id, body, link, created_by, approved_by,
      send_at, recipients, messages_used, status)
quota_setting(month, cap_messages)

issue_rule(id, code, name, condition jsonb, advice, target_menu, active)

audit_log(id, ts, staff_id, channel, ip, action, object_type, object_ref,
      prev_hash, hash)                                -- hash chain, append-only
```

- `member_ref`, `case_no`, `file_ids` = รหัสอ้างอิงเท่านั้น ไม่เก็บชื่อ/เลขบัตรสมาชิก (TOR 6.2.13 (2))
- `audit_log` revoke UPDATE/DELETE ที่ระดับ DB role + hash chain ตรวจการแก้ไข (TOR 6.2.11 (3))

## 5. ตรรกะสำคัญ

### 5.1 ผูกบัญชีเจ้าหน้าที่ (TOR 6.2.2)

```
Admin สร้าง staff → ออก invite (ใช้ครั้งเดียว, อายุ [72] ชม.)
จนท. add friend OA → Rich Menu "unverified" → กด "ลงทะเบียนเจ้าหน้าที่"
LIFF: liff.init → liff.getIDToken() → POST /auth/line {idToken}
BFF: POST https://api.line.me/oauth2/v2.1/verify (id_token, client_id) → sub = line_user_id
จนท. กรอก invite + เลขบัตร → BFF ตรวจ invite → redirect ไปหน้า ก-5 (face+liveness, token อายุสั้น)
ก-5 callback ผลผ่าน + bio_verify_ref → ตั้ง PIN 6 หลัก
สร้าง line_binding → link Rich Menu ตาม role (POST /v2/bot/user/{userId}/richmenu/{id})
audit: bind
```

ยกเลิกการผูก: set `revoked_at` → ลบ session ทั้งหมด → link Rich Menu "unverified" (TOR 6.2.2 (6), test 6.6.2 (4))

### 5.2 Session และ step-up (TOR 6.2.2 (4)(5))

| งาน | ต้องมี |
| --- | --- |
| เปิด LIFF, ประกาศ, dashboard | session ปกติ ([8] ชม., HttpOnly cookie) |
| เปิดข้อมูลรายสมาชิก, ผลหักเงิน | `pin_verified_until` > now ([15] นาที) |
| ยื่นคำขอรับเงิน / แก้ผู้รับผลประโยชน์ / สมัคร | PIN + ยืนยันสมาชิกผ่าน ก-5 |
| ลงนาม | ตาม ก-2 |

PIN ผิด 5 ครั้ง → ล็อก 15 นาที

### 5.3 Scope guard (ทุก request)

```ts
function assertScope(staff, provinceCode) {
  if (staff.role === 'central') return;                       // + ตรวจฝ่ายถ้ากำหนด
  if (staff.role === 'triplec' && regionOf(provinceCode) === staff.region_code) return;
  if (staff.role === 'province' && staff.province_codes.includes(provinceCode)) return;
  throw Forbidden();
}
```

- ค้นหาสมาชิก: BFF ส่ง `X-Scope` ไป ก-7 ให้กรองที่ต้นทาง และกรองซ้ำผลที่ได้
- เลขบัตร mask `1-xxxx-xxxxx-23-4` ยกเว้น step-up แล้ว (TOR 6.2.4 (3))
- ทุกการเปิดรายสมาชิก → `audit_log(action='member.view')`

### 5.4 AI เสิร์ฟปัญหา (TOR 6.2.5)

```
GET /members/{ref}/issues
  signals = hub.getMember(ref) + hub.getDeductions(ref) + track.listCases(ref) + files.checklist(ref)
  issues  = issue_rule.filter(active).map(r => evaluate(r.condition, signals))
  (optional) ai.summarize(issues, signals_without_pii)   # ก-3 on-prem
  return issues sorted by severity
```

ตัวอย่าง rule (`condition` jsonb):
- `{"field":"arrears_rounds","op":">=","value":2}` → "ค้างชำระ" → ปุ่มไปหน้าติดตามการหักเงิน
- `{"field":"status","op":"=","value":"near_terminate"}` → "ใกล้พ้นสภาพ"
- `{"field":"beneficiary_count","op":"=","value":0}` → "ไม่มีผู้รับผลประโยชน์" → ใบเปลี่ยนแปลง
- `{"field":"case.status","op":"=","value":"returned"}` → "เรื่องถูกส่งกลับ" → เปิดเรื่อง

### 5.5 งานสมาชิก/เอกสาร (TOR 6.2.6)

1. เลือกแบบฟอร์มจาก ก-1 (form_id + version)
2. ถ่ายภาพ: `<input type="file" accept="image/*" capture="environment">` → บีบอัด (max 1600px, JPEG 0.8) → `POST /files` (BFF stream ไป ก-10) → ได้ `file_id`
3. checklist เอกสารตามประเภทคำขอ → ห้ามส่งถ้าไม่ครบ
4. ส่ง → `track.createCase({type, member_ref, file_ids, province})` → `case_no`
5. ต้องลงนาม → ก-2 คืนลิงก์ลงนาม → แจ้ง LINE
6. ฉบับร่างเก็บใน `draft` table (ไม่ใช่ localStorage เพราะ LIFF webview ไม่คงที่)

### 5.6 กล่องสอบถาม (TOR 6.2.8)

```
new ──accept──> accepted ──answer──> answered ──close──> closed
  \                 \──forward(to_unit)──> new (assignee ใหม่)
   \──(SLA due)──> แจ้งเตือน assignee + หัวหน้า
```

- routing: `category × province → unit` (ตาราง config) province→Triple C ของเขต → central ตามฝ่าย
- ก่อนส่ง: ค้น `faq` ด้วยคำในหัวเรื่อง (pg_trgm) แสดงคำตอบที่ใกล้เคียง
- ก-4 ส่งต่อ: `POST /integration/inquiries {source:'call_center', ticket_no, province, member_ref}`
- แจ้งเตือน LINE เฉพาะ "มีเรื่องใหม่/มีคำตอบ เลขที่ INQ-xxxx" + ลิงก์ LIFF

### 5.7 Broadcast และโควตา (TOR 6.2.9)

- OA เจ้าหน้าที่ส่งด้วย **Multicast** (≤500 userId/ครั้ง) จาก `line_binding` ที่ตรงกลุ่ม ไม่ใช้ broadcast-to-all-friends เพื่อไม่ส่งถึงคนที่ยังไม่ยืนยัน
- ก่อนส่ง: `messages_used = recipients × bubbles` แสดงคู่กับ `GET /v2/bot/message/quota` และ `/quota/consumption` → ถ้า used + this > cap ของเดือน → ไม่อนุญาต
- ขั้นตอน: draft → approve (role ผู้อนุมัติ) → schedule (queue) → send → บันทึกผล
- **สรุปรายสัปดาห์** (cron จันทร์ 08:00): ต่อจังหวัด ดึง count จาก ก-6/ก-7 → Flex message "เรื่องใหม่ x / ค้าง y / ส่งกลับ z / เสร็จ w" + ปุ่ม "ดูสมาชิกที่มีปัญหา" (LIFF deep link) — **ไม่มีชื่อสมาชิก**
- ใช้ Reply API ตอบข้อความเมื่อทำได้ (ไม่นับโควตา push; นโยบาย LINE เปลี่ยนเป็นจำกัด 25,000/เดือน ตั้งแต่ 1 ก.พ. 2570 — ตรวจซ้ำตอนพัฒนา)
- test อัตโนมัติ: regex ตรวจข้อความทุกฉบับก่อนส่ง ไม่มีเลขบัตร 13 หลัก/ชื่อสมาชิก (TOR 6.6.2 (7))

**ประมาณการโควตา** (สมมติ [300] จนท.): สรุปสัปดาห์ 1,200 + ประกาศ ~1,200 + แจ้งเตือน ~6,000 ≈ 8,400 ข้อความ/เดือน → แพ็กเกจ Basic (15,000) พอ; ปรับตามจำนวนจริง

### 5.8 Rich Menu 4 ชุด

| ชุด | ปุ่ม |
| --- | --- |
| unverified | ลงทะเบียนเจ้าหน้าที่ · ติดต่อสมาคม |
| province | หน้าหลัก · ค้นหาสมาชิก · ยื่นเรื่อง/เอกสาร · ติดตามสถานะ · สอบถาม/ประสานงาน · Dashboard |
| triplec | หน้าหลัก · กล่องสอบถามเขต · ติดตามสถานะเขต · Dashboard เขต · ประกาศ · ค้นหาสมาชิก |
| central | (ส่วนใหญ่ใช้ Web) หน้าหลัก · กล่องสอบถาม · Broadcast · Dashboard |

ปุ่มเป็น `uri` → `https://liff.line.me/{liffId}?view=...` ; ทุก view ตรวจสิทธิ์ซ้ำ

### 5.9 Webhook

- ตรวจ `x-line-signature` = Base64(HMAC-SHA256(channelSecret, rawBody)) ก่อน parse (TOR 6.2.12 (2))
- `follow` → ส่งข้อความต้อนรับ + Rich Menu unverified
- `message` → auto-reply/FAQ (Reply API)
- `unfollow` → mark binding inactive (ไม่ลบ)
- ตอบ 200 ทันที แล้วประมวลผลใน queue

## 6. API

### 6.1 ที่ ก-8 เรียกใช้ (ต้องตกลงสเปกกับแต่ละโครงการ)

| ระบบ | endpoint ที่ต้องการ (ตัวอย่าง) |
| --- | --- |
| ก-7 Hub | `GET /members?q=&scope=` · `GET /members/{ref}` · `GET /members/{ref}/deductions` · `GET /stats/province/{code}` |
| ก-5 Biometric | `POST /sessions` (purpose: staff_bind / member_enroll / member_change) → redirect url · callback ผล |
| ก-6 Tracking | `POST /cases` · `GET /cases?member_ref=` · `GET /stats/province/{code}` · events `case.status_changed` |
| ก-10 Files | `POST /files` · `GET /files/{id}/link` (อายุสั้น) |
| ก-1 / ก-2 | `GET /forms/{id}` · `POST /sign-requests` |
| ก-3 AI | `POST /summarize` (ไม่มี PII) |
| ก-4 CC | ส่ง `POST /integration/inquiries` มาที่ ก-8 |

### 6.2 ที่ ก-8 ให้บริการ (`/api/v1/integration`, service token)

- `POST /notify` `{staff_ids|province|role, template, link}` — ระบบอื่นใช้ ก-8 เป็นช่องทางแจ้งเตือน LINE ของเจ้าหน้าที่ (TOR 6.2.13 (4))
- `POST /inquiries` — รับเรื่องจาก ก-4
- `GET /staff/{id}` — ข้อมูลบทบาท/พื้นที่สำหรับระบบอื่นตรวจ scope

Connector ทุกตัวมี timeout 5 วินาที + circuit breaker → หน้าจอแสดง "ระบบ X ไม่พร้อมใช้งานชั่วคราว" เมนูอื่นทำงานต่อ (TOR 6.6.2 (8))

## 7. หน้าจอ

| หน้า | หลัก |
| --- | --- |
| Home | งานรอ, สอบถามค้าง, ประกาศล่าสุด, ทางลัด |
| ค้นหาสมาชิก → หน้าสมาชิก | **กล่องปัญหาที่พบ (AI) อยู่บนสุด** → ข้อมูล, สถานะ, หักเงิน, ประวัติเรื่อง |
| ยื่นเรื่อง | เลือกประเภท → ฟอร์ม → ถ่าย/แนบ → checklist → ยืนยัน |
| ติดตามสถานะ | รายการเรื่องของพื้นที่ กรองตามสถานะ |
| สอบถาม/ประสานงาน | inbox / ส่งเรื่องใหม่ / thread |
| Dashboard | การ์ดตัวเลข + กราฟ, เลือกช่วงเวลา/พื้นที่, ส่งออก PDF/Excel |
| ประกาศ | รายการย้อนหลัง |
| Admin (web) | staff, invite, role/scope, Rich Menu, FAQ, issue rules, templates, broadcast, quota cap, audit |

UI: ปุ่มสูง ≥ 44px, font ไทยฝังในเครื่อง, ปี พ.ศ.

## 8. ความปลอดภัยและ "ไม่ส่งข้อมูลออก"

- Egress firewall: อนุญาตเฉพาะโดเมน LINE ที่จำเป็น
- ข้อความ LINE: เฉพาะเลขที่เรื่อง/จำนวน/ลิงก์ — ไม่มีชื่อ เลขบัตร ยอดเงิน
- Channel secret / access token เก็บใน secret store บนเครื่อง ไม่อยู่ใน repo
- เข้ารหัส column สำคัญ (pgcrypto) + TLS ระหว่าง service
- Admin: รหัสผ่าน + TOTP
- CSP header, ป้องกัน CSRF สำหรับ web (LIFF ใช้ cookie SameSite=None;Secure ต้องตรวจ origin)
- SAST (เช่น Semgrep) + dependency scan ใน CI ก่อน deploy (TOR 6.2.12 (5))
- บัญชี LINE OA / LINE Login channel / LIFF app สร้างในนามสมาคม ผู้รับจ้างได้สิทธิ์ admin ชั่วคราว (TOR 6.8.2)

## 9. ชุดทดสอบตรวจรับ (TOR 6.6.2)

| # | กรณี | วิธี |
| --- | --- | --- |
| 1 | ผูกบัญชีด้วย invite + ก-5, Rich Menu เปลี่ยน; invite ใช้ซ้ำ/หมดอายุไม่ได้ | e2e |
| 2 | จนท.จังหวัด A เปิดสมาชิกจังหวัด B → 403 | integration |
| 3 | ID token ปลอม/หมดอายุ, webhook signature ผิด → ปฏิเสธ | unit + integration |
| 4 | revoke binding → เข้าถึงไม่ได้ทันที | e2e |
| 5 | สอบถาม จังหวัด→Triple C→ส่วนกลาง→ปิด, ประวัติครบ, แจ้งเตือนเกิน SLA | e2e |
| 6 | ยื่นคำขอรับเงิน → case ใน ก-6 + file ใน ก-10 + สถานะแสดงใน ก-8 | integration (mock ถ้าระบบยังไม่พร้อม) |
| 7 | สรุปรายสัปดาห์ไม่มี PII; หยุดเมื่อเกิน cap | unit + e2e |
| 8 | ปิดระบบปลายทาง → ข้อความแจ้ง, เมนูอื่นใช้ได้ | chaos |
| 9 | 300 concurrent users | k6 |
| 10 | จับ traffic ขาออกทุกเมนู → มีแค่โดเมน LINE, ไม่มี PII | tcpdump/proxy log |
| 11 | backup → restore บนเครื่องทดสอบ ครบ | manual |

ใช้ mock server ของ ก-5/6/7/10 (สร้างจาก OpenAPI ที่ตกลงกัน) เพื่อพัฒนาและทดสอบก่อนระบบจริงพร้อม

## 10. Checklist ก่อนเริ่มเขียนโค้ด

- [ ] จำนวนเจ้าหน้าที่จริง (จังหวัด / Triple C / ส่วนกลาง) — ตอนนี้ใช้ [300]
- [ ] สร้าง LINE OA เจ้าหน้าที่ (แยกจากสมาชิก) + LINE Login channel + LIFF app ในนามสมาคม; เลือกแพ็กเกจ
- [ ] โดเมนและ TLS certificate สำหรับ LIFF/webhook บน server สมาคม
- [ ] ขอบเขตสิทธิ์: จนท.จังหวัดเห็นทั้งจังหวัด หรือแยกอำเภอ
- [ ] รายการประเภทเรื่องสอบถาม + ตาราง routing + SLA
- [ ] รายการเอกสารที่ต้องแนบต่อประเภทคำขอ (checklist)
- [ ] เงื่อนไข "ปัญหาที่พบ" ชุดแรก (สมาคมยืนยัน)
- [ ] OpenAPI ของ ก-5, ก-6, ก-7, ก-10 (หรือร่างที่ตกลงกัน) + กำหนดเจ้าของสเปกกลาง
- [ ] จังหวัดนำร่อง [3] จังหวัด
- [ ] นโยบายราคา/โควตา LINE ล่าสุด ณ วันเริ่มงาน
