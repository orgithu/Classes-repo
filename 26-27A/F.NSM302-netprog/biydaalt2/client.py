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