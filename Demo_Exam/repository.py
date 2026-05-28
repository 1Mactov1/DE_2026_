import sqlite3
from models import Toy, User, Order

class ToyRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def add(self, toy):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO toys (name, category, description, manufacturer,
                          supplier, price, unit, stock, discount, image_path)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                       (toy.name, toy.category, toy.description, toy.manufacturer,
                        toy.supplier, toy.price, toy.unit, toy.stock, toy.discount,
                        toy.image_path))
        conn.commit()
        conn.close()

    def get_by_id(self, id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM toys WHERE id = ?', (id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return self._row_to_toy(row)
        return None

    def get_by_name(self, name):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM toys WHERE name = ?', (name,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_toy(row) if row else None

    def get_all(self):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM toys')
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_toy(r) for r in rows]

    def update(self, toy):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''UPDATE toys SET name=?, category=?, description=?, manufacturer=?,
                          supplier=?, price=?, unit=?, stock=?, discount=?, image_path=?
                          WHERE id=?''',
                       (toy.name, toy.category, toy.description, toy.manufacturer,
                        toy.supplier, toy.price, toy.unit, toy.stock, toy.discount,
                        toy.image_path, toy.id))
        conn.commit()
        conn.close()

    def delete(self, id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM toys WHERE id = ?', (id,))
        conn.commit()
        conn.close()

    def _row_to_toy(self, row):
        return Toy(id=row[0], name=row[1], category=row[2], description=row[3],
                   manufacturer=row[4], supplier=row[5], price=row[6], unit=row[7],
                   stock=row[8], discount=row[9], image_path=row[10])


class UserRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def add(self, user):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (login, password, full_name, role) VALUES (?, ?, ?, ?)',
                       (user.login, user.password, user.full_name, user.role))
        conn.commit()
        conn.close()

    def get_by_login(self, login):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE login = ?', (login,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(id=row[0], login=row[1], password=row[2],
                        full_name=row[3], role=row[4])
        return None


class OrderRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def add_raw(self, toy_id, user_id, status, address, order_date, delivery_date):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO orders (toy_id, user_id, status, address,
                          order_date, delivery_date) VALUES (?, ?, ?, ?, ?, ?)''',
                       (toy_id, user_id, status, address, order_date, delivery_date))
        conn.commit()
        conn.close()

    def toy_in_orders(self, toy_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM orders WHERE toy_id = ?', (toy_id,))
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0

    # НОВЫЙ МЕТОД
    def get_all(self):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM orders')
        rows = cursor.fetchall()
        conn.close()
        return [Order(id=r[0], toy_id=r[1], user_id=r[2], status=r[3],
                      address=r[4], order_date=r[5], delivery_date=r[6]) for r in rows]