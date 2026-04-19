import socket
import json
import os
from datetime import datetime, timezone

CONFIG_FILE = os.getenv("SERVICES_CONFIG", "services_config.json")
OUTPUT_DIR = "service_status"


def load_services():
    with open(CONFIG_FILE) as f:
        return json.load(f)["services"]


def check_port(host: str, port: int, timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (ConnectionRefusedError, TimeoutError, OSError):
        return False


def monitor():
    services = load_services()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    for svc in services:
        is_up = check_port(svc["host"], svc["port"])
        payload = {
            "service_name":   svc["service_name"],
            "service_status": "UP" if is_up else "DOWN",
            "host_name":      svc["host_name"],
        }

        filename = os.path.join(OUTPUT_DIR, f"{svc['service_name']}-status-{timestamp}.json")
        with open(filename, "w") as f:
            json.dump(payload, f, indent=2)

        print(f"[{payload['service_status']}] {svc['service_name']} -> {filename}")


if __name__ == "__main__":
    monitor()
