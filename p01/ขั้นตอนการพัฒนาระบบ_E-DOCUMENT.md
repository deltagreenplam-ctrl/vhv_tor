# โครงการ ก-1 ระบบเอกสารดิจิทัล (E-DOCUMENT) — เอกสารเตรียมสร้างโปรเจกต์

> ใช้คู่กับ `TOR_ระบบเอกสารดิจิทัล_E-DOCUMENT.docx` (เลขข้อในวงเล็บ = TOR)
> งบ 800,000 บาท รวม VAT · 2 งวด [40]/[60] · เครื่องแม่ข่ายสมาคมจัดหา
> เส้นทางเรียกใช้ยึดผังหลัก vhv-master-flow (แก้ 1 ธ.ค. 2569)
> ต้นแบบ: TOR สตง. eDocument + OCR (โครงหลัก) และ TOR สตง. e-Office (เฉพาะกระบวนการเอกสาร)

---

## 0. ข้อสรุปที่ยืนยันแล้ว

| ประเด็น | ข้อสรุป |
| --- | --- |
| บทบาท | แพลตฟอร์มเอกสารกลาง — ระบบอื่นสร้าง/ขอเลข/OCR/อนุมัติ/ติดตามเอกสารผ่าน API |
| ขอบเขตข้อมูล | **ดิจิทัลเท่านั้น** — ไม่มีงานสแกนหรือนำเข้าเอกสารเก่า |
| OCR | "สามารถทำ OCR ได้" บน server สมาคม ด้วยซอฟต์แวร์ open source ฟรี ไม่ระบุชื่อ/เกณฑ์ความแม่นยำ |
| ฮาร์ดแวร์ | **ต้องมี GPU สำหรับ OCR** (หน่วยความจำ GPU ไม่น้อยกว่า [8] GB) — OpenThai 2.1 บน CPU ล้วนใช้ราว 2–3 นาทีต่อหน้า ส่วน GPU ราว 1.5–8 วินาทีต่อหน้า · ผู้เสนอระบุคุณลักษณะอื่นของเครื่องขั้นต่ำเอง (TOR 6.5.2) |
| สารบรรณ | **ตัดทะเบียนรับ-ส่งหนังสือออก** (เก็บแค่เลขที่เอกสารกลาง) |
| แผน | ผู้เสนอต้องเสนอแผน/แนวทางในข้อเสนอ (TOR 7.2) + ส่ง Project Plan ภายใน 15 วัน (6.3.1) |
| ไฟล์ | เก็บใน ก-10 (File Directory); ก-1 ถือ `file_id` |
| ลงนาม | ใช้ ก-2 ผ่าน API |
| ช่องทางแจ้งเตือน | LINE / Email / SMS "สามารถ...ได้" ส่งลิงก์เท่านั้น |
| เส้นทางเรียกใช้ | ตามผังหลัก vhv-master-flow: ระบบอื่นเรียก ก-1 ผ่าน ก-10 → API กลาง ก-7 เท่านั้น · ก-4 และ ก-9 ผ่าน ก-3 ก่อน (ดู §1.1) |

## 1. ขั้นตอนตามรูปแนวทาง (ปรับเป็นดิจิทัล)

```
สมาชิก / ข้อมูลดิจิทัล
  → รับเอกสาร (e-Form, แนบไฟล์, API จากระบบอื่น)          TOR 6.2.5
  → OCR (เมื่อเป็นภาพ/PDF)                                   TOR 6.2.5 (3)
  → ตรวจความถูกต้อง + ตรวจซ้ำ (+ เทียบ ก-7)                  TOR 6.2.6
  → CENTRAL PLATFORM ก-1 (มาตรฐาน, แม่แบบ, เลขที่, อนุมัติ)    TOR 6.2.2–6.2.7
  → เรียก ก-10 (ไฟล์) · ก-7 (ทะเบียน) · ก-2 (ลงนาม)           TOR 6.2.9 (3)
  → Event → ก-6 และระบบที่ลงทะเบียน (ไม่ส่งตรงถึง ก-4/ก-9)    TOR 6.2.9 (2)
  → ช่องทางผู้ใช้อ่านผลผ่าน ก-10 → ก-7 (ดู §1.1)              TOR 6.2.9 (6)
  → Track back ทุก session                                   TOR 6.2.10
```

