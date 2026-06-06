from datetime import datetime
from app.extensions import db

class PredictionImgHistory(db.Model):

    __tablename__ = "img_prediction_history"

    id = db.Column(
        db.Integer,
        primary_key=True
    )
    report_id = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )
    model_type = db.Column(
        db.String(30),
        nullable=False
    )
    prediction = db.Column(
        db.String(100),
        nullable=False
    )
    confidence = db.Column(
        db.Float,
        nullable=False
    )
    severity = db.Column(
        db.String(30),
        nullable=False
    )
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )