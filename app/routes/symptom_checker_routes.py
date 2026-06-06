from flask import Blueprint, request, jsonify, render_template, send_file, abort
import numpy as np
import pickle
import os
from tensorflow.keras.models import load_model
from app.utils.pdf_generator import generate_pdf
from flask_login import current_user, login_required
from app.models.prediction_history import PredictionHistory
from app.extensions import db

symptom_checker_routes = Blueprint(
    'symptom_checker',
    __name__
)

@symptom_checker_routes.route("/check-symptom", methods=["POST"])
def check_symptom():
    data = request.form

    print(data)

    BASE_DIR = os.path.dirname(os.path.dirname(__file__))

    models_path = os.path.join(
        BASE_DIR,
        "models_notebooks",
        "symptom_checker",
        "models"
    )

    scaler = pickle.load(
        open(os.path.join(models_path, 'scaler.pkl'), 'rb')
    )
    model = load_model(
        os.path.join(models_path, 'model.h5')
    )
    le_diagnosis = pickle.load(
        open(os.path.join(models_path, 'le_disease.pkl'), 'rb')
    )
    le_severity = pickle.load(
        open(os.path.join(models_path, 'le_severity.pkl'), 'rb')
    )
    le_treatment = pickle.load(
        open(os.path.join(models_path, 'le_treatment.pkl'), 'rb')
    )

    features = [
        int(data.get('Age')),
        int(data.get('Gender')),
        float(data.get('Heart_Rate_bpm')),
        float(data.get('Body_Temperature_C')),
        float(data.get('Oxygen_Saturation_%')),
        int(data.get('Body ache')),
        int(data.get('Cough')),
        int(data.get('Fatigue')),
        int(data.get('Fever')),
        int(data.get('Headache')),
        int(data.get('Runny nose')),
        int(data.get('Shortness of breath')),
        int(data.get('Sore throat')),
        float(data.get('bp_systole')),
        float(data.get('bp_diastole'))
    ]

    input_data = np.array(features).reshape(1, -1)

    scaled_input = scaler.transform(input_data)
    pred = model.predict(scaled_input)
    print("pred: ",pred)

    diagnosis_pred = pred[0]
    severity_pred = pred[1]
    treatment_pred = pred[2]

    diagnosis_idx = np.argmax(diagnosis_pred)
    severity_idx = np.argmax(severity_pred)
    treatment_idx = np.argmax(treatment_pred)

    diagnosis_confidence = float(np.max(diagnosis_pred))
    severity_confidence = float(np.max(severity_pred))
    treatment_confidence = float(np.max(treatment_pred))

    diagnosis = le_diagnosis.inverse_transform([diagnosis_idx])[0]
    severity = le_severity.inverse_transform([severity_idx])[0]
    treatment = le_treatment.inverse_transform([treatment_idx])[0]

    print(le_diagnosis.inverse_transform([diagnosis_idx]))
    print("diagnosis: ",diagnosis)

    try:
        new_prediction = PredictionHistory(
            # user
            user_id=current_user.id,

            # patient details
            patient_name=current_user.username,
            age=int(data.get("Age")),
            gender=str(data.get("Gender")),

            # vitals
            heart_rate=float(data.get("Heart_Rate_bpm")),
            oxygen=float(data.get("Oxygen_Saturation_%")),
            temperature=float(data.get("Body_Temperature_C")),
            bp_systole=float(data.get("bp_systole")),
            bp_diastole=float(data.get("bp_diastole")),

            # prediction
            diagnosis=diagnosis,
            severity=severity,
            treatment=treatment,

            # confidence
            diagnosis_confidence=round(diagnosis_confidence*100, 2), 
            severity_confidence=round(severity_confidence*100, 2), 
            treatment_confidence=round(treatment_confidence*100, 2)
        )

        print("CURRENT USER ID in symptom_checker:", current_user.id)

        db.session.add(new_prediction)
        db.session.commit()
        print("✅ Prediction saved successfully")

    except Exception as e:
        print("❌ DB SAVE ERROR:", e)

    return jsonify({
        "diagnosis": diagnosis,
        "severity": severity,
        "treatment": treatment,
        "confidence": {
            "diagnosis_c": round(diagnosis_confidence*100, 2),
            "severity_c": round(severity_confidence*100, 2),
            "treatment_c": round(treatment_confidence*100, 2)
        }
    })


@symptom_checker_routes.route("/download-report/<int:prediction_id>", methods=["GET"])
@login_required
def download_report(prediction_id):
    
    prediction = (
        PredictionHistory.query.get_or_404(prediction_id)
    )

    if prediction.user_id != current_user.id:
        abort(403)

    data = {
        "Age": prediction.age,
        "Gender": prediction.gender,
        "Heart_Rate_bpm": prediction.heart_rate,
        "Oxygen_Saturation_%": prediction.oxygen,
        "Body_Temperature_C": prediction.temperature,
        "bp_systole": prediction.bp_systole,
        "bp_diastole": prediction.bp_diastole,
        "Diagnosis": prediction.diagnosis,
        "Severity": prediction.severity,
        "Treatment": prediction.treatment,
        "Diagnosis_confidence": prediction.diagnosis_confidence,
        "Severity_confidence": prediction.severity_confidence,
        "Treatment_confidence": prediction.treatment_confidence
    }

    pdf_path = generate_pdf(data)

    return send_file(
        pdf_path,
        as_attachment=True
    )

@symptom_checker_routes.route("/view-report/<int:id>")
@login_required
def view_report(id):

    prediction = (PredictionHistory.query.get_or_404(id))

    if prediction.user_id != current_user.id:
        abort(403)

    data = {
        "Age": prediction.age,
        "Gender": prediction.gender,
        "Heart_Rate_bpm": prediction.heart_rate,
        "Oxygen_Saturation_%": prediction.oxygen,
        "Body_Temperature_C": prediction.temperature,
        "bp_systole": prediction.bp_systole,
        "bp_diastole": prediction.bp_diastole,
        "Diagnosis": prediction.diagnosis,
        "Severity": prediction.severity,
        "Treatment": prediction.treatment,
        "Diagnosis_confidence": prediction.diagnosis_confidence,
        "Severity_confidence": prediction.severity_confidence,
        "Treatment_confidence": prediction.treatment_confidence
    }

    pdf_path = generate_pdf(data)

    return send_file(
        pdf_path,
        as_attachment=False
    )