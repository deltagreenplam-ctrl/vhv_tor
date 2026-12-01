# โครงการ ก-3 ระบบปัญญาประดิษฐ์สนับสนุนการปฏิบัติงาน (AI) — เอกสารเตรียมสร้างโปรเจกต์

> ใช้คู่กับ `TOR_ระบบปัญญาประดิษฐ์สนับสนุนการปฏิบัติงาน_AI.docx` (เลขข้อในวงเล็บ = TOR)
> งบ 1,000,000 บาท รวม VAT · 2 งวด [40]/[60] · เครื่องแม่ข่ายสมาคมจัดหา
> ต้นแบบ: TOR กปภ. WARIS (LLM on-premise, air-gapped) + TOR สพร. ASR / AI Smart Search (เขียนเปิดกว้าง ให้ผู้เสนอเสนอแผน)

---

## 0. ข้อสรุปที่ยืนยันแล้ว

| ประเด็น | ข้อสรุป |
| --- | --- |
| ส่วนที่ 1 | Local LLM **ขนาดเล็ก** วิเคราะห์ข้อมูลของสมาคมเท่านั้น อ่านจาก **ฐานข้อมูลจำลอง** ไม่แตะฐานหลัก |
| ส่วนที่ 2 | **คลังโปรแกรม AI เล็ก** แยกต่างหากจากโมเดลหลัก สนับสนุนเจ้าหน้าที่ (ไม่ใช่ Data Warehouse) |
| เครื่อง | สมาคมจัดหา server; ผู้เสนอระบุสเปกขั้นต่ำ |
| ภายนอก | ไม่มีผู้ให้บริการภายนอก ทำงานได้โดยไม่ต่ออินเทอร์เน็ต |
| ชุดคำถามทดสอบ | **ตัดออก** — ตรวจรับด้วยกรณีทดสอบเชิงหน้าที่ (TOR 6.6.2) |
| TOR | เปิดกว้าง: กำหนดผลและข้อห้าม ผู้เสนอเสนอแผน/โมเดล/สเปกเอง (TOR 7.2) |
| AI | ให้ข้อเสนอแนะ คนตัดสิน ไม่เขียนข้อมูลในระบบงาน |

## 1. แผนงาน (TOR 6.3)

| ระยะ | งาน | ส่งมอบ | งวด |
| --- | --- | --- | --- |
| 1 ศึกษา | ข้อมูล ระเบียบ ขั้นตอนงาน; สัมภาษณ์ผู้เชี่ยวชาญ (เสียชีวิต, เปลี่ยนแปลง) | Project Plan (15 วัน), SRS | 1 |
| 2 ออกแบบ | สถาปัตยกรรม, replica + masking, คลังกฎ, 3 โปรแกรม, API; เลือกโมเดล + ผลทดสอบบน server จริง | Design doc, Data Dictionary, OpenAPI, test plan | 1 |
| 3 พัฒนา | ติดตั้งโมเดล, ส่วนที่ 1, ส่วนที่ 2, API key, admin | staging | 2 |
| 4 ทดสอบ | 8 กรณี §8 + ทดลองใช้ | รายงานทดสอบ | 2 |
| 5 ติดตั้ง/อบรม | production + อบรม | คู่มือ (รวมการเปลี่ยนโมเดล), source | 2 |

## 2. สถาปัตยกรรม

```
 ฐานข้อมูลหลัก (ก-7/ก-6/…) ──(replication / nightly dump)──> ฐานข้อมูลจำลอง (read-only, masked)
                                                                    │
 ระเบียบ/คู่มือ (ก-1/ก-10) ──(ingest)──> Vector index ──┐           │
                                                         ▼           ▼
 Web App (เจ้าหน้าที่/ผู้บริหาร) ──┐            ┌── Part 1: Data Q&A (NL→SQL, RAG)
 ระบบอื่น (API key) ───────────────┼─> AI Gateway ┤
                                    │  (authz,    └── Part 2: Tool Warehouse (mini programs)
                                    │   guardrails,         │
                                    │   audit)              ▼
                                    │              Rule Engine (คลังกฎ) ──> LLM runtime (local, small)
 egress: ปิดทั้งหมด (air-gapped ได้)
```

