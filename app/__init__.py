from flask import Flask
import os
from app.models.user import User
from app.models.prediction_history import PredictionHistory
from app.models.prediction_img_history import PredictionImgHistory

def create_app():
    backend_root = os.path.dirname(os.path.abspath(__file__))

    print(f"Backend root directory: {backend_root}")

    app = Flask(
        __name__,
        static_folder=os.path.join(backend_root, "static"),
        template_folder=os.path.join(backend_root, "templates")
    )
    
    from app.routes.general_routes import general_routes
    app.register_blueprint(general_routes)
    print("'general_routes' blueprint registered successfully")
    
    from app.routes.symptom_checker_routes import symptom_checker_routes
    app.register_blueprint(symptom_checker_routes)
    print("'symptom_checker_routes' blueprint registered successfully")

    from app.routes.auth_routes import auth_routes
    app.register_blueprint(auth_routes)
    print("'auth_routes' blueprint registered successfully")

    from app.routes.dashboard_routes import dashboard_routes
    app.register_blueprint(dashboard_routes)
    print("'dashboard_routes' blueprint registered successfully")

    from app.routes.chat_routes import chat_routes
    app.register_blueprint(chat_routes)
    print("'chat_routes' blueprint registered successfully")

    from app.routes.predict_img_routes import predict_img_routes
    app.register_blueprint(predict_img_routes)
    print("'predict_img_routes' blueprint registered successfully")
    
    return app