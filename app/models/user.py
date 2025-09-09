from flask_login import UserMixin
from datetime import datetime
from app.utils.database import execute_query, DatabaseError
import logging

logger = logging.getLogger(__name__)

class Role:
    """Role model using raw SQL queries."""
    
    def __init__(self, id=None, name=None, description=None, created_at=None, updated_at=None):
        self.id = id
        self.name = name
        self.description = description
        self.created_at = created_at
        self.updated_at = updated_at
        self._permissions = None
    
    def __repr__(self):
        return f'<Role {self.name}>'
    
    @classmethod
    def get_by_id(cls, role_id):
        """Get role by ID."""
        query = "SELECT * FROM roles WHERE id = %s"
        result = execute_query(query, (role_id,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_by_name(cls, name):
        """Get role by name."""
        query = "SELECT * FROM roles WHERE name = %s"
        result = execute_query(query, (name,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_all(cls):
        """Get all roles."""
        query = "SELECT * FROM roles ORDER BY name"
        results = execute_query(query, fetch_all=True)
        return [cls(**result) for result in results] if results else []
    
    def save(self):
        """Save role to database."""
        if self.id:
            # Update existing role
            query = """UPDATE roles 
                      SET name = %s, description = %s, updated_at = %s 
                      WHERE id = %s"""
            execute_query(query, (self.name, self.description, datetime.utcnow(), self.id), commit=True)
        else:
            # Create new role
            query = """INSERT INTO roles (name, description, created_at, updated_at) 
                      VALUES (%s, %s, %s, %s)"""
            now = datetime.utcnow()
            self.id = execute_query(query, (self.name, self.description, now, now), commit=True)
            self.created_at = now
            self.updated_at = now
    
    @property
    def permissions(self):
        """Get permissions for this role."""
        if self._permissions is None:
            query = """SELECT p.* FROM permissions p 
                      JOIN role_permissions rp ON p.id = rp.permission_id 
                      WHERE rp.role_id = %s"""
            results = execute_query(query, (self.id,), fetch_all=True)
            self._permissions = [Permission(**result) for result in results] if results else []
        return self._permissions
    
    @staticmethod
    def insert_roles():
        """Insert default roles."""
        roles = {
            'Admin': 'Administrator with full access',
            'Manager': 'Manager with limited administrative access',
            'User': 'Regular user with basic access'
        }
        for name, description in roles.items():
            role = Role.get_by_name(name)
            if role is None:
                role = Role(name=name, description=description)
                role.save()

class Permission:
    """Permission model using raw SQL queries."""
    
    def __init__(self, id=None, name=None, description=None, created_at=None):
        self.id = id
        self.name = name
        self.description = description
        self.created_at = created_at
    
    def __repr__(self):
        return f'<Permission {self.name}>'
    
    @classmethod
    def get_by_id(cls, permission_id):
        """Get permission by ID."""
        query = "SELECT * FROM permissions WHERE id = %s"
        result = execute_query(query, (permission_id,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_by_name(cls, name):
        """Get permission by name."""
        query = "SELECT * FROM permissions WHERE name = %s"
        result = execute_query(query, (name,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_all(cls):
        """Get all permissions."""
        query = "SELECT * FROM permissions ORDER BY name"
        results = execute_query(query, fetch_all=True)
        return [cls(**result) for result in results] if results else []
    
    def save(self):
        """Save permission to database."""
        if self.id:
            # Update existing permission
            query = "UPDATE permissions SET name = %s, description = %s WHERE id = %s"
            execute_query(query, (self.name, self.description, self.id), commit=True)
        else:
            # Create new permission
            query = "INSERT INTO permissions (name, description, created_at) VALUES (%s, %s, %s)"
            self.id = execute_query(query, (self.name, self.description, datetime.utcnow()), commit=True)
            self.created_at = datetime.utcnow()

class User(UserMixin):
    """User model using raw SQL queries."""
    
    def __init__(self, id=None, cognito_user_id=None, email=None, username=None, 
                 first_name=None, last_name=None, is_active=True, role_id=None,
                 created_at=None, updated_at=None, last_login=None):
        self.id = id
        self.cognito_user_id = cognito_user_id
        self.email = email
        self.username = username
        self.first_name = first_name
        self.last_name = last_name
        self.is_active = is_active
        self.role_id = role_id
        self.created_at = created_at
        self.updated_at = updated_at
        self.last_login = last_login
        self._role = None
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    @classmethod
    def get_by_id(cls, user_id):
        """Get user by ID."""
        query = "SELECT * FROM users WHERE id = %s"
        result = execute_query(query, (user_id,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_by_email(cls, email):
        """Get user by email."""
        query = "SELECT * FROM users WHERE email = %s"
        result = execute_query(query, (email,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_by_username(cls, username):
        """Get user by username."""
        query = "SELECT * FROM users WHERE username = %s"
        result = execute_query(query, (username,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_by_cognito_id(cls, cognito_user_id):
        """Get user by Cognito user ID."""
        query = "SELECT * FROM users WHERE cognito_user_id = %s"
        result = execute_query(query, (cognito_user_id,), fetch_one=True)
        if result:
            return cls(**result)
        return None
    
    @classmethod
    def get_all(cls):
        """Get all users."""
        query = "SELECT * FROM users ORDER BY created_at DESC"
        results = execute_query(query, fetch_all=True)
        return [cls(**result) for result in results] if results else []
    
    def save(self):
        """Save user to database."""
        if self.id:
            # Update existing user
            query = """UPDATE users 
                      SET cognito_user_id = %s, email = %s, username = %s, 
                          first_name = %s, last_name = %s, is_active = %s, 
                          role_id = %s, updated_at = %s, last_login = %s
                      WHERE id = %s"""
            execute_query(query, (
                self.cognito_user_id, self.email, self.username,
                self.first_name, self.last_name, self.is_active,
                self.role_id, datetime.utcnow(), self.last_login, self.id
            ), commit=True)
            self.updated_at = datetime.utcnow()
        else:
            # Create new user
            query = """INSERT INTO users 
                      (cognito_user_id, email, username, first_name, last_name, 
                       is_active, role_id, created_at, updated_at, last_login) 
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            now = datetime.utcnow()
            self.id = execute_query(query, (
                self.cognito_user_id, self.email, self.username,
                self.first_name, self.last_name, self.is_active,
                self.role_id, now, now, self.last_login
            ), commit=True)
            self.created_at = now
            self.updated_at = now
    
    def delete(self):
        """Delete user from database."""
        if self.id:
            query = "DELETE FROM users WHERE id = %s"
            execute_query(query, (self.id,), commit=True)
    
    @property
    def role(self):
        """Get user's role."""
        if self._role is None and self.role_id:
            self._role = Role.get_by_id(self.role_id)
        return self._role
    
    def get_full_name(self):
        """Return user's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def has_permission(self, permission_name):
        """Check if user has a specific permission."""
        if not self.role:
            return False
        return any(perm.name == permission_name for perm in self.role.permissions)
    
    def has_role(self, role_name):
        """Check if user has a specific role."""
        return self.role and self.role.name == role_name
    
    def is_admin(self):
        """Check if user is an admin."""
        return self.has_role('Admin')
    
    def is_manager(self):
        """Check if user is a manager."""
        return self.has_role('Manager')
    
    @staticmethod
    def create_from_cognito(cognito_data):
        """Create a user from Cognito user data."""
        # Get default role
        default_role = Role.get_by_name('User')
        
        user = User(
            cognito_user_id=cognito_data.get('sub'),
            email=cognito_data.get('email'),
            username=cognito_data.get('cognito:username', cognito_data.get('email')),
            first_name=cognito_data.get('given_name'),
            last_name=cognito_data.get('family_name'),
            role_id=default_role.id if default_role else None
        )
        
        return user
