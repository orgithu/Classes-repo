# ХОСТЫН АЮУЛГҮЙ БАЙДЛЫН ТӨЛӨВИЙГ ХЯНАХ КЛИЕНТ-СЕРВЕР СИСТЕМ

**Сүлжээний программчлал — Бие даалтын ажлын тайлан**

**Гүйцэтгэсэн оюутан:** ____________________________________  
**Оюутны код:** ____________________________________________  
**Багш:** __________________________________________________  
**Огноо:** 2026 оны 12 дугаар сарын 14

---

## Хураангуй

Энэхүү ажлаар хост компьютерийн нөөц болон сүлжээний төлөвийн мэдээллийг цуглуулж серверт дамжуулах, өгөгдлийг хадгалах, энгийн босго дээр суурилсан эрсдэлийн үнэлгээ хийх системийг Python хэлээр боловсруулав. Системийн клиент нь `psutil` сан ашиглан CPU, RAM, disk, process, нээлттэй port болон network connection-ийн мэдээлэл цуглуулна. Клиент сервертэй TLS хамгаалалттай WebSocket холболт үүсгэж хэрэглэгчийн мэдээллээр нэвтэрсний дараа хугацааны давтамжтай telemetry дамжуулна. Сервер мэдээллийг SQLite өгөгдлийн санд хадгалж, тохируулсан босготой харьцуулан эрсдэлийн түвшин тогтоож, үйл явдал болон сэрэмжлүүлгийг log файлд бичнэ. Удирдлагын `admin.py` программ нь хэрэглэгч нэмэх, өгөгдлийг нэгтгэн Markdown тайлан гаргах боломжтой. Мөн клиентэд зориулсан Docker image үүсгэж `orgilest/host-monitor-client:latest` нэрээр Docker Hub-т нийтэлсэн.

Debian сервер болон Ubuntu клиент оролцуулсан туршилтаар TLS холболт, хэрэглэгчийн нэвтрэлт, telemetry хүлээн авах, өгөгдөл хадгалах, disk-ийн босго давсан нөхцөл болон critical port илрүүлэх, тайлан үүсгэх ажиллагааг шалгав. Туршилтаар эхний холболтууд сүлжээний хаяг болон серверийн сонсож буй интерфэйсээс шалтгаалан амжилтгүй болсон. Серверийг `0.0.0.0:51543` дээр ажиллуулж, тохирох certificate-ийг клиентэд байршуулсны дараа клиент амжилттай холбогдож `Authorized` болон `ACK` хариу авсан.

**Түлхүүр үгс —** Python, клиент-сервер, WebSocket, TLS, telemetry, SQLite, `psutil`, Docker, хостын мониторинг.

---

## I. УДИРТГАЛ

### A. Асуудлын үндэслэл

Компьютерийн системийн CPU, санах ой, диск болон сүлжээний хэрэглээг хянах нь системийн ачаалал, тохиргооны алдаа, нээлттэй service болон сэжигтэй сүлжээний үйл ажиллагааг ажиглахад чухал. Кибер аюулгүй байдлын эрсдэлийг тодорхойлох, хянах нь байгууллагын аюулгүй байдлын ерөнхий ажлын нэг хэсэг болдог [7]. Нэг төхөөрөмжийн мэдээллийг гараар шалгах нь олон host эсвэл урт хугацааны хяналтад төвөгтэй байдаг. Иймд хост дээр ажиллах client хэмжилт цуглуулж, төвлөрсөн server-т илгээн хадгалдаг шийдэл боловсруулсан.

Энэхүү программ нь дараах урсгалаар ажиллана:

1. Клиент хостын үзүүлэлтүүдийг цуглуулна.
2. TLS хамгаалалттай WebSocket холболт үүсгэнэ.
3. Хэрэглэгчийн нэр, нууц үгээр нэвтэрнэ.
4. Telemetry өгөгдлөө server-т дамжуулна.
5. Сервер өгөгдлийг шалгаж SQLite-д хадгална.
6. Сервер эрсдэлийн түвшин болон шалтгааныг log-д тэмдэглэнэ.
7. Удирдлагын программ тайлан үүсгэнэ.

### B. Зорилго

Клиент-сервер архитектур ашиглан хостын аюулгүй байдлын төлөвийг хянах, бүртгэх, тайлагнах сургалтын зориулалттай систем боловсруулах.

### C. Зорилтууд

1. CPU, RAM, disk-ийн төлөвийг цуглуулах.
2. Ажиллаж буй process, нээлттэй port, network connection мэдээлэл авах.
3. Клиент-серверийн хооронд WebSocket мессеж солилцох.
4. TLS certificate ашиглан серверийн холболтыг баталгаажуулах, дамжуулалтыг шифрлэх.
5. Хэрэглэгчийн мэдээллээр нэвтрэлтийг шалгах.
6. Telemetry өгөгдлийг SQLite өгөгдлийн санд хадгалах.
7. Тохируулсан босго болон port-ийн жагсаалтаар энгийн эрсдэлийн үнэлгээ хийх.
8. Үйл явдал, сэрэмжлүүлгийг log файлд бичих.
9. Өгөгдлийг Markdown тайлан болгон гаргах.
10. Клиент программыг Docker image болгон багцалж Docker Hub-т нийтлэх.

### D. Ажлын хамрах хүрээ

Энэ тайлан нь бодитоор хийгдсэн Python клиент, Python сервер, SQLite өгөгдлийн сан, тохиргооны JSON файлууд, удирдлагын программ болон Docker клиент image-д төвлөрнө. Docker image-д зөвхөн client багтсан; server тусдаа host дээр ажиллана. Тайлан нь сургалтын ажлын хэрэгжилт ба туршилтыг баримтжуулах бөгөөд бүрэн хэмжээний enterprise security monitoring эсвэл intrusion detection system гэж үзэхгүй.

### E. Тайлангийн зохион байгуулалт

II хэсэгт ашигласан технологийн товч онол; III хэсэгт шаардлага ба загвар; IV хэсэгт хэрэгжилт, кодын тайлбар болон кодын бүрэн жагсаалт; V хэсэгт туршилт ба үр дүн; VI хэсэгт аюулгүй байдлын хязгаарлалт; VII хэсэгт дүгнэлт, цаашдын сайжруулалтыг; VIII хэсэгт ном зүйг тус тус оруулав.

---

## II. ОНОЛ, АШИГЛАСАН ТЕХНОЛОГИ

### A. Клиент-серверийн архитектур

Клиент-сервер загварт client нь үйлчилгээ хүсэгч тал, server нь хүсэлтийг хүлээн авч боловсруулдаг тал байна. Энэ төсөлд клиент host хэмжилт цуглуулж JSON мессежээр server рүү илгээдэг. Server хэрэглэгчийг шалгаж, telemetry-г боловсруулах, хадгалах, хариу илгээх үүрэгтэй. Хадгалсан мэдээллийг удирдлагын программ тайланд ашиглана.

### B. WebSocket ба WSS

WebSocket нь client болон server хоёрын хооронд нэг TCP холболтыг нээлттэй байлгаж, хоёр чиглэлд мессеж солилцох боломж олгодог. Энгийн WebSocket нь `ws://` схемтэй; TLS-ээр хамгаалсан хувилбар нь `wss://` схемтэй. Энэ системд клиент эхлээд `auth` төрлийн JSON мессеж илгээж, дараа нь `telemetry` мессежүүдийг давтамжтайгаар илгээнэ. Server амжилттай нэвтрэлтийн дараа `Authorized`, telemetry хүлээн авсны дараа `ACK` мессеж буцаана. [2]

### C. TLS certificate

TLS нь дамжуулах үеийн өгөгдлийг шифрлэж, client-д server-ийн identity-г certificate-аар шалгах боломж өгдөг. Server талд `cert.pem` болон `key.pem` хэрэглэнэ. `key.pem` бол private key тул server төхөөрөмжөөс гаргахгүй, Docker image-д хуулж болохгүй. Client тал server certificate-ийг trust anchor болгон `ssl.create_default_context(cafile=...)`-д өгнө. Холбогдох DNS hostname эсвэл IP address нь certificate-ийн subject alternative name-тай таарах шаардлагатай. [3]

### D. `psutil`

`psutil` нь үйлдлийн системийн process болон системийн нөөцийн мэдээлэл авах Python сан юм. Энэ ажилд CPU usage, virtual memory, disk usage, process-ийн PID/name/username/memory usage болон Internet socket connection-уудыг авахад хэрэглэсэн. [1]

### E. JSON

JSON нь client ба server хооронд бүтэцтэй мэдээлэл дамжуулах хөнгөн өгөгдлийн формат юм. Энэ төсөлд client dictionary-г `json.dumps()`-аар текст болгоно. Server `json.loads()` ашиглан мессежийг буцаан Python dictionary болгож боловсруулна.

### F. SQLite

SQLite нь тусдаа database server шаарддаггүй, файлд суурилсан relational database юм. Энэ төсөлд `users` болон `telemetry` хүснэгтүүдийг `database.db` файлд хадгална. SQL query-г parameter placeholder (`?`) ашиглан ажиллуулдаг. [4]

### G. Logging

`logging` сан нь программын ажиллагааны мэдээллийг түвшнээр (INFO, WARNING, ERROR) бүртгэдэг. Server-ийн log нь terminal болон `logs/server.log` файлд гарна. Жишээ нь client connect, authentication үр дүн, telemetry хүлээн авалт, эрсдэлийн сэрэмжлүүлэг зэрэг.

### H. Docker

Docker нь программ болон түүний runtime dependency-г image болгон багцалж, container хэлбэрээр ажиллуулах боломжтой. Энэ ажлын Docker image нь `python:3.13-slim` суурь image ашиглан `psutil`, `websockets` суулгаж, зөвхөн `client.py`-г хуулна. Тохиргооны файл болон certificate-ийг ажиллуулах үед volume эсвэл environment variable-аар дамжуулдаг. [5]

---

## III. ШААРДЛАГА БА СИСТЕМИЙН ЗАГВАР

### A. Функциональ шаардлага

| № | Шаардлага | Хэрэгжүүлэлт |
|---|---|---|
| 1 | Клиент мэдээлэл цуглуулах | `client.py`, `psutil` |
| 2 | WebSocket-оор мэдээлэл дамжуулах | `websockets`, `wss://` |
| 3 | Сервер мэдээлэл хүлээн авах | `server.py`, `handler()` |
| 4 | Өгөгдөл хадгалах | SQLite `telemetry` хүснэгт |
| 5 | Эрсдэлийн үнэлгээ | `evaluate_risk()` ба `threshold.json` |
| 6 | Тайлан гаргах | `admin.py`, `report.md` |
| 7 | Лог бүртгэх | `logging`, `logs/server.log` |
| 8 | Клиент контейнерчлэх | `Dockerfile`, Docker Hub image |

### B. Аюулгүй байдлын шаардлага ба хэрэгжилт

| Шаардлага | Хэрэгжүүлсэн арга |
|---|---|
| Өгөгдлийг дамжуулахдаа хамгаалах | TLS-тэй `wss://` холболт |
| Нууц үгийг plaintext-ээр database-д хадгалахгүй байх | SHA-256 hash-ийг `users.password_hash` баганад хадгалах |
| SQL query-г аюулгүй параметрчлэх | Authentication болон user insert query-д `?` placeholder ашиглах |
| Private key-г client image-д оруулахгүй байх | Docker build context-оос `key.pem`-ийг `.dockerignore`-оор хасах |
| Runtime тохиргоог image-д оруулахгүй байх | `config.json`, certificate, credential-ийг `.dockerignore`-оор хасаж, run үед өгнө |

Энэ нь сургалтын түвшний хэрэгжилт. Нууц үгийн hash-ийн сул тал болон бусад хязгаарлалтыг VI хэсэгт тайлбарлав. Аюулгүй software боловсруулахад input validation болон authentication-ийг зөв хэрэгжүүлэх нь чухал болохыг OWASP-ийн нийтлэг эрсдэлийн жагсаалтад мөн авч үздэг [6].

### C. Архитектурын диаграм

```text
┌───────────────────────────────┐
│ Client host                   │
│                               │
│ client.py                     │
│ psutil: CPU/RAM/disk/process  │
│ ports/connections             │
└───────────────┬───────────────┘
                │
                │ WSS / TLS :51543
                │ auth + telemetry (JSON)
                │
┌───────────────▼───────────────┐
│ Server host                   │
│                               │
│ server.py                     │
│ authentication               │
│ risk evaluation              │
│ SQLite database.db           │
│ logs/server.log              │
└───────────────┬───────────────┘
                │
                │ SQL queries
                │
┌───────────────▼───────────────┐
│ admin.py                      │
│ add user / create report      │
│ report.md                     │
└───────────────────────────────┘
```

### D. Системийн өгөгдөл дамжих дараалал

1. `server.py` нь `database.db` үүсгэж шаардлагатай хүснэгтүүдийг бэлдэнэ.
2. Server `cert.pem` болон `key.pem`-ийг уншиж `0.0.0.0:51543` дээр TLS WebSocket listener эхлүүлнэ.
3. Client `config.json` болон environment variables-ээс холболтын тохиргоог авна.
4. Client `wss://<server>:<port>` холболт үүсгэн certificate-ийг шалгана.
5. Client `{ "type": "auth", "username": "...", "password": "..." }` мессеж илгээнэ.
6. Server password-ийн SHA-256 hash-ийг SQLite-д байгаа hash-тай харьцуулна.
7. Нэвтрэлт амжилттай бол server `Authorized` буцаана. Нэвтрэлт амжилтгүй бол connection-ийг хаана.
8. Client telemetry цуглуулж `{ "type": "telemetry", "report": "..." }` мессеж илгээнэ.
9. Server JSON-г задалж CPU, RAM, disk, port мэдээллээр эрсдэл тооцно.
10. Server telemetry мөрийг SQLite-д оруулж, төлөвийг log-д бичээд `ACK` буцаана.
11. Удирдлагын хэрэглэгч `admin.py` ажиллуулж хэрэглэгч нэмэх эсвэл `report.md` үүсгэнэ.

### E. SQLite өгөгдлийн загвар

**users хүснэгт**

| Багана | Төрөл | Тайлбар |
|---|---|---|
| `username` | TEXT, PRIMARY KEY | Давтагдашгүй хэрэглэгчийн нэр |
| `password_hash` | TEXT, NOT NULL | Нууц үгийн hash |

**telemetry хүснэгт**

| Багана | Төрөл | Тайлбар |
|---|---|---|
| `id` | INTEGER, PRIMARY KEY AUTOINCREMENT | Дотоод мөрийн дугаар |
| `hostname` | TEXT | Мэдээлэл илгээсэн host |
| `timestamp` | TEXT | Хэмжилт хадгалсан цаг |
| `cpu` | REAL | CPU usage, хувь |
| `ram` | REAL | RAM usage, нийт хэмжээнд эзлэх хувь |
| `disk` | REAL | Disk usage, хувь |
| `open_ports` | TEXT | JSON хэлбэрийн нээлттэй port-ууд |
| `processes` | TEXT | JSON хэлбэрийн process жагсаалт |
| `connections` | TEXT | JSON хэлбэрийн connection жагсаалт |
| `risk_level` | TEXT | `NORMAL`, `HIGH`, эсвэл `CRITICAL` |
| `alert_details` | TEXT | Босго давсан шалтгаан |

### F. Төслийн файлууд

| Файл | Үүрэг |
|---|---|
| `client.py` | Хостын telemetry цуглуулах, server-т холбогдох клиент |
| `server.py` | TLS WebSocket server, authentication, үнэлгээ, хадгалалт |
| `admin.py` | User нэмэх болон тайлан гаргах CLI |
| `config.json` | Client-ийн сервер, port, certificate, хэрэглэгч, давтамж |
| `threshold.json` | CPU/RAM/disk босго, critical port |
| `database.db` | SQLite database |
| `logs/server.log` | Server log |
| `cert.pem` | TLS public certificate |
| `key.pem` | TLS private key — зөвхөн серверт хадгална |
| `Dockerfile` | Client image үүсгэх build заавар |
| `requirements-client.txt` | Docker client-ийн Python dependency |
| `.dockerignore` | Build context-оос нууц болон хэрэггүй файлыг хасах |
| `report.md` | `admin.py`-аар үүсэх host summary болон alerts |
| `document.md` | Энэ тайлан |

---

## IV. ХЭРЭГЖҮҮЛЭЛТ БА КОДЫН ТАЙЛБАР

### A. Ашигласан сангууд

| Сан | Хэрэглээ |
|---|---|
| `psutil` | CPU, RAM, disk, process, port, connection хэмжих |
| `websockets` | Асинхрон WebSocket client/server холболт |
| `asyncio` | Асинхрон event loop болон хугацааны давталт |
| `ssl` | TLS context үүсгэх |
| `json` | Мессеж, config болон threshold унших/бичих |
| `sqlite3` | Database connection болон SQL query |
| `hashlib` | SHA-256 password hash |
| `logging` | Server-ийн log |
| `platform` | Hostname авах |
| `os` | Файл, хавтас болон environment variable ашиглах |
| `datetime` | Telemetry timestamp |

### B. Клиентийн ажиллагаа

`Client.get_cpu()` нь CPU-ийн хэрэглээг хувь хэлбэрээр авна. `get_ram()` нийт, ашигласан, боломжтой RAM-ийг byte нэгжээр авна. Сервер нийт болон ашигласан хэмжээгээр RAM-ийн хувийг тооцно. `get_disk()` сонгосон root path-ийн дискний ашиглалтыг хэмжинэ.

`get_process()` нь process бүрийн PID, нэр, хэрэглэгч болон memory percentage-ийг авна. Зарим process-д хандах эрх хүрэхгүй байж болох тул тухайн process-ийн алдааг барьж үргэлжлүүлдэг. `get_port()` нь loopback биш `LISTEN` socket-уудын давтагдаагүй port-уудыг авна. `get_connection()` нь `LISTEN` биш, remote address-тай connection-уудыг жагсаана.

`ClientController.collect_all()` дээрх үзүүлэлтүүдийг hostname-оор түлхүүрлэсэн dictionary болгон нэгтгэнэ. `transmit()` TLS context үүсгэж холбогдон authentication мессеж илгээнэ. Амжилттай нэвтэрсний дараа telemetry-г дахин дахин илгээж server-ийн хариуг хэвлээд `INTERVAL` хугацаанд хүлээнэ.

### C. Серверийн ажиллагаа

`Server.setup_db()` хүснэгтүүд байхгүй бол үүсгэнэ. `users` хүснэгт хоосон үед жишээ `bob` хэрэглэгчийн анхны hash-ийг оруулна. `setup_logger()` terminal болон `logs/server.log` хоёрт бүртгэл хийдэг logger бэлдэнэ.

`authenticate()` нууц үгийн SHA-256 hash-ийг SQLite-ээс олдсон hash-тай харьцуулна. `evaluate_risk()` нь `threshold.json` утгуудтай CPU/RAM/disk-ийг харьцуулна. Critical port байвал `CRITICAL`; critical port байхгүй ч нөөцийн босго давсан бол `HIGH`; босго давсан зүйл үгүй бол `NORMAL` буцаана.

`save_telemetry()` RAM хувийг `used / total * 100` томьёогоор тооцно. Мөн ирсэн open port, process, connection мэдээллийг database-д хадгалж log үүсгэнэ. `handler()` WebSocket-оор ирсэн мессежийг уншиж JSON болгоно. `auth` төрлийг шалгана, нэвтэрсний дараах `telemetry`-г боловсруулна. `main()` TLS server context үүсгэж бүх интерфэйсийн `51543` port дээр listener эхлүүлнэ.

### D. Эрсдэлийн үнэлгээ

`threshold.json`-ийн туршилтын тохиргоо:

```json
{
    "max_cpu": 85,
    "max_ram": 90,
    "max_disk": 90,
    "critical_ports": [21, 23, 445, 3389, 4444]
}
```

Үнэлгээний дүрэм:

| Нөхцөл | Үр дүн |
|---|---|
| CPU ≥ `max_cpu` | Alert detail-д CPU өндөр гэж нэмнэ |
| RAM ≥ `max_ram` | Alert detail-д RAM өндөр гэж нэмнэ |
| Disk ≥ `max_disk` | Alert detail-д Disk өндөр гэж нэмнэ |
| Нээлттэй port `critical_ports` жагсаалтад байх | `CRITICAL` |
| Дээрх resource alert байгаа, critical port байхгүй | `HIGH` |
| Ямар ч босго давсангүй | `NORMAL` |

### E. Админ CLI ба тайлан

`admin.py` эхлүүлэхэд CLI цэс харуулна. `1` сонгоход username/password авч SHA-256 hash хадгална. `2` сонгоход `telemetry` хүснэгтийг host-оор бүлэглэн sample count, дундаж CPU/RAM/disk болон peak CPU тооцно. Мөн `risk_level != 'NORMAL'` мөрүүдийг сэрэмжлүүлэгт жагсаана. Үр дүн `report.md` файлд Markdown хэлбэрээр хадгалагдана. Server-ийг нэг удаа ажиллуулж хүснэгтүүдийг үүсгэсэн байх шаардлагатай.

### F. Docker client

`Dockerfile` нь `python:3.13-slim`-ээс эхэлж `/app` working directory үүсгэнэ, `requirements-client.txt`-оос dependency суулгаж, зөвхөн `client.py`-г image-д хуулна. `CMD` нь `python client.py` ажиллуулна.

`.dockerignore` дараах файлуудыг build context-оос хасна: `.venv`, `__pycache__`, `database.db`, `logs`, `key.pem`, `cert.pem`, `config.json`, `threshold.json`, `report.md`. Ингэснээр хувийн key, тохиргоо болон database image рүү санамсаргүй орж нийтлэгдэх эрсдэлийг бууруулна.

Docker Hub image:

```text
orgilest/host-monitor-client:latest
```

### G. Эх кодын бүрэн жагсаалт

Дараах кодын жагсаалтууд нь тайлан бичсэн үеийн төслийн файлуудтай ижил эх код юм.

#### Listing 1. `client.py`

```python
import psutil, platform, json, asyncio, ssl, websockets, os

class Client:
    def __init__(self):
        self.interval = 1

    def get_cpu(self):
        return {
            "cpu_usage": psutil.cpu_percent(self.interval)
        }

    def get_ram(self):
        mem = psutil.virtual_memory()
        return {
            "memory_usage": {
                "total": mem.total,
                "used": mem.used,
                "available": mem.available
            }
        }

    def get_disk(self, path="/"):
        usage = psutil.disk_usage(path)
        return {
            "disk_usage": {
                "percent": usage.percent,
                "free": usage.free
            }
        }

    def get_process(self):
        process_list = []
        for proc in psutil.process_iter(['pid', 'name', 'username', 'memory_percent']):
            try:
                process_list.append(proc.info)
            except:
                pass
        return {
            "processes": json.dumps(process_list)
        }
    
    def get_port(self):
        port_list = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'LISTEN':
                ip = conn.laddr.ip
                if ip[0:3] != "127" and ip != "::1" and not ip.startswith("::ffff:127."):
                    if conn.laddr.port not in port_list:
                        port_list.append(conn.laddr.port)
        return {
            "open_ports": json.dumps(port_list)
        }
    
    def get_connection(self):
        connection_list = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status != 'LISTEN' and conn.raddr:
                connection_list.append({
                    "local_ip": conn.laddr.ip,
                    "local_port": conn.laddr.port,
                    "remote_ip": conn.raddr.ip,
                    "remote_port": conn.raddr.port,
                    "status": conn.status,
                    "pid": conn.pid
                })
        return {
            "connections": json.dumps(connection_list)
        }

class ClientController:
    def __init__(self):
        self.client = Client()
        self.hostname = platform.node()
        self.config = {}
        if os.path.exists("config.json"):
            with open("config.json", "r", encoding="utf-8") as f:
                self.config = json.load(f)
        self.server = os.getenv("SERVER", self.config.get("server", "localhost"))
        self.port = int(os.getenv("PORT", self.config.get("port", 51543)))
        self.certificate = os.getenv("CERTIFICATE", self.config.get("certificate", "cert.pem"))
        self.interval = int(os.getenv("INTERVAL", self.config.get("interval", 5)))
        self.username = os.getenv("CLIENT_USERNAME", self.config.get("username", ""))
        self.password = os.getenv("CLIENT_PASSWORD", self.config.get("password", ""))
        self.host_root = os.getenv("HOST_ROOT", "/")

    def collect_all(self):
        cpu_usage = self.client.get_cpu()
        ram_usage = self.client.get_ram()
        disk_usage = self.client.get_disk(self.host_root)
        processes = self.client.get_process()
        open_ports = self.client.get_port()
        connections = self.client.get_connection()
        return {
            self.hostname: {
                **cpu_usage,
                **ram_usage,
                **disk_usage,
                **processes,
                **open_ports,
                **connections
            }
        }

    async def transmit(self):
        ssl_ctx = ssl.create_default_context(cafile=self.certificate)
        async with websockets.connect(f"wss://{self.server}:{self.port}", ssl=ssl_ctx) as ws:
            await ws.send(json.dumps({
                "type": "auth",
                "username": self.username,
                "password": self.password
            }))
            print(f"Server: {await ws.recv()}")
            while True:
                await ws.send(json.dumps({
                    "type": "telemetry",
                    "report": json.dumps(self.collect_all())
                }))
                print(f"Server: {await ws.recv()}")
                await asyncio.sleep(self.interval)

if __name__ == "__main__":
    asyncio.run(ClientController().transmit())
```

#### Listing 2. `server.py`

