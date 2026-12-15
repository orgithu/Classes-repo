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