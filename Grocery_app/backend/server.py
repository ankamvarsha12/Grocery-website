import functools
import json
import os
import secrets
import hashlib

from flask import Flask, request, jsonify
from flask import send_from_directory
from sql_connection import get_sql_connection

import products_dao
import uom_dao
import orders_dao
import users_dao

UI_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'UI')
app = Flask(__name__, static_folder=UI_FOLDER, static_url_path='')
app.secret_key = secrets.token_hex(16)

connection = get_sql_connection()

# Create users table on startup
users_dao.create_users_table(connection)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Create default admin user if it doesn't exist
try:
    existing_admin = users_dao.get_user_by_username(connection, 'admin')
    if not existing_admin:
        users_dao.create_user(connection, 'admin', hash_password('admin123'))
        print("Default admin user created (username: admin, password: admin123)")
except Exception as e:
    print(f"Warning: Could not create default admin user: {e}")

active_tokens = {}


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def get_token_from_header():
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[7:]
    return None


def validate_token(token):
    return active_tokens.get(token)


def auth_required(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        token = get_token_from_header()
        username = validate_token(token)
        if not username:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return wrapper


@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request'}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    if len(username) < 3 or len(password) < 6:
        return jsonify({'error': 'Username must be at least 3 characters and password at least 6 characters'}), 400

    # Check if user already exists
    existing_user = users_dao.get_user_by_username(connection, username)
    if existing_user:
        return jsonify({'error': 'Username already exists'}), 409

    # Create new user
    password_hash = hash_password(password)
    user_id = users_dao.create_user(connection, username, password_hash)

    return jsonify({'message': 'User created successfully', 'user_id': user_id}), 201


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request'}), 400

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    user = users_dao.get_user_by_username(connection, username)
    if user and user[2] == hash_password(password):
        token = secrets.token_hex(16)
        active_tokens[token] = username
        return jsonify({'token': token, 'username': username})

    return jsonify({'error': 'Invalid username or password'}), 401


@app.route('/logout', methods=['POST'])
def logout():
    token = get_token_from_header()
    if token:
        active_tokens.pop(token, None)
    return jsonify({'success': True})


@app.route('/auth-check', methods=['GET'])
@auth_required
def auth_check():
    return jsonify({'authenticated': True})


@app.route('/')
def serve_ui():
    return app.send_static_file('index.html')


@app.route('/login')
def serve_login():
    return app.send_static_file('login.html')


@app.route('/signup')
def serve_signup():
    return app.send_static_file('signup.html')

@app.route('/getProducts', methods=['GET'])
@auth_required
def get_products():
    response = products_dao.get_all_products(connection)
    response = jsonify(response)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/getUOM', methods=['GET'])
@auth_required
def get_uom():
    response = uom_dao.get_uoms(connection)
    response = jsonify(response)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/getAllOrders', methods=['GET'])
@auth_required
def get_all_orders():
    response = orders_dao.get_all_orders(connection)
    response = jsonify(response)
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/insertProduct', methods=['POST'])
@auth_required
def insert_product():
    request_payload = json.loads(request.form['data'])
    product_id = products_dao.insert_new_product(connection, request_payload)
    response = jsonify({
        'product_id': product_id
    })
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/insertOrder', methods=['POST'])
@auth_required
def insert_order():
    request_payload = json.loads(request.form['data'])
    order_id = orders_dao.insert_order(connection, request_payload)
    response = jsonify({
        'order_id': order_id
    })
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response

@app.route('/deleteProduct', methods=['POST'])
@auth_required
def delete_product():
    return_id = products_dao.delete_product(connection, request.form['product_id'])
    response = jsonify({
        'product_id': return_id
    })
    response.headers.add('Access-Control-Allow-Origin', '*')
    return response



if __name__ == "__main__":
    print("Starting Python Flask Server For Grocery Store Management System")
    print("Registered routes:")
    for rule in app.url_map.iter_rules():
        print(f"  {rule.rule} -> {rule.endpoint}")
    app.run(port=5000)
