from flask_login import UserMixin
from app.models.database import query_db

class User(UserMixin):
    def __init__(self, id, username, email, full_name, role):
        self.id = id
        self.username = username
        self.email = email
        self.full_name = full_name
        self.role = role
    
    @staticmethod
    def get(user_id):
        """Get user by ID"""
        user_data = query_db('SELECT * FROM users WHERE id = ?', [user_id], one=True)
        if user_data:
            return User(
                id=user_data['id'],
                username=user_data['username'],
                email=user_data['email'],
                full_name=user_data['full_name'],
                role=user_data['role']
            )
        return None
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        user_data = query_db('SELECT * FROM users WHERE username = ?', [username], one=True)
        if user_data:
            return User(
                id=user_data['id'],
                username=user_data['username'],
                email=user_data['email'],
                full_name=user_data['full_name'],
                role=user_data['role']
            )
        return None
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'

# Made with Bob
