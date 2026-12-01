# โครงการ ก-6 ระบบติดตามสถานะการดำเนินงาน (VHV Tracking) — เอกสารเตรียมสร้างโปรเจกต์

ใช้คู่กับ TOR_ระบบติดตามสถานะการดำเนินงาน_VHV_Tracking.docx
ชื่อซอฟต์แวร์ในเอกสารนี้เป็น **ตัวอย่างสำหรับทีมพัฒนา** ไม่ใช่ข้อบังคับใน TOR

---

## 0. สรุปโจทย์

- ติดตามทุกเรื่องของสมาคม (ใบสมัคร, คำขอเงินสงเคราะห์, แก้ไขทะเบียน, หนังสือรับรอง, บันทึกขออนุมัติ) ว่า **อยู่ขั้นไหน ค้างที่ใคร นานเท่าไร**
- หลักการจาก Veracity Track Document Approval: ขั้นชัด · ผู้รับผิดชอบชัด · สถานะเฉพาะเจาะจง · ส่งต่ออัตโนมัติ · แจ้งเตือน · ประวัติครบ · มองเห็นคอขวด
- เพิ่มเอง: SLA/วันทำการ, เตือนก่อนครบ, ยกระดับเมื่อเกิน, รายงาน, ความปลอดภัย, PDPA
- **On-Premise ทั้งหมด** ไม่มีคลาวด์ภายนอก (รวม CI/CD, monitoring, error report)
- ช่องทางหลัก = **Responsive Web + Dashboard**; LINE OA (ก-8) และอีเมล **เป็นช่องทางเสริมที่ "สามารถ" เชื่อมได้** ไม่ผูกมัด
- ไม่มี VA/PT ในโครงการนี้ (พิจารณารวมใน ก-11) แต่ทีมยังต้องทำ secure coding + code scanning
- งบ 600,000 บาท (รวม VAT) · 2 งวด · สมาคมจัดหาเครื่องแม่ข่าย

---

## 1. แผนการดำเนินงาน (ส่งภายใน 15 วันหลังลงนาม — TOR 6.3.1)

| ระยะ | งาน | สิ่งที่ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 เตรียมโครงการและสำรวจ | Kick-off, สัมภาษณ์งานทะเบียน/การเงิน/จนท.จังหวัด, เก็บประเภทเรื่อง ขั้นตอน ผู้อนุมัติ SLA | Project Plan, SRS | 1 |
| 2 ออกแบบ | Workflow แต่ละประเภท, ER, API, Prototype (Figma/HTML) | Technical Spec, Prototype ที่เห็นชอบ, Test Plan | 1 |
| 3 พัฒนาและตั้งค่า | Backend, Workflow engine, UI, Dashboard, ตั้งค่า 5 ประเภทเรื่อง, เชื่อม ก-1/ก-2/ก-7 | — | 2 |
| 4 ทดสอบและทดลองใช้ | Unit/Integration/UAT/Backup-Restore, ทดลองใช้กับ จนท.จริง | ผลทดสอบ T1–T9 | 2 |
| 5 ติดตั้ง อบรม ส่งมอบ | Production, นำเข้าเรื่องค้าง, อบรม, คู่มือ, Source code | ระบบใช้งานได้ + เอกสารครบ | 2 |

รายงานความคืบหน้าทุก 2 สัปดาห์ (TOR 6.3.3)

ตัวอย่างไทม์ไลน์ภายใน (ไม่ใส่ใน TOR): ระยะ 1 = 2 สัปดาห์, ระยะ 2 = 3 สัปดาห์, ระยะ 3 = 8 สัปดาห์, ระยะ 4 = 3 สัปดาห์, ระยะ 5 = 2 สัปดาห์ ≈ 4.5 เดือน

---

## 2. สถาปัตยกรรม

