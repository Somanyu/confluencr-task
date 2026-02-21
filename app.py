from flask import Flask, jsonify
from datetime import datetime
from database import Base, engine

Base.metadata.create_all(bind=engine)

app = Flask(__name__)

@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "HEALTHY",
        "current_time": datetime.now().isoformat()
    })

if __name__ == "__main__":
    app.run(debug=True)