import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "dinequick_secret_hackathon_key"
DATABASE = "dinequick.db"

# -------------------------------------------------------------------------
# DATABASE INITIALIZATION & HELPER FUNCTIONS
# -------------------------------------------------------------------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    # Force creation if it doesn't exist, or safely build schemas
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'User'
        )
    ''')
    
    # 2. Menu Items Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            available INTEGER DEFAULT 1
        )
    ''')
    
    # 3. Orders Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Placed',
            subtotal REAL NOT NULL,
            cgst REAL NOT NULL,
            sgst REAL NOT NULL,
            service_charge REAL NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    
    # 4. Order Items Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        )
    ''')
    
    # 5. Configurations Table (Tax details)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS configurations (
            key TEXT PRIMARY KEY,
            value REAL NOT NULL
        )
    ''')
    
    # --- FIX: CLEAR OUT COEXISTING PLAIN-TEXT USERS TO RE-SEED SECURE HASHES ---
    cursor.execute("DELETE FROM users WHERE username IN ('admin', 'user')")
    
    admin_pass = generate_password_hash('admin123')
    user_pass = generate_password_hash('user123')
    cursor.execute("INSERT OR IGNORE INTO users (username, email, password, role) VALUES ('admin', 'admin@example.com', ?, 'Admin')", (admin_pass,))
    cursor.execute("INSERT OR IGNORE INTO users (username, email, password, role) VALUES ('user', 'user@example.com', ?, 'User')", (user_pass,))
    
    # Seed Default Configuration Parameters
    cursor.execute("INSERT OR IGNORE INTO configurations (key, value) VALUES ('cgst', 2.5)")
    cursor.execute("INSERT OR IGNORE INTO configurations (key, value) VALUES ('sgst', 2.5)")
    cursor.execute("INSERT OR IGNORE INTO configurations (key, value) VALUES ('service_charge', 0.0)")
    
    # Seed Default Menu Items
    cursor.execute("SELECT COUNT(*) FROM menu_items")
    if cursor.fetchone()[0] == 0:
        menu_seeds = [
            ('Onion Rings', 199.00, 'Starter', 'Crispy beer batter onion rings', 1),
            ('Caesar Salad', 249.00, 'Starter', 'Romaine, croutons with Caesar dressing', 1),
            ('Wings (6 pc)', 349.00, 'Starter', 'Buffalo or BBQ wings choice', 1),
            ('Paneer Tikka', 379.00, 'Starter', 'Cottage cheese baked in clay oven', 1),
            ('Dal Makhani', 429.00, 'Main', 'Traditional black lentils with rich cream', 1),
            ('Butter Naan', 60.00, 'Main', 'Flaky flatbread baked with butter', 1),
            ('Mango Lassi', 99.00, 'Drink', 'Chilled mango yogurt drink', 1),
            ('Lassi', 79.00, 'Drink', 'Sweet churned yogurt beverage', 1)
        ]
        cursor.executemany("INSERT INTO menu_items (name, price, category, description, available) VALUES (?, ?, ?, ?, ?)", menu_seeds)
    
    conn.commit()
    conn.close()

# Initialize database structure on launch
init_db()