```
ผู้ใช้ (PC / มือถือ)  ──HTTPS──►  Nginx + ModSecurity (TLS, WAF)
  └ (เสริม) LINE LIFF                     │
                                ┌─────────┴──────────┐
                                ▼                    ▼
                         Web Frontend          API (FastAPI/NestJS)
                         (React/Vue)           + Workflow Engine
                                                     │
                 ┌───────────────┬───────────────────┼──────────────┬──────────────┐
                 ▼               ▼                   ▼              ▼              ▼
            PostgreSQL      Redis + Worker      Audit (hash     Notifier       Integrations
            (case, task,    (SLA scan, remind,   chain, in DB)  (in-app ✔,     ก-1 E-Doc
             event, log)     escalate, digest)                   email ○,       ก-2 E-Sign
                                                                 LINE ○)        ก-7 VHV Hub
✔ = บังคับ  ○ = เสริม (เปิด/ปิดได้จาก config)
```

### 2.1 Stack ตัวอย่าง

| ส่วน | เลือก | หมายเหตุ |
| --- | --- | --- |
| Backend | Python 3.12 + FastAPI + SQLAlchemy + Alembic | หรือ NestJS + Prisma |
| Workflow | state machine เขียนเอง (ตาราง config) | ไม่ต้อง BPMN engine |
| DB | PostgreSQL 16 (+ row-level security) | |
| Queue/Jobs | Redis + Celery beat / RQ | สแกน SLA ทุก 15 นาที |
| Frontend | React + Vite + Tailwind / Vue 3 + Vuetify | Responsive, ภาษาไทย, ปี พ.ศ. |
| Auth | OIDC จาก SSO ของสมาคม หรือ Keycloak ภายใน | MFA ผู้อนุมัติ/แอดมิน |
| Container | Docker Compose (prod 1 เครื่อง) | K8s ถ้าขยาย |
| CI/CD | Gitea + Gitea Actions (self-hosted runner) | |
| Code scan | SonarQube CE + Trivy + pip-audit/npm audit | gate ก่อน deploy |
| Error/APM | GlitchTip self-hosted + OpenTelemetry → Grafana Tempo/Prometheus | |
| Backup | pgBackRest (เข้ารหัส) + ทดสอบ restore | |

### 2.2 Server ขั้นต่ำ (แจ้งสมาคม — TOR 6.5.2)

- Production: 8 vCPU, 16 GB RAM, SSD 500 GB RAID1, Ubuntu 24.04 LTS
- Dev/Test: 4 vCPU, 8 GB RAM, 200 GB (แยกเครื่องหรือ VM)

---

## 3. โครงสร้าง Repository

```
vhv-tracking/
├── backend/
│   ├── app/
│   │   ├── api/            # routers: cases, tasks, admin, reports, track(public), integrations
│   │   ├── workflow/       # engine.py (transition), rules.py (assignee), sla.py
│   │   ├── models/         # SQLAlchemy
│   │   ├── services/       # notifier/, audit.py, calendar.py, attachments.py
│   │   ├── integrations/   # edoc.py, esign.py, hub.py, line.py (optional)
│   │   └── security/       # oidc.py, rbac.py, rls.py
│   ├── migrations/
│   └── tests/
├── frontend/               # pages: my-tasks, case-detail, new-case, dashboard, reports, admin/workflows, track
├── deploy/
│   ├── docker-compose.yml
│   ├── nginx/
│   └── monitoring/
├── docs/                   # SRS, Tech Spec, API (OpenAPI), คู่มือ
└── .gitea/workflows/ci.yml
```

---

## 4. Data Model

