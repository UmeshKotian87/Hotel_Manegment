from app import app, login_manager
from app.models.user import User
from app.models.database import close_db

@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.get(int(user_id))

@app.teardown_appcontext
def teardown_db(exception=None):
    """Close database connection at the end of request"""
    close_db(exception)

@app.route('/')
def index():
    """Redirect to login page"""
    from flask import redirect, url_for
    return redirect(url_for('auth.login'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)

# Made with Bob
