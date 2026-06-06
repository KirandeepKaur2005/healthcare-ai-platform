from datetime import datetime
from app.extensions import db

class PredictionHistory(db.Model):

    __tablename__ = "prediction_history"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # user
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )
    
    # patient details
    patient_name = db.Column(
        db.String(120),
        nullable=False
    )

    age = db.Column(
        db.Integer,
        nullable=False
    )

    gender = db.Column(
        db.String(20),
        nullable=False
    )

    # vitals
    heart_rate = db.Column(
        db.Float
    )

    oxygen = db.Column(
        db.Float
    )

    temperature = db.Column(
        db.Float
    )

    bp_systole = db.Column(
        db.Float
    )

    bp_diastole = db.Column(
        db.Float
    )

    # prediction
    diagnosis = db.Column(
        db.String(120),
        nullable=False
    )

    severity = db.Column(
        db.String(50),
        nullable=False
    )

    treatment = db.Column(
        db.Text,
        nullable=False
    )

    # confidence
    diagnosis_confidence = db.Column(
        db.Float
    )

    severity_confidence = db.Column(
        db.Float
    )

    treatment_confidence = db.Column(
        db.Float
    )

    # timestamp
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )