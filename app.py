from flask import Flask, request, render_template, redirect
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        odometer REAL,
        fuel_amount REAL,
        fuel_price REAL
    )''')
    conn.commit()
    conn.close()

@app.route('/add_record', methods=['POST'])
def add_record():
    date = request.form['date']
    odometer = request.form['odometer']
    fuel_amount = request.form['fuelAmount']
    fuel_price = request.form['fuelPrice']
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    c.execute("INSERT INTO records (date, odometer, fuel_amount, fuel_price) VALUES (?, ?, ?, ?)",
              (date, odometer, fuel_amount, fuel_price))
    conn.commit()
    conn.close()
    return "Record saved!"

def init_db():
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )''')
    conn.commit()
    conn.close()

@app.route('/register', methods=['POST'])
def register():
    name = request.form['registerName']
    email = request.form['registerEmail']
    password = request.form['registerPassword']
    conn = sqlite3.connect('fuel.db')
    c = conn.cursor()
    c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, password))
    conn.commit()
    conn.close()
    return redirect('/dashboard.html')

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
        return redirect('/dashboard.html')
    else:
        return "Login failed", 401
    
if __name__ == '__main__':
    init_db()
    app.run(debug=True)