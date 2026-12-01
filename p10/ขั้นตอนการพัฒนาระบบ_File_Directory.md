# โครงการ ก-10 ระบบสารบัญไฟล์และการเข้าถึงเอกสาร (File Directory) — เอกสารเตรียมสร้างโปรเจกต์

ใช้คู่กับ TOR_ระบบสารบัญไฟล์และการเข้าถึงเอกสาร_File_Directory.docx
ชื่อซอฟต์แวร์ในเอกสารนี้เป็น **ตัวอย่างสำหรับทีมพัฒนา** ไม่ใช่ข้อบังคับใน TOR

---

## 0. สรุปโจทย์

- โครงการของตัวเอง ทำหน้าที่ **ที่เก็บไฟล์ + สารบัญเอกสาร + สิทธิ์การเข้าถึง** กลางของสมาคม และเป็นตัวเสริมของ ก-1 E-Document (แนว esarabun: ส่วนจัดเก็บ)
- ระบบอื่น (ก-1, ก-2, ก-4, ก-5, ก-6, ก-7 ฯลฯ) ฝากไฟล์ผ่าน API แล้วถือแค่ `file_id`
- **ไม่รวม**: ถ่ายโอนไฟล์เดิม, ยืม–คืนเอกสารต้นฉบับ, OCR, งานรับ–ส่ง/ออกเลขหนังสือ (ก-1), ลงนาม (ก-2), เส้นทางอนุมัติ (ก-6)
- **On-Premise ทั้งหมด** ไม่มีบริการภายนอก (แปลงไฟล์, preview, ค้นหา, สแกนไวรัส, backup อยู่ในเครื่องสมาคม)
- งบ 500,000 บาท (รวม VAT) · 2 งวด · สมาคมจัดหาเครื่องแม่ข่ายและดิสก์
- ช่องทางหลัก = Responsive Web + Dashboard; อีเมล/LINE เป็นช่องทางเสริมสำหรับส่ง "ลิงก์" เท่านั้น

ต้นแบบ: TOR สำนักงาน ก.พ. ข้อ 2.1, 2.2, 2.4 (โครงสร้าง 4 ระดับ, สืบค้น, ความปลอดภัย, ดูแลระบบ, รายงาน) + คุณลักษณะสารบรรณ มหาวิทยาลัย ข้อ 1.4–1.12 (ดูเอกสาร, แนบไฟล์, สืบค้น, รายงาน, สิทธิ์, เวียน, เผยแพร่, มือถือ)

---

## 1. แผนการดำเนินงาน (ส่งภายใน 15 วันหลังลงนาม — TOR 6.3.1)

| ระยะ | งาน | ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 ศึกษา | ประเภทเอกสาร, ชั้นความลับ, อายุเก็บ, โครงสร้างหน่วยงาน, ความต้องการ API ของ ก-1/ก-6/ก-7 | Project Plan, SRS + Workflow Diagram | 1 |
| 2 ออกแบบ | โครงสร้างตู้/ลิ้นชัก/แฟ้ม, metadata กลาง, ACL, API (OpenAPI), Prototype | Tech Spec, API Doc, Prototype, Test Plan | 1 |
| 3 พัฒนา | Storage, metadata, ACL, preview, search, share/เวียน, dashboard, API, log | — | 2 |
| 4 ทดสอบ/ทดลองใช้ | T1–T10, UAT, Backup-Restore | ผลทดสอบ | 2 |
| 5 ติดตั้ง/อบรม/ส่งมอบ | Production, อบรม 2 หลักสูตร, onsite 5 วัน | ระบบ + เอกสาร + Source code | 2 |

ไทม์ไลน์ภายในโดยประมาณ: 2 + 3 + 7 + 3 + 2 สัปดาห์ ≈ 4 เดือน

---

## 2. สถาปัตยกรรม

```
ผู้ใช้ (PC/มือถือ) ──HTTPS──► Nginx (TLS, WAF, rate limit)
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                             ▼
              Web Frontend                 API (FastAPI / NestJS)
              (React/Vue + PDF.js)          ├─ Directory & Metadata
                                            ├─ ACL / Share / Circulation
  ระบบอื่น (ก-1,ก-2,ก-6,ก-7…) ──API/Webhook──►├─ Search
                                            ├─ Retention & Trash
                                            └─ Audit
          ┌───────────────┬───────────────┬──────────────┬─────────────┐
          ▼               ▼               ▼              ▼             ▼
     PostgreSQL       MinIO (S3)     OpenSearch      Workers       ClamAV
     metadata,ACL,    ไฟล์เข้ารหัส      full-text      (preview,     สแกนไวรัส
     audit            SSE-KMS ภายใน    (ICU Thai)     extract, idx)
                                                     │
                                      Gotenberg/LibreOffice + Apache Tika (ภายใน)
Egress firewall: deny all ยกเว้น SMTP ภายใน / LINE API (ถ้าเปิดใช้) / mirror อัปเดตความปลอดภัย
```