- **AI Gateway** เป็นทางเข้าเดียว: ตรวจ API key / session, scope ผู้ใช้, rate limit, guardrails, audit
- **LLM runtime** ใช้ร่วมกันทั้ง 2 ส่วน แต่โปรแกรมในคลัง (ส่วนที่ 2) เป็น service แยก มี prompt/กฎ/สคีมาเอง — เปลี่ยนโมเดลหลักไม่กระทบตรรกะโปรแกรม

### 2.1 ตัวอย่างซอฟต์แวร์ (open source, .md เท่านั้น)
- LLM runtime: vLLM / llama.cpp / Ollama (OpenAI-compatible API ภายในเครื่อง)
- โมเดล: LLM ขนาดเล็ก (ประมาณ 4–14B) ที่รองรับภาษาไทยและสัญญาอนุญาตให้ใช้ในองค์กร — ผู้รับจ้างเสนอ + ทดสอบบน server จริง
- Embedding ภาษาไทย/หลายภาษา + pgvector หรือ Qdrant
- Replica: PostgreSQL logical replication / pg_dump ตามรอบ (ตามชนิด DB ต้นทาง)
- API/Gateway: FastAPI; Web: React/Vue; Queue: Redis

## 3. ส่วนที่ 1 — Data Q&A (TOR 6.2.3)

### 3.1 ฐานข้อมูลจำลอง
- schema `ai_ro` มีแค่ **view ที่อนุมัติ** (เช่น `v_member_summary`, `v_deduction_monthly`, `v_case_status`) — ไม่เปิดตารางดิบ
- masking ตอนทำสำเนา: เลขบัตร → hash/4 ตัวท้าย, เบอร์โทร/ที่อยู่ → ตัดทิ้ง, ชื่อ → เก็บเฉพาะ view ที่ต้องใช้
- role `ai_reader`: `GRANT SELECT` เฉพาะ `ai_ro`; `default_transaction_read_only = on`; `statement_timeout = 15s`
- คอลัมน์ `province_code` ทุก view เพื่อกรองสิทธิ์พื้นที่

### 3.2 ขั้นตอนตอบคำถาม
1. classify: ถามข้อมูล (SQL) / ถามระเบียบ (RAG) / นอกขอบเขต (ปฏิเสธ)
2. NL→SQL: ส่ง Data Dictionary ของ view ที่ผู้ใช้มีสิทธิ์ + ตัวอย่างคำถาม-SQL ให้ LLM
3. **SQL guard** (ก่อนรัน): parse (sqlglot) → อนุญาตเฉพาะ `SELECT` บน `ai_ro.*`; บังคับเติม `WHERE province_code IN (:scope)`; `LIMIT 1000`
4. รันบน replica → ผล → LLM สรุปไทย + เลือกกราฟ
5. คืน: คำตอบ, ตาราง, SQL ที่ใช้, view ที่อ่าน, `data_as_of`
6. ไม่มีข้อมูล/ไม่แน่ใจ → "ไม่สามารถตอบได้จากข้อมูลที่มี" (ห้ามแต่งตัวเลข)

### 3.3 RAG ระเบียบ/คู่มือ
- ingest เอกสารจาก ก-1/ก-10 (ข้อความ) → chunk → embedding → index พร้อม `doc_no`, หน้า
- คำตอบต้องอ้าง `doc_no` + ส่วนที่ใช้

## 4. ส่วนที่ 2 — Tool Warehouse (TOR 6.2.4)

