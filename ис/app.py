import os
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, g

app = Flask(__name__)
app.secret_key = 'cyberarena-secret-key-2025'
DATABASE = 'cyberclub.db'

TARIFFS_DATA = [
    ('Почасовой Стандарт', 60, 150.00),
    ('Почасовой VIP', 60, 300.00),
    ('2 часа Стандарт', 120, 260.00),
    ('3 часа Стандарт', 180, 380.00),
    ('Дневной пакет 5 часов', 300, 550.00),
    ('Утренний пакет (08:00–14:00)', 360, 450.00),
    ('Студенческий (будни до 16:00, 3 ч)', 180, 280.00),
    ('Ночной пакет (22:00–08:00)', 600, 850.00),
    ('Абонемент 10 часов Стандарт', 600, 1200.00),
    ('Выходные (пакет 12 часов)', 720, 1100.00),
    ('VIP 3 часа', 180, 750.00),
    ('VIP Ночной безлимит', 600, 1500.00),
    ('Киберспортивный буткемп (10 ч VIP)', 600, 2200.00),
    ('PS5 1 час', 60, 250.00),
    ('PS5 3 часа + 2 геймпада', 180, 650.00),
    ('Суточный безлимит 24/7', 1440, 1800.00),
]

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    cur = db.cursor()
    cur.executescript('''
        CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name VARCHAR(100) NOT NULL,
            phone VARCHAR(20) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            balance DECIMAL(10,2) DEFAULT 0.00,
            role VARCHAR(20) DEFAULT 'client'
        );
        CREATE TABLE IF NOT EXISTS Zones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL,
            hourly_rate DECIMAL(10,2) NOT NULL,
            specs TEXT
        );
        CREATE TABLE IF NOT EXISTS Computers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zone_id INTEGER NOT NULL,
            pc_number INTEGER NOT NULL,
            status VARCHAR(20) DEFAULT 'free',
            FOREIGN KEY(zone_id) REFERENCES Zones(id)
        );
        CREATE TABLE IF NOT EXISTS tariffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL,
            duration_minutes INTEGER NOT NULL,
            price DECIMAL(10,2) NOT NULL
        );
        CREATE TABLE IF NOT EXISTS Bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            computer_id INTEGER NOT NULL,
            tariff_id INTEGER NOT NULL,
            start_time DATETIME NOT NULL,
            end_time DATETIME NOT NULL,
            total_price DECIMAL(10,2) NOT NULL,
            status VARCHAR(20) DEFAULT 'active',
            FOREIGN KEY(user_id) REFERENCES Users(id),
            FOREIGN KEY(computer_id) REFERENCES Computers(id),
            FOREIGN KEY(tariff_id) REFERENCES tariffs(id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL,
            item_name VARCHAR(100) NOT NULL,
            quantity INTEGER NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            FOREIGN KEY(booking_id) REFERENCES Bookings(id)
        );
    ''')

    cur.execute("SELECT COUNT(*) FROM Users")
    if cur.fetchone()[0] == 0:
        cur.executescript('''
            INSERT INTO Users (full_name, phone, email, password_hash, balance, role) VALUES
            ('Администратор', '+7-999-000-00-00', 'admin@club.ru', 'admin123', 10000.00, 'admin'),
            ('Иван Петров', '+7-999-111-22-33', 'ivan@mail.ru', '123456', 5000.00, 'client');
        ''')

    cur.execute("SELECT COUNT(*) FROM Zones")
    if cur.fetchone()[0] == 0:
        cur.executescript('''
            INSERT INTO Zones (name, hourly_rate, specs) VALUES
            ('Standard', 150.00, 'RTX 3060 / i5-12400F / 16GB RAM / 144Hz'),
            ('VIP', 300.00, 'RTX 4070 Ti / i7-13700K / 32GB RAM / 240Hz'),
            ('PS5 Zone', 250.00, 'PlayStation 5 / 4K TV 55" / 2 геймпада');
        ''')

    cur.execute("SELECT COUNT(*) FROM Computers")
    if cur.fetchone()[0] == 0:
        cur.executescript('''
            INSERT INTO Computers (zone_id, pc_number, status) VALUES
            (1, 1, 'free'), (1, 2, 'free'), (1, 3, 'busy'),
            (2, 1, 'free'), (2, 2, 'free'),
            (3, 1, 'free');
        ''')

    for name, duration, price in TARIFFS_DATA:
        cur.execute("SELECT id FROM tariffs WHERE name=?", (name,))
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO tariffs (name, duration_minutes, price) VALUES (?, ?, ?)",
                (name, duration, price)
            )

    db.commit()
    db.close()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Необходимо войти в аккаунт', 'error')
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Доступ запрещён', 'error')
            return redirect(url_for('index'))
        db = get_db()
        user = db.execute("SELECT role FROM Users WHERE id=?", (session['user_id'],)).fetchone()
        if not user or user['role'] != 'admin':
            flash('Доступ запрещён', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated

@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        db = get_db()
        row = db.execute("SELECT * FROM Users WHERE id=?", (session['user_id'],)).fetchone()
        if row:
            user = dict(row)
    return dict(current_user=user)

@app.route('/')
def index():
    db = get_db()
    zones = [dict(r) for r in db.execute("SELECT * FROM Zones").fetchall()]
    computers = [dict(r) for r in db.execute("SELECT * FROM Computers").fetchall()]
    tariffs = [dict(r) for r in db.execute("SELECT * FROM tariffs ORDER BY duration_minutes, price").fetchall()]
    for z in zones:
        z['computers'] = [c for c in computers if c['zone_id'] == z['id']]
    return render_template('index.html', zones=zones, computers=computers, tariffs=tariffs)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        if not all([full_name, phone, email, password]):
            flash('Заполните все поля', 'error')
            return render_template('register.html')
        db = get_db()
        try:
            db.execute(
                "INSERT INTO Users (full_name, phone, email, password_hash, balance, role) VALUES (?, ?, ?, ?, ?, ?)",
                (full_name, phone, email, password, 500.00, 'client')
            )
            db.commit()
            flash('Регистрация успешна! Бонус 500 ₽ зачислен на баланс.', 'success')
            return redirect(url_for('login_page'))
        except sqlite3.IntegrityError:
            flash('Пользователь с таким email уже существует', 'error')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        db = get_db()
        user = db.execute("SELECT * FROM Users WHERE email=? AND password_hash=?", (email, password)).fetchone()
        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            flash(f'Добро пожаловать, {user["full_name"]}!', 'success')
            return redirect(url_for('index'))
        flash('Неверный email или пароль', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из аккаунта', 'success')
    return redirect(url_for('index'))

@app.route('/bookings')
@login_required
def bookings_page():
    db = get_db()
    rows = db.execute("""
        SELECT b.*, z.name as zone_name, c.pc_number, t.name as tariff_name, t.duration_minutes
        FROM Bookings b
        JOIN Computers c ON b.computer_id = c.id
        JOIN Zones z ON c.zone_id = z.id
        JOIN tariffs t ON b.tariff_id = t.id
        WHERE b.user_id = ?
        ORDER BY b.id DESC
    """, (session['user_id'],)).fetchall()
    bookings = []
    for r in rows:
        b = dict(r)
        b['orders'] = [dict(o) for o in db.execute("SELECT * FROM orders WHERE booking_id=?", (b['id'],)).fetchall()]
        bookings.append(b)
    return render_template('bookings.html', bookings=bookings)

@app.route('/admin')
@admin_required
def admin_page():
    db = get_db()
    users = [dict(r) for r in db.execute("SELECT * FROM Users").fetchall()]
    zones = [dict(r) for r in db.execute("SELECT * FROM Zones").fetchall()]
    tariffs = [dict(r) for r in db.execute("SELECT * FROM tariffs ORDER BY duration_minutes, price").fetchall()]
    computers = [dict(r) for r in db.execute("""
        SELECT c.*, z.name as zone_name FROM Computers c JOIN Zones z ON c.zone_id = z.id
    """).fetchall()]
    bookings = [dict(r) for r in db.execute("""
        SELECT b.*, u.full_name, c.pc_number, z.name as zone_name, t.name as tariff_name
        FROM Bookings b
        JOIN Users u ON b.user_id = u.id
        JOIN Computers c ON b.computer_id = c.id
        JOIN Zones z ON c.zone_id = z.id
        JOIN tariffs t ON b.tariff_id = t.id
        ORDER BY b.id DESC
    """).fetchall()]
    orders = [dict(r) for r in db.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()]
    return render_template('admin.html', users=users, zones=zones, tariffs=tariffs, computers=computers, bookings=bookings, orders=orders)

@app.route('/api/book', methods=['POST'])
@login_required
def api_book():
    data = request.get_json()
    computer_id = data.get('computer_id')
    tariff_id = data.get('tariff_id')
    start_time_str = data.get('start_time')
    db = get_db()
    user = db.execute("SELECT * FROM Users WHERE id=?", (session['user_id'],)).fetchone()
    tariff = db.execute("SELECT * FROM tariffs WHERE id=?", (tariff_id,)).fetchone()
    computer = db.execute("SELECT * FROM Computers WHERE id=?", (computer_id,)).fetchone()
    if not tariff or not computer:
        return jsonify({'error': 'Неверные данные'}), 400
    if computer['status'] != 'free':
        return jsonify({'error': 'Компьютер уже занят'}), 400
    if user['balance'] < tariff['price']:
        return jsonify({'error': 'Недостаточно средств на балансе'}), 400
    start = datetime.strptime(start_time_str, '%Y-%m-%dT%H:%M')
    end = start + timedelta(minutes=tariff['duration_minutes'])
    db.execute(
        "INSERT INTO Bookings (user_id, computer_id, tariff_id, start_time, end_time, total_price, status) VALUES (?, ?, ?, ?, ?, ?, 'active')",
        (session['user_id'], computer_id, tariff_id,
         start.strftime('%Y-%m-%d %H:%M'), end.strftime('%Y-%m-%d %H:%M'), tariff['price'])
    )
    db.execute("UPDATE Users SET balance = balance - ? WHERE id = ?", (tariff['price'], session['user_id']))
    db.execute("UPDATE Computers SET status = 'busy' WHERE id = ?", (computer_id,))
    db.commit()
    return jsonify({'success': True})

@app.route('/api/order', methods=['POST'])
@login_required
def api_order():
    data = request.get_json()
    booking_id = data.get('booking_id')
    item_name = data.get('item_name')
    quantity = int(data.get('quantity', 1))
    price = float(data.get('price', 0))
    db = get_db()
    booking = db.execute("SELECT * FROM Bookings WHERE id=? AND user_id=?", (booking_id, session['user_id'])).fetchone()
    if not booking:
        return jsonify({'error': 'Бронь не найдена'}), 404
    total = price * quantity
    user = db.execute("SELECT * FROM Users WHERE id=?", (session['user_id'],)).fetchone()
    if user['balance'] < total:
        return jsonify({'error': 'Недостаточно средств'}), 400
    db.execute("INSERT INTO orders (booking_id, item_name, quantity, price) VALUES (?, ?, ?, ?)",
               (booking_id, item_name, quantity, total))
    db.execute("UPDATE Users SET balance = balance - ? WHERE id = ?", (total, session['user_id']))
    db.execute("UPDATE Bookings SET total_price = total_price + ? WHERE id = ?", (total, booking_id))
    db.commit()
    return jsonify({'success': True})

@app.route('/api/cancel/<int:booking_id>', methods=['POST'])
@login_required
def api_cancel(booking_id):
    db = get_db()
    booking = db.execute("SELECT * FROM Bookings WHERE id=? AND user_id=?", (booking_id, session['user_id'])).fetchone()
    if not booking or booking['status'] != 'active':
        return jsonify({'error': 'Невозможно отменить'}), 400
    db.execute("UPDATE Bookings SET status='cancelled' WHERE id=?", (booking_id,))
    db.execute("UPDATE Computers SET status='free' WHERE id=?", (booking['computer_id'],))
    db.execute("UPDATE Users SET balance = balance + ? WHERE id = ?", (booking['total_price'], session['user_id']))
    db.commit()
    return jsonify({'success': True})

@app.route('/api/admin/computer/<int:computer_id>/status', methods=['POST'])
@admin_required
def api_admin_computer_status(computer_id):
    data = request.get_json()
    status = data.get('status')
    db = get_db()
    db.execute("UPDATE Computers SET status=? WHERE id=?", (status, computer_id))
    db.commit()
    return jsonify({'success': True})

@app.route('/api/admin/user/<int:user_id>/balance', methods=['POST'])
@admin_required
def api_admin_user_balance(user_id):
    data = request.get_json()
    amount = float(data.get('amount', 0))
    db = get_db()
    db.execute("UPDATE Users SET balance = balance + ? WHERE id=?", (amount, user_id))
    db.commit()
    return jsonify({'success': True})

init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)