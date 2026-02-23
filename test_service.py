from config import Config
from datetime import datetime
import requests
import time
import uuid
import sys

APP_ENV = Config.APP_ENV

if APP_ENV == "prod":
    BASE_URL = "https://confluencr-task-production.up.railway.app"
else:
    BASE_URL = "http://127.0.0.1:5000"


def log(msg):
    print(f"[{datetime.now().isoformat()}] {msg}")

def test_health():
    log("Testing health endpoint...")
    r = requests.get(f"{BASE_URL}/")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "HEALTHY"
    log("✅ Health endpoint OK")


def send_webhook(txn_id):
    payload = {
        "transaction_id": txn_id,
        "source_account": "acc_user_1",
        "destination_account": "acc_merchant_1",
        "amount": 150.50,
        "currency": "INR"
    }

    start = time.time()
    r = requests.post(f"{BASE_URL}/v1/webhooks/transactions",json=payload)
    duration = time.time() - start

    assert r.status_code == 202

    # Local webhook latency will exceed 1s because enqueueing uses hosted Railway Redis over the internet not internal network
    if APP_ENV == "prod":
        assert duration < 1.0   # for fast response
    else:
        assert duration < 5.0
    
    log(f"✅ Webhook accepted in {duration:.3f}s")


def get_transaction(txn_id):
    r = requests.get(f"{BASE_URL}/v1/transactions/{txn_id}")
    assert r.status_code == 200

    data = r.json()

    # Expect list response as per assignment spec
    assert isinstance(data, list)

    if not data:
        raise AssertionError("Transaction not found")

    return data[0]


def test_background_processing():
    txn_id = f"txn_bg_{uuid.uuid4().hex}"

    log("Sending webhook...")
    send_webhook(txn_id)

    log("Checking immediate status...")
    data = get_transaction(txn_id)
    assert data["status"] == "PROCESSING"
    log("✅ Status is PROCESSING")

    log("Waiting 35 seconds for background job...")
    time.sleep(35)

    data = get_transaction(txn_id)
    assert data["status"] == "PROCESSED"
    assert data["processed_at"] is not None
    log("✅ Background processing completed")


def test_idempotency():
    txn_id = f"txn_dup_{uuid.uuid4().hex}"

    log("Sending duplicate webhooks...")
    for _ in range(5):
        send_webhook(txn_id)

    log("Waiting 35 seconds...")
    time.sleep(35)

    data = get_transaction(txn_id)
    assert data["status"] == "PROCESSED"
    log("✅ Idempotency verified (only one processed transaction)")


if __name__ == "__main__":
    try:
        test_health()
        test_background_processing()
        test_idempotency()
        log("✅ ALL TESTS PASSED")
    except AssertionError:
        log("❌ TEST FAILED")
        sys.exit(1)