```sql
CREATE TABLE request_type (
  id SERIAL PRIMARY KEY, code TEXT UNIQUE, name_th TEXT NOT NULL,
  case_prefix TEXT NOT NULL,           -- เช่น 'AP' ใบสมัคร, 'CL' เงินสงเคราะห์
  confidentiality SMALLINT DEFAULT 0,  -- 0 ปกติ 1 ลับ 2 ลับมาก
  active BOOLEAN DEFAULT TRUE, version INT DEFAULT 1
);

CREATE TABLE workflow_step (
  id SERIAL PRIMARY KEY, request_type_id INT REFERENCES request_type,
  seq INT NOT NULL, name_th TEXT NOT NULL,
  status_label_th TEXT NOT NULL,       -- "รอฝ่ายการเงินตรวจสอบ"
  assignee_rule JSONB NOT NULL,        -- ดู 4.1
  mode TEXT NOT NULL DEFAULT 'sequential',  -- sequential|all|any|quorum
  quorum INT, sla_workdays NUMERIC(4,1),
  escalate_to_role TEXT, requires_signature BOOLEAN DEFAULT FALSE,
  condition JSONB                       -- ข้ามขั้นได้ถ้าเงื่อนไขไม่ตรง เช่น amount < 50000
);

CREATE TABLE tracking_case (
  id BIGSERIAL PRIMARY KEY, case_no TEXT UNIQUE NOT NULL, public_token TEXT UNIQUE NOT NULL,
  request_type_id INT, province_code CHAR(2), member_ref TEXT,  -- อ้าง ก-7 ไม่เก็บข้อมูลซ้ำ
  amount NUMERIC(12,2), payload JSONB,
  status TEXT NOT NULL, current_step_seq INT, due_at TIMESTAMPTZ,
  created_by INT, created_at TIMESTAMPTZ DEFAULT now(), closed_at TIMESTAMPTZ,
  row_version INT DEFAULT 0
);

CREATE TABLE case_task (
  id BIGSERIAL PRIMARY KEY, case_id BIGINT REFERENCES tracking_case,
  step_id INT, assignee_id INT, acting_for INT,   -- มอบหมายแทน
  status TEXT,                                    -- open|done|skipped|cancelled
  decision TEXT, comment TEXT,                    -- approve|reject|return
  due_at TIMESTAMPTZ, reminded_at TIMESTAMPTZ, escalated_at TIMESTAMPTZ, acted_at TIMESTAMPTZ
);

CREATE TABLE case_attachment (
  id BIGSERIAL PRIMARY KEY, case_id BIGINT, doc_ref TEXT,  -- id ใน ก-1 หรือ path storage
  file_name TEXT, sha256 TEXT, version INT, uploaded_by INT, uploaded_at TIMESTAMPTZ
);

CREATE TABLE case_event (              -- ประวัติเส้นทาง (append-only)
  id BIGSERIAL PRIMARY KEY, case_id BIGINT, ts TIMESTAMPTZ DEFAULT now(),
  actor_id INT, acting_for INT, action TEXT,
  from_status TEXT, to_status TEXT, step_seq INT, detail JSONB,
  prev_hash BYTEA NOT NULL, hash BYTEA NOT NULL
);

CREATE TABLE access_log (              -- TOR 6.2.6 (3)-(4)
  id BIGSERIAL PRIMARY KEY, ts TIMESTAMPTZ DEFAULT now(), user_id INT,
  action TEXT, object_type TEXT, object_id TEXT,
  ip INET, user_agent TEXT, os TEXT, browser TEXT, result TEXT
);

CREATE TABLE delegation (user_id INT, delegate_id INT, start_at TIMESTAMPTZ, end_at TIMESTAMPTZ, reason TEXT);
CREATE TABLE holiday (day DATE PRIMARY KEY, name_th TEXT);
CREATE TABLE notify_channel (user_id INT, channel TEXT, target TEXT, enabled BOOLEAN);  -- inapp|email|line

REVOKE UPDATE, DELETE ON case_event, access_log FROM app_user;
```

### 4.1 assignee_rule

```json
{"type":"role", "role":"registrar"}
{"type":"role_in_province", "role":"province_officer"}          // จังหวัดของเรื่อง
{"type":"amount_band", "bands":[{"lt":50000,"role":"manager"},{"gte":50000,"role":"director"}]}
{"type":"users", "user_ids":[12,15,19]}                         // ใช้กับ quorum
{"type":"submitter"}                                            // ขั้นแก้ไขเมื่อถูกตีกลับ
```

### 4.2 เลขที่เรื่อง

