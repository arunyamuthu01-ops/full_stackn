from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from controller.config import Config
from controller.database import db
from controller.models import *

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# ---------------- DATABASE INITIALIZATION ----------------
with app.app_context():
    db.create_all()

    # ----- Default Roles -----
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(name='admin', description='System Administrator')
        db.session.add(admin_role)

    teacher_role = Role.query.filter_by(name='teacher').first()
    if not teacher_role:
        teacher_role = Role(name='teacher', description='Quiz Creator')
        db.session.add(teacher_role)

    student_role = Role.query.filter_by(name='student').first()
    if not student_role:
        student_role = Role(name='student', description='Quiz Participant')
        db.session.add(student_role)

    db.session.commit()

    # ----- Default Admin -----
    admin_user = User.query.filter_by(email='admin@vpa.com').first()
    if not admin_user:
        admin_user = User(
            username='admin',
            email='admin@vpa.com',
            password_hash=generate_password_hash('123456')
        )
        admin_user.roles.append(admin_role)
        db.session.add(admin_user)
        db.session.commit()

    print("✅ QUIZORA database initialized successfully")


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('home.html')


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid email or password', 'danger')
            return redirect(url_for('login'))

        session['user_id'] = user.user_id
        session['username'] = user.username

        role_names = [role.name for role in user.roles]

        if 'admin' in role_names:
            return redirect(url_for('admindashboard'))
        elif 'teacher' in role_names:
            return redirect(url_for('teacherdashboard'))
        elif 'student' in role_names:
            return redirect(url_for('studashboard'))

        flash('Role not assigned properly', 'warning')
        return redirect(url_for('login'))

    return render_template('login.html')


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        role = request.form.get('role')
        name = request.form.get('name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        password = request.form.get('password')
        confirm = request.form.get('confirm')

        if not all([role, name, email, mobile, password, confirm]):
            flash('Please fill out all required fields', 'warning')
            return redirect(url_for('register'))

        if password != confirm:
            flash('Passwords do not match', 'warning')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'warning')
            return redirect(url_for('register'))

        new_user = User(
            username=name,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()

        role_obj = Role.query.filter_by(name=role).first()
        new_user.roles.append(role_obj)

        if role == 'student':
            profile = Student(
                user_id=new_user.user_id,
                mobile_number=mobile,
                flag=False
            )
        else:
            profile = Teacher(
                user_id=new_user.user_id,
                mobile_number=mobile,
                flag=False
            )

        db.session.add(profile)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))



# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin/dashboard')
def admindashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template(
        'admindashboard.html',
        username=session.get('username')
    )

# ---------------- STUDENT DASHBOARD ----------------
@app.route('/student/dashboard', methods=['GET', 'POST'])
def studashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Example subjects & topics (you can later load from DB)
    subjects = {
        "Maths": ["Algebra", "Geometry", "Trigonometry"],
        "Science": ["Physics", "Chemistry", "Biology"],
        "Computer": ["Python", "Flask", "Databases"]
    }

    selected_subject = None
    topics = []

    if request.method == 'POST':
        selected_subject = request.form.get('subject')
        topics = subjects.get(selected_subject, [])

    return render_template(
        'studashboard.html',
        username=session.get('username'),
        subjects=subjects.keys(),
        topics=topics,
        selected_subject=selected_subject
    )

# ---------------- TEACHER DASHBOARD ----------------
@app.route('/teacher/dashboard', methods=['GET', 'POST'])
def teacherdashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Fetch teacher profile
    teacher = Teacher.query.filter_by(user_id=session['user_id']).first()

    # Sample subjects & topics (replace with DB later)
    subjects = {
        "Maths": ["Algebra", "Geometry", "Trigonometry"],
        "Science": ["Physics", "Chemistry", "Biology"],
        "Computer": ["Python", "Flask", "Databases"]
    }

    selected_subject = None
    topics = []

    if request.method == 'POST':
        selected_subject = request.form.get('subject')
        topics = subjects.get(selected_subject, [])

    return render_template(
        'teacherdashboard.html',
        username=session.get('username'),
        teacher=teacher,
        subjects=subjects.keys(),
        topics=topics,
        selected_subject=selected_subject
    )



if __name__ == '__main__':
    app.run(debug=True)





