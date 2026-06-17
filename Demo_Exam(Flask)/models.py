from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    orders = db.relationship('Order', backref='user', lazy=True)

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    description = db.Column(db.Text)
    manufacturer = db.Column(db.String(100))
    supplier = db.Column(db.String(100))
    price = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20))
    stock = db.Column(db.Integer, default=0)
    discount = db.Column(db.Float, default=0.0)
    image_path = db.Column(db.String(200), default='static/picture.png')

    orders = db.relationship('Order', backref='book', lazy=True)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), default='новый')
    address = db.Column(db.String(200))
    order_date = db.Column(db.String(20))
    delivery_date = db.Column(db.String(20))