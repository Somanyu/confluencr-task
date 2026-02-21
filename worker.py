from database import SessionLocal
from models import Transaction
import time
from datetime import datetime

def process_transaction(transaction_id):
    db = SessionLocal()

    try:
        tx = db.query(Transaction).filter_by(transaction_id=transaction_id).first()

        if not tx or tx.status == "PROCESSED":
            return
        
        time.sleep(30)

        tx.status = "PROCESSED"
        tx.processed_at = datetime.now()

        db.commit()
    
    except Exception:
        tx.status = "FAILED"
        db.commit()
    finally:
        db.close()