```python
import json, asyncio, ssl, logging, os, sqlite3, websockets, hashlib
from datetime import datetime

class Server:
    def __init__(self):
        self.ip_address = "0.0.0.0"
        self.port = 51543
        self.private_key = "key.pem"
        self.certificate = "cert.pem"
        self.logger = self.setup_logger()
        self.db = self.setup_db()
        with open("threshold.json", "r", encoding="utf-8") as f:
            self.threshold = json.load(f)

    def setup_db(self):
        conn = sqlite3.connect("database.db")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hostname TEXT,
                timestamp TEXT,
                cpu REAL,
                ram REAL,
                disk REAL,
                open_ports TEXT,
                processes TEXT,
                connections TEXT,
                risk_level TEXT,
                alert_details TEXT
            );
        """)
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            default_hash = hashlib.sha256("pass123".encode("utf-8")).hexdigest()
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ("bob", default_hash))
            conn.commit()
        return conn
        
    def setup_logger(self):
        os.makedirs("logs", exist_ok=True)
        logger = logging.getLogger("Server")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
            file_handler = logging.FileHandler("logs/server.log", encoding="utf-8")
            file_handler.setFormatter(formatter)
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            logger.addHandler(stream_handler)
        return logger

    async def authenticate(self, username, password):
        password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        row = self.db.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        return row is not None and row[0] == password_hash

    def evaluate_risk(self, cpu, ram, disk, open_ports):
        alerts = []

        if cpu >= self.threshold["max_cpu"]:
            alerts.append("CPU usage is high")
        if ram >= self.threshold["max_ram"]:
            alerts.append("RAM usage is high")
        if disk >= self.threshold["max_disk"]:
            alerts.append("Disk usage is high")

        critical_ports = []
        for port in open_ports:
            if port in self.threshold["critical_ports"]:
                critical_ports.append(str(port))
        if critical_ports:
            alerts.append("Critical open ports: " + ", ".join(critical_ports))

        if alerts:
            return "CRITICAL" if critical_ports else "HIGH", "; ".join(alerts)
        return "NORMAL", ""

    def save_telemetry(self, report):
        for hostname, data in report.items():
            cpu = float(data.get("cpu_usage", 0))
            memory = data.get("memory_usage", {})
            total_memory = float(memory.get("total", 0))
            used_memory = float(memory.get("used", 0))
            ram = (used_memory / total_memory * 100) if total_memory > 0 else 0
            disk = float(data.get("disk_usage", {}).get("percent", 0))

            open_ports = json.loads(data.get("open_ports", "[]"))
            processes = data.get("processes", "[]")
            connections = data.get("connections", "[]")

            risk_level, alert_details = self.evaluate_risk(cpu, ram, disk, open_ports)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            self.db.execute("""
                INSERT INTO telemetry
                (hostname, timestamp, cpu, ram, disk, open_ports, processes, connections, risk_level, alert_details)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (hostname, timestamp, cpu, ram, disk, json.dumps(open_ports), processes,
                  connections, risk_level, alert_details))
            self.db.commit()

            if risk_level != "NORMAL":
                self.logger.warning("Risk %s on %s: %s", risk_level, hostname, alert_details)
            else:
                self.logger.info("Telemetry saved for %s", hostname)

    async def handler(self, websocket):
        client_addr = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}" if websocket.remote_address else "unknown"
        self.logger.info(f"Client connected from {client_addr}")
        try:
            auth = False
            async for raw_message in websocket:
                try:
                    message = json.loads(raw_message)
                    msg_type = message["type"]
                except (json.JSONDecodeError, KeyError) as e:
                    self.logger.error(f"Invalid message format from {client_addr}: {e}")
                    continue

                if msg_type == "auth":
                    username = message.get("username", "unknown")
                    self.logger.info(f"Received auth request for user '{username}' from {client_addr}")
                    auth = await self.authenticate(username, message.get("password", ""))
                    if auth:
                        self.logger.info(f"Authentication succeeded for '{username}' ({client_addr})")
                        await websocket.send("Authorized")
                    else:
                        self.logger.warning(f"Authentication failed for '{username}' ({client_addr})")
                        await websocket.close(code=1008, reason="Unauthorized")
                elif auth:
                    self.logger.info(f"Received '{msg_type}' from {client_addr}")
                    if msg_type == "telemetry":
                        try:
                            report = json.loads(message.get("report", "{}"))
                            self.save_telemetry(report)
                            await websocket.send("ACK")
                        except (json.JSONDecodeError, TypeError) as e:
                            self.logger.error("Invalid telemetry from %s: %s", client_addr, e)
                            await websocket.send("Invalid telemetry")
                    else:
                        await websocket.send("ACK")
                else:
                    self.logger.warning(f"Unauthenticated '{msg_type}' attempt from {client_addr}")
                    await websocket.close(code=1008, reason="Unauthorized")
        except websockets.ConnectionClosed as e:
            self.logger.info(f"Client disconnected ({client_addr}) - code={e.code}, reason={e.reason}")
        except Exception as e:
            self.logger.error(f"Unexpected error with {client_addr}: {e}")

    async def main(self):
        ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_ctx.load_cert_chain(self.certificate, self.private_key)

        async with websockets.serve(self.handler, self.ip_address, self.port, ssl=ssl_ctx):
            self.logger.info(f"Server listening on wss://{self.ip_address}:{self.port}")
            await asyncio.Future()

if __name__ == "__main__":

    asyncio.run(Server().main())
```

#### Listing 3. `admin.py`

```python
import sqlite3, hashlib
from datetime import datetime

def add_user(db):
    username = input("New username: ").strip()
    password = input("New password: ").strip()
    pw_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    with db:
        db.execute(
            "INSERT OR REPLACE INTO users (username, password_hash) VALUES (?, ?)",
            (username, pw_hash)
        )
    print(f"User '{username}' saved.")

def generate_report(db):
    summary = db.execute("""
        SELECT hostname, COUNT(*), ROUND(AVG(cpu), 2), MAX(cpu), ROUND(AVG(ram), 2), ROUND(AVG(disk), 2)
        FROM telemetry
        GROUP BY hostname
    """).fetchall()

    alerts = db.execute("""
        SELECT hostname, timestamp, risk_level, alert_details
        FROM telemetry
        WHERE risk_level != 'NORMAL'
        ORDER BY id DESC
    """).fetchall()

    lines = [
        "# Host Security & Telemetry Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        "## 1. Host Resource Summary",
        "| Hostname | Samples | Avg CPU (%) | Peak CPU (%) | Avg RAM (%) | Avg Disk (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |"
    ]

    for r in summary:
        lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")

    lines.extend([
        "\n## 2. Security Alerts",
        "| Timestamp | Hostname | Severity | Details |",
        "| :--- | :--- | :--- | :--- |"
    ])

    if alerts:
        for a in alerts:
            lines.append(f"| {a[1]} | {a[0]} | **{a[2]}** | {a[3]} |")
    else:
        lines.append("| - | - | NORMAL | No threshold violations recorded |")

    with open("report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Saved report.md")


if __name__ == "__main__":
    db = sqlite3.connect("database.db")
    while True:
        choice = input("\n[1] Add user  [2] Generate report  [3] Exit: ").strip()
        if choice == "1":
            add_user(db)
        elif choice == "2":
            generate_report(db)
        elif choice == "3":
            break
```

#### Listing 4. Docker build file and dependency

`Dockerfile`:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements-client.txt .
RUN pip install --no-cache-dir -r requirements-client.txt

COPY client.py .

CMD ["python", "client.py"]
```

`requirements-client.txt`:

```text
psutil
websockets
```

#### Listing 5. `config.json`-ийн жишээ

Доорх нууц үг нь зөвхөн төслийн туршилтын default утга. Өөр орчинд хэрэглэгчийн жинхэнэ нууц үгийг тохируулна.

```json
{
    "server": "localhost",
    "port": 51543,
    "certificate": "cert.pem",
    "interval": 5,
    "username": "bob",
    "password": "pass123"
}
```

#### Listing 6. `threshold.json`

```json
{
    "max_cpu": 85,
    "max_ram": 90,
    "max_disk": 90,
    "critical_ports": [21, 23, 445, 3389, 4444]
}
```

#### Listing 7. `.dockerignore`

```text
.venv
__pycache__
*.py[cod]
database.db
logs
key.pem
cert.pem
config.json
threshold.json
report.md
```

---

## V. ТУРШИЛТ БА ҮР ДҮН

### A. Туршилтын орчин

`test.txt`-д тэмдэглэсэн бодит CLI болон server log-ийн дагуу туршилтыг дараах орчинд хийсэн:

| Үүрэг | Төхөөрөмж/OS | Хэрэглэсэн зүйл |
|---|---|---|
| Сервер | Debian | Python `server.py`, TLS certificate/key, SQLite |
| Клиент | Ubuntu | Docker client container |
| Сүлжээ | Хоёр host | Server-ийн `51543` port |
| Хэрэглэгч | `bob` | Нэвтрэлтийн туршилтын user |
| Итгэмжлэх файл | `cert.pem` | Client талд хуулж ашигласан TLS certificate |
| Docker image | `orgilest/host-monitor-client:latest` | Docker Hub-ээс авсан client image |

### B. Server эхлүүлэх

Server талд `cert.pem`-ийг Ubuntu клиент рүү `scp`-ээр хуулж, дараа нь Python server ажиллуулсан:

```console
scp cert.pem orgdg@172.16.62.130:/home/orgdg/netprog-bd/
python3 server.py
```

Server log:

```text
2026-12-14 19:11:10,821 - INFO - Server listening on wss://0.0.0.0:51543
```

Энд `0.0.0.0` нь серверийн host дээрх бүх network interface-ээс холболт хүлээн авахыг илэрхийлнэ. `51543` нь тохируулсан WebSocket port юм.

### C. Docker image шалгах, татах

Клиент төхөөрөмж дээр image байгааг `docker images` командаар харсан:

```text
IMAGE                                 ID
orgilest/host-monitor-client:latest   811e69624cf6
```

Өөр төхөөрөмж дээр Docker Hub-ээс татаж авах команд:

```sh
docker pull orgilest/host-monitor-client:latest
```

Image-д тохиргоо суулгахгүй тул туршилтын client дээр `config.json` болон `cert.pem` файлыг volume mount хийж container ажиллуулсан:

```sh
docker run --rm --network=host \
  -v "$(pwd)/config.json:/app/config.json:ro" \
  -v "$(pwd)/cert.pem:/app/cert.pem:ro" \
  orgilest/host-monitor-client:latest
```

`--network=host` нь тухайн Linux host-ийн network namespace ашиглах тохиргоо. Энэ тохиргоо нь server рүү тухайн host-оос хандах боломжийг ашигласан. `:ro` нь тохиргоо болон certificate-ийн mount-ийг read-only болгоно.

### D. Алдаатай эхний холболтын оролдлого

Эхний удаад client server-ийн хаяг руу холбогдож чадалгүй `ConnectionRefusedError` авсан. Server ажиллаагүй эсвэл client-д заасан IP/interface дээр сонсохгүй байхад TCP холболтыг хүлээн авах процесс байхгүйгээс энэ алдаа үүснэ. `--add-host=telemetry-server:172.16.62.1` нэмсэн ч `172.16.62.1:51543` руу холболт татгалзсан хэвээр байв. Ингэснээр зөвхөн hostname mapping хийх нь хангалтгүй; заасан IP нь server-ийн бодит хүрэх хаяг байх, мөн server тухайн interface дээр listen хийх хэрэгтэй нь харагдсан.

Ажилласан оролдлогын дараах клиент output:

```text
Server: Authorized
Server: ACK
Server: ACK
Server: ACK
Server: ACK
```

Энэ output нь client нэвтэрч, дараагийн telemetry мессежүүдэд server-ээс acknowledgement авсныг харуулна.

### E. Server-ийн authentication болон telemetry log

Амжилттай client холболтын server log:

```text
2026-12-14 19:11:16,751 - INFO - Client connected from 172.16.62.130:46688
2026-12-14 19:11:16,752 - INFO - Received auth request for user 'bob' from 172.16.62.130:46688
2026-12-14 19:11:16,752 - INFO - Authentication succeeded for 'bob' (172.16.62.130:46688)
2026-12-14 19:11:17,756 - INFO - Received 'telemetry' from 172.16.62.130:46688
2026-12-14 19:11:17,762 - WARNING - Risk HIGH on ubuntu: Disk usage is high
2026-12-14 19:11:23,772 - INFO - Received 'telemetry' from 172.16.62.130:46688
2026-12-14 19:11:23,782 - WARNING - Risk HIGH on ubuntu: Disk usage is high
```

Server-ийн log-д клиент `172.16.62.130` хаягаас холбогдсон, `bob` хэрэглэгчээр амжилттай authentication хийсэн, telemetry хэд хэдэн удаа хүлээн авсан гэж бүртгэгдсэн. Ubuntu host-ийн disk usage тохируулсан `90%` босгоос давсан тул `HIGH` түвшний сэрэмжлүүлэг үүссэн. `test.txt`-д энэ alert ойролцоогоор зургаан секундийн давтамжтайгаар гарсан нь `interval` тохиргоотой нийцнэ.

### F. Нээлттэй critical port ба эрсдэлийн үр дүн

Өмнөх туршилтын log-д Debian host дээр `21` port илэрч `CRITICAL` сэрэмжлүүлэг гарсан:

```text
2026-12-14 18:16:18,183 - WARNING - Risk CRITICAL on debian: Critical open ports: 21
2026-12-14 18:16:24,234 - WARNING - Risk CRITICAL on debian: Critical open ports: 21
```

`threshold.json`-д `21` нь `critical_ports` жагсаалтад байгаа тул сервер нээлттэй port илэрсэн хэмжилт бүрийг `CRITICAL` гэж ангилсан.

### G. Тайлан үүсгэх туршилт

`admin.py` ажиллуулж `[2] Generate report` сонгосон. Программ `report.md` файл үүсгэсэн. Дараа нь `[1] Add user` сонгож `john` хэрэглэгчийг нэмээд `[3] Exit` сонгосон. CLI output:

```text
[1] Add user  [2] Generate report  [3] Exit: 2
Saved report.md

