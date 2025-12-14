"""
Setup script to initialize the Smart Grocery System
Run this file to create the database and seed initial data
"""

from app import app, db
from models import User, Category, Product, Inventory
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

def setup_database():
    """Create database and tables"""
    with app.app_context():
        # Drop all existing tables and recreate
        print("Creating database tables...")
        db.drop_all()
        db.create_all()
        print("✓ Database tables created successfully!")

def seed_admin_user():
    """Create default admin user"""
    with app.app_context():
        admin = User(
            username='admin@grocery.com',
            password=generate_password_hash('admin123'),
            full_name='System Administrator',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin user created: admin@grocery.com / admin123")

def seed_sample_data():
    """Add sample categories and products"""
    with app.app_context():
        # Sample Categories
        categories = [
            Category(name='Fruits & Vegetables', description='Fresh produce'),
            Category(name='Dairy Products', description='Milk, cheese, yogurt, etc.'),
            Category(name='Beverages', description='Drinks and refreshments'),
            Category(name='Snacks', description='Chips, cookies, and snacks'),
            Category(name='Bakery', description='Bread, cakes, and pastries')
        ]
        
        for cat in categories:
            db.session.add(cat)
        
        db.session.commit()
        print("✓ Sample categories created")

        # Sample Products
        products = [
            {
                'name': 'Fresh Apples',
                'brand': 'Farm Fresh',
                'category_id': 1,
                'price': 120.00,
                'expiry_date': datetime.now().date() + timedelta(days=10),
                'reorder_level': 20,
                'stock': 50
            },
            {
                'name': 'Whole Milk',
                'brand': 'Amul',
                'category_id': 2,
                'price': 60.00,
                'expiry_date': datetime.now().date() + timedelta(days=5),
                'reorder_level': 30,
                'stock': 100
            },
            {
                'name': 'Orange Juice',
                'brand': 'Tropicana',
                'category_id': 3,
                'price': 150.00,
                'expiry_date': datetime.now().date() + timedelta(days=15),
                'reorder_level': 15,
                'stock': 40
            },
            {
                'name': 'Potato Chips',
                'brand': 'Lays',
                'category_id': 4,
                'price': 20.00,
                'expiry_date': datetime.now().date() + timedelta(days=60),
                'reorder_level': 50,
                'stock': 200
            },
            {
                'name': 'White Bread',
                'brand': 'Britannia',
                'category_id': 5,
                'price': 40.00,
                'expiry_date': datetime.now().date() + timedelta(days=3),
                'reorder_level': 25,
                'stock': 60
            }
        ]

        for prod_data in products:
            stock_qty = prod_data.pop('stock')
            product = Product(**prod_data)
            db.session.add(product)
            db.session.flush()
            
            inventory = Inventory(
                product_id=product.id,
                quantity_available=stock_qty
            )
            db.session.add(inventory)
        
        db.session.commit()
        print("✓ Sample products created")

def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("Smart Grocery Inventory & Demand Forecasting System")
    print("Setup & Initialization")
    print("="*60 + "\n")
    
    try:
        setup_database()
        seed_admin_user()
        
        choice = input("\nDo you want to add sample data? (y/n): ")
        if choice.lower() == 'y':
            seed_sample_data()
        
        print("\n" + "="*60)
        print("Setup completed successfully!")
        print("="*60)
        print("\nYou can now run the application:")
        print("  python app.py")
        print("\nDefault admin credentials:")
        print("  Email: admin@grocery.com")
        print("  Password: admin123")
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error during setup: {str(e)}")
        print("Please check the error and try again.")

if __name__ == '__main__':
    main()