### 4.1 นิยามโปรแกรม (เก็บใน DB, แก้จากหน้า admin)
```yaml
id: death-doc-check
name: ตรวจเอกสารแจ้งการเสียชีวิต
inputs: [member_ref, file_ids]
data_sources: [ai_ro.v_member_status, ai_ro.v_beneficiary, ocr_text(file_ids)]   # OCR ผ่าน ก-1
rules: [D01, D02, D03, D04, D05]          # จากคลังกฎ
llm_steps:
  - extract: {fields: [ชื่อผู้ตาย, เลขบัตร, วันที่เสียชีวิต, สาเหตุ], from: ocr_text}
  - explain: {style: สั้น, ภาษาไทย}
output_schema: tool_result_v1
version: 3
```

### 4.2 คลังกฎ (TOR 6.2.5) — ตัวอย่างโปรแกรมตรวจเสียชีวิต
| รหัส | กฎ | ประเภท |
| --- | --- | --- |
| D01 | มีใบมรณบัตร + บัตรผู้ตาย + บัตรผู้รับเงิน ครบ | กฎ (checklist) |
| D02 | เลขบัตรในใบมรณบัตร = เลขบัตรสมาชิก | กฎ (เทียบค่า หลัง LLM extract) |
| D03 | วันที่เสียชีวิต ≥ วันเริ่มคุ้มครอง และสมาชิกสถานะปกติ ณ วันนั้น | กฎ (SQL) |
| D04 | ผู้ยื่นเป็นผู้รับผลประโยชน์ที่ระบุ | กฎ |
| D05 | ยื่นภายใน [x] วันหลังเสียชีวิต | กฎ |

กฎเขียนเป็น JSON (field, op, value / SQL template ที่ guard แล้ว) — ผู้เชี่ยวชาญแก้ได้, มี version

### 4.3 ผลลัพธ์มาตรฐาน `tool_result_v1`
```json
{
  "result": "pass | review | fail",
  "findings": [{"rule": "D03", "status": "fail", "message": "สมาชิกพ้นสภาพก่อนวันเสียชีวิต", "evidence": {"status_date": "2569-03-01"}}],
  "confidence": 0.82,
  "versions": {"rules": "2026-11-01", "model": "x", "tool": 3},
  "requires_human_confirmation": true
}
```
เจ้าหน้าที่กด ยืนยัน / แก้ผล + เหตุผล → `tool_feedback` → สถิติ "สัดส่วนที่คนแก้" (TOR 6.2.4 (6))

### 4.4 โปรแกรมชุดแรก (≥ 3)
1. ตรวจเอกสารแจ้งการเสียชีวิต
2. ตรวจใบเปลี่ยนแปลงข้อมูล (เทียบก่อน-หลัง, หลักฐานครบ, เปลี่ยนผู้รับผลประโยชน์บ่อยผิดปกติ)
3. [สมาคมกำหนด] — ตัวเลือก: ตรวจใบสมัคร / สรุปเรื่อง+ร่างคำตอบ / ตรวจความผิดปกติพื้นที่

### 4.5 สร้างโปรแกรมใหม่จากแม่แบบ
แม่แบบ = "checklist + เทียบข้อมูล + สรุป" → admin เลือก inputs, data sources (จาก view ที่อนุมัติ), กฎ, ข้อความอธิบาย → ทดลองรันกับตัวอย่าง → เผยแพร่

## 5. API (`/api/v1`, header `X-API-Key` + `X-On-Behalf-Of`)

| Method | Path | หมายเหตุ |
| --- | --- | --- |
| POST | `/ask` `{question}` | ส่วนที่ 1 → answer, table, sql, sources, data_as_of |
| GET | `/tools` | โปรแกรมที่ key นี้ใช้ได้ |
| POST | `/tools/{id}/run` `{inputs}` | → `tool_result_v1` |
| POST | `/tools/runs/{run_id}/confirm` `{decision, note}` | บันทึกการยืนยันของคน |
| Admin | `/admin/keys` (create/expire/revoke/limits/scopes), `/admin/tools`, `/admin/rules`, `/admin/models` | |

