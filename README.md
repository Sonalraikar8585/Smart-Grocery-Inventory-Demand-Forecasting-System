# Smart Grocery Inventory & Demand Forecasting System

A Flask-based web application for grocery store inventory management with AI-powered demand forecasting.

## Features

- **User Authentication**: Admin and Staff role-based access
- **Category Management**: Create, edit, and delete product categories
- **Product Management**: Comprehensive product catalog with pricing and expiry tracking
- **Inventory Control**: Real-time stock tracking with low-stock alerts
- **Sales Recording**: Track sales transactions and update inventory automatically
- **Demand Forecasting**: AI/ML-based predictions using Moving Average and Linear Regression
- **Analytics Dashboard**: Visual insights with Chart.js
- **REST API**: JSON endpoints for products, inventory, and sales data

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: Jinja2, HTML5, CSS3, Bootstrap 5
- **Database**: SQLite
- **Charts**: Chart.js
- **Icons**: Font Awesome

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone or download the project**

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python app.py
```

5. **Access the application**
- Open your browser and go to: `http://127.0.0.1:5000`

## Default Credentials

**Admin Account:**
- Email: `admin@grocery.com`
- Password: `admin123`

**Staff Account:**
- Register through the registration page

## Project Structure

```
grocery-system/
│
├── app.py                      # Main Flask application
├── models.py                   # Database models
├── forecasting.py              # AI forecasting module
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
│
├── templates/
│   ├── base.html              # Base template
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── sales.html             # Sales listing
│   ├── add_sale.html          # Add sale form
│   │
│   ├── admin/
│   │   ├── dashboard.html     # Admin dashboard
│   │   ├── categories.html    # Category listing
│   │   ├── add_category.html  # Add category form
│   │   ├── edit_category.html # Edit category form
│   │   ├── products.html      # Product listing
│   │   ├── add_product.html   # Add product form
│   │   ├── edit_product.html  # Edit product form
│   │   ├── inventory.html     # Inventory management
│   │   ├── update_inventory.html # Restock form
│   │   └── forecast.html      # Demand forecasting
│   │
│   └── user/
│       ├── dashboard.html     # Staff dashboard
│       ├── products.html      # Product catalog (read-only)
│       └── forecast.html      # Forecasts (read-only)
│
└── grocery_system.db          # SQLite database (auto-created)
```

## Database Schema

### Users
- id, username, password, full_name, role, date_created

### Categories
- id, name, description

### Products
- id, category_id, name, brand, price, expiry_date, reorder_level

### Inventory
- id, product_id, quantity_available, last_updated

### Sales
- id, product_id, quantity_sold, sale_date

### Demand Forecasts
- id, product_id, forecast_date, predicted_quantity, model_used, created_at

## Features Guide

### Admin Features

1. **Dashboard**: Overview of products, categories, alerts, and analytics
2. **Category Management**: Add, edit, delete product categories
3. **Product Management**: Complete CRUD operations for products
4. **Inventory Management**: Track stock levels, restock products, view alerts
5. **Sales Management**: View all sales transactions
6. **Demand Forecasting**: Generate AI predictions for product demand

### Staff Features

1. **Dashboard**: Overview of products and recent sales
2. **Product Catalog**: View products and stock levels (read-only)
3. **Sales Recording**: Add new sales transactions
4. **View Forecasts**: Access demand predictions (read-only)

## API Endpoints

- `GET /api/products` - Get all products (JSON)
- `GET /api/inventory/<product_id>` - Get inventory for a product
- `GET /api/sales/stats` - Get sales statistics (Admin only)

## Forecasting Models

### Moving Average (7-day)
Calculates average sales over the last 7 days. Best for stable demand patterns.

### Linear Regression
Uses historical trends to predict future demand. Best for growing or declining trends.

**Note**: Requires at least 3 sales records to generate forecasts.

## Key Features Implementation

### Low Stock Alerts
- Automatically flags products when stock falls below reorder level
- Visible on admin dashboard and inventory pages

### Expiry Tracking
- Monitors products expiring within 7 days
- Displays count on admin dashboard

### Automatic Stock Deduction
- Stock automatically reduces when sales are recorded
- Real-time inventory updates

### Role-Based Access Control
- Admin: Full access to all features
- Staff: Limited access (view products, add sales, view forecasts)

## Troubleshooting

### Database Issues
If you encounter database errors, delete `grocery_system.db` and restart the application to recreate the database.

### Port Already in Use
If port 5000 is occupied, modify the last line in `app.py`:
```python
app.run(debug=True, port=5001)
```

### Module Not Found
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

