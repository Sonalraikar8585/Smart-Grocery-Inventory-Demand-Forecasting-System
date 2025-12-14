from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import os
from models import db, User, Category, Product, Inventory, Sales, DemandForecast
from forecasting import generate_forecast

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///grocery_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        full_name = request.form['full_name']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        new_user = User(
            username=username,
            password=hashed_password,
            full_name=full_name,
            role='staff'
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    total_products = Product.query.count()
    total_categories = Category.query.count()
    low_stock_count = Inventory.query.join(Product).filter(
        Inventory.quantity_available <= Product.reorder_level
    ).count()
    
    today = datetime.now().date()
    expiring_soon = Product.query.filter(
        Product.expiry_date <= today + timedelta(days=7)
    ).count()
    
    recent_sales = Sales.query.order_by(Sales.sale_date.desc()).limit(5).all()
    low_stock_items = Inventory.query.join(Product).filter(
        Inventory.quantity_available <= Product.reorder_level
    ).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_products=total_products,
                         total_categories=total_categories,
                         low_stock_count=low_stock_count,
                         expiring_soon=expiring_soon,
                         recent_sales=recent_sales,
                         low_stock_items=low_stock_items)

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    total_products = Product.query.count()
    low_stock_count = Inventory.query.join(Product).filter(
        Inventory.quantity_available <= Product.reorder_level
    ).count()
    
    recent_sales = Sales.query.order_by(Sales.sale_date.desc()).limit(5).all()
    
    return render_template('user/dashboard.html',
                         total_products=total_products,
                         low_stock_count=low_stock_count,
                         recent_sales=recent_sales)

# Category Management
@app.route('/admin/categories')
@admin_required
def categories():
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@app.route('/admin/categories/add', methods=['GET', 'POST'])
@admin_required
def add_category():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        new_category = Category(name=name, description=description)
        db.session.add(new_category)
        db.session.commit()
        
        flash('Category added successfully!', 'success')
        return redirect(url_for('categories'))
    
    return render_template('admin/add_category.html')

@app.route('/admin/categories/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_category(id):
    category = Category.query.get_or_404(id)
    
    if request.method == 'POST':
        category.name = request.form['name']
        category.description = request.form['description']
        db.session.commit()
        
        flash('Category updated successfully!', 'success')
        return redirect(url_for('categories'))
    
    return render_template('admin/edit_category.html', category=category)

@app.route('/admin/categories/delete/<int:id>')
@admin_required
def delete_category(id):
    category = Category.query.get_or_404(id)
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully!', 'success')
    return redirect(url_for('categories'))

# Product Management
@app.route('/admin/products')
@admin_required
def products():
    products = Product.query.all()
    return render_template('admin/products.html', products=products)

@app.route('/user/products')
@login_required
def user_products():
    products = Product.query.all()
    return render_template('user/products.html', products=products)

@app.route('/admin/products/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        brand = request.form['brand']
        category_id = request.form['category_id']
        price = float(request.form['price'])
        expiry_date = datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date()
        reorder_level = int(request.form['reorder_level'])
        initial_quantity = int(request.form['initial_quantity'])
        
        new_product = Product(
            name=name,
            brand=brand,
            category_id=category_id,
            price=price,
            expiry_date=expiry_date,
            reorder_level=reorder_level
        )
        db.session.add(new_product)
        db.session.flush()
        
        inventory = Inventory(
            product_id=new_product.id,
            quantity_available=initial_quantity
        )
        db.session.add(inventory)
        db.session.commit()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    
    categories = Category.query.all()
    return render_template('admin/add_product.html', categories=categories)

@app.route('/admin/products/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    
    if request.method == 'POST':
        product.name = request.form['name']
        product.brand = request.form['brand']
        product.category_id = request.form['category_id']
        product.price = float(request.form['price'])
        product.expiry_date = datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date()
        product.reorder_level = int(request.form['reorder_level'])
        db.session.commit()
        
        flash('Product updated successfully!', 'success')
        return redirect(url_for('products'))
    
    categories = Category.query.all()
    return render_template('admin/edit_product.html', product=product, categories=categories)

@app.route('/admin/products/delete/<int:id>')
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('products'))

# Inventory Management
@app.route('/admin/inventory')
@admin_required
def inventory():
    inventory_items = Inventory.query.all()
    return render_template('admin/inventory.html', inventory_items=inventory_items)

@app.route('/admin/inventory/update/<int:id>', methods=['GET', 'POST'])
@admin_required
def update_inventory(id):
    inventory = Inventory.query.get_or_404(id)
    
    if request.method == 'POST':
        quantity = int(request.form['quantity'])
        inventory.quantity_available += quantity
        inventory.last_updated = datetime.now()
        db.session.commit()
        
        flash('Inventory updated successfully!', 'success')
        return redirect(url_for('inventory'))
    
    return render_template('admin/update_inventory.html', inventory=inventory)

# Sales Management
@app.route('/sales')
@login_required
def sales():
    sales = Sales.query.order_by(Sales.sale_date.desc()).all()
    return render_template('sales.html', sales=sales)

@app.route('/sales/add', methods=['GET', 'POST'])
@login_required
def add_sale():
    if request.method == 'POST':
        product_id = int(request.form['product_id'])
        quantity_sold = int(request.form['quantity_sold'])
        
        inventory = Inventory.query.filter_by(product_id=product_id).first()
        
        if inventory and inventory.quantity_available >= quantity_sold:
            sale = Sales(
                product_id=product_id,
                quantity_sold=quantity_sold,
                sale_date=datetime.now()
            )
            
            inventory.quantity_available -= quantity_sold
            inventory.last_updated = datetime.now()
            
            db.session.add(sale)
            db.session.commit()
            
            flash('Sale recorded successfully!', 'success')
            return redirect(url_for('sales'))
        else:
            flash('Insufficient stock!', 'danger')
    
    products = Product.query.all()
    return render_template('add_sale.html', products=products)

# Forecasting
@app.route('/admin/forecast')
@admin_required
def forecast():
    # Get all products for the dropdown
    products = Product.query.order_by(Product.name).all()
    
    # Get existing forecasts for the table
    forecasts = DemandForecast.query.order_by(DemandForecast.forecast_date.desc()).all()
    
    return render_template('admin/forecast.html',
                           products=products,
                           forecasts=forecasts)

@app.route('/user/forecast')
@login_required
def user_forecast():
    forecasts = DemandForecast.query.order_by(DemandForecast.forecast_date.desc()).all()
    return render_template('user/forecast.html', forecasts=forecasts)

@app.route('/admin/forecast/generate/<int:product_id>')
@admin_required
def generate_forecast_route(product_id):
    forecast_data = generate_forecast(product_id)
    
    if forecast_data:
        flash('Forecast generated successfully!', 'success')
    else:
        flash('Not enough data to generate forecast.', 'warning')
    
    return redirect(url_for('forecast'))

# API Routes
@app.route('/api/products')
@login_required
def api_products():
    products = Product.query.all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'brand': p.brand,
        'price': p.price,
        'category': p.category.name
    } for p in products])

@app.route('/api/inventory/<int:product_id>')
@login_required
def api_inventory(product_id):
    inventory = Inventory.query.filter_by(product_id=product_id).first()
    if inventory:
        return jsonify({
            'product_id': inventory.product_id,
            'quantity': inventory.quantity_available,
            'last_updated': inventory.last_updated.strftime('%Y-%m-%d %H:%M:%S')
        })
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/sales/stats')
@admin_required
def api_sales_stats():
    sales = Sales.query.all()
    sales_by_date = {}
    
    for sale in sales:
        date_str = sale.sale_date.strftime('%Y-%m-%d')
        if date_str not in sales_by_date:
            sales_by_date[date_str] = 0
        sales_by_date[date_str] += sale.quantity_sold
    
    return jsonify(sales_by_date)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if not exists
        if not User.query.filter_by(username='admin@grocery.com').first():
            admin = User(
                username='admin@grocery.com',
                password=generate_password_hash('admin123'),
                full_name='System Administrator',
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: admin@grocery.com / admin123")
    
    app.run(debug=True)