from datetime import datetime, timedelta, timezone
from pathlib import Path
import random

OUT = Path(__file__).resolve().parents[1] / "logs" / "auth.log"
random.seed(42)

hosts = ["server-01", "server-02", "app-gateway-01"]
users = ["admin", "root", "bindu", "deploy", "service"]
normal_ips = ["192.0.2.21", "192.0.2.35", "198.51.100.14"]
suspicious_ips = ["203.0.113.77", "203.0.113.88"]

now = datetime.now(timezone.utc).replace(microsecond=0)
start = now - timedelta(hours=24)
events = []

# Normal background authentication activity.
for _ in range(150):
    ts = start + timedelta(seconds=random.randint(0, 24 * 3600))
    host = random.choice(hosts)
    pid = random.randint(1000, 9999)
    user = random.choice(users)
    ip = random.choice(normal_ips)
    port = random.randint(30000, 60000)
    if random.random() < 0.72:
        line = (f"{ts.isoformat().replace('+00:00', 'Z')} {host} "
                f"sshd[{pid}]: Accepted password for {user} from {ip} port {port} ssh2")
    else:
        line = (f"{ts.isoformat().replace('+00:00', 'Z')} {host} "
                f"sshd[{pid}]: Failed password for {user} from {ip} port {port} ssh2")
    events.append((ts, line))

# Two deliberate bursts to make the dashboard and threshold alert demonstrable.
for ip in suspicious_ips:
    burst_start = now - timedelta(minutes=12 if ip.endswith("77") else 42)
    for i in range(8):
        ts = burst_start + timedelta(seconds=i * 25)
        host = random.choice(hosts)
        pid = random.randint(1000, 9999)
        user = random.choice(["admin", "root", "oracle"])
        port = random.randint(30000, 60000)
        line = (f"{ts.isoformat().replace('+00:00', 'Z')} {host} "
                f"sshd[{pid}]: Failed password for invalid user {user} "
                f"from {ip} port {port} ssh2")
        events.append((ts, line))

events.sort(key=lambda x: x[0])
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(line for _, line in events) + "\n", encoding="utf-8")
print(f"Wrote {len(events)} authentication events to {OUT}")
print("Synthetic data only: documentation IP ranges are used; no real accounts are involved.")
