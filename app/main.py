from datetime import date, timedelta
from flask import Blueprint, render_template, redirect, url_for, request, flash, Response
from flask_login import login_required, current_user
from sqlalchemy import func
from .extensions import db
from .models import Product, User
from .forms import ProductForm
main_bp=Blueprint("main",__name__)

@main_bp.route("/healthz")
def healthz():
    return {"status": "ok"}, 200

@main_bp.route("/")
def index():
    if current_user.is_authenticated: return redirect(url_for("main.dashboard"))
    return render_template("landing.html")

@main_bp.route("/dashboard")
@login_required
def dashboard():
    today=date.today(); own=Product.query.filter_by(user_id=current_user.id)
    total=own.count(); active=own.filter_by(status="Active").count()
    expired=own.filter(Product.status=="Active",Product.expiry_date<today).count()
    today_count=own.filter(Product.status=="Active",Product.expiry_date==today).count()
    soon=own.filter(Product.status=="Active",Product.expiry_date>today,Product.expiry_date<=today+timedelta(days=7)).count()
    upcoming=own.filter(Product.status=="Active",Product.expiry_date>today+timedelta(days=7),Product.expiry_date<=today+timedelta(days=30)).count()
    alerts=own.filter(Product.status=="Active",Product.expiry_date<=today+timedelta(days=30)).order_by(Product.expiry_date.asc()).limit(8).all()
    medicine=own.filter_by(category="Medicine").count(); grocery=own.filter_by(category="Grocery").count()
    recent=own.order_by(Product.created_at.desc()).limit(5).all()
    return render_template("dashboard.html",total=total,active=active,expired=expired,today_count=today_count,soon=soon,upcoming=upcoming,alerts=alerts,medicine=medicine,grocery=grocery,recent=recent)

@main_bp.route("/analytics")
@login_required
def analytics():
    own=Product.query.filter_by(user_id=current_user.id)
    categories={c:own.filter_by(category=c).count() for c in ["Medicine","Grocery"]}
    statuses={s:own.filter_by(status=s).count() for s in ["Active","Consumed","Discarded"]}
    today=date.today(); expiry={"Expired":own.filter(Product.status=="Active",Product.expiry_date<today).count(),"Next 7 days":own.filter(Product.status=="Active",Product.expiry_date>=today,Product.expiry_date<=today+timedelta(days=7)).count(),"8–30 days":own.filter(Product.status=="Active",Product.expiry_date>today+timedelta(days=7),Product.expiry_date<=today+timedelta(days=30)).count(),"Safe":own.filter(Product.status=="Active",Product.expiry_date>today+timedelta(days=30)).count()}
    return render_template("analytics.html",categories=categories,statuses=statuses,expiry=expiry,total=own.count())

@main_bp.route("/settings",methods=["GET","POST"])
@login_required
def settings():
    if request.method=="POST":
        name=request.form.get("name","").strip(); new=request.form.get("new_password",""); confirm=request.form.get("confirm_password","")
        if len(name)<2 or len(name)>80: flash("Name must be between 2 and 80 characters.","error")
        elif new and (len(new)<8 or new!=confirm): flash("New password must be at least 8 characters and both password fields must match.","error")
        else:
            current_user.name=name
            if new: current_user.set_password(new)
            db.session.commit(); flash("Your settings have been updated.","success"); return redirect(url_for("main.settings"))
    return render_template("settings.html")

@main_bp.route("/export.csv")
@login_required
def export_csv():
    import csv, io
    products=Product.query.filter_by(user_id=current_user.id).order_by(Product.expiry_date).all()
    out=io.StringIO(); writer=csv.writer(out); writer.writerow(["Product","Category","Quantity","Purchase date","Expiry date","Lifecycle status","Expiry status"])
    for p in products: writer.writerow([p.name,p.category,p.quantity,p.purchase_date,p.expiry_date,p.status,p.expiry_label])
    return Response("\ufeff"+out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=expiryalert-inventory.csv"})
