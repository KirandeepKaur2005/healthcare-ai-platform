from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

general_routes = Blueprint(
    'general',
    __name__,
    template_folder='../templates'
)

@general_routes.route("/", methods=["GET", "POST"])
def home():
    if current_user.is_authenticated:
        return render_template("home.html")
    return redirect(url_for('auth.login'))

@general_routes.route("/disease")
def diag():
    return render_template("diagnosis.html")