from datetime import date, datetime
from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from .extensions import db
from .models import Product
from .forms import ProductForm
products_bp=Blueprint("products",__name__)
def owned_product(product_id):
    product=Product.query.filter_by(id=product_id,user_id=current_user.id).first()
    if product is None: abort(404)
    return product
@products_bp.route("/")
@login_required
def inventory():
    q=Product.query.filter_by(user_id=current_user.id)
    search=request.args.get("q","").strip(); category=request.args.get("category",""); status=request.args.get("status",""); sort=request.args.get("sort","expiry")
    if search: q=q.filter(Product.name.ilike(f"%{search}%"))
    if category in ("Medicine","Grocery"): q=q.filter_by(category=category)
    if status in ("Active","Consumed","Discarded"): q=q.filter_by(status=status)
    q=q.order_by(Product.name.asc() if sort=="name" else Product.quantity.desc() if sort=="quantity" else Product.expiry_date.asc())
    return render_template("products/inventory.html",products=q.all(),search=search,category=category,status=status,sort=sort)
@products_bp.route("/add",methods=["GET","POST"])
@login_required
def add():
    form=ProductForm()
    if form.validate_on_submit():
        p=Product(user_id=current_user.id,name=form.name.data.strip(),category=form.category.data,quantity=form.quantity.data,purchase_date=form.purchase_date.data,expiry_date=form.expiry_date.data,status="Active")
        db.session.add(p); db.session.commit(); flash("Product added to your inventory.","success"); return redirect(url_for("products.inventory"))
    return render_template("products/form.html",form=form,title="Add a product")
@products_bp.route("/<int:product_id>/edit",methods=["GET","POST"])
@login_required
def edit(product_id):
    p=owned_product(product_id); form=ProductForm(obj=p)
    if form.validate_on_submit():
        p.name=form.name.data.strip(); p.category=form.category.data; p.quantity=form.quantity.data; p.purchase_date=form.purchase_date.data; p.expiry_date=form.expiry_date.data; db.session.commit(); flash("Product updated.","success"); return redirect(url_for("products.inventory"))
    return render_template("products/form.html",form=form,title="Edit product")
@products_bp.post("/<int:product_id>/status")
@login_required
def change_status(product_id):
    p=owned_product(product_id); status=request.form.get("status")
    if status not in ("Active","Consumed","Discarded"): abort(400)
    p.status=status; p.status_changed_at=datetime.utcnow(); db.session.commit(); flash(f"{p.name} marked as {status.lower()}.","success"); return redirect(url_for("products.inventory"))
@products_bp.post("/<int:product_id>/delete")
@login_required
def delete(product_id):
    p=owned_product(product_id); db.session.delete(p); db.session.commit(); flash("Product permanently deleted.","info"); return redirect(url_for("products.inventory"))
@products_bp.route("/history")
@login_required
def history():
    products=Product.query.filter_by(user_id=current_user.id).filter(Product.status.in_(["Consumed","Discarded"])).order_by(Product.status_changed_at.desc()).all()
    return render_template("products/history.html",products=products)
