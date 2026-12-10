from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory, Response, make_response
from flask_migrate import Migrate
from models import db, Course
import hashlib
from functools import wraps
import os

# -----------------------
# App Factory
# -----------------------
def create_app():
    app = Flask(__name__, static_folder='static')
    
    database_url = os.environ.get("DATABASE_URL", "sqlite:///app.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
        
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

    db.init_app(app)
    return app

app = create_app()

migrate = Migrate(app, db)

with app.app_context():
    db.create_all()


# -----------------------
# Login Required Decorator
# -----------------------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


# -----------------------
# Error Handlers
# -----------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('maintenance.html'), 500

# -----------------------
# Public Routes (SEO, Trailing Slash, & MIME Header Optimized)
# -----------------------
@app.route('/robots.txt')
@app.route('/robots.txt/')
@app.route('/sitemap.xml')
@app.route('/sitemap.xml/')
def static_from_root():
    # Strip any trailing slashes to accurately locate the filename inside your /static folder
    filename = request.path.strip('/')
    
    response = make_response(send_from_directory(app.static_folder, filename))
    
    # Force explicit headers so Google does not drop the handshake
    if 'robots.txt' in request.path:
        response.headers['Content-Type'] = 'text/plain; charset=utf-8'
    elif 'sitemap.xml' in request.path:
        response.headers['Content-Type'] = 'application/xml; charset=utf-8'
        
    # Extra insurance: explicitly tell proxies not to cache an unstable structure
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

@app.route('/')
def home():
    return render_template('index.html')


@app.route("/courses")
def courses():
    return render_template(
        "courses.html",
        mrcp1_courses=Course.query.filter_by(category="MRCP1").order_by(Course.display_order).all(),
        mrcp2_courses=Course.query.filter_by(category="MRCP2").order_by(Course.display_order).all(),
        medicine_courses=Course.query.filter_by(category="MEDICINE").order_by(Course.display_order).all(),
        paces_courses=Course.query.filter_by(category="PACES").order_by(Course.display_order).all(),
        free_courses=Course.query.filter_by(category="Free Courses").order_by(Course.display_order).all(),
        upcoming_courses=Course.query.filter_by(category="New & Upcoming").order_by(Course.display_order).all()
    )


# -----------------------
# Admin Login System
# -----------------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        stored_hash = os.environ.get("ADMIN_HASH")
        pepper = os.environ.get("PEPPER_KEY")
        admin_user = os.environ.get("ADMIN_USER")

        attempt_combo = password + pepper
        attempt_hash = hashlib.sha256(attempt_combo.encode('utf-8')).hexdigest()

        if username == admin_user and attempt_hash == stored_hash:
            session["admin"] = True
            return redirect(url_for("admin"))

        return render_template("admin/login.html", error="Invalid credentials")

    return render_template("admin/login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("home"))


# -----------------------
# Admin Dashboard
# -----------------------
@app.route("/admin")
@login_required
def admin():
    courses = Course.query.all()
    return render_template("admin/dashboard.html", courses=courses)


# -----------------------
# Add Course
# -----------------------
@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_course():
    if request.method == "POST":
        course = Course(
            name=request.form["name"],
            category=request.form["category"],
            image=request.form["image"],
            description=request.form["description"],
            contents=request.form.get("contents"),
            fees=request.form.get("fees"),
            display_order=int(request.form.get("display_order", 0))
        )

        db.session.add(course)
        db.session.commit()

        return redirect(url_for("admin"))

    return render_template("admin/add_course.html")


# -----------------------
# Edit Course
# -----------------------
@app.route("/admin/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_course(id):
    course = Course.query.get_or_404(id)

    if request.method == "POST":
        course.name = request.form["name"]
        course.category = request.form["category"]
        course.image = request.form["image"]
        course.description = request.form["description"]
        course.contents = request.form.get("contents")
        course.fees = request.form.get("fees")
        course.display_order = int(request.form.get("display_order", 0))

        db.session.commit()
        return redirect(url_for("admin"))

    return render_template("admin/edit_course.html", course=course)


# -----------------------
# Delete Course
# -----------------------
@app.route("/admin/delete/<int:id>", methods=['POST'])
@login_required
def delete_course(id):
    course = Course.query.get_or_404(id)

    db.session.delete(course)
    db.session.commit()

    return redirect(url_for("admin"))


# -----------------------
# Test Routes
# -----------------------
@app.route('/ecg')
def ecg_hub():
    return redirect(url_for('tests'))


@app.route('/tests')
def tests():
    return render_template('tests.html')


@app.route('/ecg/theory')
def ecg_theory():
    return render_template('tests/ecg/theory.html')


@app.route('/ecg/picture')
def ecg_picture():
    return render_template('tests/ecg/picture.html')


@app.route('/medicine/cvs')
def medicine_cvs():
    return render_template('tests/medicine/cvs.html')

@app.route('/medicine/endocrine')
def medicine_endocrine():
    return render_template('tests/medicine/endocrine.html')

@app.route('/medicine/gi_liver')
def medicine_gi_liver():
    return render_template('tests/medicine/gi_liver.html')

@app.route('/medicine/hematology')
def medicine_hematology():
    return render_template('tests/medicine/hematology.html')

@app.route('/medicine/infection')
def medicine_infection():
    return render_template('tests/medicine/infection.html')

@app.route('/medicine/miscellaneous')
def medicine_miscellaneous():
    return render_template('tests/medicine/miscellaneous.html')

@app.route('/medicine/neurology')
def medicine_neurology():
    return render_template('tests/medicine/neurology.html')

@app.route('/medicine/renal_fluid_electrolytes')
def medicine_renal_fluid_electrolytes():
    return render_template('tests/medicine/renal_fluid_electrolytes.html')

@app.route('/medicine/respiration')
def medicine_respiration():
    return render_template('tests/medicine/respiration.html')


@app.route('/medicine/rheumatology')
def medicine_rheumatology():
    return render_template('tests/medicine/rheumatology.html')


@app.route('/mrcp/clinical_sciences')
def mrcp_clinical_sciences():
    return render_template('tests/mrcp/clinical_sciences.html')

@app.route('/mrcp/cvs')
def mrcp_cvs():
    return render_template('tests/mrcp/cvs.html')

@app.route('/mrcp/endocrine_and_dm')
def mrcp_endocrine_and_dm():
    return render_template('tests/mrcp/endocrine_and_dm.html')

@app.route('/mrcp/gi_liver')
def mrcp_gi_liver():
    return render_template('tests/mrcp/gi_liver.html')

@app.route('/mrcp/hematology')
def mrcp_hematology():
    return render_template('tests/mrcp/hematology.html')

@app.route('/mrcp/infection')
def mrcp_infection():
    return render_template('tests/mrcp/infection.html')

@app.route('/mrcp/neurology')
def mrcp_neurology():
    return render_template('tests/mrcp/neurology.html')

@app.route('/mrcp/renal_electrolytes')
def mrcp_renal_electrolytes():
    return render_template('tests/mrcp/renal_electrolytes.html')

@app.route('/mrcp/respiration')
def mrcp_respiration():
    return render_template('tests/mrcp/respiration.html')

@app.route('/mrcp/rheumatology')
def mrcp_rheumatology():
    return render_template('tests/mrcp/rheumatology.html')

@app.route('/mrcp/specialities')
def mrcp_specialities():
    return render_template('tests/mrcp/specialities.html')


# -----------------------
# Run App
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)