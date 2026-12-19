from datetime import datetime
from urllib.parse import urlsplit
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from sqlalchemy import func
from .extensions import db
from .models import User
from .forms import RegisterForm, LoginForm
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated: return redirect(url_for("main.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter(func.lower(User.email) == email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(name=form.name.data.strip(), email=email)
            user.set_password(form.password.data)
            db.session.add(user); db.session.commit()
            login_user(user); flash("Your account is ready. Welcome to ExpiryAlert!", "success")
            return redirect(url_for("main.dashboard"))
    return render_template("auth/register.html", form=form)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(func.lower(User.email) == form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_url = request.args.get("next")
            # Only redirect to a local path; never accept an external redirect target.
            if next_url:
                parsed = urlsplit(next_url)
                if parsed.scheme or parsed.netloc or not next_url.startswith("/"):
                    next_url = None
            return redirect(next_url or url_for("main.dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("auth/login.html", form=form)

@auth_bp.post("/logout")
def logout():
    logout_user(); flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