# -------------------------------------------------------------------------
# SECURITY AUTHENTICATION DECORATORS
# -------------------------------------------------------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("You have been logged out.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'Admin':
            flash("Unauthorized Access Restricted to Admins.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# -------------------------------------------------------------------------
# AUTHENTICATION ROUTES
# -------------------------------------------------------------------------
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        
        # Check standard hash security maps
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            if user['role'] == 'Admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'Staff':
                return redirect(url_for('kitchen'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid credentials setup. Please try again.", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# -------------------------------------------------------------------------
# ADMIN CONTROLLER MODULES
# -------------------------------------------------------------------------
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users").fetchall()
    
    # KPI Stats Computations
    total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_admins = conn.execute("SELECT COUNT(*) FROM users WHERE role='Admin'").fetchone()[0]
    active_tables = conn.execute("SELECT COUNT(DISTINCT table_id) FROM orders WHERE status != 'Served'").fetchone()[0]
    revenue = conn.execute("SELECT SUM(total) FROM orders WHERE date(created_at) = date('now')").fetchone()[0] or 0.0
    
    # FETCH UPDATED CONTEXT: Fetch recent global restaurant orders to display in admin space
    recent_orders = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 10").fetchall()
    
    conn.close()
    return render_template('admin_dashboard.html', users=users, total_users=total_users, 
                           total_admins=total_admins, active_tables=active_tables, revenue=revenue, recent_orders=recent_orders)

@app.route('/admin/users/add', methods=['POST'])
@admin_required
def add_user():
    username = request.form.get('username')
    email = request.form.get('email')
    password = generate_password_hash(request.form.get('password'))
    role = request.form.get('role')
    
    conn = get_db_connection()
    try:
        conn.execute("INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)", 
                     (username, email, password, role))
        conn.commit()
    except sqlite3.IntegrityError:
        flash("Username already exists!", "danger")
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/users/update/<int:user_id>', methods=['POST'])
@admin_required
def update_user(user_id):
    email = request.form.get('email')
    role = request.form.get('role')
    conn = get_db_connection()
    conn.execute("UPDATE users SET email = ?, role = ? WHERE id = ?", (email, role, user_id))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/panel')
@admin_required
def admin_panel():
    conn = get_db_connection()
    items = conn.execute("SELECT * FROM menu_items").fetchall()
    
    # Load Tax parameters maps
    config_rows = conn.execute("SELECT * FROM configurations").fetchall()
    config = {row['key']: row['value'] for row in config_rows}
    
    # Active Table Tracking Matrices
    table_rows = conn.execute("SELECT table_id, status FROM orders WHERE status != 'Served'").fetchall()
    active_tables = {row['table_id']: row['status'] for row in table_rows}
    
    conn.close()
    return render_template('admin_panel.html', items=items, config=config, active_tables=active_tables)
@app.route('/admin/menu/add', methods=['POST'])
@admin_required
def add_menu_item():
    name = request.form.get('name')
    category = request.form.get('category')
    price = request.form.get('price')
    
    if name and category and price:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO menu_items (name, price, category, description, available) VALUES (?, ?, ?, '', 1)",
            (name, float(price), category)
        )
        conn.commit()
        conn.close()
        flash(f"'{name}' added to the menu under {category}.", "success")
    else:
        flash("Failed to add item. Check form parameter metrics.", "danger")
        
    return redirect(url_for('admin_panel'))
@app.route('/admin/menu/update/<int:item_id>', methods=['POST'])
@admin_required
def update_menu_item(item_id):
    price = request.form.get('price')
    conn = get_db_connection()
    conn.execute("UPDATE menu_items SET price = ? WHERE id = ?", (price, item_id))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/config/update', methods=['POST'])
@admin_required
def update_config():
    conn = get_db_connection()
    conn.execute("UPDATE configurations SET value = ? WHERE key = 'cgst'", (request.form.get('cgst'),))
    conn.execute("UPDATE configurations SET value = ? WHERE key = 'sgst'", (request.form.get('sgst'),))
    conn.execute("UPDATE configurations SET value = ? WHERE key = 'service_charge'", (request.form.get('service_charge'),))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel'))

# -------------------------------------------------------------------------
# CUSTOMER / WORKSPACE TABLE ENGINE
# -------------------------------------------------------------------------
@app.route('/table/<table_id>')
def table_entry(table_id):
    session['table_id'] = table_id
    if 'cart' not in session:
        session['cart'] = {}
    return redirect(url_for('menu_browser'))

@app.route('/menu')
def menu_browser():
    table_id = session.get('table_id', 'T1')
    conn = get_db_connection()
    starters = conn.execute("SELECT * FROM menu_items WHERE category='Starter' AND available=1").fetchall()
    mains = conn.execute("SELECT * FROM menu_items WHERE category='Main' AND available=1").fetchall()
    drinks = conn.execute("SELECT * FROM menu_items WHERE category='Drink' AND available=1").fetchall()
    conn.close()
    return render_template('menu.html', starters=starters, mains=mains, drinks=drinks, table_id=table_id)

# -------------------------------------------------------------------------
# DYNAMIC CART MANAGEMENT (VJS ASYNC COMPATIBLE ENDPOINTS)
# -------------------------------------------------------------------------
@app.route('/api/cart/update', methods=['POST'])
def update_cart_api():
    data = request.json
    item_id = str(data.get('item_id'))
    action = data.get('action') 
    
    cart = session.get('cart', {})
    
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    
    if not item:
        return jsonify({'success': False, 'message': 'Item error'}), 404
        
    if action == 'add' or action == 'increment':
        cart[item_id] = cart.get(item_id, 0) + 1
    elif action == 'decrement':
        if item_id in cart:
            cart[item_id] -= 1
            if cart[item_id] <= 0:
                cart.pop(item_id)
                
    session['cart'] = cart
    session.modified = True
    
    total_qty = sum(cart.values())
    return jsonify({'success': True, 'cart_count': total_qty})

@app.route('/cart')
def view_cart():
    table_id = session.get('table_id', 'T1')
    cart = session.get('cart', {})
    
    conn = get_db_connection()
    cart_items = []
    subtotal = 0.0
    
    for item_id, qty in cart.items():
        item = conn.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,)).fetchone()
        if item:
            line_total = item['price'] * qty
            subtotal += line_total
            cart_items.append({
                'id': item['id'],
                'name': item['name'],
                'description': item['description'],
                'price': item['price'],
                'qty': qty,
                'line_total': line_total
            })
            
    cgst_pct = conn.execute("SELECT value FROM configurations WHERE key='cgst'").fetchone()['value']
    sgst_pct = conn.execute("SELECT value FROM configurations WHERE key='sgst'").fetchone()['value']
    sc_pct = conn.execute("SELECT value FROM configurations WHERE key='service_charge'").fetchone()['value']
    conn.close()
    
    cgst_val = round(subtotal * (cgst_pct / 100.0), 2)
    sgst_val = round(subtotal * (sgst_pct / 100.0), 2)
    sc_val = round(subtotal * (sc_pct / 100.0), 2)
    total_bill = round(subtotal + cgst_val + sgst_val + sc_val, 2)
    
    return render_template('cart.html', cart_items=cart_items, subtotal=subtotal,
                           cgst=cgst_val, sgst=sgst_val, service_charge=sc_val, 
                           total=total_bill, table_id=table_id)

