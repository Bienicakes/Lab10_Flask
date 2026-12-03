import os
import uuid
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from models import db, User, Student
from forms import RegistrationForm, LoginForm, StudentForm, ProfileForm

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "tupm-26-1154-bien-plamenio-secret-key"
    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "instance", "app.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "static", "uploads")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message_category = "error"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    with app.app_context():
        db.create_all()
        # Seed initial student record if empty
        if Student.query.count() == 0:
            seed_student = Student(
                full_name="Bien Plamenio",
                email="biencharles.plamenio@tup.edu.ph",
                student_id="TUPM-26-1154",
                section="BSECE-1C"
            )
            db.session.add(seed_student)
            db.session.commit()

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/contact")
    def contact():
        return render_template("contact.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        form = RegistrationForm()
        if form.validate_on_submit():
            print("Form submitted!")
            existing = User.query.filter_by(email=form.email.data.strip()).first()
            if existing:
                flash("Email already registered.", "error")
                return redirect(url_for("register"))
            user = User(
                email=form.email.data.strip(),
                role=form.role.data,
                display_name=form.email.data.split("@")[0].title()
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Account created successfully! Please log in.", "success")
            return redirect(url_for("login"))
        else:
            print("Validation failed.")
        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.strip()).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash(f"Welcome back, {user.email}!", "success")
                return redirect(url_for("students"))
            flash("Invalid email or password.", "error")
        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "success")
        return redirect(url_for("home"))

    @app.route("/students")
    @login_required
    def students():
        student_list = Student.query.order_by(Student.full_name).all()
        form = StudentForm()
        return render_template("students.html", students=student_list, form=form)

    @app.route("/add-student", methods=["POST"])
    @login_required
    def add_student():
        if current_user.role != "admin":
            flash("Permission denied: Only admin users can add students.", "error")
            return redirect(url_for("students"))
        form = StudentForm()
        if form.validate_on_submit():
            exists = Student.query.filter(
                (Student.email == form.email.data.strip()) |
                (Student.student_id == form.student_id.data.strip())
            ).first()
            if exists:
                flash("Student email or ID already exists.", "error")
                return redirect(url_for("students"))
            new_student = Student(
                full_name=form.full_name.data.strip(),
                email=form.email.data.strip(),
                student_id=form.student_id.data.strip(),
                section=form.section.data.strip()
            )
            db.session.add(new_student)
            db.session.commit()
            flash(f"Added student: {new_student.full_name}", "success")
        else:
            flash("Invalid student form input.", "error")
        return redirect(url_for("students"))

    @app.route("/delete-student/<int:student_id>", methods=["POST"])
    @login_required
    def delete_student(student_id):
        if current_user.role != "admin":
            flash("Permission denied: Only admin users can delete students.", "error")
            return redirect(url_for("students"))
        student = db.session.get(Student, student_id)
        if student:
            db.session.delete(student)
            db.session.commit()
            flash(f"Deleted student: {student.full_name}", "success")
        return redirect(url_for("students"))

    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def profile():
        form = ProfileForm(obj=current_user)
        if form.validate_on_submit():
            current_user.display_name = form.display_name.data.strip()
            if form.avatar.data:
                raw_name = secure_filename(form.avatar.data.filename)
                if raw_name:
                    unique_name = f"{uuid.uuid4().hex[:8]}_{raw_name}"
                    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
                    form.avatar.data.save(save_path)
                    current_user.image_filename = unique_name
            db.session.commit()
            flash("Profile updated successfully!", "success")
            return redirect(url_for("profile"))
        return render_template("profile.html", form=form)

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("404.html"), 404

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