[1] Add user  [2] Generate report  [3] Exit: 1
New username: john
New password: pass123
User 'john' saved.
```

Туршилтаар үүсгэсэн `report.md`-ийн summary:

| Host | Samples | Avg CPU (%) | Peak CPU (%) | Avg RAM (%) | Avg Disk (%) |
|---|---:|---:|---:|---:|---:|
| debian | 4 | 11.75 | 14.5 | 52.62 | 50.45 |
| ubuntu | 10 | 0.19 | 0.5 | 37.77 | 98.7 |

Тайланд Ubuntu host дээр disk usage `98.7%` байсан 10 alert, Debian host дээр critical port `21` илэрсэн 4 alert орсон. Эдгээр утга нь туршилтын тухайн өгөгдлийн сангийн жишээ бөгөөд системийн дараагийн ажиллуулалтад өөрчлөгдөнө.

### H. Туршилтын үр дүнгийн нэгтгэл

| № | Туршилт | Хүлээгдсэн үр дүн | Ажиглагдсан үр дүн |
|---|---|---|---|
| 1 | Docker image жагсаах | Client image харагдах | `orgilest/host-monitor-client:latest` харагдсан |
| 2 | Алсын server-т холбогдох | WSS connection үүсэх | Эхний хаяг дээр connection refused; зөв server interface ашигласны дараа амжилттай |
| 3 | Нэвтрэх | `Authorized` авах | Client `Server: Authorized` хэвлэсэн |
| 4 | Telemetry илгээх | Серверээс `ACK` авах | Олон удаагийн `ACK` авсан |
| 5 | Өндөр disk usage | `HIGH` alert | Ubuntu host дээр disk босго давж `HIGH` log гарсан |
| 6 | Critical port илрүүлэх | `CRITICAL` alert | Debian host дээр port `21`-ээс `CRITICAL` гарсан |
| 7 | Тайлан | `report.md` үүсэх | Host summary, alerts-тэй Markdown тайлан үүссэн |
| 8 | Хэрэглэгч нэмэх | Database-д user нэмэгдэх | `john` хэрэглэгч хадгалагдсан гэж CLI мэдээлсэн |

### I. Туршилтын хязгаарлалт

1. Туршилтын `test.txt`-д тасалсан client session-ийн дараа server `code=1011` disconnect тэмдэглэсэн. Тиймээс олон цагийн тасралтгүй ажиллагааны тогтвортой байдлыг энэ туршилтаар батлаагүй.
2. Эхний холболтын оролдлогууд амжилтгүй байсан. Ажиллахын тулд server-ийн бодит IP, interface, firewall болон TLS certificate-ийн hostname/IP таарч байх ёстой.
3. Тайлангийн sample-ийн тоо болон үзүүлэлт нь туршилтын database-ийн тухайн үеийн төлөвөөс хамаарна.
4. `test.txt`-д тэмдэглэсэн Docker run command нь config/certificate mount болон `--network=host` ашигласан. Host PID namespace болон root filesystem mount-тай бүх metric-ийг баталгаажуулсан тусгай туршилт тайланд бүртгэгдээгүй.
5. Энэ туршилтын үр дүн нь босго дээр суурилсан энгийн ажиглалт бөгөөд хортой үйлдлийг бүрэн илрүүлнэ гэсэн баталгаа биш.

---

## VI. АЮУЛГҮЙ БАЙДАЛ, ХЯЗГААРЛАЛТ, ХЭЛЭЛЦҮҮЛЭГ

### A. TLS хамгаалалт

Client `wss://` ашиглаж server certificate-ийг шалгана. Иймээс network traffic шифрлэгдэнэ. `key.pem` нь нууц private key тул зөвхөн server дээр хадгалах шаардлагатай. Хэрэв certificate self-signed бол client талд зөв certificate файл зааж өгөх ёстой. Certificate-ийн нэр `SERVER` утгатай зөрвөл TLS hostname validation холболтыг татгалзана.

### B. Password storage-ийн хязгаарлалт

Программ password-ийг plaintext хэлбэрээр SQLite-д хадгалахгүй бөгөөд SHA-256 hash хадгалдаг. Гэхдээ SHA-256 нь password storage-д зориулагдсан удаан, salt-тай password hashing algorithm биш. Мөн эхний хэрэглэгч `bob`/`pass123` байдлаар автомат үүсдэг. Бодит хэрэглээнд default нууц үгийг өөрчлөх, `bcrypt`, `scrypt` эсвэл `Argon2` зэрэг password hashing арга хэрэглэх шаардлагатай.

Клиентийн `config.json`-д нууц үг хадгалагдаж болдог. Энэ нь тухайн төслийн энгийн тохиргооны арга бөгөөд эрхийн хамгаалалттай secret management биш. Docker image-д `config.json` орохгүй; run үед mount эсвэл environment variable-аар өгнө. Shared terminal болон command history-д нууц үг бичихээс зайлсхийх хэрэгтэй.

### C. Input validation

Server мессежийн JSON parse алдааг зарим тохиолдолд барьдаг боловч telemetry-ийн schema, утгын хүрээ, мэдээллийн хэмжээ бүрэн шалгагдаагүй. `save_telemetry()` нь ирсэн тоон утгыг `float()` болгон хувиргаж, JSON жагсаалт задална. Гажсан бүтэц эсвэл хэт их хэмжээтэй мессежид зориулсан бүрэн хамгаалалт энэ сургалтын хувилбарт байхгүй.

### D. Эрсдэлийн үнэлгээний хүрээ

Үнэлгээ нь зөвхөн CPU/RAM/disk босго болон critical port жагсаалтад тулгуурлана. Энэ нь anomaly detection, threat intelligence, process signature шалгалт, user behavior analysis зэрэг илүү нарийн арга биш. Нээлттэй port-ийг зөвхөн дугаараар нь эрсдэл гэж ангилдаг тул тухайн host дээр port ашиглах бодит шаардлагыг мэдэхгүй.

### E. Docker эрх болон хостын хэмжилт

Container тусгаарлалт нь client-д host-ийн бүх мэдээллийг автоматаар харуулахгүй. Linux host-ийн process, network болон root filesystem хэмжих шаардлагатай бол нэмэлт namespace/mount тохиргоо хэрэгтэй байж болно. `--pid=host`, `--network=host`, `-v /:/host:ro` нь host-ийн мэдээлэлд илүү өргөн хандалт олгоно. Root mount нь read-only боловч маш өргөн харагдах хүрээ олгох тул зөвхөн итгэмжлэгдсэн client host-д ашиглах хэрэгтэй.

