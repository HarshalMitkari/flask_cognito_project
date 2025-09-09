-- Initial data for Flask Cognito Project
-- Insert default roles and permissions

-- Insert default roles
INSERT IGNORE INTO roles (name, description) VALUES
('Admin', 'Administrator with full access to all features'),
('Manager', 'Manager with limited administrative access'),
('User', 'Regular user with basic access to application features');

-- Insert default permissions
INSERT IGNORE INTO permissions (name, description) VALUES
('read_users', 'Can view user information'),
('edit_users', 'Can modify user information'),
('delete_users', 'Can delete users'),
('manage_roles', 'Can manage user roles'),
('admin_access', 'Full administrative access'),
('manage_permissions', 'Can manage permissions'),
('view_analytics', 'Can view application analytics'),
('manage_settings', 'Can manage application settings');

-- Assign permissions to roles
-- Admin gets all permissions
INSERT IGNORE INTO role_permissions (role_id, permission_id) 
SELECT r.id, p.id FROM roles r, permissions p WHERE r.name = 'Admin';

-- Manager gets limited permissions
INSERT IGNORE INTO role_permissions (role_id, permission_id) 
SELECT r.id, p.id FROM roles r, permissions p 
WHERE r.name = 'Manager' AND p.name IN ('read_users', 'edit_users', 'view_analytics');

-- User gets basic permissions (none by default - they just have access to their own data)
