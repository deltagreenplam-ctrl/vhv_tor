# โครงการ ก-7 ระบบศูนย์กลางการสื่อสารและข้อมูลสมาชิก (VHV HUB) — เอกสารเตรียมสร้างโปรเจกต์

> ใช้คู่กับ `TOR_ระบบศูนย์กลางการสื่อสาร_VHV_HUB.docx` (เลขข้อในวงเล็บ = TOR)
> งบ 800,000 บาท รวม VAT **รวมเครื่องแม่ข่าย 1 เครื่อง** · 2 งวด 40/60
> ต้นแบบ: TOR ศูนย์ช่วยเหลือสังคม พม. (Omni Channel, API Key, Supervisor) + TOR บัตรส่งเสริม BOI (Central DB, versioning, data security)

---

## 0. ข้อสรุปที่ยืนยันแล้ว

| ประเด็น | ข้อสรุป |
| --- | --- |
| Hardware | เครื่องแม่ข่าย **1 เครื่อง** อยู่ในงบ 800,000 — เป็น **server หลักของสมาคม** |
| โครงการอื่น | TOR ที่เขียนว่า "สมาคมจัดหาเครื่องแม่ข่าย" = เครื่องเสมือนบน server ของ ก-7 |
| LINE OA | ก-7 ไม่ได้เป็นเจ้าของ OA; Hub **เชื่อม** LINE OA ของสมาคมเข้ากล่องข้อความรวม |
| ระบบเดิม | Hub **อ่านและปรับปรุงกลับ** ได้ (ตามกลุ่มข้อมูลที่สมาคมกำหนด) |
| SMS | **ไม่ใช้** |
| สถานที่ติดตั้ง | ตามที่สมาคมกำหนด |
| งวด | 40 / 60 (งวด 1 รวมเครื่องที่ติดตั้งพร้อมใช้) |
| แผน | ผู้เสนอเสนอแผนในข้อเสนอ (7.2) + ยืนยันภายใน 15 วัน **ก่อนซื้อเครื่อง** (6.4.2) |

## 1. ข้อควรระวังเรื่องงบ
เครื่อง 1 เครื่องที่รองรับ ~11 ระบบ (RAID, PSU คู่, RAM พอ) กินงบส่วนใหญ่ของ 800,000 — ข้อเสนอต้องแยกราคา HW/SW (6.3.1) เพื่อให้สมาคมเห็นว่าเหลือค่าพัฒนาเท่าไร ถ้าค่าพัฒนาเหลือน้อยเกินไป ให้ลดโมดูลรอง (เช่น รายงาน, บอท) ไปเฟสถัดไปแทนการลดคุณภาพทะเบียนกลาง/API

## 2. Hardware (TOR 6.3) — ตัวอย่างประมาณการขนาด (ผู้เสนอต้องคำนวณเอง)

| ทรัพยากร | ประมาณการขั้นต่ำ | เหตุผล |
| --- | --- | --- |
| CPU | 2 × 16 cores (หรือ 1 × 32) | ~11 VM เล็ก-กลาง + DB |
| RAM | 256 GB | DB กลาง 32 GB + Hub 16 GB + VM อื่นเฉลี่ย 8–16 GB |
| Disk | SSD RAID 10 ใช้ได้ ≥ 4 TB | DB + ไฟล์ ก-10 + snapshot |
| อื่น ๆ | PSU คู่, iDRAC/iLO/IPMI, NIC 10GbE × 2 | ดูแลระยะไกลภายใน |
| Backup | NAS/ดิสก์แยกตามที่สมาคมกำหนด | 3-2-1 อย่างน้อยสำเนา offsite 1 ชุดที่สมาคมถือ |

> ถ้า ก-3 AI ต้องใช้การ์ดประมวลผล ให้เลือก chassis ที่มีช่องรองรับไว้ (ไม่ต้องซื้อการ์ดในโครงการนี้)

### 2.1 การแบ่งเครื่องเสมือน (ตัวอย่าง)
| VM | โครงการ | vCPU / RAM |
| --- | --- | --- |
| hub-db | PostgreSQL กลาง (Member Master) | 8 / 32 GB |
| hub-app | API Gateway, Inbox, Event, Adapter, Keycloak | 8 / 16 GB |
| edoc | ก-1 (+ ก-2) | 4 / 16 GB |
| staff-line | ก-8 / ก-9 | 4 / 8 GB |
| tracking | ก-6 | 4 / 8 GB |
| bio | ก-5 | 4 / 8 GB |
| callcenter | ก-4 | 4 / 8 GB |
| files | ก-10 | 4 / 8 GB |
| ai | ก-3 (CPU ถ้าไม่มีการ์ด) | 8 / 64 GB |
| monitor | Prometheus/Grafana/Loki | 2 / 8 GB |
| dmz-proxy | Reverse proxy รับ webhook LINE/LIFF | 2 / 4 GB |

Hypervisor ตัวอย่าง: Proxmox VE (open source) — snapshot ก่อนอัปเดต, backup job ไป NAS