### 2.1 Stack ตัวอย่าง

| ส่วน | เลือก | หมายเหตุ |
| --- | --- | --- |
| Backend | Python 3.12 FastAPI + SQLAlchemy + Alembic | หรือ NestJS |
| DB | PostgreSQL 16 | ltree สำหรับโครงสร้าง |
| Object storage | MinIO (single node + erasure หรือ RAID) | versioning on, SSE ด้วยกุญแจภายใน |
| Search | OpenSearch 2.x (analyzer `icu_tokenizer` สำหรับไทย) | ทางเลือกเล็ก: PostgreSQL FTS + PyThaiNLP |
| Text extract | Apache Tika server | ไม่ทำ OCR |
| Preview | Gotenberg (LibreOffice) → PDF, PDF.js ฝั่งหน้าเว็บ | |
| Watermark | pypdf / qpdf | ทำตอนดาวน์โหลด |
| Antivirus | ClamAV (clamd) + freshclam จาก mirror ภายใน | |
| Queue | Redis + Celery / RQ | |
| Auth | Keycloak (OIDC) เชื่อม LDAP/AD หรือ SSO ของสมาคม | MFA admin |
| Frontend | React + Vite / Vue 3 | Navigation Tree, Dashboard |
| CI/CD | Gitea + Actions, SonarQube CE, Trivy | ภายใน |
| Monitor | Prometheus + Grafana, GlitchTip | ภายใน |
| Backup | pgBackRest + `mc mirror`/restic ไปดิสก์/NAS ของสมาคม | เข้ารหัส |

### 2.2 เครื่องขั้นต่ำ (แจ้งสมาคม — TOR 6.5.2)

- App + DB + Search: 8 vCPU, 32 GB RAM, SSD 300 GB
- File storage: [2–4] TB usable RAID (ประเมินจากปริมาณใหม่ต่อปี เพราะไม่มีการย้ายไฟล์เดิม)
- Dev/Test: 4 vCPU, 16 GB, 200 GB
- Backup target: ดิสก์/NAS แยกเครื่อง ≥ 2 เท่าของ storage

---

## 3. โครงสร้าง Repository

```
file-directory/
├── backend/app/
│   ├── api/            # nodes, files, versions, search, shares, circulations, access-requests,
│   │                   # dashboard, reports, admin, integration (v1)
│   ├── domain/         # directory.py, acl.py, retention.py, metadata_schema.py
│   ├── storage/        # minio.py, hashing.py, encryption.py
│   ├── workers/        # scan.py, extract.py, preview.py, index.py, retention_job.py, chain_verify.py
│   ├── integrations/   # webhooks.py, ldap_sync.py, notifier (inapp ✔, email ○, line ○)
│   └── security/       # oidc.py, tokens.py (signed download URLs)
├── frontend/           # tree view, file list, viewer, share dialog, dashboard, reports, admin
├── deploy/             # docker-compose.yml, nginx/, minio/, opensearch/, keycloak/
└── docs/               # SRS, Tech Spec, openapi.yaml, metadata-standard.md, คู่มือ
```

---

## 4. Data Model

