from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, IntegerField, DateField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, ValidationError
from datetime import date
class RegisterForm(FlaskForm):
    name=StringField("Full name", validators=[DataRequired(), Length(min=2,max=80)])
    email=StringField("Email address", validators=[DataRequired(), Email(), Length(max=254)])
    password=PasswordField("Password", validators=[DataRequired(), Length(min=8,max=128)])
    confirm=PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")])
    submit=SubmitField("Create account")
class LoginForm(FlaskForm):
    email=StringField("Email address", validators=[DataRequired(), Email()])
    password=PasswordField("Password", validators=[DataRequired()])
    remember=BooleanField("Remember me")
    submit=SubmitField("Log in")
class ProductForm(FlaskForm):
    name=StringField("Product name", validators=[DataRequired(), Length(max=100)])
    category=SelectField("Category", choices=[("Medicine","Medicine"),("Grocery","Grocery")], validators=[DataRequired()])
    quantity=IntegerField("Quantity", validators=[DataRequired(), NumberRange(min=1,max=100000)])
    purchase_date=DateField("Purchase date", validators=[DataRequired()])
    expiry_date=DateField("Expiry date", validators=[DataRequired()])
    submit=SubmitField("Save product")
    def validate_purchase_date(self, field):
        if field.data and field.data > date.today(): raise ValidationError("Purchase date cannot be in the future.")
    def validate_expiry_date(self, field):
        if field.data and self.purchase_date.data and field.data < self.purchase_date.data: raise ValidationError("Expiry date cannot be before purchase date.")