### 1.1 เส้นทางเข้า ก-1 ตามผังหลัก (vhv-master-flow / vhv-arch3)

ก-1 เป็นงานบริการหลัง ก-7 ช่องทางผู้ใช้และ AI ห้ามเรียก ก-1 ตรง ทุกเส้นเข้า ก-7 ต้องผ่าน ก-10 ก่อน

| ผู้เรียก | เส้นทาง | API ของ ก-1 |
| --- | --- | --- |
| เจ้าหน้าที่ใช้เว็บ ก-1 | ล็อกอิน ก-5 → เว็บ ก-1 (เครือข่ายภายใน) | ทุกหน้าจอ |
| ก-8 ยื่นเอกสาร / อนุมัติ (ธุรกรรม) | ก-8 → ก-10 → ก-7 → ก-1 | `POST /documents` · `/submit` · `/actions` |
| ก-8 ขอวิเคราะห์ / ค้นเรื่อง | ก-8 → ก-3 → ก-10 → ก-7 → ก-1 | `GET /search` |
| ก-9 ผู้บริหารขอรายงาน | ก-9 → ก-3 → ก-10 → ก-7 → ก-1 | `GET /search` · `/reports/summary` |
| ก-4 Call Center ถามสถานะ | ก-4 → ก-3 → ก-10 → ก-7 → ก-1 | `GET /documents/{no}/status` · `/trail` |
| ข้อมูลลึก (เนื้อหาเอกสารลับ) | … → ก-3 → ก-5 → ก-10 → ก-7 → ก-1 | `GET /documents/{no}` (สิทธิ์ชั่วคราว) |
| ก-5 สร้างเอกสาร LNR | ก-5 → ก-7 → ก-1 | `POST /documents` |
| ก-6 ติดตามสถานะ | รับ event จาก ก-1 · อ่านสถานะผ่าน ก-7 | `POST /webhooks` · `GET /status` |

- ถามตอบทั่วไปตอบที่ช่องทางได้เลย ไม่ต้องเรียก ก-1
- ก-1 ออกขาออกได้เฉพาะ ก-10, ก-7, ก-2, ก-5 และปลายทาง webhook ที่ลงทะเบียน (egress firewall)
- ข้อตีความที่ต้องยืนยัน: เว็บเจ้าหน้าที่ของ ก-1 ไม่ผ่าน ก-10 (ผังหลักไม่ได้กำหนดเส้นนี้)

## 2. แผนงาน (TOR 6.3)

| ระยะ | งาน | ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 ศึกษา | ประเภทเอกสาร, แบบฟอร์มจริง, เส้นทางอนุมัติ, ความต้องการ API ของ ก-2/5/6/7/8/10 | Project Plan (15 วัน), SRS + Workflow | 1 |
| 2 ออกแบบ | มาตรฐานเอกสาร, รูปแบบเลขที่, OpenAPI, mockup | Tech Spec, เอกสารมาตรฐานเอกสาร, API doc, test plan | 1 |
| 3 พัฒนา | §3–§6 ด้านล่าง + ตั้งค่า 8 ประเภท / 8 แม่แบบ | staging | 2 |
| 4 ทดสอบ | 10 กรณีตาม §7 + ทดลองใช้ | รายงานทดสอบ | 2 |
| 5 ติดตั้ง/อบรม | production, อบรม 2+1 รุ่น | คู่มือ, source | 2 |

## 3. สถาปัตยกรรม

```
 Web (SPA, Responsive) ─┐
 ก-7 API กลาง* ────────┼─> Document API ──> PostgreSQL (doc, numbering, workflow, audit)
                         │        │      └──> Search index (ไทย/อังกฤษ)
                         │        ├──> Queue ──> Worker: OCR · สร้าง PDF · webhook
                         │        ├──> ก-10 Files API (เก็บไฟล์)
                         │        ├──> ก-2 Sign API · ก-7 Member API · ก-5/SSO
                         │        └──> Notifier (ก-8 LINE / email / SMS — ลิงก์เท่านั้น)
 egress firewall: ปิดขาออกทั้งหมด ยกเว้นปลายทางที่สมาคมอนุญาต
 *คำขอจากระบบอื่นมาถึงทาง ก-7 หลังผ่าน ก-10 แล้วเท่านั้น (§1.1)
```

