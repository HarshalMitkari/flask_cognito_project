#!/usr/bin/env python
"""Database initialization script using raw SQL."""

import os
import pymysql
from urllib.parse import urlparse
from app import create_app

def parse_database_url(url):
    """Parse database URL and return connection parameters."""
    # Remove the mysql+pymysql:// part
    url = url.replace('mysql+pymysql://', '')
    
    if '@' in url:
        auth, host_db = url.split('@', 1)
        if ':' in auth:
            user, password = auth.split(':', 1)
        else:
            user, password = auth, ''
    else:
        raise ValueError("Invalid database URL format")
    
    if '/' in host_db:
        host_port, database = host_db.split('/', 1)
    else:
        raise ValueError("Database name not specified in URL")
    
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
        'charset': 'utf8mb4'
    }

def read_sql_file(filepath):
    """Read SQL file and return its contents."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: SQL file {filepath} not found")
        return None

def execute_sql_script(connection, sql_script):
    """Execute SQL script with multiple statements."""
    if not sql_script:
        return False
    
    # Split the script into individual statements
    statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
    
    try:
        with connection.cursor() as cursor:
            for statement in statements:
                if statement:
                    print(f"Executing: {statement[:50]}...")
                    cursor.execute(statement)
            connection.commit()
            print("SQL script executed successfully")
            return True
    except Exception as e:
        connection.rollback()
        print(f"Error executing SQL script: {str(e)}")
        return False

def init_database():
    """Initialize the database with schema and initial data."""
    app = create_app()
    
    with app.app_context():
        # Get database URL from config
        if app.config['FLASK_ENV'] == 'production':
            db_url = app.config.get('PROD_DATABASE_URL')
        else:
            db_url = app.config.get('DEV_DATABASE_URL')
        
        if not db_url:
            print("Error: Database URL not configured")
            return False
        
        try:
            # Parse database URL
            db_config = parse_database_url(db_url)
            
            # Connect to MySQL server (without specifying database)
            server_config = db_config.copy()
            database_name = server_config.pop('database')
            
            print(f"Connecting to MySQL server at {db_config['host']}...")
            connection = pymysql.connect(**server_config)
            
            # Create database if it doesn't exist
            with connection.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
                cursor.execute(f"USE {database_name}")
            connection.commit()
            print(f"Database '{database_name}' created/selected successfully")
            
            # Read and execute schema SQL
            schema_sql = read_sql_file('database/schema.sql')
            if schema_sql:
                print("Creating database schema...")
                if not execute_sql_script(connection, schema_sql):
                    return False
            else:
                print("Warning: Could not read schema.sql file")
                return False
            
            # Read and execute initial data SQL
            initial_data_sql = read_sql_file('database/initial_data.sql')
            if initial_data_sql:
                print("Inserting initial data...")
                if not execute_sql_script(connection, initial_data_sql):
                    return False
            else:
                print("Warning: Could not read initial_data.sql file")
                return False
            
            connection.close()
            print("\n✅ Database initialization completed successfully!")
            print(f"Database '{database_name}' is ready to use.")
            return True
            
        except Exception as e:
            print(f"❌ Database initialization failed: {str(e)}")
            return False

if __name__ == '__main__':
    print("🚀 Initializing Flask Cognito Project Database...")
    print("=" * 50)
    
    success = init_database()
    
    if success:
        print("\n📋 Next steps:")
        print("1. Configure your AWS Cognito settings in .env file")
        print("2. Run the application with: python app.py")
        print("3. Access the app at http://localhost:5000")
    else:
        print("\n❌ Database initialization failed. Please check the errors above.")
        exit(1)
