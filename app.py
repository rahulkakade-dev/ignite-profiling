from flask import Flask, request, jsonify
from uuid import uuid4
from threading import Thread
from flask import current_app
from db import db
from models import ProfileRequest
from worker import run_profile_job

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "postgresql://postgres:postgres@localhost:5432/warehouse"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)


@app.route("/profiles", methods=["POST"])
def submit_profile():
    payload = request.json
    request_id = f"prof_{uuid4().hex[:12]}"

    record = ProfileRequest(
        id=request_id,
        status="queued",
        request_payload=payload
    )
    db.session.add(record)
    db.session.commit()

    Thread(
        target=run_profile_job,
        args=(current_app._get_current_object(), request_id)
    ).start()

    return jsonify({
        "request_id": request_id,
        "status": "queued"
    }), 202


@app.route("/profiles/<request_id>", methods=["GET"])
def get_profile(request_id):
    record = ProfileRequest.query.get(request_id)
    if not record:
        return jsonify({"error": "Not found"}), 404

    return jsonify(record.to_dict())