ตัวอย่างซอฟต์แวร์ (open source, ใส่ใน .md เท่านั้น): PostgreSQL, Redis, FastAPI/NestJS, OpenSearch หรือ PostgreSQL full-text + ตัวตัดคำไทย, ตัวสร้าง PDF จาก HTML ที่ฝังฟอนต์ TH Sarabun, OCR engine โอเพนซอร์สที่อ่านภาษาไทยได้ (ติดตั้งในเครื่อง ไม่มีค่าใช้จ่าย)

### 3.1 OCR (เขียนให้น้อย ตามที่สมาคมกำหนด)
- เป็น worker ในคิว รับ `file_id` → คืนข้อความ + ไฟล์ PDF ที่ค้นหาได้ → index
- ออกแบบให้ "เปลี่ยน engine ได้" ด้วย interface เดียว (`ocr(file) -> {text, pages, searchable_pdf}`) ไม่ผูกกับโมเดลใด
- ดาวน์โหลดโมเดลครั้งเดียวตอนติดตั้ง แล้วทำงาน offline; ห้ามเรียก OCR API ภายนอก (test 6.6.2 (9))
- โมเดลที่วางแผนใช้: OpenThai 2.1 OCR Markdown (0.63B, OpenMDW-1.1) รันด้วย vLLM บน GPU หรือ llama.cpp ฉบับ fork ของผู้พัฒนา → **ต้องมี GPU** ในเครื่อง ก-7 เพราะ CPU ล้วนช้าราว 2–3 นาทีต่อหน้า
- ช่วยกรอกข้อมูล (TOR 6.2.5 (3)): จับคู่ข้อความกับช่องของแม่แบบแบบง่าย (regex/ตำแหน่ง) แล้วให้ผู้ใช้ยืนยัน

## 4. Data Model

```sql
doc_type(code PK, name, category, default_secrecy, retention_years,
         workflow_id, required_attachments jsonb, extra_fields jsonb, active)

template(id PK, doc_type_code, version, form_schema jsonb,      -- ช่อง + กฎตรวจ
         layout_html text, status, created_by, created_at)      -- ประวัติรุ่น

number_series(id PK, doc_type_code, pattern,                     -- 'สอสม.{TYPE}-{BE_YEAR}-{SEQ:6}'
              reset_yearly bool, current_year int, current_seq bigint)
number_reservation(series_id, number, reserved_by, status)      -- reserved|used|void (void ไม่ reuse)

document(id PK, doc_no UNIQUE, doc_type_code, template_id, title,
         data jsonb, status,                                     -- draft|review|pending|approved|returned|cancelled|archived
         secrecy, member_ref, case_no, province_code,
         source_system, file_ids text[], pdf_file_id, created_by, created_at)

ocr_job(id, file_id, document_id, status, text_ref, searchable_pdf_file_id, error)

workflow(id PK, name, steps jsonb)                               -- [{seq, mode:'serial'|'parallel', approvers, sla_hours}]
wf_instance(id, document_id, step_seq, assignee, acting_for, action, comment, acted_at, due_at)

note(id, document_id, author, visibility,                        -- public|private
     body, created_at)
read_log(document_id, user_id, opened_at)

dup_check(document_id, file_sha256, member_ref, doc_type_code, result)

webhook_sub(id, system, url, events text[], secret)
audit_log(id, ts, user_id, system, channel, session_id, ip, action,
          object_type, object_ref, prev_hash, hash)              -- append-only + hash chain
```

## 5. ตรรกะสำคัญ

### 5.1 เลขที่เอกสารไม่ซ้ำ (TOR 6.2.4)
```sql
-- ใน transaction เดียวกับการบันทึกเอกสาร
SELECT current_year, current_seq FROM number_series WHERE id=$1 FOR UPDATE;
-- ถ้าปีเปลี่ยนและ reset_yearly → seq = 0
UPDATE number_series SET current_seq = current_seq + 1 ... RETURNING current_seq;
```
ทดสอบ: ยิงขอเลขพร้อมกัน 500 ครั้ง → ต้องไม่ซ้ำ (test 6.6.2 (2))

