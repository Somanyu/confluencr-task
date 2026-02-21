from flask import Flask, jsonify, request
from datetime import datetime
from database import Base, engine, SessionLocal
from models import Transaction
from sqlalchemy.exc import IntegrityError
from redis_queue import queue
from worker import process_transaction

Base.metadata.create_all(bind=engine)

app = Flask(__name__)

@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "HEALTHY",
        "current_time": datetime.now().isoformat()
    })


@app.route("/v1/webhooks/transactions", methods=["POST"])
def receive_webhook():
    data = request.json
    db = SessionLocal()

    try:
        tx = Transaction(
            transaction_id=data["transaction_id"],
            source_account=data["source_account"],
            destination_account=data["destination_account"],
            amount=data["amount"],
            currency=data["currency"],
            status="PROCESSING",
            created_at=datetime.now(),
        )

        db.add(tx)
        db.commit()

        queue.enqueue(process_transaction, data["transaction_id"])

    except IntegrityError:
        db.rollback() # ignore duplicate webhook


if __name__ == "__main__":
    app.run(debug=True)