`{prefix}-{ปีพ.ศ.2หลัก}-{รหัสจังหวัด}-{running 6 หลัก}` เช่น `CL-69-40-000123`
`public_token` = สุ่ม 10 ตัวอักษร (base32) ใช้ใน QR / หน้า track เพื่อกันการเดาเลข

---

## 5. Workflow Engine

### 5.1 สถานะ

```
DRAFT → SUBMITTED → IN_PROGRESS(step n) → PENDING_SIGNATURE → COMPLETED
                         │  └→ RETURNED → (ผู้ยื่นแก้) → IN_PROGRESS(step ที่ตีกลับ)
                         └→ REJECTED
ทุกสถานะ (ยกเว้นปิดแล้ว) → CANCELLED (เฉพาะผู้ยื่น/แอดมิน + เหตุผล)
```

ข้อความที่ผู้ใช้เห็นมาจาก `workflow_step.status_label_th` ไม่ใช่โค้ดสถานะ

### 5.2 transition (pseudo-code)

```python
def transition(case_id, task_id, action, actor, comment=None, idem_key=None):
    with db.begin():
        case = lock_case(case_id)                       # SELECT ... FOR UPDATE
        task = get_task(task_id)
        assert task.case_id == case.id and task.status == "open"
        assert can_act(actor, task)                     # เจ้าของ task หรือผู้รับมอบหมายแทนที่ active
        assert not actor.is_admin_only                  # แอดมินอนุมัติแทนไม่ได้ (TOR 6.2.8(6))
        if action == "return": require(comment)
        task.decision, task.comment, task.acted_at, task.status = action, comment, now(), "done"

        step = current_step(case)
        if action == "reject":
            set_status(case, "REJECTED")
        elif action == "return":
            open_task_for_submitter(case, return_to=step.seq)
            set_status(case, "RETURNED")
        elif step_complete(step, case):                 # sequential/all/any/quorum
            cancel_other_open_tasks(case, step)
            nxt = next_applicable_step(case, step)      # ข้ามขั้นตาม condition
            if nxt is None:            set_status(case, "COMPLETED")
            elif nxt.requires_signature: create_esign_job(case, nxt); set_status(case, "PENDING_SIGNATURE")
            else:                      open_tasks(case, nxt)          # คำนวณ due_at ตามวันทำการ
        append_event(case, actor, action, comment)      # hash chain ใน transaction เดียวกัน
    notify_after_commit(case)
```

### 5.3 SLA / เตือน / ยกระดับ (job ทุก 15 นาที)

```python
for task in open_tasks():
    used = workdays_elapsed(task.created_at, now(), holidays) / task.sla
    if used >= 0.8 and not task.reminded_at:   notify(task.assignee, "ใกล้ครบกำหนด"); mark_reminded()
    if used >= 1.0 and not task.escalated_at:  notify(task.assignee, "เกินกำหนด")
                                               notify(supervisor_of(task), "ยกระดับ"); mark_escalated()
    if used >= 2.0:                            flag_for_executive_report(task)
# 08:00 ทุกวันทำการ: digest งานค้างรายคน
```

TOR 6.6.2 (3) ต้องยกระดับภายใน 15 นาทีหลังครบกำหนด → job interval ≤ 15 นาที

### 5.4 Notifier

```python
class Channel(Protocol):
    def send(self, user, message: NotifyMessage) -> None: ...

CHANNELS = {"inapp": InApp(), "email": SmtpInternal(), "line": LineOA()}   # email/line เปิดผ่าน config
message = NotifyMessage(case_no="CL-69-40-000123", type_th="คำขอรับเงินสงเคราะห์",
                        text="มีเรื่องรอดำเนินการ", url=f"{BASE}/cases/{token}")
# ห้ามใส่ชื่อสมาชิก เลขบัตร หรือจำนวนเงินในข้อความที่ออกนอกระบบ
```

---

## 6. API (OpenAPI)

