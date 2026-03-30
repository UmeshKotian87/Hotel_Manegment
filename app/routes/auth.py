from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import check_password_hash, generate_password_hash
from app.models.database import get_db
from app.models.user import User

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page for both admin and user"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        db = get_db()
        user_data = db.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        
        if user_data and check_password_hash(user_data['password'], password):
            user = User(
                id=user_data['id'],
                username=user_data['username'],
                email=user_data['email'],
                full_name=user_data['full_name'],
                role=user_data['role']
            )
            login_user(user)
            
            # Redirect based on role
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('user.dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        
        db = get_db()
        error = None
        
        # Validation
        if not username or not password or not email or not full_name:
            error = 'All fields are required'
        elif db.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone():
            error = f'Username {username} is already registered'
        elif db.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone():
            error = f'Email {email} is already registered'
        
        if error is None:
            db.execute(
                'INSERT INTO users (username, password, email, full_name, phone, role) VALUES (?, ?, ?, ?, ?, ?)',
                (username, generate_password_hash(password), email, full_name, phone, 'user')
            )
            db.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
        
        flash(error, 'error')
    
    return render_template('register.html')

@bp.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('auth.login'))

# Made with Bob
