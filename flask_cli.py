#!/usr/bin/env python
"""Flask CLI commands for database initialization and management using raw SQL."""

import click
from flask.cli import with_appcontext
from app import create_app
from app.models.user import Role, Permission

def init_db_command():
    """Initialize the database with default data using raw SQL."""
    # Insert default roles
    Role.insert_roles()
    
    # Insert default permissions (optional)
    permissions = [
        ('read_users', 'Can view user information'),
        ('edit_users', 'Can modify user information'),
        ('delete_users', 'Can delete users'),
        ('manage_roles', 'Can manage user roles'),
        ('admin_access', 'Full administrative access')
    ]
    
    for perm_name, perm_desc in permissions:
        permission = Permission.get_by_name(perm_name)
        if not permission:
            permission = Permission(name=perm_name, description=perm_desc)
            permission.save()
    
    click.echo('Database initialized successfully!')

@click.command()
@with_appcontext
def init_db():
    """Initialize database command."""
    init_db_command()

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        init_db_command()
