from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    # Конфигурация
    app.config['SECRET_KEY'] = 'your-secret-key-change-this'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///warehouse.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    login_manager.login_view = 'routes.login'
    login_manager.login_message = 'Пожалуйста, войдите для доступа'
    
    # Импортируем и регистрируем маршруты
    from app import routes
    app.register_blueprint(routes.bp)
    
    # Создаем таблицы и пользователей
    with app.app_context():
        db.create_all()
        
        # Создаем пользователей при первом запуске
        from app.models import User
        if not User.query.first():
            users = [
                User(
                    username='Lenar',
                    email='Lenar@mail.ru',
                    password=bcrypt.generate_password_hash('123').decode('utf-8'),
                    role='admin'
                ),
                User(
                    username='director',
                    email='director@mail.ru',
                    password=bcrypt.generate_password_hash('123').decode('utf-8'),
                    role='director'
                ),
                User(
                    username='storekeeper',
                    email='storekeeper@mail.ru',
                    password=bcrypt.generate_password_hash('123').decode('utf-8'),
                    role='storekeeper'
                ),
                User(
                    username='manager',
                    email='manager@mail.ru',
                    password=bcrypt.generate_password_hash('123').decode('utf-8'),
                    role='manager'
                ),
                User(
                    username='accountant',
                    email='accountant@mail.ru',
                    password=bcrypt.generate_password_hash('123').decode('utf-8'),
                    role='accountant'
                ),
                User(
                    username='viewer',
                    email='viewer@mail.ru',
                    password=bcrypt.generate_password_hash('123').decode('utf-8'),
                    role='viewer'
                )
            ]
            
            for user in users:
                db.session.add(user)
            
            db.session.commit()
            print('✅ Пользователи созданы:')
            print('   - admin@mail.ru (Администратор)')
            print('   - director@mail.ru (Директор)')
            print('   - storekeeper@mail.ru (Кладовщик)')
            print('   - manager@mail.ru (Менеджер)')
            print('   - accountant@mail.ru (Бухгалтер)')
            print('   - viewer@mail.ru (Наблюдатель)')
    
    return app

@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return User.query.get(int(user_id))