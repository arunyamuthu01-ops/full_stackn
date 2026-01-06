from controller.database import db

# ---------------- ROLE MODEL ----------------
class Role(db.Model):
    __tablename__ = 'roles'

    role_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(255))

    users = db.relationship(
        'User',
        secondary='user_roles',
        back_populates='roles'
    )

    def __repr__(self):
        return f"<Role {self.name}>"


# ---------------- USER MODEL ----------------
class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    roles = db.relationship(
        'Role',
        secondary='user_roles',
        back_populates='users'
    )

    student_profile = db.relationship(
        'Student',
        backref='user',
        uselist=False,
        cascade='all, delete'
    )

    teacher_profile = db.relationship(
        'Teacher',
        backref='user',
        uselist=False,
        cascade='all, delete'
    )

    def __repr__(self):
        return f"<User {self.email}>"


# ---------------- USER_ROLES (MANY-TO-MANY) ----------------
class UserRole(db.Model):
    __tablename__ = 'user_roles'

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.user_id'),
        primary_key=True
    )
    role_id = db.Column(
        db.Integer,
        db.ForeignKey('roles.role_id'),
        primary_key=True
    )


# ---------------- STUDENT MODEL ----------------
class Student(db.Model):
    __tablename__ = 'students'

    student_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.user_id'),
        unique=True,
        nullable=False
    )

    mobile_number = db.Column(db.String(15), nullable=False)
    flag = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Student UserID={self.user_id}>"


# ---------------- TEACHER MODEL ----------------
class Teacher(db.Model):
    __tablename__ = 'teachers'

    teacher_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.user_id'),
        unique=True,
        nullable=False
    )

    mobile_number = db.Column(db.String(15), nullable=False)
    flag = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Teacher UserID={self.user_id}>"




  