from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, jsonify, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import bp
from app.auth.forms import LoginForm, RegisterForm, ConfirmationForm
from app.models.user import User
from app.services.cognito import CognitoService

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    
    # Generate Cognito login URL
    cognito_service = CognitoService()
    redirect_uri = url_for('auth.cognito_callback', _external=True)
    cognito_login_url = cognito_service.get_authorization_url(redirect_uri)
    
    if form.validate_on_submit():
        try:
            # Authenticate with Cognito
            response = cognito_service.initiate_auth(form.username.data, form.password.data)
            
            if response.get('AuthenticationResult'):
                access_token = response['AuthenticationResult']['AccessToken']
                
                # Get user info from Cognito
                user_info = cognito_service.get_user_info(access_token)
                
                # Find or create user in our database
                user = User.get_by_cognito_id(user_info['sub'])
                if not user:
                    user = User.create_from_cognito(user_info)
                    user.save()
                
                # Update last login
                user.last_login = datetime.utcnow()
                user.save()
                
                # Log the user in
                login_user(user, remember=form.remember_me.data)
                
                if request.is_json:
                    return jsonify({'success': True, 'redirect': url_for('main.dashboard')})
                
                flash('Login successful!', 'success')
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
            
        except Exception as e:
            current_app.logger.error(f'Login error: {str(e)}')
            error_message = 'Invalid username or password'
            
            if request.is_json:
                return jsonify({'success': False, 'message': error_message})
            
            flash(error_message, 'error')
    
    return render_template('auth/login.html', form=form, cognito_login_url=cognito_login_url)

@bp.route('/cognito-callback')
def cognito_callback():
    code = request.args.get('code')
    if not code:
        flash('Authorization failed', 'error')
        return redirect(url_for('auth.login'))
    
    try:
        cognito_service = CognitoService()
        redirect_uri = url_for('auth.cognito_callback', _external=True)
        
        # Exchange code for tokens
        tokens = cognito_service.exchange_code_for_tokens(code, redirect_uri)
        access_token = tokens['access_token']
        
        # Get user info
        user_info = cognito_service.get_user_info(access_token)
        
        # Find or create user
        user = User.get_by_cognito_id(user_info['sub'])
        if not user:
            user = User.create_from_cognito(user_info)
            user.save()
        
        # Update last login
        user.last_login = datetime.utcnow()
        user.save()
        
        # Log the user in
        login_user(user)
        
        flash('Login successful!', 'success')
        return redirect(url_for('main.dashboard'))
        
    except Exception as e:
        current_app.logger.error(f'Cognito callback error: {str(e)}')
        flash('Authentication failed', 'error')
        return redirect(url_for('auth.login'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegisterForm()
    
    if form.validate_on_submit():
        try:
            cognito_service = CognitoService()
            
            # Register with Cognito
            response = cognito_service.sign_up(
                username=form.username.data,
                password=form.password.data,
                email=form.email.data,
                first_name=form.first_name.data,
                last_name=form.last_name.data
            )
            
            # Store registration data in session for confirmation
            session['registration_data'] = {
                'username': form.username.data,
                'email': form.email.data,
                'first_name': form.first_name.data,
                'last_name': form.last_name.data
            }
            
            flash('Registration successful! Please check your email for a confirmation code.', 'success')
            return redirect(url_for('auth.confirm'))
            
        except Exception as e:
            current_app.logger.error(f'Registration error: {str(e)}')
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('auth/register.html', form=form)

@bp.route('/confirm', methods=['GET', 'POST'])
def confirm():
    form = ConfirmationForm()
    
    if form.validate_on_submit():
        try:
            cognito_service = CognitoService()
            
            # Confirm registration
            cognito_service.confirm_sign_up(form.username.data, form.confirmation_code.data)
            
            # Get registration data from session
            reg_data = session.pop('registration_data', {})
            
            # Create user in our database (they'll be linked when they first login)
            flash('Account confirmed successfully! You can now login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            current_app.logger.error(f'Confirmation error: {str(e)}')
            flash('Confirmation failed. Please check the code and try again.', 'error')
    
    return render_template('auth/confirm.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    try:
        # Generate Cognito logout URL
        cognito_service = CognitoService()
        redirect_uri = url_for('main.index', _external=True)
        cognito_logout_url = cognito_service.logout_url(redirect_uri)
        
        # Logout from Flask-Login
        logout_user()
        flash('You have been logged out.', 'info')
        
        # Redirect to Cognito logout to clear Cognito session
        return redirect(cognito_logout_url)
        
    except Exception as e:
        current_app.logger.error(f'Logout error: {str(e)}')
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('main.index'))
