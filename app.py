import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "chayangkun_flower_secret"

# 1. เชื่อมต่อฐานข้อมูลโดยใช้ os.path เพื่อรองรับ Windows และ PythonAnywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'flowers_store.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# --- ROUTES ---

@app.route('/')
def index():
    conn = get_db_connection()
    # ดึงข้อมูลสินค้าพร้อมชื่อหมวดหมู่
    flowers = conn.execute('''
        SELECT f.*, c.category_name 
        FROM Flowers f 
        JOIN Categories c ON f.category_id = c.category_id
    ''').fetchall()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return render_template('index.html', flowers=flowers, categories=categories)

# --- CRUD สำหรับ Flowers ---

@app.route('/flower/add', methods=['POST'])
def add_flower():
    name = request.form['flower_name']
    cat_id = request.form['category_id']
    price = request.form['price']
    stock = request.form['quantity_in_stock']
    color = request.form['color']
    desc = request.form['description']
    
    conn = get_db_connection()
    conn.execute('''INSERT INTO Flowers (flower_name, category_id, price, quantity_in_stock, color, description) 
                    VALUES (?, ?, ?, ?, ?, ?)''', (name, cat_id, price, stock, color, desc))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/flower/edit/<int:id>', methods=['POST'])
def edit_flower(id):
    name = request.form['flower_name']
    price = request.form['price']
    stock = request.form['quantity_in_stock']
    
    conn = get_db_connection()
    conn.execute('UPDATE Flowers SET flower_name=?, price=?, quantity_in_stock=? WHERE flower_id=?', 
                 (name, price, stock, id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/flower/delete/<int:id>')
def delete_flower(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Flowers WHERE flower_id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# --- CRUD สำหรับ Categories ---

@app.route('/category/add', methods=['POST'])
def add_category():
    name = request.form['category_name']
    desc = request.form['description']
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Categories (category_name, description) VALUES (?, ?)', (name, desc))
        conn.commit()
    except sqlite3.IntegrityError:
        flash("หมวดหมู่นี้มีอยู่แล้ว!")
    conn.close()
    return redirect(url_for('index'))

@app.route('/category/delete/<int:id>')
def delete_category(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Categories WHERE category_id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)