@app.route('/order/place', methods=['POST'])
def place_order():
    table_id = session.get('table_id', 'T1')
    cart = session.get('cart', {})
    if not cart:
        flash("Your cart is empty!", "warning")
        return redirect(url_for('menu_browser'))
        
    conn = get_db_connection()
    
    subtotal = 0.0
    order_items_buffer = []
    for item_id, qty in cart.items():
        item = conn.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,)).fetchone()
        if item:
            subtotal += item['price'] * qty
            order_items_buffer.append((item['id'], item['name'], qty, item['price']))
            
    cgst_pct = conn.execute("SELECT value FROM configurations WHERE key='cgst'").fetchone()['value']
    sgst_pct = conn.execute("SELECT value FROM configurations WHERE key='sgst'").fetchone()['value']
    sc_pct = conn.execute("SELECT value FROM configurations WHERE key='service_charge'").fetchone()['value']
    
    cgst_val = round(subtotal * (cgst_pct / 100.0), 2)
    sgst_val = round(subtotal * (sgst_pct / 100.0), 2)
    sc_val = round(subtotal * (sc_pct / 100.0), 2)
    total_bill = round(subtotal + cgst_val + sgst_val + sc_val, 2)
    
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (table_id, status, subtotal, cgst, sgst, service_charge, total, created_at)
        VALUES (?, 'Placed', ?, ?, ?, ?, ?, ?)
    ''', (table_id, subtotal, cgst_val, sgst_val, sc_val, total_bill, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    
    order_id = cursor.lastrowid
    
    for item_id, item_name, qty, price in order_items_buffer:
        cursor.execute('''
            INSERT INTO order_items (order_id, item_id, item_name, quantity, price)
            VALUES (?, ?, ?, ?, ?)
        ''', (order_id, item_id, item_name, qty, price))
        
    conn.commit()
    conn.close()
    
    session['cart'] = {}
    return redirect(url_for('order_status', order_id=order_id))

@app.route('/order/status/<int:order_id>')
def order_status(order_id):
    conn = get_db_connection()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
    conn.close()
    if not order:
        flash("Order Record Matrix Not Found.", "danger")
        return redirect(url_for('menu_browser'))
    return render_template('order_status.html', order=order, items=items)

# -------------------------------------------------------------------------
# KITCHEN MONITOR OPERATIONS PIPELINES
# -------------------------------------------------------------------------
# -------------------------------------------------------------------------
# KITCHEN MONITOR OPERATIONS PIPELINES
# -------------------------------------------------------------------------
@app.route('/kitchen')
def kitchen():
    conn = get_db_connection()
    
    # 1. Fetch live active orders (Placed, Cooking, Ready)
    active_orders = conn.execute("SELECT * FROM orders WHERE status != 'Served' ORDER BY id ASC").fetchall()
    
    orders_data = []
    for order in active_orders:
        items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],)).fetchall()
        orders_data.append({
            'meta': order,
            'order_items': items
        })
        
    # 2. Fetch recent historical orders (including Served) to display in the side history panel
    historical_orders = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 8").fetchall()
    
    conn.close()
    return render_template('kitchen.html', orders=orders_data, historical_orders=historical_orders)

@app.route('/kitchen/transition/<int:order_id>/<next_status>')
def transition_status(order_id, next_status):
    conn = get_db_connection()
    conn.execute("UPDATE orders SET status = ? WHERE id = ?", (next_status, order_id))
    conn.commit()
    conn.close()
    return redirect(url_for('kitchen'))

# -------------------------------------------------------------------------
# PROFILE & UTILITY VIEWS
# -------------------------------------------------------------------------
@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def user_dashboard():
    conn = get_db_connection()
    user_id = session['user_id']
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if email:
            conn.execute("UPDATE users SET email = ? WHERE id = ?", (email, user_id))
        if password and len(password) >= 6:
            hashed_pass = generate_password_hash(password)
            conn.execute("UPDATE users SET password = ? WHERE id = ?", (hashed_pass, user_id))
        conn.commit()
        flash("Profile metadata successfully shifted.", "success")
        
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    recent_orders = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 3").fetchall()
    conn.close()
    return render_template('user_dashboard.html', user=user, recent_orders=recent_orders)

@app.route('/admin/qr-display')
@admin_required
def qr_display():
    conn = get_db_connection()
    # Fetch all active order matrices that are not fully served yet
    table_rows = conn.execute("SELECT table_id, id, status, total FROM orders WHERE status != 'Served'").fetchall()
    
    # Store table orders into a dictionary mapped by table_id
    active_tables_map = {}
    for row in table_rows:
        active_tables_map[row['table_id']] = {
            'order_id': row['id'],
            'status': row['status'],
            'total': row['total']
        }
    conn.close()
    return render_template('qr_display.html', active_tables=active_tables_map)

if __name__ == '__main__':
    app.run(debug=True, port=5000)