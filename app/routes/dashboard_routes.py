from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models.prediction_history import PredictionHistory
from app.models.prediction_img_history import PredictionImgHistory
from sqlalchemy import func
from app.extensions import db
from datetime import datetime

dashboard_routes = Blueprint(
    'dashboard',
    __name__,
    template_folder='../templates'
)

@dashboard_routes.route("/dashboard")
@login_required
def dashboard():

    # total predictions
    symptom_cnt = PredictionHistory.query.filter_by(user_id=current_user.id).count()
    img_cnt = PredictionImgHistory.query.filter_by(user_id=current_user.id).count()
    total_predictions = symptom_cnt + img_cnt

    # latest prediction
    latest_symptom = (
        PredictionHistory.query.filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .first()
    )
    latest_img = (
        PredictionImgHistory.query.filter_by(user_id=current_user.id)
        .order_by(PredictionImgHistory.created_at.desc())
        .first()
    )

    if latest_symptom and latest_img:
        latest_prediction = latest_symptom if latest_symptom.created_at > latest_img.created_at else latest_img
    else:
        latest_prediction = latest_symptom or latest_img

    # recent predictions
    recent_symptoms = (
        PredictionHistory.query.filter_by(user_id=current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .limit(4)
        .all()
    )

    recent_imgs = (
        PredictionImgHistory.query.filter_by(user_id=current_user.id)
        .order_by(PredictionImgHistory.created_at.desc())
        .limit(4)
        .all()
    )

    recent_combined = []
    
    for recent_symptom in recent_symptoms:
        recent_combined.append({
            'id': str(recent_symptom.id),
            'created_at': recent_symptom.created_at,
            'diagnosis': recent_symptom.diagnosis,
            'severity': recent_symptom.severity,
            'diagnosis_confidence': recent_symptom.diagnosis_confidence,
            'source_type': 'Symptom Analysis'
        })
        
    for recent_img in recent_imgs:
        recent_combined.append({
            'id': recent_img.report_id,
            'created_at': recent_img.created_at,
            'diagnosis': recent_img.prediction,
            'severity': recent_img.severity,
            'diagnosis_confidence': recent_img.confidence,
            'source_type': f"{recent_img.model_type} Scan"
        })

    recent_predictions = sorted(recent_combined, key=lambda x: x['created_at'], reverse=True)[:4]


    symptom_activity = (
        db.session.query(
            func.date(PredictionHistory.created_at),
            func.count(PredictionHistory.id)
        )
        .filter(PredictionHistory.user_id == current_user.id)
        .group_by(func.date(PredictionHistory.created_at))
        .order_by(func.date(PredictionHistory.created_at))
        .all()
    )
    img_activity = (
        db.session.query(
            func.date(PredictionImgHistory.created_at),
            func.count(PredictionImgHistory.id)
        )
        .filter(PredictionImgHistory.user_id == current_user.id)
        .group_by(func.date(PredictionImgHistory.created_at))
        .order_by(func.date(PredictionImgHistory.created_at))
        .all()
    )

    prediction_activity = {}

    for item in symptom_activity:
        # Convert date objects to standard text string format 'YYYY-MM-DD' if necessary
        date_str = str(item[0])
        if date_str in prediction_activity:
            prediction_activity[date_str] = prediction_activity[date_str] + item[1]
        else:
            prediction_activity[date_str] = item[1]

    for item in img_activity:
        date_str = str(item[0])
        if date_str in prediction_activity:
            prediction_activity[date_str] = prediction_activity[date_str] + item[1]
        else:
            prediction_activity[date_str] = item[1]

    sorted_activity = sorted(prediction_activity.items())

    print("pred activity: ", prediction_activity)

    chart_labels = []
    chart_values = []
    
    for date_str, count in sorted_activity:
        formatted_date = datetime.strptime(date_str, "%Y-%m-%d").strftime("%b %d")
        chart_labels.append(formatted_date)
        chart_values.append(count)

    if not chart_values:
        chart_values = [0]

    if not chart_labels:
        chart_labels = ["No Data"]

    # print("CURRENT USER ID in dashboard_routes:", current_user.id)

    final_activity = sorted(prediction_activity, reverse=True)

    return render_template(
        "dashboard.html",
        total_predictions=total_predictions,
        latest_prediction=latest_prediction,
        recent_predictions=recent_predictions,
        prediction_activity=final_activity,
        chart_labels=chart_labels,
        chart_values=chart_values
    )