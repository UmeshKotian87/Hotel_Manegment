from flask import Flask
from flask_login import LoginManager
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['DATABASE'] = os.path.join(os.path.dirname(__file__), '..', 'hotel_management.db')

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

from app.routes import auth, admin, user
from app.models.database import init_db

# Register blueprints
app.register_blueprint(auth.bp)
app.register_blueprint(admin.bp)
app.register_blueprint(user.bp)

# Initialize database
with app.app_context():
    init_db()

# Made with Bob