### 5.2 ตรวจความถูกต้องและซ้ำ (TOR 6.2.6)
1. JSON Schema ของ `template.form_schema` (required, pattern, เลขบัตร 13 หลัก + checksum, วันที่ พ.ศ.)
2. SHA-256 ไฟล์ซ้ำ → แจ้ง
3. `member_ref + doc_type + ช่วงเวลา [30] วัน` ซ้ำ → แจ้ง
4. เทียบ ก-7: ชื่อ/เลขบัตร/สถานะสมาชิก ไม่ตรง → คิวตรวจ
5. ไม่ผ่าน → `status='review'` + เข้าคิวของผู้มีสิทธิ์

### 5.3 Workflow (TOR 6.2.7 — จาก e-Office 2.16–2.22)
- steps แบบ serial/parallel, `sla_hours` ต่อขั้น → สีเหลือง (ใกล้ครบ 80%) / แดง (เกิน)
- action: approve / reject / return / forward / recall (ตามสิทธิ์) / cancel
- ผู้ปฏิบัติงานแทน: ตาราง delegation (from, to, start, end) — บันทึก `acting_for`
- ลงนาม: เรียก ก-2 → ได้ไฟล์ลงนาม → เก็บ ก-10 → lock เอกสาร (แก้ไม่ได้)
- ทุก action → event + audit

### 5.4 Track back (TOR 6.2.10)
- ทุก request บันทึก `channel` (web/line/callcenter/api) + `session_id` + `system`
- `GET /documents/{no}/trail` → timeline ทั้งหมด
- hash chain: `hash = sha256(prev_hash || row_json)`; job รายวันตรวจทั้งสาย (test 6.6.2 (8))

### 5.5 Event (TOR 6.2.9 (2))
`document.created · document.submitted · document.approved · document.returned · document.cancelled · ocr.completed`
ส่ง POST + header `X-Signature: HMAC-SHA256(secret, body)`; retry 1m/5m/30m/2h

## 6. API (`/api/v1`, service token + `X-On-Behalf-Of`)

ระบบอื่นเรียกผ่าน ก-10 → API กลาง ก-7 เท่านั้น (§1.1) · ก-1 ไม่เปิดพอร์ตให้ช่องทางผู้ใช้เรียกตรง

| Method | Path | ผู้เรียก (ตามผังหลัก) |
| --- | --- | --- |
| GET | `/doc-types`, `/templates/{id}` | เว็บ ก-1 · ระบบอื่นผ่าน ก-7 |
| POST | `/numbers/{doc_type}` · `/numbers/{doc_type}/reserve` | เว็บ ก-1 · ระบบอื่นผ่าน ก-7 |
| POST | `/documents` (doc_type, template, data, file_ids, member_ref) → doc_no + pdf | ก-8 → ก-10 → ก-7 · ก-5 → ก-7 |
| POST | `/documents/{no}/submit` · `/actions` | เว็บ ก-1 · ก-8 → ก-10 → ก-7 |
| GET | `/documents/{no}` · `/documents/{no}/status` · `/documents/{no}/trail` | ก-3 (แทน ก-4/ก-8/ก-9) → ก-10 → ก-7 · ก-6 ผ่าน ก-7 |
| POST | `/ocr` (file_id) → job_id · GET `/ocr/{job}` | ภายใน ก-1 · ระบบอื่นผ่าน ก-7 |
| GET | `/search?q=&type=&status=&member_ref=` | ก-3 → ก-10 → ก-7 · เว็บ ก-1 |
| POST | `/webhooks` | ก-6 และระบบที่ลงทะเบียนรับ event |
| GET | `/documents?assignee=me&status=` — รายการงานของฉัน (เพิ่มใหม่) | เว็บ ก-1 (หน้าหลัก, งานรออนุมัติ) · ก-8 → ก-10 → ก-7 |
| GET | `/documents?status=review` — คิวตรวจ (เพิ่มใหม่) | เว็บ ก-1 (คิวตรวจ) |
| GET | `/reports/summary?from=&to=&type=` — รายงานสรุป (เพิ่มใหม่) | เว็บ ก-1 (รายงาน) · ก-9 → ก-3 → ก-10 → ก-7 |

