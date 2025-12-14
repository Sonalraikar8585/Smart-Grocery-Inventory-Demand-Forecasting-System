from datetime import datetime, timedelta
from models import db, Sales, DemandForecast, Product
from sqlalchemy import func

def moving_average_forecast(sales_data, window=7):
    """
    Simple Moving Average forecasting
    """
    if len(sales_data) < window:
        return sum(sales_data) / len(sales_data) if sales_data else 0
    
    return sum(sales_data[-window:]) / window

def linear_regression_forecast(sales_data, days_ahead=7):
    """
    Simple Linear Regression forecasting
    """
    if len(sales_data) < 2:
        return sum(sales_data) / len(sales_data) if sales_data else 0
    
    n = len(sales_data)
    x_values = list(range(n))
    y_values = sales_data
    
    # Calculate slope and intercept
    x_mean = sum(x_values) / n
    y_mean = sum(y_values) / n
    
    numerator = sum((x_values[i] - x_mean) * (y_values[i] - y_mean) for i in range(n))
    denominator = sum((x_values[i] - x_mean) ** 2 for i in range(n))
    
    if denominator == 0:
        return y_mean
    
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean
    
    # Predict for next period
    predicted_value = slope * n + intercept
    
    return max(0, predicted_value)  # Ensure non-negative prediction

def generate_forecast(product_id, method='moving_average', days_back=30, days_ahead=7):
    """
    Generate demand forecast for a product
    """
    product = Product.query.get(product_id)
    if not product:
        return None
    
    # Get historical sales data
    start_date = datetime.now() - timedelta(days=days_back)
    sales_records = Sales.query.filter(
        Sales.product_id == product_id,
        Sales.sale_date >= start_date
    ).order_by(Sales.sale_date).all()
    
    if len(sales_records) < 3:
        return None  # Not enough data
    
    # Aggregate daily sales
    daily_sales = {}
    for sale in sales_records:
        date_key = sale.sale_date.date()
        if date_key not in daily_sales:
            daily_sales[date_key] = 0
        daily_sales[date_key] += sale.quantity_sold
    
    # Get sales data as list
    sales_data = list(daily_sales.values())
    
    # Generate forecast
    if method == 'moving_average':
        predicted_quantity = moving_average_forecast(sales_data, window=7)
        model_name = 'Moving Average (7-day)'
    elif method == 'linear_regression':
        predicted_quantity = linear_regression_forecast(sales_data, days_ahead)
        model_name = 'Linear Regression'
    else:
        predicted_quantity = moving_average_forecast(sales_data)
        model_name = 'Moving Average'
    
    # Store forecast
    forecast_date = datetime.now().date() + timedelta(days=days_ahead)
    
    # Check if forecast already exists for this date
    existing_forecast = DemandForecast.query.filter_by(
        product_id=product_id,
        forecast_date=forecast_date
    ).first()
    
    if existing_forecast:
        existing_forecast.predicted_quantity = predicted_quantity
        existing_forecast.model_used = model_name
        existing_forecast.created_at = datetime.now()
    else:
        new_forecast = DemandForecast(
            product_id=product_id,
            forecast_date=forecast_date,
            predicted_quantity=predicted_quantity,
            model_used=model_name
        )
        db.session.add(new_forecast)
    
    db.session.commit()
    
    return {
        'product_id': product_id,
        'product_name': product.name,
        'forecast_date': forecast_date,
        'predicted_quantity': round(predicted_quantity, 2),
        'model_used': model_name
    }

def generate_all_forecasts():
    """
    Generate forecasts for all products with sufficient sales data
    """
    products = Product.query.all()
    forecasts = []
    
    for product in products:
        forecast = generate_forecast(product.id)
        if forecast:
            forecasts.append(forecast)
    
    return forecasts