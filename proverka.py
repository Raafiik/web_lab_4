from app import app
from models import User
with app.app_context():
    users = User.query.all()
    if not users:
        print("No users found in the database.")
    for user in users:
        print(f"ID: {user.id}, Login: {user.login}, Surname: {user.surname}, Name: {user.name}, Patronymic: {user.patronymic or 'N/A'}, Role ID: {user.role_id}")