```sql
-- โครงสร้าง 4 ระดับ (ตู้ > ลิ้นชัก > แฟ้ม > แฟ้มย่อย) ใช้ ltree
CREATE EXTENSION IF NOT EXISTS ltree;
CREATE TABLE node (
  id BIGSERIAL PRIMARY KEY,
  path LTREE NOT NULL,                 -- เช่น central.c01.d02.f005
  kind TEXT NOT NULL CHECK (kind IN ('cabinet','drawer','folder','subfolder')),
  name_th TEXT NOT NULL,
  scope TEXT NOT NULL CHECK (scope IN ('central','unit','province','personal')),
  owner_unit TEXT, province_code CHAR(2), owner_user INT,
  quota_bytes BIGINT, used_bytes BIGINT DEFAULT 0,
  deleted_at TIMESTAMPTZ
);
CREATE INDEX ON node USING gist (path);

CREATE TABLE document (
  id BIGSERIAL PRIMARY KEY,
  file_id UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),   -- รหัสอ้างอิงที่ระบบอื่นถือ
  node_id BIGINT REFERENCES node,
  title TEXT NOT NULL, description TEXT, category TEXT, doc_type TEXT,
  keywords TEXT[], confidentiality SMALLINT DEFAULT 0,       -- 0 ปกติ 1 ลับ 2 ลับมาก 3 ลับที่สุด
  retention_until DATE, source_system TEXT,                  -- 'ka1','ka6','manual'...
  member_ref TEXT, case_no TEXT, doc_no TEXT,                -- เลขอ้างอิงข้ามระบบ
  current_version INT DEFAULT 1, page_count INT,
  created_by INT, created_at TIMESTAMPTZ DEFAULT now(),
  deleted_at TIMESTAMPTZ, deleted_by INT                     -- ถังขยะ 30 วัน
);

CREATE TABLE document_version (
  document_id BIGINT REFERENCES document, version INT,
  object_key TEXT NOT NULL, sha256 BYTEA NOT NULL, size_bytes BIGINT,
  mime TEXT, original_name TEXT, preview_key TEXT, text_indexed BOOLEAN DEFAULT FALSE,
  av_status TEXT,                                            -- clean|infected|pending
  created_by INT, created_at TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (document_id, version)
);

CREATE TABLE acl (                        -- สิทธิ์ต่อ node หรือ document
  id BIGSERIAL PRIMARY KEY, node_id BIGINT, document_id BIGINT,
  principal_type TEXT CHECK (principal_type IN ('user','group','role','unit','province')),
  principal_id TEXT,
  perms TEXT[] NOT NULL,                  -- node: create,edit,delete,view | file: add,delete,view,upload,download
  inherit BOOLEAN DEFAULT TRUE, granted_by INT, granted_at TIMESTAMPTZ
);

CREATE TABLE share_link (token TEXT PRIMARY KEY, document_id BIGINT, created_by INT,
  expires_at TIMESTAMPTZ, require_login BOOLEAN DEFAULT TRUE, max_uses INT, uses INT DEFAULT 0);

CREATE TABLE circulation (id BIGSERIAL PRIMARY KEY, document_id BIGINT, created_by INT, cancelled_at TIMESTAMPTZ);
CREATE TABLE circulation_recipient (circulation_id BIGINT, user_id INT, opened_at TIMESTAMPTZ, acknowledged_at TIMESTAMPTZ);

CREATE TABLE access_request (id BIGSERIAL PRIMARY KEY, document_id BIGINT, requester INT,
  reason TEXT, approver INT, status TEXT, decided_at TIMESTAMPTZ, expires_at TIMESTAMPTZ);

CREATE TABLE webhook_sub (id SERIAL PRIMARY KEY, system TEXT, url TEXT, events TEXT[], secret TEXT);

CREATE TABLE audit_log (
  id BIGSERIAL PRIMARY KEY, ts TIMESTAMPTZ DEFAULT now(),
  actor TEXT, on_behalf_of INT, action TEXT,       -- LOGIN, VIEW, DOWNLOAD, UPLOAD, EDIT, DELETE, RESTORE, ACL_CHANGE, SHARE...
  object_type TEXT, object_id TEXT, ip INET, user_agent TEXT, detail JSONB,
  prev_hash BYTEA NOT NULL, hash BYTEA NOT NULL
);
REVOKE UPDATE, DELETE ON audit_log FROM app_user;
```

### 4.1 มาตรฐาน metadata กลาง (ส่งมอบเป็น `docs/metadata-standard.md`)

| field | บังคับ | ตัวอย่าง |
| --- | --- | --- |
| title | ✔ | ใบมรณบัตร นาย ก. |
| doc_type | ✔ | `death_certificate`, `application_form`, `signed_letter`, `report` |
| source_system | ✔ | `ka1` `ka2` `ka6` `ka7` `manual` |
| confidentiality | ✔ | 0–3 |
| retention_until | | 2579-12-31 (เก็บเป็น ค.ศ. แสดง พ.ศ.) |
| member_ref | | อ้าง ก-7 (ไม่เก็บชื่อ/เลขบัตรซ้ำ) |
| case_no / doc_no | | `CL-69-40-000123` / เลขหนังสือ ก-1 |
| province_code | | `40` |
| keywords | | [] |

