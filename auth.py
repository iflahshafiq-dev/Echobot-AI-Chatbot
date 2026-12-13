from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required
from models import db, User

auth = Blueprint("auth", __name__)


# ---------------- REGISTER ----------------
@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Duplicate email check
        if User.query.filter_by(email=email).first():
            flash("❌ Email already registered", "danger")
            return redirect(url_for("auth.register"))

        user = User(
            email=email,
            password=generate_password_hash(password)
        )

        db.session.add(user)
        db.session.commit()

        flash("✅ Account created successfully. Please login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


# ---------------- LOGIN ----------------
@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("dashboard"))

        flash("❌ Invalid email or password", "danger")

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("✅ Logged out successfully", "success")
    return redirect(url_for("auth.login"))

# -------------- pricing ----------------
@auth.route("/pricing")
def pricing():
    return render_template("pricing.html")


