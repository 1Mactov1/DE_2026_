import os
import csv
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, User, Book, Order

app = Flask(__name__)
app.secret_key = 'super-secret-key-change-it'

# Настройка SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'shop.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# ---------- Функция импорта CSV (универсальная) ----------
def import_file(filename, model, expected_headers, mapping=None, converters=None):
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.isfile(filepath):
        print(f"⚠️ Файл {filename} не найден.")
        return

    try:
        with open(filepath, encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames

            if mapping is None:
                mapping = {h: h for h in expected_headers}

            if not all(col in headers for col in mapping.values()):
                print(f"⚠️ Заголовки в {filename} не распознаны. Пропускаем.")
                return

            converters = converters or {}
            for row in reader:
                data = {}
                for model_field, csv_field in mapping.items():
                    value = row.get(csv_field, '')
                    if model_field in converters:
                        value = converters[model_field](value)
                    data[model_field] = value

                if model == Book and not data.get('image_path'):
                    data['image_path'] = 'static/picture.png'

                db.session.add(model(**data))
            db.session.commit()
            print(f"✅ {filename} загружен.")
    except Exception as e:
        print(f"❌ Ошибка {filename}: {e}")
        db.session.rollback()

def import_csv():
    if User.query.first() is not None:
        return

    import_file('users.csv', User,
                ['login', 'password', 'full_name', 'role'])

    import_file('books.csv', Book,
                ['name', 'category', 'description', 'manufacturer',
                 'supplier', 'price', 'unit', 'stock', 'discount', 'image_path'],
                mapping={
                    'name': 'name', 'category': 'category', 'description': 'description',
                    'manufacturer': 'manufacturer', 'supplier': 'supplier',
                    'price': 'price', 'unit': 'unit', 'stock': 'stock',
                    'discount': 'discount', 'image_path': 'image_path'
                },
                converters={
                    'price': float, 'stock': int, 'discount': float
                })

    import_file('orders.csv', Order,
                ['book_id', 'user_id', 'status', 'address', 'order_date', 'delivery_date'],
                converters={
                    'book_id': int, 'user_id': int
                })

with app.app_context():
    db.create_all()
    import_csv()

# ---------- Вспомогательные функции ----------
def get_current_user():
    user_id = session.get('user_id')
    if user_id:
        return db.session.get(User, user_id)
    return None

@app.context_processor
def inject_user():
    return {'user': get_current_user()}

def role_required(roles):
    def decorator(f):
        @wraps(f)  # <-- ЭТО ГЛАВНОЕ: сохраняет имя функции
        def wrapped(*args, **kwargs):
            user = get_current_user()
            if not user or user.role not in roles:
                flash('Доступ запрещён', 'danger')
                return redirect(url_for('catalog'))
            return f(*args, **kwargs)
        return wrapped
    return decorator

# ---------- Маршруты ----------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form.get('login')
        password = request.form.get('password')
        user = User.query.filter_by(login=login, password=password).first()
        if user:
            session['user_id'] = user.id
            flash('Вход выполнен', 'success')
            return redirect(url_for('catalog'))
        else:
            flash('Неверный логин или пароль', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    was_logged_in = session.get('user_id') is not None
    session.clear()
    if was_logged_in:
        flash('Вы вышли из системы', 'info')
    next_url = request.args.get('next')
    return redirect(next_url) if next_url else redirect(url_for('login'))

@app.route('/catalog')
def catalog():
    user = get_current_user()
    query = Book.query

    if user and user.role in ['manager', 'admin']:
        search = request.args.get('search', '')
        if search:
            query = query.filter(Book.name.ilike(f'%{search}%'))
        supplier = request.args.get('supplier', '')
        if supplier and supplier != 'Все поставщики':
            query = query.filter(Book.supplier == supplier)
        sort = request.args.get('sort', '')
        if sort == 'stock_asc':
            query = query.order_by(Book.stock.asc())
        elif sort == 'stock_desc':
            query = query.order_by(Book.stock.desc())

    books = query.all()
    suppliers = db.session.query(Book.supplier).distinct().all()
    suppliers = [s[0] for s in suppliers if s[0]]

    return render_template('catalog.html',
                           books=books,
                           suppliers=suppliers,
                           search=request.args.get('search', ''),
                           supplier_selected=request.args.get('supplier', ''),
                           sort_selected=request.args.get('sort', ''))

@app.route('/add_book', methods=['GET', 'POST'])
@role_required(['admin'])
def add_book():
    # Получаем списки для выпадающих списков
    categories = db.session.query(Book.category).distinct().order_by(Book.category).all()
    suppliers = db.session.query(Book.supplier).distinct().order_by(Book.supplier).all()
    categories = [c[0] for c in categories if c[0]]
    suppliers = [s[0] for s in suppliers if s[0]]

    if request.method == 'POST':
        book = Book(
            name=request.form['name'],
            category=request.form['category'],
            description=request.form['description'],
            manufacturer=request.form['manufacturer'],
            supplier=request.form['supplier'],
            price=float(request.form['price']),
            unit=request.form['unit'],
            stock=int(request.form['stock']),
            discount=float(request.form.get('discount', 0)),
        )
        db.session.add(book)
        db.session.commit()
        flash('Книга добавлена', 'success')
        return redirect(url_for('catalog'))
    return render_template('add_edit_book.html', book=None, mode='add',
                           categories=categories, suppliers=suppliers)

@app.route('/edit_book/<int:id>', methods=['GET', 'POST'])
@role_required(['admin'])
def edit_book(id):
    book = Book.query.get_or_404(id)
    categories = db.session.query(Book.category).distinct().order_by(Book.category).all()
    suppliers = db.session.query(Book.supplier).distinct().order_by(Book.supplier).all()
    categories = [c[0] for c in categories if c[0]]
    suppliers = [s[0] for s in suppliers if s[0]]

    if request.method == 'POST':
        book.name = request.form['name']
        book.category = request.form['category']
        book.description = request.form['description']
        book.manufacturer = request.form['manufacturer']
        book.supplier = request.form['supplier']
        book.price = float(request.form['price'])
        book.unit = request.form['unit']
        book.stock = int(request.form['stock'])
        book.discount = float(request.form.get('discount', 0))
        db.session.commit()
        flash('Книга обновлена', 'success')
        return redirect(url_for('catalog'))
    return render_template('add_edit_book.html', book=book, mode='edit',
                           categories=categories, suppliers=suppliers)

@app.route('/delete_book/<int:id>', methods=['POST'])
@role_required(['admin'])
def delete_book(id):
    book = Book.query.get_or_404(id)
    if Order.query.filter_by(book_id=id).first():
        flash('Нельзя удалить книгу, которая присутствует в заказах', 'danger')
    else:
        db.session.delete(book)
        db.session.commit()
        flash('Книга удалена', 'success')
    return redirect(url_for('catalog'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)