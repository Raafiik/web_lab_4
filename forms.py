from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Optional

class UserForm(FlaskForm):
    login = StringField('Login', validators=[DataRequired()], render_kw={'class': 'form-control'})
    password = PasswordField('Password', validators=[DataRequired()], render_kw={'class': 'form-control'})
    surname = StringField('Surname', validators=[DataRequired()], render_kw={'class': 'form-control'})
    name = StringField('Name', validators=[DataRequired()], render_kw={'class': 'form-control'})
    patronymic = StringField('Patronymic', validators=[Optional()], render_kw={'class': 'form-control'})
    role_id = SelectField('Role', coerce=int, validators=[Optional()], render_kw={'class': 'form-control'})
    submit = SubmitField('Save', render_kw={'class': 'btn btn-primary'})

class ChangePasswordForm(FlaskForm):
    old_password = PasswordField('Old Password', validators=[DataRequired()], render_kw={'class': 'form-control'})
    new_password = PasswordField('New Password', validators=[DataRequired()], render_kw={'class': 'form-control'})
    confirm_password = PasswordField('Confirm New Password', validators=[DataRequired()], render_kw={'class': 'form-control'})
    submit = SubmitField('Change Password', render_kw={'class': 'btn btn-primary'})

class UserEditForm(FlaskForm):
    surname = StringField('Surname', validators=[DataRequired()], render_kw={'class': 'form-control'})
    name = StringField('Name', validators=[DataRequired()], render_kw={'class': 'form-control'})
    patronymic = StringField('Patronymic', validators=[Optional()], render_kw={'class': 'form-control'})
    role_id = SelectField('Role', coerce=int, validators=[Optional()], render_kw={'class': 'form-control'})
    submit = SubmitField('Save', render_kw={'class': 'btn btn-primary'})