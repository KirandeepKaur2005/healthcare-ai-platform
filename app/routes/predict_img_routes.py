from flask import Blueprint, render_template, redirect, url_for, jsonify, request, send_file, abort
from flask_login import current_user, login_required
import os
import warnings
import numpy as np
import tensorflow as tf
from PIL import Image
from gradio_client import Client
from app.utils.img_pdf_generator import generate_image_report
from app.models.prediction_img_history import PredictionImgHistory
import secrets
from app.extensions import db
from dotenv import load_dotenv

load_dotenv()

predict_img_routes = Blueprint(
    'predict_img',
    __name__,
    template_folder='app/templates',
    static_folder="app/static"
)

HF_SPACE_NAME = os.getenv("HF_SPACE_NAME")
hf_client = Client(HF_SPACE_NAME)

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# Step ONE directory backward to the parent directory ('app')
BASE_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))

MODEL_CONFIG = {
    "eyes": {
        "format": "keras",
        # "path": os.path.join(BASE_DIR, "models_notebooks","eye_disease_resnet50.keras"),
        "class_names": [
            "Cataract",
            "Diabetic Retinopathy",
            "Glaucoma",
            "Normal",
        ],
        "img_size": (224, 224),
    },
    "skin": {
        "format": "keras",
        # "path": os.path.join(BASE_DIR, "backend", "prediction", "skin-disease-prediction", "skin_model.tflite"),
        "class_names": [
            "Atopic Dermatitis",
            "Basal Cell Carcinoma",
            "Benign Keratosis-like Lesions",
            "Eczema",
            "Melanocytic Nevi",
            "Melanoma",
            "Psoriasis",
            "Seborrheic Keratoses and other Benign Tumors",
            "Tinea Ringworm Candidiasis and other Fungal Infections",
            "Warts Molluscum and other Viral Infections",
        ],
        "img_size": (224, 224),
    }
}

def preprocess_image(file, model_type):
    config = MODEL_CONFIG[model_type]
    size = config["img_size"]

    img = Image.open(file).convert("RGB")
    img = img.resize(size)

    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)

    # ResNet normalization
    img_array = tf.keras.applications.resnet50.preprocess_input(img_array)
    return img_array

KERAS_MODEL_CACHE = {}

def load_keras_model(model_type):
    if model_type not in KERAS_MODEL_CACHE:
        path = MODEL_CONFIG[model_type]["path"]
        if not os.path.exists(path):
            raise FileNotFoundError(f"Model not found: {path}")

        print(f"Loading Keras model: {model_type}")
        KERAS_MODEL_CACHE[model_type] = tf.keras.models.load_model(path, compile=False)

    return KERAS_MODEL_CACHE[model_type]

def run_keras_inference(model_type, img_array):
    model = load_keras_model(model_type)
    preds = model.predict(img_array)[0]
    return preds

# routes

@predict_img_routes.route("/predict-img")
@login_required
def predict_img():
    types = [
        {"label": "Eye", "value": "eyes"},
        {"label": "Skin", "value": "skin"}
    ] 
    return render_template("diagnosis_img.html", types=types)

@predict_img_routes.route("/predict-disease-img", methods=["POST", "GET"])
@login_required
def predict_disease_img():
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    image_file = request.files["image"]

    model_type = request.form.get("type", "eyes").lower()

    if model_type not in MODEL_CONFIG:
        return jsonify({"error": f"Invalid type. Use one of {list(MODEL_CONFIG.keys())}"}), 400

    try:
        img_array = preprocess_image(image_file, model_type)

        processed_list = img_array.tolist()

        # Send the preprocessed data list to Hugging Face
        if model_type == "eyes":
            result = hf_client.predict(
                data_list=processed_list, 
                api_name="/predict_eye"
            )
        elif model_type == "skin":
            result = hf_client.predict(
                data_list=processed_list, 
                api_name="/predict_skin"
            )

        preds = np.array(result, dtype=np.float32).flatten()

        idx = int(np.argmax(preds))
        prediction = MODEL_CONFIG[model_type]["class_names"][idx]
        confidence = float(preds[idx])
        confidence = round(confidence * 100, 2)

        severity = "Mild"
        if model_type == "eyes":
            if prediction == "Cataract":
                severity = "Moderate"
            elif prediction in ["Diabetic Retinopathy", "Glaucoma"]:
                severity = "Severe"

        if model_type == "skin":
            if prediction in ["Atopic Dermatitis", "Eczema", "Psoriasis", "Tinea Ringworm Candidiasis and other Fungal Infections", "Warts Molluscum and other Viral Infections"]:
                severity = "Moderate"
            elif prediction in ["Basal Cell Carcinoma", "Melanoma"]:
                severity = "Severe"

        random_suffix = secrets.token_hex(3).upper()
        report_id = f"VAL-{model_type[:3].upper()}-{random_suffix}"
        new_prediction = PredictionImgHistory(
            report_id=report_id,
            user_id=current_user.id,
            model_type=model_type,
            prediction=prediction,
            confidence=confidence,
            severity=severity
        )

        print("CURRENT USER ID in symptom_checker:", current_user.id)

        db.session.add(new_prediction)
        db.session.commit()
        print("✅ Prediction saved successfully")

        return jsonify(
            {
                "prediction": prediction,
                "confidence": confidence,
                "type": model_type,
                "severity": severity
            }
        )
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500
    
@predict_img_routes.route("/download-img-report/<string:report_id>", methods=["GET"])
@login_required
def download_img_pred_report(report_id): 
    try:
        prediction = (
            PredictionImgHistory.query.filter_by(report_id=report_id)
            .first_or_404()
        )

        if prediction.user_id != current_user.id:
            abort(403)

        data = {
            "model_type": prediction.model_type,
            "prediction": prediction.prediction,
            "confidence": prediction.confidence,
            "severity": prediction.severity,
            "report_id": prediction.report_id,
            "current_date": prediction.created_at.strftime("%Y-%m-%d")
        }

        pdf_path = generate_image_report(data)

        return send_file(
            pdf_path,
            as_attachment=True
        )

    except Exception as e:
        print(f"--- [PARAMETERIZED REPORT ROUTE ERROR]: {str(e)} ---")
        return jsonify({"status": "error", "error": str(e)}), 500
    
@predict_img_routes.route("/view-img-report/<string:report_id>", methods=["GET"])
@login_required
def view_img_report(report_id):
    try:
        prediction = (
            PredictionImgHistory.query.filter_by(report_id=report_id)
            .first_or_404()
        )

        if prediction.user_id != current_user.id:
            abort(403)

        data = {
            "model_type": prediction.model_type,
            "prediction": prediction.prediction,
            "confidence": prediction.confidence,
            "severity": prediction.severity,
            "report_id": prediction.report_id,
            "current_date": prediction.created_at.strftime("%Y-%m-%d")
        }

        pdf_path = generate_image_report(data)

        return send_file(
            pdf_path,
            as_attachment=False
        )

    except Exception as e:
        print(f"--- [IMAGE VIEW ROUTE ERROR]: {str(e)} ---")
        return jsonify({"status": "error", "error": str(e)}), 500