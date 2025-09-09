from functools import wraps
from flask import abort, request, jsonify
from flask_login import current_user

def require_role(role_name):
    """Decorator to require a specific role."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                if request.is_json:
                    return jsonify({'error': 'Authentication required'}), 401
                abort(401)
            
            if not current_user.has_role(role_name):
                if request.is_json:
                    return jsonify({'error': 'Insufficient permissions'}), 403
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def require_permission(permission_name):
    """Decorator to require a specific permission."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                if request.is_json:
                    return jsonify({'error': 'Authentication required'}), 401
                abort(401)
            
            if not current_user.has_permission(permission_name):
                if request.is_json:
                    return jsonify({'error': 'Insufficient permissions'}), 403
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def require_admin(f):
    """Decorator to require admin role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            if request.is_json:
                return jsonify({'error': 'Authentication required'}), 401
            abort(401)
        
        if not current_user.is_admin():
            if request.is_json:
                return jsonify({'error': 'Admin access required'}), 403
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function

def require_manager_or_admin(f):
    """Decorator to require manager or admin role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            if request.is_json:
                return jsonify({'error': 'Authentication required'}), 401
            abort(401)
        
        if not (current_user.is_admin() or current_user.is_manager()):
            if request.is_json:
                return jsonify({'error': 'Manager or Admin access required'}), 403
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function

def require_roles(*role_names):
    """Decorator to require any of the specified roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                if request.is_json:
                    return jsonify({'error': 'Authentication required'}), 401
                abort(401)
            
            if not any(current_user.has_role(role) for role in role_names):
                if request.is_json:
                    return jsonify({'error': 'Insufficient permissions'}), 403
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
