from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from functools import wraps
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from model import predict_review
from database import get_network_cluster_data, get_dashboard_stats, create_user, get_user_by_username
import os
import secrets

app = Flask(__name__)
# Secure session key (in a real app, generate once and load from Env)
app.secret_key = secrets.token_hex(16)
# Enable CORS for Chrome Extension support
CORS(app)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Username and Password are required.', 'danger')
            return redirect(url_for('register'))
            
        pass_hash = generate_password_hash(password)
        if create_user(username, pass_hash):
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username already exists.', 'danger')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = get_user_by_username(username)
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            next_page = request.args.get('next') or url_for('home')
            return redirect(next_page)
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    """Render the homepage."""
    return render_template('index.html')

@app.route('/dashboard')
@login_required
def dashboard():
    """Render the V2/V3 Dataset Visualization Dashboard."""
    return render_template('dashboard.html')

@app.route('/analyze_review', methods=['POST'])
@login_required
def analyze():
    """
    V3 AI Intelligence Endpoint.
    Receives JSON input: { "review_text": "...", "rating": 5, "reviewer_id": "user123" }
    Returns comprehensive feature array including V3 metrics.
    """
    try:
        data = request.get_json()
        
        if not data or 'review_text' not in data:
            return jsonify({"error": "No review_text provided."}), 400
            
        review_text = data['review_text'].strip()
        rating = data.get('rating', None)
        reviewer_id = data.get('reviewer_id', None)
        
        if len(review_text) == 0:
            return jsonify({"error": "Review text cannot be empty."}), 400
            
        # Push through V3 Model Pipeline
        result = predict_review(review_text, rating, reviewer_id)
        
        return jsonify(result), 200
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/dashboard_data')
@login_required
def dashboard_data():
    """
    Returns live database metrics for the Dashboard charts.
    """
    try:
        network_data = get_network_cluster_data()
        dashboard_stats = get_dashboard_stats()
        return jsonify({
            "network_clusters": network_data,
            "stats": dashboard_stats
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Run in debug mode for local testing
    os_port = 5000
    app.run(debug=True, port=os_port)
