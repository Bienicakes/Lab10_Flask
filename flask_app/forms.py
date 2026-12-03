from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo

class RegistrationForm(FlaskForm):
    email = StringField(
        "Email",
        description="Your school email address",
        validators=[DataRequired(), Email(), Length(max=50)]
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6, max=64)]
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    role = SelectField(
        "Role",
        choices=[("admin", "Admin (Full Access)"), ("viewer", "Viewer (Read-Only)")],
        default="admin"
    )
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=50)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class StudentForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    student_id = StringField("Student ID", validators=[DataRequired(), Length(max=30)])
    section = StringField("Section", default="BSECE-1C", validators=[DataRequired(), Length(max=30)])
    submit = SubmitField("Add Student")

class ProfileForm(FlaskForm):
    display_name = StringField("Display Name", validators=[DataRequired(), Length(max=100)])
    avatar = FileField(
        "Profile Picture (.jpg, .jpeg, .png)",
        validators=[FileAllowed(["jpg", "jpeg", "png"], "Images only (.jpg, .jpeg, .png)!")]
    )
    submit = SubmitField("Update Profile")
