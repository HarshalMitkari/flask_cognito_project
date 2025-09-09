import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class BaseConfig:
    """Base configuration class."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    # Raw SQL connection will use DATABASE_URL or env-specific URLs
    DATABASE_URL = os.environ.get('DATABASE_URL')
    
    # AWS Cognito configuration
    AWS_COGNITO_REGION = os.environ.get('AWS_COGNITO_REGION', 'us-east-1')
    AWS_COGNITO_USER_POOL_ID = os.environ.get('AWS_COGNITO_USER_POOL_ID')
    AWS_COGNITO_USER_POOL_CLIENT_ID = os.environ.get('AWS_COGNITO_USER_POOL_CLIENT_ID')
    AWS_COGNITO_USER_POOL_CLIENT_SECRET = os.environ.get('AWS_COGNITO_USER_POOL_CLIENT_SECRET')
    AWS_COGNITO_DOMAIN = os.environ.get('AWS_COGNITO_DOMAIN')
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    
    # Application settings
    WTF_CSRF_ENABLED = True
    BOOTSTRAP_SERVE_LOCAL = True

class DevelopmentConfig(BaseConfig):
    """Development configuration."""
    DEBUG = True
    
    # MySQL Database URL for development
    DEV_DATABASE_URL = os.environ.get('DEV_DATABASE_URL') or \
        'mysql+pymysql://root:rootroot@localhost/flask_app_dev'
    
    # Allow CSRF to be disabled for testing
    WTF_CSRF_ENABLED = False

class TestingConfig(BaseConfig):
    """Testing configuration."""
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    
    # Use SQLite or in-memory for testing if desired
    TEST_DATABASE_URL = os.environ.get('TEST_DATABASE_URL') or \
        'mysql+pymysql://root:password@localhost/flask_app_test'

class ProductionConfig(BaseConfig):
    """Production configuration."""
    DEBUG = False
    
    # MySQL Database URL for production
    PROD_DATABASE_URL = os.environ.get('PROD_DATABASE_URL') or \
        'mysql+pymysql://user:password@localhost/flask_app_prod'
    
    # Additional security settings for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class Config:
    """Configuration factory."""
    
    @staticmethod
    def get_config(env_name):
        """Get configuration class based on environment name."""
        config_map = {
            'development': DevelopmentConfig,
            'testing': TestingConfig,
            'production': ProductionConfig
        }
        return config_map.get(env_name.lower(), DevelopmentConfig)
