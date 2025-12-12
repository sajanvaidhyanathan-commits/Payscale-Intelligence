from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Quote
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///kibo_pricing.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists')
        else:
            new_user = User(username=username, password=generate_password_hash(password), theme_color='#38bdf8', background_color='#0f172a')
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    quotes = Quote.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', quotes=quotes, user=current_user)

@app.route('/calculate', methods=['POST'])
@login_required
def calculate():
    try:
        # 1. Inputs
        customer_name = request.form.get('customer_name')
        years = int(request.form.get('years', 1))
        discount_percent = float(request.form.get('discount', 0.0))
        
        # Products (Checkboxes)
        selected_products = request.form.getlist('products') 
        # e.g. ['oms', 'ecomm']

        from pricing_engine import calculate_product_quote
        tcv, breakdown = calculate_product_quote(selected_products, discount_percent, years)
        
        import json
        
        # Save Quote
        new_quote = Quote(
            user_id=current_user.id,
            customer_name=customer_name,
            products_json=json.dumps(selected_products),
            years_input=years,
            discount_input=discount_percent,
            total_tcv=tcv,
            breakdown_json=json.dumps(breakdown)
        )
        db.session.add(new_quote)
        db.session.commit()
        
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        flash(f"Error calculating quote: {str(e)}")
        return redirect(url_for('dashboard'))

@app.route('/settings', methods=['POST'])
@login_required
def update_settings():
    theme_color = request.form.get('theme_color')
    background_color = request.form.get('background_color')
    
    if theme_color:
        current_user.theme_color = theme_color
    if background_color:
        current_user.background_color = background_color
        
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
