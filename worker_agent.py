import getpass
import platform
import subprocess
import time

import psutil
import requests

API_BASE = "https://project-unlimited-gpu-works.onrender.com"
HEARTBEAT_INTERVAL = 30


def detect_nvidia_gpu():
    """Return NVIDIA GPU name and VRAM in GB, or None values if unavailable."""
    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.free",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        first_gpu = result.stdout.strip().splitlines()[0]
        name, total_mib, free_mib = [part.strip() for part in first_gpu.split(",")]
        return {
            "gpu_name": name,
            "gpu_vram_total_gb": round(float(total_mib) / 1024, 2),
            "gpu_vram_available_gb": round(float(free_mib) / 1024, 2),
        }
    except (FileNotFoundError, subprocess.SubprocessError, IndexError, ValueError):
        return {
            "gpu_name": None,
            "gpu_vram_total_gb": None,
            "gpu_vram_available_gb": None,
        }


def collect_resources():
    memory = psutil.virtual_memory()
    resources = {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "ram_total_gb": round(memory.total / (1024 ** 3), 2),
        "ram_available_gb": round(memory.available / (1024 ** 3), 2),
        "current_task": None,
    }
    resources.update(detect_nvidia_gpu())
    return resources


def main():
    print("Project Unlimited GPU Works - Worker Agent")
    worker_id = input("Worker ID: ").strip()
    registration_key = getpass.getpass("UGW registration key: ")

    if not worker_id or not registration_key:
        print("Worker ID and registration key are required.")
        return

    endpoint = f"{API_BASE}/api/workers/{worker_id}/heartbeat"
    headers = {"X-UGW-Registration-Key": registration_key}

    print("\nStarting worker heartbeat. Press Ctrl+C to stop.")
    while True:
        try:
            payload = collect_resources()
            response = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=20,
            )
            response.raise_for_status()
            data = response.json()
            print(
                f"Heartbeat OK | CPU {payload['cpu_percent']}% | "
                f"RAM {payload['ram_available_gb']}/{payload['ram_total_gb']} GB"
            )
            if payload["gpu_name"]:
                print(
                    f"GPU: {payload['gpu_name']} | "
                    f"VRAM available: {payload['gpu_vram_available_gb']} GB"
                )
            else:
                print("NVIDIA GPU telemetry unavailable (CPU/RAM reporting continues).")
        except requests.RequestException as exc:
            print(f"Heartbeat failed: {exc}")
        except KeyboardInterrupt:
            print("\nWorker agent stopped.")
            break

        try:
            time.sleep(HEARTBEAT_INTERVAL)
        except KeyboardInterrupt:
            print("\nWorker agent stopped.")
            break


if __name__ == "__main__":
    main()