### F. Role-based access control

Энэ хувилбарт role-based access control хэрэгжээгүй. Нэвтэрсэн client нь telemetry илгээх эрхтэй гэж үзнэ. Admin CLI нь локал байдлаар ажиллана. Энэ нь функциональ хүрээний энгийн хувилбар бөгөөд бодит орчинд хэрэглэгчийн role болон зөвшөөрлийг ялгах шаардлагатай.

### G. Сүлжээний шаардлага

Server `0.0.0.0:51543` дээр listen хийнэ. Энэ нь бүх интерфэйсээр холболт хүлээн авдаг тул firewall дээр зөвхөн шаардлагатай client-үүдээс `51543` port руу хандах эрх өгөх хэрэгтэй. Server-ийг интернетэд ил гаргах бол нэмэлт network policy, access control болон production certificate шаардлагатай.

---

## VII. ДҮГНЭЛТ БА ЦААШДЫН АЖИЛ

Энэ бие даалтаар Python-д суурилсан хостын төлөв хянах клиент-сервер систем хэрэгжүүлэв. Client `psutil` ашиглан CPU, RAM, disk, process, нээлттэй port болон network connection мэдээлэл цуглуулж TLS хамгаалалттай WebSocket-оор server рүү илгээдэг. Server хэрэглэгчийн нэвтрэлтийг шалгаж, telemetry-г SQLite-д хадгалж, босго давсан үзүүлэлтүүдэд `HIGH` эсвэл `CRITICAL` төлөв оноон log файлд бичдэг. `admin.py` хэрэглэгч нэмэх, host-ийн хэмжилтийг нэгтгэх, сэрэмжлүүлэгтэй Markdown тайлан үүсгэх боломжтой. Client-ийг Docker image болгон багцалж Docker Hub-т нийтэлсэн.

Debian болон Ubuntu host хооронд хийсэн туршилтаар эхний network connection алдааг server-ийн сонсох interface болон хаягийг тохируулж шийдсэн. Үүний дараа клиент `Authorized` авч, telemetry бүрт `ACK` хүлээн авсан. Server-ийн log болон тайланд Ubuntu host-ийн дискний хэрэглээний `HIGH` alert, Debian host-ийн critical port `21`-ийн `CRITICAL` alert туссан. Admin CLI хэрэглэгч нэмэх болон тайлан гаргах үйлдэл хийсэн.

Зорилго нь сургалтын даалгаврын үндсэн шаардлагуудыг харуулах байсан. Системийг бодит хамгаалалтын орчинд шууд ашиглахын өмнө password hashing, нууц тохиргооны хадгалалт, input validation, рольд суурилсан эрх, connection retry/reconnect, database transaction management, host-specific Docker isolation, automated test болон production certificate-ийг сайжруулах шаардлагатай.

### Цаашид хийх боломжтой сайжруулалт

1. SHA-256-ийг `Argon2`, `bcrypt` эсвэл `scrypt`-ээр солих.
2. Default хэрэглэгч/нууц үгийг эхлүүлэх үед интерактив байдлаар тохируулах.
3. Environment secret эсвэл secret manager ашиглах.
4. Telemetry JSON-ийн schema болон numeric range validation нэмэх.
5. Client reconnect/backoff болон server shutdown handling нэмэх.
6. Өгөгдлийн сангийн transaction-ийг нэг telemetry report түвшинд гүйцэтгэх.
7. CPU/RAM/disk болон port үнэлгээнд илүү нарийн severity mapping хийх.
8. Unit/integration test нэмж, олон host, урт хугацааны ажиллуулалтыг шалгах.
9. Хэрэглэгчийн role болон admin authorization нэмэх.
10. Docker image-ийн dependency version-уудыг pin хийх, image scanning хийх.

---

## VIII. НОМ ЗҮЙ

[1] psutil developers, “psutil documentation,” [Online]. Available: https://psutil.readthedocs.io/. Accessed: Dec. 14, 2026.

[2] Python `websockets` developers, “websockets documentation,” [Online]. Available: https://websockets.readthedocs.io/. Accessed: Dec. 14, 2026.

[3] Python Software Foundation, “SSL — TLS/SSL wrapper for socket objects,” *Python 3 Documentation*, [Online]. Available: https://docs.python.org/3/library/ssl.html. Accessed: Dec. 14, 2026.

[4] SQLite Consortium, “SQLite Documentation,” [Online]. Available: https://www.sqlite.org/docs.html. Accessed: Dec. 14, 2026.

[5] Docker, “Docker Docs,” [Online]. Available: https://docs.docker.com/. Accessed: Dec. 14, 2026.

[6] OWASP Foundation, “OWASP Top 10,” [Online]. Available: https://owasp.org/www-project-top-ten/. Accessed: Dec. 14, 2026.

[7] National Institute of Standards and Technology, “The NIST Cybersecurity Framework (CSF) 2.0,” Feb. 2024. [Online]. Available: https://www.nist.gov/cyberframework.

[8] Сүлжээний программчлалын хичээлийн бие даалтын ажлын заавар, “Хостын аюулгүй байдлыг клиент болон сервер программын тусламжтай хянах систем боловсруулах,” 2026.

---

## ХАВСРАЛТ A. ТАЙЛАНГ GOOGLE DOCS-Д БЭЛТГЭХ ТЭМДЭГЛЭЛ

Энэ Markdown тайланг Google Docs руу хуулсны дараа дараах байдлаар эцсийн формат хийж болно:

1. Тайлангийн title, abstract, keywords-ийг эхний хуудсанд үлдээх.
2. `I.`, `II.` зэрэг хэсгийн нэрийг IEEE загварын section heading хэлбэрээр форматлах.
3. Эх кодын listing-үүдийг monospace font (жишээ нь `Courier New`) болон бага font size-тай болгох.
4. Хүснэгт, зураг, кодын жагсаалтад дугаар/тайлбар нэмэх.
5. Оюутны нэр, код, багшийн мэдээллийг нүүр хэсэгт бөглөх.
6. Хуудасны дугаар, хоёр багана хэрэгтэй эсэхийг багшийн өгсөн IEEE template-тэй тулгах.

IEEE хэвлэлийн template нь яг формат, баганын хэмжээ, margin зэргийг тогтоодог тул сургуулийн/багшийн өгсөн template байвал энэ тайлангийн агуулгыг түүнд шилжүүлж форматлах нь зүйтэй. Markdown дахь `#`, `##`, хүснэгтийн тэмдэглэгээ нь Google Docs-д энгийн текст хэлбэрээр орж болох тул Docs-д хуулсны дараа heading болон table formatting-ийг шалгана.
