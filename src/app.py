from flask import Flask, send_file, jsonify, request, url_for
from flask_cors import CORS
import stripe
import os
import sqlite3
from datetime import datetime
from pathlib import Path


app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['STRIPE_SECRET_KEY'] = os.getenv('STRIPE_SECRET_KEY', 'sk_test_your_key_here')
app.config['STRIPE_PUBLISHABLE_KEY'] = os.getenv('STRIPE_PUBLISHABLE_KEY', 'pk_test_your_key_here')
app.config['DATA_DIR'] = os.getenv('DATA_DIR', 'data')

# Initialize Stripe
stripe.api_key = app.config['STRIPE_SECRET_KEY']

# Data directory
DATA_DIR = Path(app.config['DATA_DIR'])
DATA_DIR.mkdir(exist_ok=True)

# Database setup
DB_PATH = 'customers.db'


def init_db():
    """Initialize the customer database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            name TEXT,
            purchase_date TIMESTAMP,
            list_name TEXT,
            last_contact TIMESTAMP,
            stripe_session_id TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT,
            price INTEGER,
            file_path TEXT,
            count INTEGER,
            active INTEGER DEFAULT 1
        )
    ''')
    
    # Insert default products if not exists
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        default_products = [
            ('Italian Restaurants Paris', 'Italian restaurants in Paris with ratings > 4.5', 1000, 'italian_restaurants_paris_clean.csv', 50),
            ('Plumbers Lyon', 'Plumbers in Lyon with contact details', 1500, 'plumbers_lyon_clean.csv', 100),
            ('Real Estate Agents Paris', 'Real estate agents in Paris', 2000, 'real_estate_paris_clean.csv', 50),
        ]
        cursor.executemany(
            'INSERT INTO products (name, description, price, file_path, count) VALUES (?, ?, ?, ?, ?)',
            default_products
        )
    
    conn.commit()
    conn.close()


# Initialize database on startup
init_db()


@app.route('/')
def index():
    """Home page."""
    return jsonify({
        'name': 'AutoLead API',
        'version': '1.0.0',
        'endpoints': {
            'products': '/api/products',
            'download': '/api/download/<product_id>',
            'checkout': '/api/create-checkout-session',
            'webhook': '/api/webhook'
        }
    })


@app.route('/api/products', methods=['GET'])
def list_products():
    """List available lead products."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM products WHERE active = 1')
    products = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # Convert price to human-readable format
    for product in products:
        product['price_eur'] = product['price'] / 100
        product['price_formatted'] = f"€{product['price'] / 100:.2f}"
    
    return jsonify(products)


@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a specific product by ID."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM products WHERE id = ? AND active = 1', (product_id,))
    product = cursor.fetchone()
    
    conn.close()
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    product = dict(product)
    product['price_eur'] = product['price'] / 100
    product['price_formatted'] = f"€{product['price'] / 100:.2f}"
    
    return jsonify(product)


@app.route('/api/download/<int:product_id>', methods=['GET'])
def download_file(product_id):
    """
    Download the lead file.
    In production, verify payment via session_id from Stripe.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    product = cursor.fetchone()
    
    conn.close()
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Check if file exists
    file_path = DATA_DIR / product['file_path']
    
    if not file_path.exists():
        # Return sample data message
        return jsonify({
            'message': 'Data file not yet available',
            'product': product['name'],
            'note': 'The scraping is in progress. Please check back later.'
        }), 404
    
    timestamp = datetime.now().strftime('%Y%m%d')
    download_name = f"{product['name'].lower().replace(' ', '_')}_{timestamp}.csv"
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=download_name,
        mimetype='text/csv'
    )


@app.route('/api/create-checkout-session', methods=['POST'])
def create_checkout():
    """Create a Stripe checkout session."""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        
        if not product_id:
            return jsonify({'error': 'Product ID is required'}), 400
        
        # Get product from database
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM products WHERE id = ? AND active = 1', (product_id,))
        product = cursor.fetchone()
        
        conn.close()
        
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        product = dict(product)
        
        # Create Stripe checkout session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'eur',
                    'product_data': {
                        'name': product['name'],
                        'description': product['description'],
                    },
                    'unit_amount': product['price'],
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=f"{request.host_url}success?session_id={{CHECKOUT_SESSION_ID}}&product_id={product_id}",
            cancel_url=f"{request.host_url}cancel",
            metadata={
                'product_id': str(product_id),
                'product_name': product['name'],
            }
        )
        
        return jsonify({
            'id': session.id,
            'url': session.url
        })
        
    except stripe.error.StripeError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/verify-purchase', methods=['POST'])
def verify_purchase():
    """Verify a purchase and return download link."""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        # Verify with Stripe
        session = stripe.checkout.Session.retrieve(session_id)
        
        if session.payment_status == 'paid':
            product_id = session.metadata.get('product_id')
            
            return jsonify({
                'verified': True,
                'product_id': product_id,
                'download_url': f"/api/download/{product_id}"
            })
        else:
            return jsonify({'verified': False, 'error': 'Payment not completed'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/webhook', methods=['POST'])
def webhook():
    """Handle Stripe webhooks."""
    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')
    
    # In production, verify the webhook signature
    # For now, we'll just log it
    app.logger.info(f"Webhook received: {payload}")
    
    return jsonify({'status': 'received'})


@app.route('/api/customers', methods=['GET'])
def list_customers():
    """List all customers (admin only)."""
    # In production, add authentication
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM customers ORDER BY purchase_date DESC')
    customers = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify(customers)


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get sales statistics."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Total customers
    cursor.execute('SELECT COUNT(*) FROM customers')
    total_customers = cursor.fetchone()[0]
    
    # Total revenue (estimated)
    cursor.execute('SELECT SUM(p.price) FROM customers c JOIN products p ON c.list_name = p.name')
    total_revenue = cursor.fetchone()[0] or 0
    
    # Products available
    cursor.execute('SELECT COUNT(*) FROM products WHERE active = 1')
    products_available = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_customers': total_customers,
        'total_revenue_eur': total_revenue / 100,
        'products_available': products_available
    })


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