API 3 ตัวท้ายเพิ่มตามหน้าจอที่ออกแบบ ต้องอยู่ใน OpenAPI ฉบับส่งมอบงวด 1 (ระยะออกแบบ)

OpenAPI เป็นเอกสารส่งมอบงวด 1 — ระบบอื่นอ้างอิงฉบับนี้

## 7. ชุดทดสอบตรวจรับ (TOR 6.6.2)

| # | กรณี | วิธี |
| --- | --- | --- |
| 1 | ผู้ใช้สร้างประเภท+แม่แบบใหม่เอง → PDF | e2e |
| 2 | ขอเลขพร้อมกัน 500 ครั้งไม่ซ้ำ, void ไม่ reuse | load + unit |
| 3 | แนบภาพ/PDF → OCR → ค้นจากข้อความได้ | e2e |
| 4 | เอกสารซ้ำ/ไม่ตรง ก-7 → คิวตรวจ | integration (mock ก-7) |
| 5 | อนุมัติหลายระดับ, ส่งกลับ, ดึงกลับ, ผู้ปฏิบัติแทน | e2e |
| 6 | ระบบอื่นสร้าง/ขอเลข/อ่านสถานะ + ได้ event | contract test |
| 7 | ไม่มีสิทธิ์ → เปิด/ค้นไม่ได้ | integration |
| 8 | แก้ audit ตรงใน DB → ตรวจพบ | script |
| 9 | จับ traffic ทุกส่วนรวม OCR → ไม่มีขาออก | tcpdump/firewall log |
| 10 | backup → restore ครบ | manual |

## 8. มาตรฐานเอกสารเริ่มต้น (ร่าง — สมาคมยืนยัน)

| รหัส | ประเภท | เลขที่ตัวอย่าง |
| --- | --- | --- |
| APP | ใบสมัครสมาชิก | สอสม.APP-2570-000001 |
| CHG | ใบเปลี่ยนแปลงข้อมูล | สอสม.CHG-2570-000001 |
| DTH | แจ้งการเสียชีวิต | สอสม.DTH-2570-000001 |
| CLM | คำขอรับเงินสงเคราะห์ | สอสม.CLM-2570-000001 |
| CRT | หนังสือรับรอง | สอสม.CRT-2570-000001 |
| LNR | ลงทะเบียน LINE ใหม่ | สอสม.LNR-2570-000001 |
| MEM | บันทึกข้อความภายใน | สอสม.MEM-2570-000001 |
| ANN | ประกาศ | สอสม.ANN-2570-000001 |

Metadata กลาง: `doc_no, doc_type, title, from, to, date, member_ref, case_no, province, secrecy, retention, source_system, status`

## 9. Checklist ก่อนเริ่มเขียนโค้ด

- [ ] รายการ 8 ประเภทเอกสาร + แบบฟอร์มจริง (ไฟล์ดิจิทัล) สำหรับทำแม่แบบ
- [ ] รูปแบบเลขที่และอักษรย่อที่สมาคมใช้จริง
- [ ] เส้นทางอนุมัติของแต่ละประเภท + ผู้อนุมัติ + SLA
- [ ] ปลายทางที่ firewall อนุญาตออก (ถ้ามี)
- [ ] สเปก API ของ ก-7, ก-10, ก-2 (หรือร่างที่ตกลงกัน)
- [ ] ผู้ใช้นำร่องสำหรับทดลองใช้
- [ ] สเปก GPU ของเครื่อง ก-7 สำหรับ OCR (หน่วยความจำ GPU ไม่น้อยกว่า [8] GB)
- [ ] ข้อตกลงเส้นทาง ก-10 → ก-7 → ก-1: รูปแบบ token บริการ, header `X-On-Behalf-Of`, รหัสอ้างอิงที่ ก-10 ตรวจ
