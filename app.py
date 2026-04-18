import sqlite3
from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(__name__)
DATABASE = 'database.db'

# ฟังก์ชันสำหรับเชื่อมต่อ Database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # ทำให้ดึงข้อมูลออกมาเป็นชื่อคอลัมน์ได้
    return conn

# หน้าแรก: แสดงรายการสินค้าทั้งหมด
@app.route('/')
def index():
    db = get_db()
    # ใช้ JOIN เพื่อเอาชื่อหมวดหมู่มาแสดงแทน ID
    query = '''
        SELECT items.*, categories.name as cat_name 
        FROM items 
        JOIN categories ON items.category_id = categories.id
    '''
    movies = db.execute(query).fetchall()
    db.close()
    return render_template('index.html', movies=movies)

# หน้าเพิ่มสินค้า
@app.route('/add', methods=['GET', 'POST'])
def add_item():
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        stock = request.form['stock']
        category_id = request.form['category_id']
        image = request.form['image'] # แบบง่าย: ใส่เป็น URL รูปภาพ

        db.execute('INSERT INTO items (name, price, stock, category_id, image) VALUES (?, ?, ?, ?, ?)',
                   (name, price, stock, category_id, image))
        db.commit()
        db.close()
        return redirect(url_for('index'))
    
    # ดึง categories ไปแสดงใน Dropdown
    categories = db.execute('SELECT * FROM categories').fetchall()
    return render_template('add.html', categories=categories)

# หน้าแก้ไขสินค้า
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_item(id):
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        stock = request.form['stock']
        category_id = request.form['category_id']
        image = request.form['image']

        db.execute('UPDATE items SET name=?, price=?, stock=?, category_id=?, image=? WHERE id=?',
                   (name, price, stock, category_id, image, id))
        db.commit()
        db.close()
        return redirect(url_for('index'))

    item = db.execute('SELECT * FROM items WHERE id = ?', (id,)).fetchone()
    categories = db.execute('SELECT * FROM categories').fetchall()
    return render_template('edit.html', item=item, categories=categories)

# ลบสินค้า
@app.route('/delete/<int:id>')
def delete_item(id):
    db = get_db()
    db.execute('DELETE FROM items WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
