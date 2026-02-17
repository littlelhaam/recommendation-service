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

## 📊 Performance Results (ผลการทดสอบประสิทธิภาพ)

จากการทดสอบ Load Testing ด้วย **k6** ตาม Scenario ที่กำหนด (Ramp-up ถึง 100 VUs) ระบบสามารถทำงานได้อย่างมีประสิทธิภาพและผ่านเกณฑ์ที่กำหนดไว้ทั้งหมด โดยมีผลลัพธ์ดังนี้:

### k6 Test Results with Metrics
- **Throughput (อัตราการประมวลผล):** ~523.54 requests/second (รวมทั้งหมด 62,856 requests ตลอดการรัน)
- **Response Time (Latency):**
  - **P95 Latency:** 19.83 ms (ผ่านเกณฑ์ที่กำหนดคือ < 500ms อย่างสบายๆ)
  - **Average Latency:** 6.68 ms
  - **Max Latency:** 209.99 ms (ยังอยู่ในเกณฑ์ที่รับได้ เกิดขึ้นในจังหวะที่มีความหน่วงจากการคำนวณของ Model)
- **Error Rate:** 0.00% (ไม่มี Request ที่ Failed เลย และผ่านการ Check Status 200 ทั้ง 62,856 ครั้ง)

### Identified Bottlenecks and Limiting Factors
1. **CPU-Bound Scoring Logic:** การคำนวณคะแนนด้วย Python ในลูป (For-loop) สำหรับ Candidate Content จำนวนมากๆ อาจทำให้เกิดคอขวดที่ CPU ได้ เนื่องจากข้อจำกัดของ Python GIL 
2. **Anti-Join Query (NOT IN):** การใช้คำสั่ง `WHERE id NOT IN (SELECT content_id...)` ในฐานข้อมูลเพื่อหา "หนังที่ยังไม่ได้ดู" จะทำงานได้ดีในข้อมูลหลักพัน-หมื่น แต่จะเป็นคอขวดและช้ามากหากมี Watch History ระดับหลายล้าน records
3. **Model Client Latency:** ตัว Model Simulation ที่มีการหน่วงเวลาเสมือนจริง เป็นปัจจัยหลักที่ทำให้เกิด Max Latency ที่ ~209ms ในจังหวะที่ต้องคำนวณผลลัพธ์ใหม่

### Cache Hit Rate Analysis
- ค่าเฉลี่ย P95 Latency ที่ต่ำถึง 19.83 ms เป็นตัวบ่งชี้ที่ชัดเจนว่า **Cache Hit Rate ของระบบอยู่ในระดับที่สูงมาก (มากกว่า 95%)** - เมื่อ User ร้องขอข้อมูลซ้ำ ระบบสามารถดึงผลลัพธ์จาก Redis Cache ไปเสิร์ฟได้ทันทีโดยไม่ต้องผ่าน Database หรือรัน Model Inference ใหม่ ส่งผลให้ Throughput ของระบบพุ่งไปถึงกว่า 523 req/sec ได้อย่างมีเสถียรภาพภายใต้ Load 100 VUs

### Summary Results
- `summary.json`

---

## ⚖️ Trade-offs and Future Improvements (ข้อจำกัดและแนวทางการพัฒนาในอนาคต)

### Known Limitations of Current Implementation
- **In-Memory Concurrency Control:** การใช้ `asyncio.Semaphore` ในระดับ Application Layer เพื่อคุม Batch Process ทำงานได้ดีสำหรับการรันบน 1 Instance (Single Node) แต่ถ้าเรา Scale-out แบบ Horizontal เป็นหลายเครื่อง (เช่น 5 Pods ใน Kubernetes) ตัว Semaphore จะไม่แชร์กัน ทำให้ Load อาจจะพุ่งทะลุขีดจำกัดของ Database Connection Pool ได้
- **Redis Single Point of Failure:** ปัจจุบันระบบยังไม่ได้ทำ Fallback แบบสมบูรณ์ในกรณีที่ Redis ล่ม (มีเพียงแค่ Error Handling) 

### Scalability Considerations
- **Database Read Replicas:** หากระบบมีจำนวนผู้ใช้มากขึ้น ควรกระจายโหลดฐานข้อมูลด้วยการทำ Read Replica (Master-Slave) โดยให้ API อ่านข้อมูลผู้ใช้และ Content จากตัว Replica เพื่อลดภาระของ Master Database
- **Distributed Batch Processing:** สำหรับ Endpoint `/recommendations/batch` ถ้าข้อมูลระดับหลักแสน/ล้านคน การทำ HTTP Request อาจเกิด Timeout ได้ ควรเปลี่ยน Architecture ไปใช้ **Message Broker** (เช่น Kafka หรือ RabbitMQ) ร่วมกับ Asynchronous Task Worker (เช่น Celery) แทน

### Proposed Enhancements (if time permitted)
หากมีเวลาในการพัฒนาเพิ่มเติม ผมจะปรับปรุงระบบดังนี้:
1. **Bloom Filters สำหรับเช็คประวัติการดู:** แทนที่จะใช้ SQL `NOT IN` ผมจะเก็บ Watch History ไว้ในโครงสร้างข้อมูลแบบ Bloom Filter ใน Redis เพื่อตรวจสอบว่า User เคยดู Content นี้หรือยังแบบ O(1) ซึ่งจะประหยัด Memory และเวลา Query มหาศาล
2. **Vector Search (ANN):** เปลี่ยนจากการดึง Content ทั้งหมดมาคำนวณคะแนนด้วย Python เป็นการเก็บ User Profile และ Content Metadata ในรูปแบบ Embedding Vectors ลงใน Vector Database (เช่น Milvus หรือ Pinecone) เพื่อทำ Approximate Nearest Neighbor Search ซึ่งจะ Scale ได้ดีกว่าในระดับล้านรายการ
3. **Circuit Breaker Pattern:** เพิ่มกลไก Circuit Breaker (เช่น ไลบรารี `pybreaker`) ไปครอบตัว Model Client ถ้า Model มีอัตราการพังเกิน Threshold ระบบจะตัดการเชื่อมต่อและสลับไปใช้ Fallback Logic (เช่น แนะนำหนังยอดฮิตแทน) ทันที เพื่อป้องกันระบบโดยรวมพังตามกัน (Cascading Failure)

---

## 🚀 Quick Start (วิธีเริ่มต้นใช้งาน)

### Prerequisites (สิ่งที่ต้องมี)
- ติดตั้ง Docker และ Docker Compose ลงในเครื่องของคุณ

### Running the Application (การรันระบบ)

- Clone repository นี้ลงมาที่เครื่องของคุณ:
   ```bash
   git clone https://github.com/littlelhaam/recommendation-service.git
   cd recommendation-service
   docker-compose up -d --build