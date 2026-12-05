"""Start the bundled validation API, call /health and /predict, then stop it."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import httpx


HERE = Path(__file__).resolve().parent
SERVICE = HERE / "service"
BASE_URL = "http://127.0.0.1:8000"

DEMO_CUSTOMER = {
    "gender": "Female",
    "age": 35,
    "region": "England",
    "job_classification": "Other",
    "tenure_days": 180,
    "marketing_consent": False,
}


def main() -> int:
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=SERVICE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        with httpx.Client(timeout=5.0) as client:
            for _ in range(40):
                if process.poll() is not None:
                    raise RuntimeError("The API process stopped. Install the service requirements and retry.")
                try:
                    health = client.get(f"{BASE_URL}/health")
                    if health.is_success:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(0.5)
            else:
                raise RuntimeError("The API did not become ready at http://127.0.0.1:8000")

            prediction = client.post(f"{BASE_URL}/predict", json=DEMO_CUSTOMER)
            prediction.raise_for_status()

        print("GET /health")
        print(json.dumps(health.json(), indent=2))
        print("\nPOST /predict (fictional example; marketing consent is false)")
        print(json.dumps(prediction.json(), indent=2))
        print("\nGovernance check:")
        result = prediction.json()
        print(f"model_status={result['model_status']}")
        print(f"decision_use={result['decision_use']}")
        print(f"human_approval_required={result['human_approval_required']}")
        print(f"eligible_for_outreach={result['eligible_for_outreach']}")
        return 0
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