| Method | Path | ใช้ทำอะไร |
| --- | --- | --- |
| POST | `/api/cases` | ยื่นเรื่อง |
| GET | `/api/cases?status=&type=&province=&from=&to=` | ค้นหา (กรองตามสิทธิ์) |
| GET | `/api/cases/{id}` | รายละเอียด + ประวัติ |
| POST | `/api/tasks/{id}/actions` | approve / reject / return (+ Idempotency-Key) |
| POST | `/api/cases/{id}/attachments` | แนบไฟล์ (ส่งต่อไป ก-1) |
| GET | `/api/me/tasks` | งานของฉัน |
| GET | `/api/dashboard/summary` | สถิติ dashboard |
| GET | `/api/reports/{name}?format=xlsx|pdf` | รายงาน |
| CRUD | `/api/admin/request-types`, `/workflow-steps`, `/holidays`, `/delegations` | ตั้งค่าไม่ต้องเขียนโปรแกรม |
| GET | `/api/public/track?no=&token=` | ตรวจสถานะสาธารณะ (rate limit) |
| POST | `/api/integrations/cases` | ระบบอื่นสร้างเรื่อง (service token) |
| PATCH | `/api/integrations/cases/{no}/status` | ระบบอื่นปรับสถานะ |
| POST | `/api/integrations/esign/callback` | ผลการลงนามจาก ก-2 |

หน้า track สาธารณะคืนเฉพาะ: `case_no, type_th, current_label_th, submitted_at, expected_at` — ไม่มีชื่อเจ้าหน้าที่/ความเห็น

---

## 7. ความปลอดภัย

- OIDC SSO + MFA (ผู้อนุมัติ, แอดมิน); lockout หลังผิด 5 ครั้ง
- RBAC: `province_officer, reviewer, approver, executive, admin, auditor`
- RLS ใน PostgreSQL: `province_code = current_setting('app.province')` สำหรับ province_officer
- เรื่องระดับลับ: ตรวจสิทธิ์เพิ่ม + แจ้งเตือนผู้เกี่ยวข้องเมื่อมีคนเปิดดู (TOR 6.2.6(5))
- TLS 1.2+, HSTS, CSP; เข้ารหัสดิสก์และ backup
- Secure coding: OWASP ASVS L1 checklist, SonarQube quality gate, Trivy image scan ใน CI (ทดแทน VA/PT ที่ตัดออก ในระดับทีมพัฒนา)
- Egress firewall: อนุญาตออกเฉพาะ LINE API / SMTP (ถ้าเปิดใช้) — ใช้พิสูจน์ T9

---

## 8. Audit hash chain

```python
def append_event(case, actor, action, comment):
    prev = last_hash() or b"\x00" * 32
    body = canonical_json({"case": case.id, "ts": now_iso(), "actor": actor.id,
                           "action": action, "from": case.prev_status, "to": case.status, "c": comment})
    h = sha256(prev + body)
    insert(case_event, ..., prev_hash=prev, hash=h)

# nightly: verify_chain() → ถ้าไม่ต่อเนื่อง แจ้งแอดมิน + auditor
```

---

## 9. Dashboard และรายงาน

- การ์ด: เรื่องเปิดอยู่ / เกินกำหนด / ใกล้ครบ / ปิดเดือนนี้
- กราฟ: เวลาเฉลี่ยต่อขั้น (หาคอขวด), เรื่องค้างรายจังหวัด, อัตราตีกลับ + เหตุผลยอดนิยม
- รายงาน (TOR 6.2.5(2)): ค้างรายผู้รับผิดชอบ · เกินกำหนด · ระยะเวลารายประเภท · การตีกลับ
- ส่งออก Excel (openpyxl) / PDF (WeasyPrint + ฟอนต์ Sarabun) — ทำบนเครื่องเอง

---

## 10. ประเภทเรื่องชุดแรก (ต้องยืนยันกับสมาคม)

