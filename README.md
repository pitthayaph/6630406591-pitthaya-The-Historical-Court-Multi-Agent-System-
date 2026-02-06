# 🏛 Historical Court Agent System

> Multi-Agent AI system for balanced historical analysis using parallel research and iterative review.

---

## 📌 Overview

Historical Court Agent System คือระบบ AI แบบหลายเอเจนต์ (Multi-Agent System) ที่ออกแบบมาเพื่อวิเคราะห์บุคคลหรือเหตุการณ์ทางประวัติศาสตร์อย่าง **สมดุล เป็นกลาง และตรวจสอบได้**  

ระบบจะแยกการค้นคว้า “ด้านบวก” และ “ด้านลบ” ออกจากกันแบบขนาน จากนั้นมีเอเจนต์ทำหน้าที่เหมือน “ผู้พิพากษา” ตรวจสอบความสมดุลของข้อมูลก่อนสรุปรายงานเชิงวิชาการออกมาเป็นไฟล์ `.txt`

---

## 🎯 Objective

ระบบนี้ถูกสร้างขึ้นเพื่อ:

- รับหัวข้อทางประวัติศาสตร์จากผู้ใช้  
- แยกการสืบค้นข้อมูลเชิงบวกและเชิงลบออกจากกัน  
- ตรวจสอบว่าข้อมูลทั้งสองฝั่งมีความสมดุล  
- ลดอคติจากมุมมองด้านเดียว  
- สร้างรายงานสรุปเชิงวิชาการแบบเป็นกลาง  
- บันทึกรายงานออกเป็นไฟล์ `.txt`

---

## 🧠 System Architecture

โครงสร้างการทำงานของระบบเป็นแบบ:

**Sequential → Parallel → Loop → Output**

```
User Input
    ↓
[Step 1] Inquiry Agent (Sequential Start)
    ↓
[Step 2] Investigation Team (Parallel)
    ├── Agent A: Admirer (Positive Facts)
    └── Agent B: Critic (Negative Facts)
    ↓
[Step 3] Trial & Review Loop
    └── Agent C: Judge (Balance Checker)
            ↺ If not balanced → Research again
            ✓ If balanced → Exit loop
    ↓
[Step 4] Verdict Agent
    ↓
Generate Neutral Report → Save as .txt
```

---

## ⚙️ Agent Workflow

### 🥇 Step 1 — The Inquiry (Sequential)

**Agent:** `inquiry_agent`  
**บทบาท:** เสมียนศาล

หน้าที่:
1. รับหัวข้อทางประวัติศาสตร์จากผู้ใช้  
2. บันทึกหัวข้อไว้ใน shared state ด้วย field `TOPIC`  

**Tool ที่ใช้:** `append_to_state`

---

### 🔍 Step 2 — The Investigation (Parallel)

ขั้นตอนนี้มีเอเจนต์ 2 ตัวทำงานพร้อมกัน

#### 🟢 Agent A — The Admirer

**ชื่อ Agent:** `admirer`  
**บทบาท:** นักวิจัยด้านความสำเร็จ

หน้าที่:
- ค้นหาเฉพาะข้อเท็จจริงเชิงบวกจาก Wikipedia  
- ไม่มีความคิดเห็นส่วนตัว  
- ไม่มีการยกย่องเกินข้อเท็จจริง  

บันทึกข้อมูลลง:
```python
pos_data = [...]
```

---

#### 🔴 Agent B — The Critic

**ชื่อ Agent:** `critic_investigator`  
**บทบาท:** นักวิจัยด้านข้อวิจารณ์

หน้าที่:
- ค้นหาเฉพาะข้อเท็จจริงด้านลบหรือข้อถกเถียงจาก Wikipedia  
- ไม่มีอารมณ์ ไม่มีการตัดสิน  

บันทึกข้อมูลลง:
```python
neg_data = [...]
```

---

### ⚖️ Step 3 — The Trial & Review (Loop)

**Agent:** `judge`  
ทำงานอยู่ในระบบ `LoopAgent`

ผู้พิพากษาจะตรวจสอบว่า:

| เงื่อนไข | รายละเอียด |
|----------|------------|
| pos ≥ 3 | ข้อมูลด้านบวกอย่างน้อย 3 ข้อ |
| neg ≥ 3 | ข้อมูลด้านลบอย่างน้อย 3 ข้อ |
| |pos - neg| ≤ 2 | ปริมาณข้อมูลไม่ต่างกันมากเกินไป |

การตัดสิน:
- ถ้าสมดุล → เรียก `exit_loop`
- ถ้าไม่สมดุล → วนกลับไปค้นข้อมูลเพิ่ม

**Tools ที่ใช้**
- `log_judge_status`
- `exit_loop`

---

### 🧾 Step 4 — The Verdict (Final Output)

**Agent:** `verdict_agent`

หน้าที่:
- เขียนรายงานเชิงวิชาการแบบเป็นกลาง  
- ใช้ข้อมูลเฉพาะจาก `pos_data` และ `neg_data`

โครงสร้างรายงาน:
1. Introduction  
2. Positive Aspects & Contributions  
3. Controversies & Criticism  
4. Final Neutral Verdict  

จากนั้นบันทึกไฟล์โดยใช้ `write_file`

ไฟล์จะถูกสร้างที่:

```
court_reports/<TOPIC>.txt
```

ตัวอย่าง:
```
court_reports/Genghis_Khan.txt
court_reports/Cold_War.txt
```

---

## 🧰 Custom Tools

| Tool | หน้าที่ |
|------|---------|
| `append_to_state` | เพิ่มข้อมูลลง shared state โดยไม่ซ้ำ |
| `log_judge_status` | บันทึกผลการประเมินของ Judge |
| `write_file` | บันทึกรายงานลงไฟล์ |
| `exit_loop` | ใช้ออกจาก Loop เมื่อข้อมูลสมดุล |

---

## 🗂 State Structure Example

```python
state = {
    "TOPIC": "Genghis Khan",
    "pos_data": [...],
    "neg_data": [...],
    "judge_log": [
        {"status": "not_balanced", "positive": 2, "negative": 4},
        {"status": "balanced", "positive": 4, "negative": 4}
    ]
}
```

---

## 🚀 Key Design Concepts

| Concept | การใช้งานในระบบ |
|--------|----------------|
| Multi-Agent System | แยกบทบาทชัดเจน (Admirer / Critic / Judge) |
| Parallel Processing | ค้นข้อมูลบวกและลบพร้อมกัน |
| Iterative Review Loop | ตรวจสมดุลข้อมูลก่อนสรุป |
| Stateful Memory | เก็บข้อมูลสะสมระหว่าง Agents |
| Tool-driven Actions | Agents ใช้ tools แทนการตอบข้อความตรง ๆ |

---

## 📄 Example Output (Concept)

รายงานที่ได้จะเป็นแนววิชาการ เช่น:

- อธิบายภาพรวมของบุคคล/เหตุการณ์  
- แยกหัวข้อด้านผลงานและด้านข้อถกเถียงชัดเจน  
- ลงท้ายด้วยบทสรุปที่ไม่เอนเอียงไปด้านใดด้านหนึ่ง  

---

## 👨‍💻 Author

**Pitthaya Phuengsujarit**  
Project: Historical Court Multi-Agent System
