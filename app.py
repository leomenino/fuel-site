from flask import Flask, request, render_template, redirect, url_for, flash, session
import sqlite3
import datetime


app = Flask(__name__)
app.secret_key = 'your_secret_key'

def init_db():
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    # Create users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )''')
    # Create records table
    c.execute('''CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        date TEXT,
        odometer REAL,
        fuel_amount REAL,
        fuel_price REAL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')
    conn.commit()
    conn.close()

@app.route('/add_record', methods=['POST'])
def add_record():
    user_id = session.get('user_id')
    if not user_id:
        flash('Please log in to add a record.', 'error')
        return redirect(url_for('index'))
    date = request.form['date']
    odometer = request.form['odometer']
    fuel_amount = request.form['fuelAmount']
    fuel_price = request.form['fuelPrice']
    
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    c.execute("INSERT INTO records (user_id, date, odometer, fuel_amount, fuel_price) VALUES (?, ?, ?, ?, ?)",
              (user_id, date, odometer, fuel_amount, fuel_price))
    conn.commit()
    conn.close()
    flash('Record saved!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/register', methods=['POST'])
def register():
    name = request.form['registerName']
    email = request.form['registerEmail']
    password = request.form['registerPassword']
    # You should hash the password in production!

    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    # Check if email already exists
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    if c.fetchone():
        conn.close()
        flash('Email already registered. Please use another email or login.', 'error')
        return redirect(url_for('index'))  # Or wherever your main page is
    # Insert new user
    c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, password))
    conn.commit()
    conn.close()
    flash('Registration successful! Welcome!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['POST'])
def login():
    email = request.form['loginEmail']
    password = request.form['loginPassword']
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
    user = c.fetchone()
    conn.close()
    if user:
        session['user_id'] = user[0]
        flash('Login successful! Welcome back!', 'success')
        return redirect(url_for('dashboard'))
    else:
        flash('Invalid credentials. Please try again.', 'error')
        return redirect(url_for('index'))  

@app.route('/dashboard')
def dashboard():
    user_id = session.get('user_id')
    if not user_id:
        flash('You must be logged in to view the dashboard.', 'error')
        return redirect(url_for('index'))
    conn = sqlite3.connect('fuel.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM records WHERE user_id=? ORDER BY date", (user_id,))
    records = c.fetchall()
    conn.close()

    # Calcular stats atuais
    total_distance = 0
    total_fuel = 0
    total_cost = 0
    avg_consumption = 0

    if records:
        odometers = [float(r['odometer']) for r in records if r['odometer'] not in (None, '', ' ')]
        total_fuel = sum(float(r['fuel_amount']) for r in records if r['fuel_amount'] not in (None, '', ' '))
        total_cost = sum(
            float(r['fuel_amount']) * float(r['fuel_price'])
            for r in records
            if r['fuel_amount'] not in (None, '', ' ') and r['fuel_price'] not in (None, '', ' ')
        )
        total_distance = max(odometers) - min(odometers) if len(odometers) > 1 else 0
        avg_consumption = (total_fuel / total_distance * 100) if total_distance > 0 else 0

    # Calcular consumo médio do mês atual e do mês anterior
    now = datetime.datetime.now()
    this_month = now.strftime('%Y-%m')
    last_month = (now.replace(day=1) - datetime.timedelta(days=1)).strftime('%Y-%m')

    def month_stats(month):
        month_records = [r for r in records if r['date'].startswith(month)]
        valid_odometers = [float(r['odometer']) for r in month_records if r['odometer'] not in (None, '', ' ')]
        if len(valid_odometers) < 2:
            return 0
        distance = max(valid_odometers) - min(valid_odometers)
        fuel = sum(float(r['fuel_amount']) for r in month_records if r['fuel_amount'] not in (None, '', ' '))
        return (fuel / distance * 100) if distance > 0 else 0

    avg_this_month = month_stats(this_month)
    avg_last_month = month_stats(last_month)
    diff_from_last_month = round(avg_this_month - avg_last_month, 2)

    def month_distance(month):
        month_records = [r for r in records if r['date'].startswith(month)]
        odometers = [float(r['odometer']) for r in month_records if r['odometer'] not in (None, '', ' ')]
        if len(odometers) < 2:
            return 0
        return max(odometers) - min(odometers)

    distance_this_month = month_distance(this_month)
    distance_last_month = month_distance(last_month)
    diff_distance = round(distance_this_month - distance_last_month, 2)

    def month_cost(month):
        month_records = [r for r in records if r['date'].startswith(month)]
        return sum(
            float(r['fuel_amount']) * float(r['fuel_price'])
            for r in month_records
            if r['fuel_amount'] not in (None, '', ' ') and r['fuel_price'] not in (None, '', ' ')
        )

    cost_this_month = month_cost(this_month)
    cost_last_month = month_cost(last_month)
    diff_cost = round(cost_this_month - cost_last_month, 2)

    return render_template(
        'dashboard.html',
        records=records,
        diff_distance=diff_distance,
        diff_cost=diff_cost,
        total_distance=round(total_distance, 2),
        total_fuel=round(total_fuel, 2),
        total_cost=round(total_cost, 2),
        avg_consumption=round(avg_consumption, 2),
        diff_from_last_month=diff_from_last_month,
        user_name=user['name'] if 'user' in locals() and user else 'User'
    )



@app.route('/')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)