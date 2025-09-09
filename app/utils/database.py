import pymysql
import pymysql.cursors
from flask import current_app, g
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)

class DatabaseError(Exception):
    """Custom exception for database operations."""
    pass

def get_db_config():
    """Get database configuration from Flask config."""
    if current_app.config['FLASK_ENV'] == 'testing':
        # For testing, we'll use a simple dict to simulate database
        return None
    
    db_url = current_app.config.get('DATABASE_URL')
    if not db_url:
        if current_app.config['FLASK_ENV'] == 'production':
            db_url = current_app.config.get('PROD_DATABASE_URL')
        else:
            db_url = current_app.config.get('DEV_DATABASE_URL')
    
    if not db_url or not db_url.startswith('mysql'):
        raise DatabaseError("MySQL database URL not configured properly")
    
    # Parse MySQL URL: mysql+pymysql://user:password@host:port/database
    # Remove the mysql+pymysql:// part
    db_url = db_url.replace('mysql+pymysql://', '')
    
    if '@' in db_url:
        auth, host_db = db_url.split('@', 1)
        if ':' in auth:
            user, password = auth.split(':', 1)
        else:
            user, password = auth, ''
    else:
        raise DatabaseError("Invalid database URL format")
    
    if '/' in host_db:
        host_port, database = host_db.split('/', 1)
    else:
        raise DatabaseError("Database name not specified in URL")
    
    if ':' in host_port:
        host, port = host_port.split(':', 1)
        port = int(port)
    else:
        host, port = host_port, 3306
    
    return {
        'host': host,
        'port': port,
        'user': user,
        'password': password,
        'database': database,
        'charset': 'utf8mb4',
        'cursorclass': pymysql.cursors.DictCursor,
        'autocommit': False
    }

def get_db_connection():
    """Get database connection, creating one if necessary."""
    if 'db' not in g:
        config = get_db_config()
        if config is None:
            # Return None for testing mode
            return None
        
        try:
            g.db = pymysql.connect(**config)
        except Exception as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            raise DatabaseError(f"Database connection failed: {str(e)}")
    
    return g.db

def close_db(e=None):
    """Close database connection."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

@contextmanager
def get_db_cursor(commit=False):
    """Context manager for database cursor."""
    connection = get_db_connection()
    if connection is None:
        # For testing mode, yield None
        yield None
        return
    
    cursor = connection.cursor()
    try:
        yield cursor
        if commit:
            connection.commit()
    except Exception as e:
        connection.rollback()
        logger.error(f"Database operation failed: {str(e)}")
        raise DatabaseError(f"Database operation failed: {str(e)}")
    finally:
        cursor.close()

def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    """Execute a SQL query and return results."""
    with get_db_cursor(commit=commit) as cursor:
        if cursor is None:
            # Return empty result for testing
            return None if fetch_one else [] if fetch_all else None
        
        try:
            cursor.execute(query, params or ())
            
            if fetch_one:
                return cursor.fetchone()
            elif fetch_all:
                return cursor.fetchall()
            elif commit:
                return cursor.rowcount
            else:
                return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
                
        except Exception as e:
            logger.error(f"Query execution failed: {query}, params: {params}, error: {str(e)}")
            raise DatabaseError(f"Query execution failed: {str(e)}")

def execute_many(query, params_list, commit=True):
    """Execute a query with multiple parameter sets."""
    with get_db_cursor(commit=commit) as cursor:
        if cursor is None:
            return 0
        
        try:
            cursor.executemany(query, params_list)
            return cursor.rowcount
        except Exception as e:
            logger.error(f"Bulk query execution failed: {query}, error: {str(e)}")
            raise DatabaseError(f"Bulk query execution failed: {str(e)}")

def init_app(app):
    """Initialize database utilities with Flask app."""
    app.teardown_appcontext(close_db)