---

## 5. ตรรกะสำคัญ

### 5.1 ตรวจสิทธิ์ (ทุก request, ฝั่ง server)

```python
def can(user, perm, doc):
    if doc.deleted_at and perm != "restore": return False
    if doc.confidentiality > user.clearance: return False
    if active_access_grant(user, doc, perm): return True
    for acl in acl_chain(doc):                       # document → subfolder → folder → drawer → cabinet
        if matches(acl.principal, user) and perm in acl.perms:
            return True
        if not acl.inherit: break
    return False
```

ผลค้นหา: ใส่ filter สิทธิ์ลงใน query ของ OpenSearch (เก็บ `allowed_principals` ใน index) แล้วกรองซ้ำฝั่ง API

### 5.2 Upload pipeline

```
รับไฟล์ → ตรวจ white list + ขนาด → คำนวณ SHA-256 (แจ้งถ้าซ้ำ)
→ เก็บ MinIO (quarantine bucket) → ClamAV → ผ่าน: ย้ายเข้า bucket หลัก
→ worker: Tika extract text (ไม่ OCR) → index; Gotenberg → preview PDF
→ บันทึก document_version + audit UPLOAD → webhook file.created
```

### 5.3 Download

- ปุ่มดาวน์โหลด → API ตรวจ `can(download)` → สร้าง URL ลงนามอายุ 60 วินาที (presigned ภายใน, ผ่าน Nginx)
- ถ้าโฟลเดอร์ตั้ง "ขออนุญาตก่อนดาวน์โหลด" → สร้าง access_request
- ไฟล์ PDF: ใส่ลายน้ำ `สำเนา · ชื่อผู้ดาวน์โหลด · วันที่ · v{n}` แบบ on-the-fly
- audit DOWNLOAD; ถ้า confidentiality ≥ 1 → แจ้งผู้เกี่ยวข้อง

### 5.4 Retention / Trash (job รายวัน)

- `deleted_at < now() - 30 days` → ลบถาวร (เก็บ audit)
- `retention_until - 30 days` → แจ้งเจ้าของ; ครบอายุ → ขึ้นรายการ "รอขอทำลาย" + รายงานส่งออก

### 5.5 Audit hash chain + ตรวจไฟล์

- แบบเดียวกับ ก-6: `hash = sha256(prev_hash || canonical(row))`, verify ทุกคืน
- job รายสัปดาห์สุ่มตรวจ SHA-256 ของไฟล์ใน MinIO เทียบ DB (TOR 6.6.2 (7))

---

## 6. API สำหรับระบบอื่น (`/api/v1/integration`, service token + `X-On-Behalf-Of` user)

| Method | Path | ใช้ทำอะไร |
| --- | --- | --- |
| POST | `/files` (multipart: file + metadata JSON + node_path) | ฝากไฟล์ → `{file_id, version, sha256}` |
| POST | `/files/{file_id}/versions` | เวอร์ชันใหม่ |
| GET | `/files/{file_id}` | metadata (ตามสิทธิ์ผู้ใช้ปลายทาง) |
| GET | `/files/{file_id}/content` | 302 → signed URL |
| GET | `/files/{file_id}/preview` | PDF preview |
| GET | `/files/{file_id}/verify?sha256=` | ตรวจความถูกต้อง |
| POST | `/files/{file_id}/links` | ลิงก์ชั่วคราว (ใช้กับอีเมล/LINE) |
| GET | `/search?q=&member_ref=&case_no=&doc_type=` | ค้นหาข้ามระบบตามสิทธิ์ |
| POST | `/webhooks` | ลงทะเบียน event: `file.created`, `file.version`, `file.retention_due`, `file.deleted` |
| GET | `/org/sync` | (ภายใน) ดึงโครงสร้างองค์กร/ผู้ใช้จาก LDAP/ก-7 |

ตัวอย่างการใช้:
- **ก-1 E-Document**: แนบไฟล์หนังสือ → เก็บที่ ก-10, ก-1 เก็บ `file_id`
- **ก-2 E-Signing**: PDF ที่ลงนามแล้ว → `POST /files/{id}/versions`
- **ก-6 VHV Tracking**: แนบเอกสารคำขอ, ใช้ `verify` ตรวจว่าไฟล์ไม่ถูกแก้
- **ก-7 VHV Hub**: หน้า "แฟ้มสมาชิก" = `GET /search?member_ref=`
- **ก-3 AI**: ค้น/อ่านเฉพาะเอกสารที่ผู้ถามมีสิทธิ์ (ผ่าน On-Behalf-Of)

