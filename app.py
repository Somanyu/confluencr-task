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
    finally:
        db.close()
    
    return "", 202


@app.route("/v1/transactions/<transaction_id>", methods=["GET"])
def get_transaction(transaction_id):
    db = SessionLocal()
    tx = db.query(Transaction).filter_by(transaction_id=transaction_id).first()
    db.close()

    if not tx:
        return jsonify({"error": "Not found"}), 404

    return jsonify([
        {
            "transaction_id": tx.transaction_id,
            "source_account": tx.source_account,
            "destination_account": tx.destination_account,
            "amount": float(tx.amount),
            "currency": tx.currency,
            "status": tx.status,
            "created_at": tx.created_at.isoformat(),
            "processed_at": tx.processed_at.isoformat() if tx.processed_at else None
        }
    ])


if __name__ == "__main__":
    app.run(debug=True)