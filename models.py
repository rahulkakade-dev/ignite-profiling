from db import db
from datetime import datetime

class ProfileRequest(db.Model):
    __tablename__ = "profile_requests"

    id = db.Column(db.String, primary_key=True)
    status = db.Column(db.String, nullable=False)
    request_payload = db.Column(db.JSON, nullable=False)
    result = db.Column(db.JSON)
    error = db.Column(db.JSON)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def to_dict(self):
        return {
            "request_id": self.id,
            "status": self.status,
            "result": self.result,
            "error": self.error
        }