---

## 7. หน้าจอ

- **Dashboard**: ไฟล์ใหม่วันนี้, เอกสารเวียนรอรับทราบ, คำขอสิทธิ์รอดำเนินการ, ใกล้ครบอายุ, พื้นที่ใช้ (กราฟ), ปริมาณหน้าที่ลดกระดาษ
- **Navigation Tree + รายการไฟล์** (ลากวาง, หลายไฟล์, สแกนผ่าน browser/อัปโหลดจากกล้องมือถือ)
- **Viewer** (PDF.js: zoom, หมุน, พิมพ์บางหน้า, ดูเวอร์ชัน)
- **แชร์/เวียน** (เลือกผู้รับ, สถานะเปิดดู/รับทราบ, ยกเลิก)
- **รายงาน** 5 รายการตาม TOR 6.2.8 (2) → PDF/Excel
- **Admin**: โครงสร้าง, quota, white list, ชั้นความลับ, อายุเก็บ, กลุ่ม/บทบาท, webhook, log viewer

---

## 8. ความปลอดภัยและ "ไม่ส่งข้อมูลออก"

- Egress firewall (nftables) deny-by-default; whitelist: SMTP ภายใน, LINE API (ถ้าเปิด), mirror ภายใน
- ทุก container ไม่มี telemetry: ปิด OpenSearch/MinIO/Keycloak call-home, ไม่ใช้ CDN ภายนอก (bundle font/JS เอง)
- MinIO SSE + KES/กุญแจบนเครื่อง; ดิสก์ LUKS
- Signed URL อายุสั้น, ไม่มี public bucket
- Keycloak: lockout 5 ครั้ง, MFA (TOTP) สำหรับ admin
- CI: SonarQube quality gate, Trivy, dependency audit

---

## 9. ชุดทดสอบตรวจรับ (TOR 6.6.2)

| # | กรณี | ผ่านเมื่อ |
| --- | --- | --- |
| T1 | สร้าง 4 ระดับ + นำเข้าทุกประเภท + preview เป็น PDF | สำเร็จทั้งหมด |
| T2 | ผู้ใช้จังหวัด/ฝ่าย A เปิด/ค้นเอกสารของ B | ปฏิเสธ, ไม่โผล่ในผลค้น |
| T3 | ค้นคำไทยในเนื้อหา Word/Excel/PDF ข้อความ | พบ |
| T4 | แก้ 3 เวอร์ชัน → คืน v1; ลบ → กู้จากถังขยะ | สำเร็จ |
| T5 | ไฟล์นอก white list / EICAR test file | ปฏิเสธ |
| T6 | ฝากไฟล์ผ่าน API ได้ file_id, เปิดตามสิทธิ์ | สำเร็จ |
| T7 | แก้ไฟล์ตรงใน MinIO / แก้ audit_log ตรงใน DB | ตรวจพบ |
| T8 | ลิงก์หมดอายุ / ผู้ไม่มีสิทธิ์เปิด | เปิดไม่ได้ |
| T9 | ดักจับ traffic ขาออกระหว่าง upload/preview/search/backup | ไม่มีปลายทางภายนอก |
| T10 | Backup → Restore บนเครื่องทดสอบ | ข้อมูล+ไฟล์ครบ, hash ตรง |

---

## 10. Checklist ก่อนเริ่มเขียนโค้ด

- [ ] Project Plan เห็นชอบ (ภายใน 15 วัน)
- [ ] โครงสร้างตู้/ลิ้นชัก/แฟ้มชุดแรก + ประเภทเอกสาร + ชั้นความลับ + อายุเก็บตามระเบียบสมาคม
- [ ] ระบบบัญชีผู้ใช้ของสมาคม (มี LDAP/AD หรือไม่) และโครงสร้างหน่วยงาน/จังหวัด
- [ ] รายการ API ที่ ก-1, ก-6, ก-7 ต้องใช้ (ตกลงร่วมกันกับผู้รับจ้างโครงการนั้น)
- [ ] เครื่องแม่ข่าย + ดิสก์เก็บไฟล์ + ที่เก็บ backup จากสมาคม
- [ ] เปิดช่องทางเสริมอีเมล/LINE หรือไม่