| code | ชื่อ | ขั้นตอน | SLA รวม |
| --- | --- | --- | --- |
| AP | ใบสมัครสมาชิก | ทะเบียนตรวจ → หัวหน้างานอนุมัติ → ออกเลขสมาชิก (ก-7) | 7 วันทำการ |
| CL | คำขอรับเงินสงเคราะห์ | ตรวจเอกสาร → การเงินตรวจ → อนุมัติตามวงเงิน → ลงนาม (ก-2) → จ่ายเงิน | 15 |
| RG | แก้ไขทะเบียน/ผู้รับผลประโยชน์ | ทะเบียนตรวจ → อนุมัติ → บันทึก ก-7 | 5 |
| CT | หนังสือรับรอง | ตรวจ → ลงนาม → ส่งเอกสาร | 3 |
| MM | บันทึกขออนุมัติภายใน | หัวหน้างาน → การเงิน → ผู้อำนวยการ/กรรมการ (ตามวงเงิน) | 3 |

---

## 11. CI/CD และ Environment

```yaml
# .gitea/workflows/ci.yml (ย่อ)
on: [push]
jobs:
  test:   { steps: [checkout, "pip install -r req.txt", "pytest -q --cov", "npm ci && npm test"] }
  scan:   { needs: test, steps: ["sonar-scanner", "trivy fs --exit-code 1 --severity HIGH,CRITICAL ."] }
  build:  { needs: scan, steps: ["docker build -t registry.local/vhv-tracking:${SHA} ."] }
  deploy-test: { needs: build, steps: ["ssh test 'docker compose pull && docker compose up -d'"] }
  # production: manual approval เท่านั้น
```

- Registry ภายใน (Gitea packages / Harbor)
- Dev/Test ใช้ข้อมูลจำลอง; Production แยกเครื่อง/credential

---

## 12. ชุดทดสอบตรวจรับ (ตรงกับ TOR 6.6.2)

| # | กรณี | ผ่านเมื่อ |
| --- | --- | --- |
| T1 | ยื่นเรื่องทุกประเภทจนจบ | ผ่านทุกขั้น สถานะ/ผู้รับผิดชอบถูก |
| T2 | ตีกลับจากขั้นอนุมัติ | กลับผู้ยื่น + เหตุผล, แก้แล้วกลับขั้นเดิม, ฉบับเดิมดูได้ |
| T3 | ปล่อยเกินกำหนด | เตือน + ยกระดับภายใน 15 นาที |
| T4 | จนท.จังหวัด A เปิดเรื่องจังหวัด B | ปฏิเสธ (ทั้ง UI, API, SQL ผ่าน RLS) |
| T5 | แอดมินอนุมัติแทน | ปฏิเสธ |
| T6 | แก้/ลบ case_event ใน DB | verify_chain ตรวจพบ |
| T7 | หน้า track + ข้อความแจ้งเตือน | ไม่มีชื่อ จนท./ความเห็น/ข้อมูลส่วนบุคคล |
| T8 | แอดมินสร้างประเภทเรื่อง 3 ขั้นผ่าน UI | ใช้ได้ทันที ไม่แก้โค้ด |
| T9 | ดักจับ traffic ขาออก | มีแค่ LINE/SMTP ที่เปิดใช้ |

เพิ่มเติม: Unit, Integration, UAT, Backup & Restore test (TOR 6.6.1)

---

## 13. Checklist ก่อนเริ่มเขียนโค้ด

- [ ] Project Plan ได้รับความเห็นชอบ (ภายใน 15 วัน)
- [ ] ยืนยันประเภทเรื่อง ขั้นตอน ผู้อนุมัติ วงเงิน SLA
- [ ] ยืนยันวิธี SSO และรายชื่อ/บทบาทผู้ใช้
- [ ] สเปก API ของ ก-1, ก-2, ก-7 (หรือ mock ถ้ายังไม่พร้อม — TOR 6.2.9(4))
- [ ] ตัดสินใจเปิดช่องทางเสริม: อีเมล / LINE OA
- [ ] ข้อมูลยืนยันในหน้าตรวจสถานะสาธารณะ
- [ ] เครื่องแม่ข่ายจากสมาคมพร้อม (Prod + Dev/Test)
