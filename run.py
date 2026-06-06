from flask import Flask, render_template
from app import create_app
from app.extensions import db, login_manager, bcrypt
from app.models.user import User
from dotenv import load_dotenv
import os

load_dotenv()

app = create_app()

app.config["SECRET_KEY"] = os.getenv("MY_SECRET_KEY")
# app.config['SECRET_KEY'] = 'mysecretkey123'
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mydb.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
login_manager.init_app(app)
bcrypt.init_app(app)

# to redirect to login page when user tries to access dashboard without login (instead of giving 401)
login_manager.login_view = "auth.login"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

with app.app_context():
    # db.metadata.tables['img_prediction_history'].drop(db.engine)
    db.create_all()

if __name__ == "__main__":
    print("\n" + "="*50)
    print("Starting Flask Development Server")
    print("="*50 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)