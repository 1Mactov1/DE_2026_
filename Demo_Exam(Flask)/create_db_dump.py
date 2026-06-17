# create_db_dump.py
import sqlite3
import os

DB_PATH = 'instance/shop.db'
DUMP_PATH = 'database_dump.sql'

def dump_database():
    if not os.path.exists(DB_PATH):
        print(f"❌ База данных не найдена: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    with open(DUMP_PATH, 'w', encoding='utf-8') as f:
        f.write("-- Дамп базы данных shop.db\n")
        f.write("-- Создан автоматически\n\n")
        f.write("-- Схема таблиц\n")
        for line in conn.iterdump():
            if line.startswith('CREATE TABLE') or line.startswith('INSERT INTO'):
                f.write(line + '\n')

    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    with open(DUMP_PATH, 'w', encoding='utf-8') as f:
        f.write("-- Дамп базы данных shop.db\n")
        f.write("-- Создан автоматически\n\n")
        for table in tables:
            table_name = table[0]
            # Получаем CREATE TABLE
            cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            create_sql = cursor.fetchone()[0]
            f.write(f"{create_sql};\n\n")
            # Получаем данные
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            if rows:
                # Получаем имена колонок
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = [col[1] for col in cursor.fetchall()]
                placeholders = ','.join(['?'] * len(columns))
                insert_sql = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders});"
                for row in rows:
                    # Экранируем строки
                    escaped_row = []
                    for val in row:
                        if val is None:
                            escaped_row.append('NULL')
                        elif isinstance(val, str):
                            escaped_row.append(f"'{val.replace("'", "''")}'")
                        else:
                            escaped_row.append(str(val))
                    f.write(f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({','.join(escaped_row)});\n")
                f.write("\n")
        f.write("-- Конец дампа\n")

    print(f"✅ Дамп базы данных создан: {DUMP_PATH}")

if __name__ == '__main__':
    dump_database()