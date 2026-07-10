"""
E-commerce Application - Main Service
Demonstrates Prometheus metrics collection
"""
from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, Gauge, generate_latest
import time
import random

app = Flask(__name__)

# Prometheus Metrics
REQUEST_COUNT = Counter('ecommerce_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('ecommerce_request_duration_seconds', 'Request latency', ['endpoint'])
ACTIVE_USERS = Gauge('ecommerce_active_users', 'Number of active users')
ORDER_COUNT = Counter('ecommerce_orders_total', 'Total orders', ['status'])
CART_SIZE = Histogram('ecommerce_cart_size', 'Shopping cart size')
PRODUCT_VIEWS = Counter('ecommerce_product_views_total', 'Product views', ['product_id'])
INVENTORY_LEVEL = Gauge('ecommerce_inventory_level', 'Inventory level', ['product_id'])

# Simulate some initial data
ACTIVE_USERS.set(random.randint(50, 150))

@app.route('/')
def home():
    start_time = time.time()
    response = jsonify({
        'service': 'E-commerce Application',
        'status': 'running',
        'endpoints': ['/products', '/orders', '/cart', '/metrics']
    })
    REQUEST_LATENCY.labels(endpoint='/').observe(time.time() - start_time)
    REQUEST_COUNT.labels(method='GET', endpoint='/', status=200).inc()
    return response

@app.route('/products')
def get_products():
    start_time = time.time()
    
    # Simulate product data
    products = [
        {'id': '1', 'name': 'Laptop', 'price': 999.99, 'stock': 50},
        {'id': '2', 'name': 'Smartphone', 'price': 599.99, 'stock': 100},
        {'id': '3', 'name': 'Headphones', 'price': 79.99, 'stock': 200},
        {'id': '4', 'name': 'Tablet', 'price': 399.99, 'stock': 75},
    ]
    
    # Update inventory metrics
    for product in products:
        INVENTORY_LEVEL.labels(product_id=product['id']).set(product['stock'])
    
    REQUEST_LATENCY.labels(endpoint='/products').observe(time.time() - start_time)
    REQUEST_COUNT.labels(method='GET', endpoint='/products', status=200).inc()
    
    return jsonify(products)

@app.route('/products/<product_id>')
def get_product(product_id):
    start_time = time.time()
    
    # Track product views
    PRODUCT_VIEWS.labels(product_id=product_id).inc()
    
    # Simulate product detail
    product = {
        'id': product_id,
        'name': f'Product {product_id}',
        'price': random.uniform(10, 1000),
        'description': 'High quality product'
    }
    
    REQUEST_LATENCY.labels(endpoint='/products/:id').observe(time.time() - start_time)
    REQUEST_COUNT.labels(method='GET', endpoint='/products/:id', status=200).inc()
    
    return jsonify(product)

@app.route('/cart', methods=['GET', 'POST'])
def cart():
    start_time = time.time()
    
    if request.method == 'POST':
        # Simulate adding to cart
        cart_size = random.randint(1, 10)
        CART_SIZE.observe(cart_size)
        
        REQUEST_LATENCY.labels(endpoint='/cart').observe(time.time() - start_time)
        REQUEST_COUNT.labels(method='POST', endpoint='/cart', status=200).inc()
        
        return jsonify({'message': 'Item added to cart', 'cart_size': cart_size})
    
    REQUEST_LATENCY.labels(endpoint='/cart').observe(time.time() - start_time)
    REQUEST_COUNT.labels(method='GET', endpoint='/cart', status=200).inc()
    
    return jsonify({'cart_items': []})

@app.route('/orders', methods=['POST'])
def create_order():
    start_time = time.time()
    
    # Simulate order creation with random success/failure
    success = random.random() > 0.1  # 90% success rate
    
    if success:
        ORDER_COUNT.labels(status='success').inc()
        status_code = 201
        response = jsonify({
            'order_id': random.randint(1000, 9999),
            'status': 'confirmed',
            'total': random.uniform(50, 500)
        })
    else:
        ORDER_COUNT.labels(status='failed').inc()
        status_code = 500
        response = jsonify({'error': 'Order processing failed'})
    
    REQUEST_LATENCY.labels(endpoint='/orders').observe(time.time() - start_time)
    REQUEST_COUNT.labels(method='POST', endpoint='/orders', status=status_code).inc()
    
    return response, status_code

@app.route('/metrics')
def metrics():
    """Prometheus metrics endpoint"""
    # Update active users with some variance
    ACTIVE_USERS.set(random.randint(50, 150))
    return generate_latest(), 200, {'Content-Type': 'text/plain; charset=utf-8'}

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
