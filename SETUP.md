# Flask Cognito Project - Quick Setup Guide

## 🚀 Quick Start (5 minutes)

### 1. Environment Setup
```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
```bash
# Copy environment template
cp .env.sample .env

# Edit .env file with your settings
nano .env  # or use your preferred editor
```

**Required Environment Variables:**
```env
SECRET_KEY=your-super-secret-key-here
FLASK_ENV=development
DEV_DATABASE_URL=mysql+pymysql://root:password@localhost/flask_app_dev
AWS_COGNITO_REGION=us-east-1
AWS_COGNITO_USER_POOL_ID=your-pool-id
AWS_COGNITO_USER_POOL_CLIENT_ID=your-client-id
AWS_COGNITO_USER_POOL_CLIENT_SECRET=your-client-secret
AWS_COGNITO_DOMAIN=your-domain
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
```

### 3. Database Setup
```bash
# Option 1: Automated setup (recommended)
python init_database.py

# Option 2: Manual setup
mysql -u root -p -e "CREATE DATABASE flask_app_dev;"
mysql -u root -p flask_app_dev < database/schema.sql
mysql -u root -p flask_app_dev < database/initial_data.sql
```

### 4. AWS Cognito Configuration
1. Go to AWS Cognito Console
2. Create a User Pool
3. Configure App Client:
   - Enable `USER_PASSWORD_AUTH` flow
   - Add redirect URI: `http://localhost:5000/auth/cognito-callback`
   - Add logout URI: `http://localhost:5000/`
   - Enable scopes: `openid`, `profile`, `email`

### 5. Run the Application
```bash
python app.py
```

Visit: `http://localhost:5000`

## 🔧 Troubleshooting

### Common Issues:

**Import Errors:**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

**Database Connection Issues:**
```bash
# Check MySQL is running
brew services start mysql  # macOS
sudo systemctl start mysql  # Linux

# Verify database exists
mysql -u root -p -e "SHOW DATABASES;"
```

**Cognito Configuration Issues:**
- Verify all AWS credentials are correct in `.env`
- Check redirect URIs match exactly (no trailing slashes)
- Ensure User Pool has correct authentication flows enabled

## 📋 Dependency Information

**Core Dependencies:**
- Flask 2.3.3
- Werkzeug 2.3.7 (compatible version)
- PyMySQL 1.1.0 (raw SQL connector)
- boto3 1.28.82 (AWS SDK)
- python-jose 3.3.0 (JWT handling)

**Development Environment:**
- Python 3.9+ recommended
- MySQL 8.0+ or MariaDB 10.3+
- AWS Account with Cognito access

## 🚀 Production Deployment

For production deployment:

1. Set `FLASK_ENV=production` in environment
2. Use strong `SECRET_KEY`
3. Configure production database URL
4. Use HTTPS for all URLs
5. Set up proper logging
6. Use gunicorn: `gunicorn -w 4 app:app`

## 📁 Project Structure Summary

```
flask_cognito_project/
├── app/                    # Application package
│   ├── auth/              # Authentication routes
│   ├── main/              # Main application routes
│   ├── models/            # Database models (raw SQL)
│   ├── services/          # External services (Cognito)
│   ├── templates/         # HTML templates
│   ├── static/           # CSS, JS, images
│   └── utils/            # Database utilities
├── database/             # SQL schema and data files
├── config/              # Environment configurations
├── .env                 # Environment variables
└── requirements.txt     # Python dependencies
```

## ✅ Verification Checklist

- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Environment variables configured
- [ ] Database created and initialized
- [ ] AWS Cognito configured
- [ ] Application starts without errors
- [ ] Can access home page at localhost:5000
