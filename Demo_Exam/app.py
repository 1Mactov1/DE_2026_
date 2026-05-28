import os
import csv
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import Toy, User
from repository import ToyRepository, UserRepository, OrderRepository
from services import ToyService, UserService
from dto import ToyDTO

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['DATABASE'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'shop.db')

# Инициализация БД и импорт данных
def init_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        login TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        full_name TEXT NOT NULL,
                        role TEXT NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS toys (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        description TEXT,
                        manufacturer TEXT,
                        supplier TEXT,
                        price REAL NOT NULL,
                        unit TEXT,
                        stock INTEGER NOT NULL,
                        discount REAL DEFAULT 0,
                        image_path TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS orders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        toy_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        status TEXT NOT NULL,
                        address TEXT,
                        order_date TEXT,
                        delivery_date TEXT,
                        FOREIGN KEY (toy_id) REFERENCES toys(id),
                        FOREIGN KEY (user_id) REFERENCES users(id))''')
    conn.commit()
    conn.close()

def import_data():
    # Импорт пользователей
    if os.path.exists('data/import/users.csv'):
        with open('data/import/users.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                repo = UserRepository(app.config['DATABASE'])
                if not repo.get_by_login(row['login']):
                    repo.add(User(id=None, login=row['login'], password=row['password'],
                                  full_name=row['full_name'], role=row['role']))
    # Импорт игрушек
    if os.path.exists('data/import/toys.csv'):
        with open('data/import/toys.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                repo = ToyRepository(app.config['DATABASE'])
                if not repo.get_by_name(row['name']):
                    repo.add(Toy(id=None, name=row['name'], category=row['category'],
                                 description=row.get('description', ''),
                                 manufacturer=row.get('manufacturer', ''),
                                 supplier=row.get('supplier', ''),
                                 price=float(row['price']), unit=row.get('unit', 'шт.'),
                                 stock=int(row['stock']), discount=float(row.get('discount', 0)),
                                 image_path=row.get('image_path', '')))
    # Импорт заказов
    if os.path.exists('data/import/orders.csv'):
        with open('data/import/orders.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                repo = OrderRepository(app.config['DATABASE'])
                repo.add_raw(row['toy_id'], row['user_id'], row['status'],
                             row.get('address', ''), row.get('order_date', ''),
                             row.get('delivery_date', ''))

init_db()
import_data()

# Контроллеры
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('products'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        user_service = UserService(app.config['DATABASE'])
        user = user_service.authenticate(login, password)
        if user:
            session['user_id'] = user.id
            session['user_role'] = user.role
            session['user_name'] = user.full_name
            return redirect(url_for('products'))
        else:
            flash('Неверный логин или пароль')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        full_name = request.form['full_name']
        user_service = UserService(app.config['DATABASE'])
        if user_service.get_user_by_login(login):
            flash('Пользователь с таким логином уже существует')
        else:
            user_service.register(login, password, full_name)
            flash('Регистрация прошла успешно. Теперь вы можете войти.')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/guest')
def guest():
    session['user_id'] = None
    session['user_role'] = 'guest'
    session['user_name'] = 'Гость'
    return redirect(url_for('products'))

@app.route('/products')
def products():
    if 'user_role' not in session:
        return redirect(url_for('login'))
    
    toy_repo = ToyRepository(app.config['DATABASE'])
    toys = toy_repo.get_all()
    
    query = request.args.get('q', '').strip()
    supplier = request.args.get('supplier', '')
    sort = request.args.get('sort', '')
    
    if query:
        toys = [t for t in toys if query.lower() in t.name.lower() or
                query.lower() in t.description.lower() or
                query.lower() in t.category.lower() or
                query.lower() in t.manufacturer.lower() or
                query.lower() in t.supplier.lower()]
    if supplier and supplier != 'Все поставщики':
        toys = [t for t in toys if t.supplier == supplier]
    if sort == 'asc':
        toys.sort(key=lambda t: t.stock)
    elif sort == 'desc':
        toys.sort(key=lambda t: t.stock, reverse=True)
    
    suppliers = list(set(t.supplier for t in toy_repo.get_all()))
    
    return render_template('products.html', toys=toys, suppliers=suppliers,
                           current_query=query, current_supplier=supplier,
                           current_sort=sort)

@app.route('/admin/products')
def admin_products():
    if 'user_role' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    toy_repo = ToyRepository(app.config['DATABASE'])
    toys = toy_repo.get_all()
    return render_template('products.html', toys=toys, suppliers=[],
                           admin_mode=True)

@app.route('/admin/product/add', methods=['GET', 'POST'])
def add_product():
    if 'user_role' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    toy_service = ToyService(app.config['DATABASE'], app.config['UPLOAD_FOLDER'])
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        description = request.form['description']
        manufacturer = request.form['manufacturer']
        supplier = request.form['supplier']
        price = float(request.form['price'])
        unit = request.form['unit']
        stock = int(request.form['stock'])
        discount = float(request.form['discount'])
        
        image_path = ''
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                image_path = toy_service.save_image(file)
        
        toy = Toy(id=None, name=name, category=category, description=description,
                  manufacturer=manufacturer, supplier=supplier, price=price,
                  unit=unit, stock=stock, discount=discount, image_path=image_path)
        repo = ToyRepository(app.config['DATABASE'])
        repo.add(toy)
        return redirect(url_for('admin_products'))
    return render_template('product_form.html', toy=None)

@app.route('/admin/product/<int:id>/edit', methods=['GET', 'POST'])
def edit_product(id):
    if 'user_role' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    repo = ToyRepository(app.config['DATABASE'])
    toy = repo.get_by_id(id)
    if not toy:
        flash('Товар не найден')
        return redirect(url_for('admin_products'))
    
    toy_service = ToyService(app.config['DATABASE'], app.config['UPLOAD_FOLDER'])
    if request.method == 'POST':
        toy.name = request.form['name']
        toy.category = request.form['category']
        toy.description = request.form['description']
        toy.manufacturer = request.form['manufacturer']
        toy.supplier = request.form['supplier']
        toy.price = float(request.form['price'])
        toy.unit = request.form['unit']
        toy.stock = int(request.form['stock'])
        toy.discount = float(request.form['discount'])
        
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                old_image = toy.image_path
                toy.image_path = toy_service.save_image(file)
                if old_image and os.path.exists(old_image):
                    os.remove(old_image)
        
        repo.update(toy)
        return redirect(url_for('admin_products'))
    
    return render_template('product_form.html', toy=toy)

@app.route('/admin/product/<int:id>/delete')
def delete_product(id):
    if 'user_role' not in session or session['user_role'] != 'admin':
        return redirect(url_for('login'))
    order_repo = OrderRepository(app.config['DATABASE'])
    if order_repo.toy_in_orders(id):
        flash('Нельзя удалить товар, который есть в заказах')
    else:
        repo = ToyRepository(app.config['DATABASE'])
        toy = repo.get_by_id(id)
        if toy and toy.image_path and os.path.exists(toy.image_path):
            os.remove(toy.image_path)
        repo.delete(id)
    return redirect(url_for('admin_products'))

@app.route('/orders')
def orders_list():
    if 'user_role' not in session or session['user_role'] not in ['admin', 'manager']:
        return redirect(url_for('login'))
    order_repo = OrderRepository(app.config['DATABASE'])
    toy_repo = ToyRepository(app.config['DATABASE'])
    orders = order_repo.get_all()
    enriched_orders = []
    for order in orders:
        toy = toy_repo.get_by_id(order.toy_id)
        enriched_orders.append({
            'id': order.id,
            'toy_name': toy.name if toy else 'Неизвестный товар',
            'status': order.status,
            'address': order.address,
            'order_date': order.order_date,
            'delivery_date': order.delivery_date
        })
    return render_template('orders.html', orders=enriched_orders)

if __name__ == '__main__':
    app.run(debug=True)