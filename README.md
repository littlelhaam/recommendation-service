# Backend Recommendation Service 🚀

🔗 **GitHub Repository:** https://github.com/littlelhaam/recommendation-service.git

RESTful API สำหรับให้บริการระบบแนะนำคอนเทนต์ (Content Recommendations) ที่พร้อมใช้งานบนระดับ Production พัฒนาด้วย Python (FastAPI), PostgreSQL และ Redis โดยมุ่งเน้นที่ประสิทธิภาพสูง (High Performance), การจัดการการทำงานพร้อมกัน (Concurrency Management) และการออกแบบสถาปัตยกรรมแบบแบ่งเลเยอร์ที่รองรับการขยายตัว (Scalable Layered Architecture)

## 🛠️ Tech Stack (เทคโนโลยีที่ใช้)
- **Language:** Python 3.12
- **Framework:** FastAPI (Asynchronous web framework)
- **Database:** PostgreSQL (ใช้ `asyncpg` สำหรับการทำงานแบบ async)
- **Cache Layer:** Redis (ใช้ `redis.asyncio`)
- **Package Manager:** `uv` (เพื่อการจัดการ Dependency ที่รวดเร็วขั้นสุด)
- **Containerization:** Docker & Docker Compose
- **Load Testing:** k6

---

## 🏗️ System Architecture & Design Decisions (สถาปัตยกรรมและการออกแบบ)



โปรเจกต์นี้ยึดหลักการออกแบบแบบ **Layered Architecture** (การแยกส่วนความรับผิดชอบ หรือ Separation of Concerns) อย่างเคร่งครัด เพื่อให้โค้ดดูแลรักษาง่ายและทดสอบได้สะดวก:

1. **API / Handler Layer (`app/api/handlers.py`):** จัดการ HTTP requests, ตรวจสอบความถูกต้องของข้อมูล (Input validation) และจัดการข้อผิดพลาด (HTTP exceptions)
2. **Service Layer (`app/services/recommendation.py`):** เป็นส่วนของ Business logic หลัก ทำหน้าที่ประสานงานระหว่าง Cache, Repository และ ML Model
3. **Repository Layer (`app/repositories/data_access.py`):** จัดการการคุยกับฐานข้อมูล โดยใช้คำสั่ง SQL `JOIN` ที่มีประสิทธิภาพเพื่อป้องกันปัญหา **N+1 query** เวลาดึงประวัติการดู (Watch history) ของผู้ใช้งาน
4. **Cache Layer (`app/cache/redis_layer.py`):** จัดการการเชื่อมต่อ Redis และการทำ Caching แบบกำหนดอายุ (TTL)
5. **Model Client (`app/ml/model_client.py`):** จำลองการทำงานของระบบ Machine Learning รวมถึงลอจิกการให้คะแนน (Scoring algorithms), การจำลองความหน่วงเวลาเสมือนจริง (Latency 30-50ms) และจำลองโอกาสเกิดข้อผิดพลาด (Failure rate 1.5%)

### Key Optimizations (จุดเด่นด้านการปรับแต่งประสิทธิภาพ)
- **Bounded Concurrency สำหรับ Batch Processing:** ใช้ `asyncio.Semaphore` ใน Service layer เพื่อจำกัดจำนวน Worker ที่ทำงานพร้อมกัน (Concurrent tasks) ป้องกันปัญหา Database connection pool เต็มและหลีกเลี่ยงปัญหา Memory spikes เมื่อมีโหลด (Load) เข้ามาหนักๆ
- **Database Indexing:** เพิ่ม Index ในจุดสำคัญ (เช่น Composite index บน `user_watch_history(user_id, watched_at DESC)`) เพื่อรีดประสิทธิภาพการ Query ข้อมูลสำหรับการดึงประวัติเพื่อนำไปแนะนำคอนเทนต์
- **Caching Strategy:** ผลลัพธ์การแนะนำจะถูกเก็บใน Redis โดยมีอายุ (TTL) 10 นาที โดยใช้รูปแบบ Key คือ `rec:user:{user_id}:limit:{limit}`

---

## 🚀 Quick Start (วิธีเริ่มต้นใช้งาน)

### Prerequisites (สิ่งที่ต้องมี)
- ติดตั้ง Docker และ Docker Compose ลงในเครื่องของคุณ

### Running the Application (การรันระบบ)

1. Clone repository นี้ลงมาที่เครื่องของคุณ:
   ```bash
   git clone https://github.com/littlelhaam/recommendation-service.git
   cd recommendation-service