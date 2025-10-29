from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import re
from datetime import datetime
from forms import UserForm, ChangePasswordForm
from models import db, User, Role

app = Flask(__name__)
app.secret_key = 'your-secret-key' 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def validate_password(password):
    errors = []
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if len(password) > 128:
        errors.append("Password must not exceed 128 characters.")
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter.")
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter.")
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one digit.")
    if re.search(r'\s', password):
        errors.append("Password must not contain spaces.")
    if not re.match(r'^[A-Za-z0-9~!?@#$%^&*_\-\+\(\)\[\]\{\}\>\<\\\/\|\"\',\.\:;]*$', password):
        errors.append("Password contains invalid characters.")
    return errors

def validate_login(login):
    errors = []
    if not login:
        errors.append("Login cannot be empty.")
    if len(login) < 5:
        errors.append("Login must be at least 5 characters long.")
    if not re.match(r'^[A-Za-z0-9]+$', login):
        errors.append("Login must contain only Latin letters and digits.")
    return errors

@app.route('/')
def index():
    users = User.query.all()
    return render_template('index.html', users=users)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        user = User.query.filter_by(login=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=remember)
            flash('You have successfully logged in!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid login or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/user/<int:user_id>')
def user_view(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('user_view.html', user=user)

@app.route('/user/create', methods=['GET', 'POST'])
@login_required
def user_create():
    form = UserForm()
    form.role_id.choices = [(0, 'None')] + [(role.id, role.name) for role in Role.query.all()]
    if form.validate_on_submit():
        login = form.login.data
        password = form.password.data
        surname = form.surname.data
        name = form.name.data
        patronymic = form.patronymic.data
        role_id = form.role_id.data if form.role_id.data != 0 else None

        login_errors = validate_login(login)
        password_errors = validate_password(password)
        errors = {}
        if login_errors:
            errors['login'] = login_errors
        if password_errors:
            errors['password'] = password_errors
        if not name:
            errors['name'] = ['Name cannot be empty.']
        if not surname:
            errors['surname'] = ['Surname cannot be empty.']

        if errors:
            for field, field_errors in errors.items():
                for error in field_errors:
                    form[field].errors.append(error)
            return render_template('user_form.html', form=form, action='Create')

        if User.query.filter_by(login=login).first():
            flash('Login already exists.', 'danger')
            return render_template('user_form.html', form=form, action='Create')

        user = User(
            login=login,
            password_hash=generate_password_hash(password),
            surname=surname,
            name=name,
            patronymic=patronymic,
            role_id=role_id,
            created_at=datetime.utcnow()
        )
        try:
            db.session.add(user)
            db.session.commit()
            flash('User created successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating user: {str(e)}', 'danger')
    return render_template('user_form.html', form=form, action='Create')

# @app.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
# @login_required
# def user_edit(user_id):
#     user = User.query.get_or_404(user_id)
#     form = UserForm()
#     form.role_id.choices = [(0, 'None')] + [(role.id, role.name) for role in Role.query.all()]
#     if form.validate_on_submit():
#         surname = form.surname.data
#         name = form.name.data
#         patronymic = form.patronymic.data
#         role_id = form.role_id.data if form.role_id.data != 0 else None

#         errors = {}
#         if not name:
#             errors['name'] = ['Name cannot be empty.']
#         if not surname:
#             errors['surname'] = ['Surname cannot be empty.']

#         if errors:
#             for field, field_errors in errors.items():
#                 for error in field_errors:
#                     form[field].errors.append(error)
#             return render_template('user_form.html', form=form, action='Edit', user=user)

#         user.surname = surname
#         user.name = name
#         user.patronymic = patronymic
#         user.role_id = role_id
#         try:
#             db.session.commit()
#             flash('User updated successfully!', 'success')
#             return redirect(url_for('index'))
#         except Exception as e:
#             db.session.rollback()
#             flash(f'Error updating user: {str(e)}', 'danger')
#     else:
#         form.surname.data = user.surname
#         form.name.data = user.name
#         form.patronymic.data = user.patronymic
#         form.role_id.data = user.role_id if user.role_id else 0
#     return render_template('user_form.html', form=form, action='Edit', user=user)

from forms import UserForm, UserEditForm, ChangePasswordForm  

@app.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def user_edit(user_id):
    user = User.query.get_or_404(user_id)
    form = UserEditForm()
    form.role_id.choices = [(0, 'None')] + [(role.id, role.name) for role in Role.query.all()]
    if form.validate_on_submit():
        user.surname = form.surname.data
        user.name = form.name.data
        user.patronymic = form.patronymic.data
        user.role_id = form.role_id.data if form.role_id.data != 0 else None
        try:
            db.session.commit()
            flash('User updated successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating user: {str(e)}', 'danger')
    else:
        form.surname.data = user.surname
        form.name.data = user.name
        form.patronymic.data = user.patronymic
        form.role_id.data = user.role_id if user.role_id else 0
    return render_template('user_form.html', form=form, action='Edit', user=user)

@app.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
def user_delete(user_id):
    user = User.query.get_or_404(user_id)
    try:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {str(e)}', 'danger')
    return redirect(url_for('index'))

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        old_password = form.old_password.data
        new_password = form.new_password.data
        confirm_password = form.confirm_password.data

        errors = {}
        if not check_password_hash(current_user.password_hash, old_password):
            errors['old_password'] = ['Incorrect old password.']
        password_errors = validate_password(new_password)
        if password_errors:
            errors['new_password'] = password_errors
        if new_password != confirm_password:
            errors['confirm_password'] = ['Passwords do not match.']

        if errors:
            for field, field_errors in errors.items():
                for error in field_errors:
                    form[field].errors.append(error)
            return render_template('change_password.html', form=form)

        current_user.password_hash = generate_password_hash(new_password)
        try:
            db.session.commit()
            flash('Password changed successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error changing password: {str(e)}', 'danger')
    return render_template('change_password.html', form=form)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not Role.query.first():
            roles = [
                Role(name='Admin', description='Administrator role'),
                Role(name='User', description='Regular user role')
            ]
            db.session.bulk_save_objects(roles)
            db.session.commit()
        
        # Создание тестового администратора
        if not User.query.filter_by(login='admin1').first():
            admin_user = User(
                login='admin1',
                password_hash=generate_password_hash('admin123'),
                surname='Иванов',
                name='Иван',
                patronymic='Иванович',
                role_id=Role.query.filter_by(name='Admin').first().id,
                created_at=datetime.utcnow()
            )
            db.session.add(admin_user)

        # Создание тестового пользователя
        if not User.query.filter_by(login='user1').first():
            regular_user = User(
                login='user1',
                password_hash=generate_password_hash('user123'),
                surname='Петров',
                name='Петр',
                patronymic='Петрович',
                role_id=Role.query.filter_by(name='User').first().id,
                created_at=datetime.utcnow()
            )
            db.session.add(regular_user)
        
        db.session.commit()
    app.run(debug=True)