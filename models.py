from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='staff')
    date_created = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f'<User {self.username}>'


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

    products = db.relationship(
        'Product',
        backref='category',
        lazy=True,
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<Category {self.name}>'


class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    brand = db.Column(db.String(100))
    price = db.Column(db.Float, nullable=False)
    expiry_date = db.Column(db.Date)
    reorder_level = db.Column(db.Integer, default=10)
    date_added = db.Column(db.DateTime, default=datetime.now)

    inventory = db.relationship(
        'Inventory',
        backref='product',
        uselist=False,
        cascade='all, delete-orphan'
    )

    sales = db.relationship(
        'Sales',
        backref='product',
        lazy=True,
        cascade='all, delete-orphan'
    )

    # ✅ SINGLE source of truth
    forecasts = db.relationship(
        'DemandForecast',
        backref='product',
        lazy=True,
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<Product {self.name}>'


class Inventory(db.Model):
    __tablename__ = 'inventory'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity_available = db.Column(db.Integer, nullable=False, default=0)
    last_updated = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f'<Inventory Product:{self.product_id} Qty:{self.quantity_available}>'


class Sales(db.Model):
    __tablename__ = 'sales'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity_sold = db.Column(db.Integer, nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f'<Sale Product:{self.product_id} Qty:{self.quantity_sold}>'


class DemandForecast(db.Model):
    __tablename__ = 'demand_forecasts'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    forecast_date = db.Column(db.Date, nullable=False)
    predicted_quantity = db.Column(db.Float, nullable=False)
    model_used = db.Column(db.String(50), default='Moving Average')
    created_at = db.Column(db.DateTime, default=datetime.now)

    # ❌ NO relationship here (handled by backref)

    def __repr__(self):
        return f'<Forecast Product:{self.product_id} Date:{self.forecast_date}>'