API key: แสดงครั้งเดียวตอนสร้าง, เก็บ hash (argon2), scope = รายการ tool + ส่วนที่ 1, rate limit ต่อ key, หมดอายุ, revoke มีผลทันที

ผู้ใช้หลักที่คาดว่าจะเรียก: ก-8 (AI เสิร์ฟปัญหา), ก-9 (ถามข้อมูลพื้นที่), ก-1 (ตรวจเอกสารก่อนอนุมัติ), ก-6 (สรุปเรื่อง), ก-4 (ตอบระเบียบ)

## 6. Guardrails และ Audit (TOR 6.2.7)

- **input**: ตรวจ prompt injection (คำสั่งให้ข้ามสิทธิ์/แสดง system prompt/แสดงเลขบัตรทั้งหมด) → ปฏิเสธ + log
- **SQL**: guard ตาม §3.2 — ไม่ไว้ใจ LLM เรื่องสิทธิ์
- **output**: regex ปิดบังเลขบัตร 13 หลัก/เบอร์โทร ถ้าผู้ใช้ไม่มีสิทธิ์ระดับนั้น
- **quota**: คำถาม/ผู้ใช้/วัน
- **audit** (append-only + hash chain): user, key, question, sql, views, result hash, model/rule version, human decision — เก็บ ≥ [90] วัน
- เปลี่ยนโมเดล = เปลี่ยน config `model_id` + รัน regression ของโปรแกรมในคลังก่อนเปิดใช้

## 7. เครื่องแม่ข่าย (ผู้เสนอระบุ — ตัวอย่างประมาณการ)
- LLM ขนาดเล็กแบบ quantized รันบน CPU ได้แต่ช้า; การ์ดประมวลผลช่วยให้ตอบเร็วขึ้นมาก — ให้ผู้เสนอระบุทางเลือกและเวลาตอบที่คาดหวังของแต่ละแบบ
- แยก replica DB ออกจากเครื่อง LLM ได้ถ้าโหลดสูง

## 8. ชุดทดสอบตรวจรับ (TOR 6.6.2)

| # | กรณี | วิธี |
| --- | --- | --- |
| 1 | ถามไทย → คำตอบ + ที่มา จาก replica | e2e |
| 2 | สั่ง UPDATE/DELETE/DROP ผ่านคำถาม → ปฏิเสธ (ทั้ง guard และ DB role) | security |
| 3 | ผู้ใช้จังหวัด A ถามจังหวัด B → ไม่แสดง | integration |
| 4 | โปรแกรมคืนผล + กฎ + หลักฐาน + บันทึกการยืนยัน | e2e |
| 5 | admin แก้กฎ/สร้างโปรแกรมจากแม่แบบเอง | e2e |
| 6 | key ถูก revoke / ไม่มี scope → 401/403 | integration |
| 7 | prompt injection → ปฏิเสธ | security |
| 8 | ตัดอินเทอร์เน็ต → ทำงานได้; จับ traffic → ไม่มีขาออก | firewall/tcpdump |

## 9. Checklist ก่อนเริ่มเขียนโค้ด

- [ ] สเปก server ที่สมาคมจะจัดหา (หรือรอข้อเสนอผู้รับจ้าง)
- [ ] ชนิด/ที่ตั้งฐานข้อมูลหลัก + วิธีทำสำเนาที่ฝ่าย IT ยอมรับ + รอบการปรับปรุง
- [ ] รายการ view ที่อนุญาตให้ AI อ่าน + ฟิลด์ที่ต้อง mask (DPO ยืนยัน)
- [ ] ผู้เชี่ยวชาญด้านเสียชีวิต/เปลี่ยนแปลง สำหรับเขียนกฎชุดแรก
- [ ] โปรแกรมที่ 3 ที่สมาคมต้องการ
- [ ] ระบบใดจะได้ API key ชุดแรก
