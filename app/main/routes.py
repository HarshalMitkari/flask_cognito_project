from datetime import datetime
from flask import render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from app.main import bp
from app.decorators import require_admin, require_manager_or_admin
from app.models.user import User, Role

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@bp.route('/admin')
@require_manager_or_admin
def admin():
    # Get all users for admin panel
    users = User.get_all()
    roles = Role.get_all()
    return render_template('admin.html', users=users, roles=roles)

# API Routes
@bp.route('/api/user-data')
@login_required
def api_user_data():
    """Return current user data as JSON."""
    return jsonify({
        'username': current_user.username,
        'email': current_user.email,
        'first_name': current_user.first_name,
        'last_name': current_user.last_name,
        'role': current_user.role.name if current_user.role else 'No Role',
        'is_active': current_user.is_active,
        'last_login': current_user.last_login.isoformat() if current_user.last_login else None,
        'created_at': current_user.created_at.isoformat()
    })

@bp.route('/api/test')
@login_required
def api_test():
    """Test API endpoint."""
    return jsonify({
        'message': 'API is working correctly!',
        'timestamp': datetime.utcnow().isoformat(),
        'user': current_user.username,
        'status': 'success'
    })

@bp.route('/api/users')
@require_admin
def api_users():
    """Get all users (admin only)."""
    users = User.get_all()
    return jsonify([{
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role.name if user.role else 'No Role',
        'is_active': user.is_active,
        'created_at': user.created_at.isoformat() if user.created_at else None,
        'last_login': user.last_login.isoformat() if user.last_login else None
    } for user in users])

@bp.route('/api/user/<int:user_id>/role', methods=['POST'])
@require_admin
def api_update_user_role(user_id):
    """Update user role (admin only)."""
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    role_id = request.json.get('role_id')
    
    if role_id:
        role = Role.get_by_id(role_id)
        if not role:
            return jsonify({'success': False, 'message': 'Role not found'}), 404
        
        user.role_id = role_id
        user.save()
        
        return jsonify({
            'success': True,
            'message': f'User {user.username} role updated to {role.name}'
        })
    
    return jsonify({'success': False, 'message': 'Invalid role ID'}), 400

@bp.route('/api/user/<int:user_id>/status', methods=['POST'])
@require_admin
def api_update_user_status(user_id):
    """Update user active status (admin only)."""
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    is_active = request.json.get('is_active')
    
    if isinstance(is_active, bool):
        user.is_active = is_active
        user.save()
        
        status = 'activated' if is_active else 'deactivated'
        return jsonify({
            'success': True,
            'message': f'User {user.username} {status} successfully'
        })
    
    return jsonify({'success': False, 'message': 'Invalid status value'}), 400

# Error handlers
@bp.errorhandler(404)
def not_found_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Not found'}), 404
    return render_template('errors/404.html'), 404

@bp.errorhandler(403)
def forbidden_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Forbidden'}), 403
    return render_template('errors/403.html'), 403

@bp.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Internal server error'}), 500
    return render_template('errors/500.html'), 500
