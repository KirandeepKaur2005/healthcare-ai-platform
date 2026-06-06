from flask import Blueprint, request, redirect, render_template, flash, get_flashed_messages
from app.models.user import User
from app.extensions import db, bcrypt
from flask_login import login_user, logout_user, login_required, current_user

auth_routes = Blueprint(
    'auth',
    __name__,
    template_folder='../templates'
)

@auth_routes.route("/register", methods=["GET", "POST"])
def register():
    if request.method == 'POST':
        data = request.form
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email already registered!")
            return redirect("/register")

        new_user = User(
            username=username,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")
    
    return render_template("register.html")

@auth_routes.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.form
        email = data.get("email")
        password = data.get("password")

        user = User.query.filter_by(email=email).first()

        if not user:
            flash("Email not registered")
            return redirect("/login")

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect('/dashboard')
        
        else:
            flash("Password is incorrect")
            return redirect("/login")

    return render_template("login.html")

@auth_routes.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/login")