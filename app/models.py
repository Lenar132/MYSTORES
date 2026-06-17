from app import db
from datetime import datetime
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='client')  
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    main_account_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # Связь с движениями
    movements = db.relationship('Movement', backref='user', lazy=True)
    
    # Связи для мультиаккаунтности
    account_links = db.relationship(
        'AccountLink',
        foreign_keys='AccountLink.user_id',
        back_populates='user',
        lazy='dynamic'
    )
    
    # Связь с главным аккаунтом (если это дополнительный)
    main_account = db.relationship('User', remote_side=[id], foreign_keys=[main_account_id])
    
    # Права доступа
    def can_add_product(self):
        return self.role in ['admin', 'storekeeper']
    
    def can_sell(self):
        return self.role in ['admin', 'manager', 'storekeeper']
    
    def can_view_reports(self):
        return self.role in ['admin', 'director', 'accountant', 'viewer']
    
    def can_manage_users(self):
        return self.role == 'admin'
    
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def linked_accounts(self):
        """Возвращает список связанных аккаунтов"""
        return [link.linked_user for link in self.account_links if link.linked_user]
    
    def __repr__(self):
        return f'<User {self.username}>'


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    article = db.Column(db.String(50), unique=True)
    quantity = db.Column(db.Float, default=0)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50))
    unit = db.Column(db.String(10), default='шт')
    manufacturer = db.Column(db.String(100))
    min_stock = db.Column(db.Float, default=5)
    location = db.Column(db.String(50))
    
    movements = db.relationship('Movement', backref='product', lazy=True)
    
    def __repr__(self):
        return f'<Product {self.name}>'


class Movement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(10))
    quantity = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    comment = db.Column(db.String(200))
    
    def __repr__(self):
        return f'<Movement {self.type} {self.quantity}>'


class AccountLink(db.Model):
    """Связь между аккаунтами пользователя"""
    __tablename__ = 'account_link'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    linked_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связи
    user = db.relationship('User', foreign_keys=[user_id], back_populates='account_links')
    linked_user = db.relationship('User', foreign_keys=[linked_user_id])
    
    def __repr__(self):
        return f'<AccountLink {self.user_id} -> {self.linked_user_id}>'