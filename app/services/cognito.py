import boto3
import requests
import base64
import hashlib
import hmac
from jose import jwt, JWTError
from flask import current_app, url_for
from botocore.exceptions import ClientError

class CognitoService:
    def __init__(self):
        self.region = current_app.config['AWS_COGNITO_REGION']
        self.user_pool_id = current_app.config['AWS_COGNITO_USER_POOL_ID']
        self.client_id = current_app.config['AWS_COGNITO_USER_POOL_CLIENT_ID']
        self.client_secret = current_app.config['AWS_COGNITO_USER_POOL_CLIENT_SECRET']
        self.domain = current_app.config['AWS_COGNITO_DOMAIN']
        
        # Initialize Cognito client
        self.cognito_client = boto3.client(
            'cognito-idp',
            region_name=self.region,
            aws_access_key_id=current_app.config['AWS_ACCESS_KEY_ID'],
            aws_secret_access_key=current_app.config['AWS_SECRET_ACCESS_KEY']
        )
        
        # Get JWKS for token verification
        self.jwks_url = f"https://cognito-idp.{self.region}.amazonaws.com/{self.user_pool_id}/.well-known/jwks.json"
    
    def _get_secret_hash(self, username):
        """Generate secret hash for Cognito operations."""
        if not self.client_secret:
            return None
        
        message = username + self.client_id
        dig = hmac.new(
            self.client_secret.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.b64encode(dig).decode()
    
    def get_authorization_url(self, redirect_uri):
        """Get Cognito authorization URL."""
        return (
            f"https://{self.domain}.auth.{self.region}.amazoncognito.com/oauth2/authorize?"
            f"client_id={self.client_id}&"
            f"response_type=code&"
            f"scope=openid+profile+email&"
            f"redirect_uri={redirect_uri}"
        )
    
    def exchange_code_for_tokens(self, code, redirect_uri):
        """Exchange authorization code for tokens."""
        token_url = f"https://{self.domain}.auth.{self.region}.amazoncognito.com/oauth2/token"
        
        data = {
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'code': code,
            'redirect_uri': redirect_uri
        }
        
        # Add client secret if available
        if self.client_secret:
            auth_string = f"{self.client_id}:{self.client_secret}"
            auth_bytes = base64.b64encode(auth_string.encode()).decode()
            headers = {'Authorization': f'Basic {auth_bytes}'}
        else:
            headers = {}
        
        response = requests.post(token_url, data=data, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Token exchange failed: {response.text}")
    
    def verify_token(self, token):
        """Verify JWT token and return user claims."""
        try:
            # Get JWKS
            jwks_response = requests.get(self.jwks_url)
            jwks = jwks_response.json()
            
            # Decode token header to get kid
            unverified_header = jwt.get_unverified_header(token)
            kid = unverified_header['kid']
            
            # Find the correct key
            key = None
            for jwk in jwks['keys']:
                if jwk['kid'] == kid:
                    key = jwk
                    break
            
            if not key:
                raise Exception('Unable to find a signing key that matches')
            
            # Verify and decode token
            claims = jwt.decode(
                token,
                key,
                algorithms=['RS256'],
                audience=self.client_id,
                issuer=f"https://cognito-idp.{self.region}.amazonaws.com/{self.user_pool_id}"
            )
            
            return claims
        
        except JWTError as e:
            raise Exception(f"Token verification failed: {str(e)}")
    
    def get_user_info(self, access_token):
        """Get user information from Cognito."""
        try:
            response = self.cognito_client.get_user(AccessToken=access_token)
            
            # Convert attributes to dictionary
            user_attributes = {}
            for attr in response.get('UserAttributes', []):
                user_attributes[attr['Name']] = attr['Value']
            
            return {
                'username': response.get('Username'),
                'email': user_attributes.get('email'),
                'email_verified': user_attributes.get('email_verified') == 'true',
                'given_name': user_attributes.get('given_name'),
                'family_name': user_attributes.get('family_name'),
                'sub': user_attributes.get('sub'),
                'cognito:username': user_attributes.get('cognito:username', response.get('Username'))
            }
            
        except ClientError as e:
            raise Exception(f"Failed to get user info: {str(e)}")
    
    def sign_up(self, username, password, email, first_name=None, last_name=None):
        """Register a new user with Cognito."""
        try:
            user_attributes = [
                {'Name': 'email', 'Value': email}
            ]
            
            if first_name:
                user_attributes.append({'Name': 'given_name', 'Value': first_name})
            if last_name:
                user_attributes.append({'Name': 'family_name', 'Value': last_name})
            
            kwargs = {
                'ClientId': self.client_id,
                'Username': username,
                'Password': password,
                'UserAttributes': user_attributes
            }
            
            if self.client_secret:
                kwargs['SecretHash'] = self._get_secret_hash(username)
            
            response = self.cognito_client.sign_up(**kwargs)
            return response
            
        except ClientError as e:
            raise Exception(f"Sign up failed: {str(e)}")
    
    def confirm_sign_up(self, username, confirmation_code):
        """Confirm user registration."""
        try:
            kwargs = {
                'ClientId': self.client_id,
                'Username': username,
                'ConfirmationCode': confirmation_code
            }
            
            if self.client_secret:
                kwargs['SecretHash'] = self._get_secret_hash(username)
            
            response = self.cognito_client.confirm_sign_up(**kwargs)
            return response
            
        except ClientError as e:
            raise Exception(f"Confirmation failed: {str(e)}")
    
    def initiate_auth(self, username, password):
        """Authenticate user with username and password."""
        try:
            kwargs = {
                'ClientId': self.client_id,
                'AuthFlow': 'USER_PASSWORD_AUTH',
                'AuthParameters': {
                    'USERNAME': username,
                    'PASSWORD': password
                }
            }
            
            if self.client_secret:
                kwargs['AuthParameters']['SECRET_HASH'] = self._get_secret_hash(username)
            
            response = self.cognito_client.initiate_auth(**kwargs)
            return response
            
        except ClientError as e:
            raise Exception(f"Authentication failed: {str(e)}")
    
    def logout_url(self, redirect_uri):
        """Get Cognito logout URL."""
        return (
            f"https://{self.domain}.auth.{self.region}.amazoncognito.com/logout?"
            f"client_id={self.client_id}&"
            f"logout_uri={redirect_uri}"
        )
