"""
Load Generator for E-commerce Application
Simulates user traffic to generate metrics
"""
import requests
import random
import time
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:5001"

def make_request(endpoint, method='GET'):
    """Make HTTP request to the application"""
    try:
        if method == 'GET':
            response = requests.get(f"{BASE_URL}{endpoint}")
        elif method == 'POST':
            response = requests.post(f"{BASE_URL}{endpoint}", json={})
        return response.status_code
    except Exception as e:
        print(f"Error: {e}")
        return None

def simulate_user_session():
    """Simulate a typical user session"""
    # View products
    make_request('/products')
    time.sleep(random.uniform(0.5, 2))
    
    # View specific product
    product_id = random.randint(1, 4)
    make_request(f'/products/{product_id}')
    time.sleep(random.uniform(0.5, 2))
    
    # Add to cart (50% chance)
    if random.random() > 0.5:
        make_request('/cart', method='POST')
        time.sleep(random.uniform(0.5, 1))
        
        # Create order (70% chance if added to cart)
        if random.random() > 0.3:
            make_request('/orders', method='POST')
    
    time.sleep(random.uniform(1, 3))

def run_load_test(duration_minutes=60, users=5):
    """Run load test for specified duration"""
    print(f"Starting load test: {users} concurrent users for {duration_minutes} minutes")
    
    end_time = time.time() + (duration_minutes * 60)
    
    with ThreadPoolExecutor(max_workers=users) as executor:
        while time.time() < end_time:
            for _ in range(users):
                executor.submit(simulate_user_session)
            time.sleep(5)
    
    print("Load test completed")

if __name__ == '__main__':
    # Run load test: 5 concurrent users for 60 minutes
    # Adjust parameters as needed
    run_load_test(duration_minutes=60, users=5)