### 2.2 เครือข่าย
```
Internet ──> Firewall ──> DMZ: dmz-proxy (443 เท่านั้น: /line/webhook, /liff)
                    └──> LAN ภายใน: hub-app, hub-db, VM โครงการอื่น, ระบบเดิม
egress: อนุญาตเฉพาะ api.line.me, api-data.line.me, access.line.me (+ SMTP ภายในถ้าใช้อีเมล)
```

## 3. Software (TOR 6.2)

### 3.1 สถาปัตยกรรม
```
 LINE OA สมาคม ─webhook─> dmz-proxy ─> Channel Connector ─┐
 Email / Web form ───────────────────> Channel Connector ─┼─> Unified Inbox ─> Agent UI (Web)
 ก-4 Call Center ───── API ──────────────────────────────┘        │
                                                                    ├─> เปิดเรื่อง ก-6
 ระบบ ก-1..ก-11 ── API key ──> API Gateway ──> Member Master (PostgreSQL)
                                     │               │ versions, RLS, pgcrypto
                                     │               └─ outbox ─> Event Bus ─> webhook ระบบที่ลงทะเบียน
 ระบบเดิม <── Adapter (API / DB / file) ──> Sync Engine ──> Member Master + Reconcile report
 SSO: Keycloak ใช้ร่วมทุกระบบ · Audit: append-only + hash chain
```

### 3.2 ตัวอย่างซอฟต์แวร์ (open source, .md เท่านั้น)
API Gateway: Kong / APISIX · DB: PostgreSQL 16 · Event: NATS / RabbitMQ · Inbox: พัฒนาเอง หรือ Chatwoot (self-host) · SSO: Keycloak · Sync/CDC: Debezium หรือ job ตามรอบ · Monitor: Prometheus + Grafana + Loki

### 3.3 Data Model หลัก
```sql
member(member_ref PK, national_id_enc, national_id_hash, name_th, birth_date,
       status, province_code, district_code, joined_at, terminated_at,
       source_system, updated_at, version)
member_version(member_ref, version, data jsonb, changed_by, source_system,
       ref_doc_no, changed_at)                         -- ทุกการแก้ (TOR 6.2.2 (3))
beneficiary(id, member_ref, name_enc, relation, share_pct, valid_from, valid_to)
deduction(member_ref, round, amount, status, posted_at)  -- อาจ sync จากระบบเดิม
channel_binding(member_ref, channel, external_id, verified_at, verify_ref)  -- LINE userId ฯ

api_client(id, system, key_hash, scopes text[], rate_limit, expires_at, revoked_at)
event_subscription(id, client_id, url, events text[], secret)
outbox(id, event, payload, created_at, sent_at, attempts)

conversation(id, channel, external_user, member_ref NULL, category, province_code,
       assignee, status, sla_due_at, case_no NULL, opened_at, closed_at)
message(id, conversation_id, direction, author, body, attachments, sent_at)  -- append-only
canned_reply(id, category, title, body, active)
bot_faq(id, intent, patterns text[], answer, active)
broadcast(id, audience, body, approved_by, sent_at, recipients)

sync_rule(entity, field_group, source_of_truth, direction, schedule)
sync_run(id, started_at, finished_at, in_count, out_count, mismatch_count)
sync_mismatch(run_id, member_ref, field, hub_value, legacy_value, resolved)
audit_log(id, ts, actor, system, ip, action, object, object_ref, prev_hash, hash)
```
RLS: `CREATE POLICY p_area ON member USING (province_code = ANY(current_setting('app.provinces')::text[]))`

### 3.4 API ตัวอย่าง (`/api/v1`, `X-API-Key` + `X-On-Behalf-Of`)
| Method | Path | ใช้โดย |
| --- | --- | --- |
| GET | `/members?q=&province=` · `/members/{ref}` · `/members/{ref}/versions` | ทุกระบบ |
| PATCH | `/members/{ref}` (field group ตาม scope + `ref_doc_no`) | ก-1, ก-5 |
| GET | `/members/{ref}/deductions` · `/members/{ref}/beneficiaries` | ก-8, ก-9, ก-4 |
| GET | `/stats/{area_type}/{code}` | ก-6, ก-9, ก-3 |
| POST | `/bindings` (member_ref, channel, external_id, verify_ref) | ก-5, ก-8 |
| POST | `/conversations` · `/conversations/{id}/messages` | ก-4 |
| POST | `/subscriptions` | ลงทะเบียนรับ event |
Events: `member.updated · member.status_changed · binding.created · conversation.created · conversation.closed`

