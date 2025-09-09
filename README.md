# Flask Cognito Project

A comprehensive Flask web application with AWS Cognito authentication, role-based access control, and MySQL database integration.

## Features

- **AWS Cognito Authentication**: Secure user authentication using AWS Cognito
- **Role-Based Access Control**: Admin, Manager, and User roles with granular permissions
- **Multi-Environment Support**: Development, Testing, and Production configurations
- **MySQL Database**: Raw SQL queries with PyMySQL connector
- **Responsive UI**: Bootstrap 5 with custom CSS and JavaScript
- **AJAX Integration**: Dynamic content loading and form submissions
- **RESTful API**: JSON API endpoints for frontend interactions

## Project Structure

```
flask_cognito_project/
├── app/
│   ├── __init__.py              # Flask application factory
│   ├── auth/                    # Authentication blueprint
│   │   ├── __init__.py
│   │   ├── routes.py           # Auth routes (login, register, logout)
│   │   └── forms.py            # WTForms for authentication
│   ├── main/                    # Main application blueprint
│   │   ├── __init__.py
│   │   └── routes.py           # Main routes and API endpoints
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py             # User, Role, Permission models
│   ├── services/
│   │   ├── __init__.py
│   │   └── cognito.py          # AWS Cognito service integration
│   ├── templates/
│   │   ├── base.html           # Base template
│   │   ├── index.html          # Home page
│   │   ├── dashboard.html      # User dashboard
│   │   └── auth/
│   │       └── login.html      # Login page
│   ├── static/
│   │   ├── css/
│   │   │   └── custom.css      # Custom styles
│   │   └── js/
│   │       └── app.js          # Custom JavaScript
│   └── decorators.py           # Role-based authorization decorators
├── config/
│   ├── __init__.py
│   └── config.py               # Environment configurations
├── database/                   # Database schema and initial data SQL files
├── app.py                      # Application entry point
├── requirements.txt            # Python dependencies
├── .env.sample                 # Environment variables template
├── .gitignore                  # Git ignore file
└── README.md                   # This file
```

## Setup Instructions

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd flask_cognito_project

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
# Copy the sample environment file
cp .env.sample .env

# Edit .env file with your configuration
```

Required environment variables:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development

# Database Configuration
DEV_DATABASE_URL=mysql+pymysql://username:password@localhost/flask_app_dev

# AWS Cognito Configuration
AWS_COGNITO_REGION=us-east-1
AWS_COGNITO_USER_POOL_ID=your-user-pool-id
AWS_COGNITO_USER_POOL_CLIENT_ID=your-client-id
AWS_COGNITO_USER_POOL_CLIENT_SECRET=your-client-secret
AWS_COGNITO_DOMAIN=your-cognito-domain
AWS_ACCESS_KEY_ID=your-access-key-id
AWS_SECRET_ACCESS_KEY=your-secret-access-key
```

### 3. Setup AWS Cognito

1. Create a User Pool in AWS Cognito Console
2. Configure App Client with these settings:
   - Enable SRP authentication flows
   - Enable OAuth 2.0 flows
   - Add redirect URIs: `http://localhost:5000/auth/cognito-callback`
   - Set logout URLs: `http://localhost:5000/`
   - Enable `openid`, `profile`, and `email` scopes

### 4. Setup MySQL Database

```bash
# Create database
mysql -u root -p
CREATE DATABASE flask_app_dev;
```

### 5. Initialize Database

```bash
# Run the database initialization script
python init_database.py

# This script will:
# 1. Create the database if it doesn't exist
# 2. Create all tables using raw SQL
# 3. Insert default roles and permissions
```

Alternatively, you can run the SQL files manually:

```bash
# Connect to MySQL and run the schema
mysql -u root -p flask_app_dev < database/schema.sql

# Insert initial data
mysql -u root -p flask_app_dev < database/initial_data.sql
```

### 6. Run the Application

```bash
# Development
python app.py

# Or using Flask CLI
flask run
```

Visit `http://localhost:5000` to access the application.

## Environment Configurations

### Development
- Debug mode enabled
- MySQL database with raw SQL queries
- CSRF protection disabled for testing

### Testing
- Testing mode enabled
- MySQL test database
- CSRF protection disabled

### Production
- Debug mode disabled
- MySQL database with connection pooling
- Enhanced security settings
- HTTPS cookies

## API Endpoints

### Authentication
- `GET /auth/login` - Login page
- `POST /auth/login` - Login form submission
- `GET /auth/register` - Registration page
- `POST /auth/register` - Registration form submission
- `GET /auth/logout` - Logout

### Main Application
- `GET /` - Home page
- `GET /dashboard` - User dashboard (login required)
- `GET /profile` - User profile (login required)
- `GET /admin` - Admin panel (admin/manager required)

### API Endpoints
- `GET /api/user-data` - Current user data (JSON)
- `GET /api/test` - Test endpoint (JSON)
- `GET /api/users` - All users (admin only)
- `POST /api/user/<id>/role` - Update user role (admin only)
- `POST /api/user/<id>/status` - Update user status (admin only)

## Role-Based Access Control

### Roles
- **Admin**: Full access to all features
- **Manager**: Limited administrative access
- **User**: Basic user access

### Decorators
```python
from app.decorators import require_admin, require_role, require_permission

@require_admin
def admin_only_view():
    pass

@require_role('Manager')
def manager_only_view():
    pass

@require_permission('edit_users')
def permission_based_view():
    pass
```

## Frontend Features

### Bootstrap 5 Integration
- Responsive design
- Modern UI components
- Dark/light theme support

### AJAX Functionality
- Dynamic content loading
- Form submissions without page reload
- Real-time updates

### Custom JavaScript
- Utility functions
- Form validation
- Toast notifications
- Loading overlays

## Security Features

- CSRF protection
- Secure session management
- Input validation and sanitization
- SQL injection prevention
- XSS protection
- Role-based authorization
- AWS Cognito integration

## Deployment

### Docker (Optional)
```bash
# Build image
docker build -t flask-cognito-app .

# Run container
docker run -p 5000:5000 --env-file .env flask-cognito-app
```

### Production Deployment
1. Set `FLASK_ENV=production`
2. Use a production WSGI server (gunicorn included)
3. Configure reverse proxy (nginx)
4. Set up SSL certificates
5. Use production database
6. Configure proper logging

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.
