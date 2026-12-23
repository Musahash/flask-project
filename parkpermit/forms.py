"""Forms with server-side allowlist validation."""
from datetime import date

from flask_wtf import FlaskForm
from wtforms import DateField, PasswordField, SelectField, StringField
from wtforms.validators import InputRequired, Length, Regexp, ValidationError


class SignUpForm(FlaskForm):
    email = StringField("Email", [InputRequired(), Length(max=80), Regexp(
        r"^[A-Za-z0-9._-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+\Z", message="Enter a valid email.")])
    password = PasswordField("Password (12 characters or more)",
                             [InputRequired(), Length(min=12, max=100)])


class SignInForm(FlaskForm):
    email = StringField("Email", [InputRequired(), Length(max=80)])
    password = PasswordField("Password", [InputRequired(), Length(max=100)])


class PermitForm(FlaskForm):
    car = StringField("Car", [InputRequired(), Regexp(
        r"^[A-Za-z0-9 -]{2,40}\Z", message="Use 2-40 letters, numbers, spaces or dashes.")])
    plate = StringField("Plate number (encrypted)", [InputRequired(), Regexp(
        r"^[A-Za-z0-9 ]{4,12}\Z", message="Use 4-12 letters, numbers or spaces.")])
    zone = SelectField("Parking zone", choices=["North", "South", "Visitors"])
    start_date = DateField("Start date", [InputRequired()])

    def validate_start_date(self, field):
        if field.data < date.today():
            raise ValidationError("The start date cannot be in the past.")