### 3.5 กล่องข้อความรวม (TOR 6.2.5–6.2.6)
1. LINE webhook → ตรวจ `x-line-signature` → หา `channel_binding` จาก userId
2. ยังไม่ผูก → บอทตอบเรื่องทั่วไป + ปุ่ม "ยืนยันตัวตน" (เปิดหน้า ก-5) — ไม่เปิดข้อมูลส่วนบุคคล
3. ผูกแล้ว → conversation มี `member_ref` → Agent UI แสดงการ์ดสมาชิกข้างแชท (สถานะ, หักเงิน, เอกสาร, คำร้องจาก ก-6)
4. Routing: category (จากเมนู/คำสำคัญ) × province → คิวของจังหวัด/ส่วนกลาง
5. "คุยกับเจ้าหน้าที่" → handoff พร้อมประวัติ; SLA เกิน → แจ้งหัวหน้า
6. ปุ่ม "เปิดเรื่อง" → POST ก-6 → `case_no` ผูกกับ conversation
7. ทุกข้อความ append-only; ส่งออกไม่มีเลขบัตรเต็ม

### 3.6 เชื่อมและปรับปรุงระบบเดิม (TOR 6.2.9)
1. **สำรวจ** (ระยะ 1): ชนิด DB, ตาราง, วิธีเข้าถึง, ผู้ดูแล, ช่วงเวลาที่ปลอดภัย
2. **Initial load**: ดึงทั้งหมด → แปลง → ตรวจ (เลขบัตร checksum, ซ้ำ) → เข้า member + รายงานปัญหา
3. **Sync**: ตาม `sync_rule` — แต่ละ field group มี source_of_truth (legacy/hub) และ direction (in/out/both)
4. **Write-back**: ผ่าน API ระบบเดิมถ้ามี; ถ้าเขียนลง DB ตรง → ทำใน transaction, ตาราง/คอลัมน์ที่อนุญาตเท่านั้น, **backup ก่อนทุกรอบ** (TOR 6.2.9 (4))
5. **Reconcile**: ทุกรอบเทียบ hash ราย record → `sync_mismatch` → หน้าจอให้เจ้าหน้าที่ตัดสิน
6. ย้าย source of truth มาที่ Hub ทีละกลุ่มเมื่อสมาคมพร้อม

## 4. แผนงาน (TOR 6.4)

| ระยะ | งาน | ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 | สำรวจระบบเดิม, ช่องทาง, ความต้องการ ก-1..ก-11 | แผนฉบับสมบูรณ์ + ผลสำรวจ + สเปกเครื่องยืนยัน (15 วัน) | 1 |
| 2 | ออกแบบ + **จัดหาและติดตั้งเครื่อง** + Hypervisor + backup + firewall | Design, OpenAPI, รายงานติดตั้งเครื่อง, เอกสารแบ่งทรัพยากร | 1 |
| 3 | Member Master, Gateway, Event, Inbox, Adapter | staging | 2 |
| 4 | 8 กรณีทดสอบ + ทดลองใช้ | รายงานทดสอบ | 2 |
| 5 | production + อบรม | คู่มือ, source, รหัสผ่าน admin | 2 |

**ลำดับสำคัญ**: OpenAPI ของ Member Master ต้องเสร็จเร็วที่สุด (ระยะ 2) เพราะ ก-1, ก-3, ก-5, ก-6, ก-8, ก-9 อ้างถึง

## 5. ชุดทดสอบตรวจรับ (TOR 6.7.2)

| # | กรณี | วิธี |
| --- | --- | --- |
| 1 | ถอดดิสก์ 1 ลูก ระบบยังทำงาน; สร้าง VM ใหม่ได้ | manual |
| 2 | API key ถูก/เพิกถอน/ไม่มี scope | integration |
| 3 | แก้สมาชิก → version + event ถึงผู้รับ | integration |
| 4 | LINE → Inbox → ผูกสมาชิกหลังยืนยัน → การ์ดสมาชิก | e2e |
| 5 | handoff พร้อมประวัติ; เจ้าหน้าที่จังหวัดอื่นไม่เห็น | e2e |
| 6 | initial load + write-back + mismatch report | integration กับสำเนาระบบเดิม |
| 7 | จับ traffic ขาออก → มีแค่ LINE (+ SMTP ภายใน) | firewall log |
| 8 | backup → restore ครบ (DB + VM) | manual |

## 6. Checklist ก่อนเริ่ม

- [ ] สถานที่ติดตั้ง, ตู้ Rack, ไฟ, แอร์, UPS ของห้อง, อินเทอร์เน็ต + IP คงที่ (สมาคมกำหนด)
- [ ] ข้อมูลระบบเดิม: ชื่อระบบ, ชนิด DB, ผู้ดูแล, มี API หรือไม่, สำเนาสำหรับทดสอบ
- [ ] กลุ่มข้อมูลที่อนุญาตให้ Hub เขียนกลับ + source of truth ของแต่ละกลุ่ม
- [ ] LINE OA ของสมาคมที่จะเชื่อม + channel secret/token
- [ ] ที่จัดเก็บสำรองแยก (NAS/ดิสก์) ที่สมาคมกำหนด
- [ ] ประเภทเรื่องสื่อสาร + routing ตามจังหวัด + SLA
- [ ] รายการระบบที่จะได้ API key ชุดแรก
