from flask import request, jsonify, session
from functools import wraps
from models import db, Admin, Opportunity, PasswordReset
import re

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

def validate_email(email):
    """Validate email format"""
    pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return re.match(pattern, email) is not None

# ===== AUTHENTICATION ROUTES =====

def signup():
    """
    US-1.1: Admin Sign Up
    Create a new admin account with validation
    """
    data = request.get_json()

    # Validate required fields
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    full_name = data.get('fullName', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    confirm_password = data.get('confirmPassword', '').strip()

    # Validation errors
    errors = {}

    if not full_name:
        errors['fullName'] = 'Full name is required'

    if not email:
        errors['email'] = 'Email is required'
    elif not validate_email(email):
        errors['email'] = 'Invalid email format'

    if not password:
        errors['password'] = 'Password is required'
    elif len(password) < 8:
        errors['password'] = 'Password must be at least 8 characters'

    if not confirm_password:
        errors['confirmPassword'] = 'Confirm password is required'
    elif password != confirm_password:
        errors['confirmPassword'] = 'Passwords do not match'

    if errors:
        return jsonify({'errors': errors}), 400

    # Check if email already exists
    existing_admin = Admin.query.filter_by(email=email).first()
    if existing_admin:
        return jsonify({'error': 'An account with this email already exists'}), 409

    # Create new admin
    try:
        admin = Admin(full_name=full_name, email=email)
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()

        return jsonify({
            'message': 'Account created successfully. Please log in.',
            'admin': admin.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create account'}), 500

def login():
    """
    US-1.2: Admin Login
    Authenticate admin with email and password
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    remember_me = data.get('rememberMe', False)

    # Validate inputs
    if not email or not password:
        return jsonify({'error': 'Invalid email or password'}), 401

    # Find admin
    admin = Admin.query.filter_by(email=email).first()

    # Check credentials (generic error for security)
    if not admin or not admin.check_password(password):
        return jsonify({'error': 'Invalid email or password'}), 401

    # Set session
    session['admin_id'] = admin.id
    session['admin_email'] = admin.email
    session['admin_name'] = admin.full_name

    # Handle "Remember Me"
    if remember_me:
        session.permanent = True

    return jsonify({
        'message': 'Login successful',
        'admin': admin.to_dict()
    }), 200

def logout():
    """Logout admin"""
    session.clear()
    return jsonify({'message': 'Signed out successfully'}), 200

def forgot_password():
    """
    US-1.3: Forgot Password
    Generate a password reset token
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email = data.get('email', '').strip()

    # Always return same message for privacy
    if not email or not validate_email(email):
        return jsonify({
            'message': 'If an account exists with this email, a reset link has been sent.'
        }), 200

    # Check if admin exists
    admin = Admin.query.filter_by(email=email).first()
    if admin:
        # Generate reset token
        token = PasswordReset.create_reset_token(admin.id)
        # In production, send this via email: send_reset_email(admin.email, token)
        # For now, log it internally
        print(f'Password reset token for {admin.email}: {token}')

    # Always return same success message
    return jsonify({
        'message': 'If an account exists with this email, a reset link has been sent.'
    }), 200

def reset_password():
    """
    Reset password using token
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    token = data.get('token', '').strip()
    new_password = data.get('password', '').strip()
    confirm_password = data.get('confirmPassword', '').strip()

    # Validate inputs
    if not token:
        return jsonify({'error': 'Reset token is required'}), 400

    if not new_password or len(new_password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400

    if new_password != confirm_password:
        return jsonify({'error': 'Passwords do not match'}), 400

    # Verify token
    admin = PasswordReset.verify_token(token)
    if not admin:
        return jsonify({'error': 'Reset link has expired. Please request a new one.'}), 400

    # Update password
    try:
        admin.set_password(new_password)
        db.session.commit()

        # Delete all password reset tokens for this admin
        PasswordReset.query.filter_by(admin_id=admin.id).delete()
        db.session.commit()

        return jsonify({'message': 'Password reset successfully. Please log in.'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to reset password'}), 500

def get_current_admin():
    """Get current logged-in admin"""
    admin_id = session.get('admin_id')
    admin = Admin.query.get(admin_id)

    if not admin:
        session.clear()
        return jsonify({'error': 'Admin not found'}), 404

    return jsonify(admin.to_dict()), 200

# ===== OPPORTUNITY MANAGEMENT ROUTES =====

def get_opportunities():
    """
    US-2.1: View All Opportunities
    Get all opportunities created by the logged-in admin
    """
    admin_id = session.get('admin_id')

    opportunities = Opportunity.query.filter_by(admin_id=admin_id).all()

    return jsonify({
        'opportunities': [opp.to_dict() for opp in opportunities],
        'count': len(opportunities)
    }), 200

def create_opportunity():
    """
    US-2.2: Add a New Opportunity
    Create a new opportunity for the logged-in admin
    """
    admin_id = session.get('admin_id')
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    # Validate required fields
    errors = {}

    name = data.get('name', '').strip()
    if not name:
        errors['name'] = 'Opportunity name is required'

    duration = data.get('duration', '').strip()
    if not duration:
        errors['duration'] = 'Duration is required'

    start_date = data.get('startDate', '').strip()
    if not start_date:
        errors['startDate'] = 'Start date is required'

    description = data.get('description', '').strip()
    if not description:
        errors['description'] = 'Description is required'

    skills_raw = data.get('skills', '').strip()
    if not skills_raw:
        errors['skills'] = 'Skills are required'

    category = data.get('category', '').strip()
    if not category:
        errors['category'] = 'Category is required'

    future_opportunities = data.get('futureOpportunities', '').strip()
    if not future_opportunities:
        errors['futureOpportunities'] = 'Future opportunities information is required'

    # Optional field
    max_applicants = data.get('maxApplicants')
    if max_applicants:
        try:
            max_applicants = int(max_applicants)
        except (ValueError, TypeError):
            errors['maxApplicants'] = 'Maximum applicants must be a number'
    else:
        max_applicants = None

    if errors:
        return jsonify({'errors': errors}), 400

    # Valid categories
    valid_categories = ['Technology', 'Business', 'Design', 'Marketing', 'Data Science', 'Other']
    if category not in valid_categories:
        return jsonify({'error': 'Invalid category'}), 400

    # Create opportunity
    try:
        opportunity = Opportunity(
            admin_id=admin_id,
            name=name,
            duration=duration,
            start_date=start_date,
            description=description,
            skills=skills_raw,
            category=category,
            future_opportunities=future_opportunities,
            max_applicants=max_applicants
        )
        db.session.add(opportunity)
        db.session.commit()

        return jsonify({
            'message': 'Opportunity created successfully',
            'opportunity': opportunity.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create opportunity'}), 500

def get_opportunity(opportunity_id):
    """
    US-2.4: View Opportunity Details
    Get details of a specific opportunity
    """
    admin_id = session.get('admin_id')

    opportunity = Opportunity.query.filter_by(
        id=opportunity_id,
        admin_id=admin_id
    ).first()

    if not opportunity:
        return jsonify({'error': 'Opportunity not found'}), 404

    return jsonify(opportunity.to_dict()), 200

def update_opportunity(opportunity_id):
    """
    US-2.5: Edit an Opportunity
    Update an existing opportunity
    """
    admin_id = session.get('admin_id')

    opportunity = Opportunity.query.filter_by(
        id=opportunity_id,
        admin_id=admin_id
    ).first()

    if not opportunity:
        return jsonify({'error': 'Opportunity not found'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    # Validate required fields
    errors = {}

    if 'name' in data:
        name = data.get('name', '').strip()
        if not name:
            errors['name'] = 'Opportunity name is required'
        else:
            opportunity.name = name

    if 'duration' in data:
        duration = data.get('duration', '').strip()
        if not duration:
            errors['duration'] = 'Duration is required'
        else:
            opportunity.duration = duration

    if 'startDate' in data:
        start_date = data.get('startDate', '').strip()
        if not start_date:
            errors['startDate'] = 'Start date is required'
        else:
            opportunity.start_date = start_date

    if 'description' in data:
        description = data.get('description', '').strip()
        if not description:
            errors['description'] = 'Description is required'
        else:
            opportunity.description = description

    if 'skills' in data:
        skills_raw = data.get('skills', '').strip()
        if not skills_raw:
            errors['skills'] = 'Skills are required'
        else:
            opportunity.skills = skills_raw

    if 'category' in data:
        category = data.get('category', '').strip()
        if not category:
            errors['category'] = 'Category is required'
        else:
            valid_categories = ['Technology', 'Business', 'Design', 'Marketing', 'Data Science', 'Other']
            if category not in valid_categories:
                errors['category'] = 'Invalid category'
            else:
                opportunity.category = category

    if 'futureOpportunities' in data:
        future_opportunities = data.get('futureOpportunities', '').strip()
        if not future_opportunities:
            errors['futureOpportunities'] = 'Future opportunities information is required'
        else:
            opportunity.future_opportunities = future_opportunities

    if 'maxApplicants' in data:
        max_applicants = data.get('maxApplicants')
        if max_applicants:
            try:
                opportunity.max_applicants = int(max_applicants)
            except (ValueError, TypeError):
                errors['maxApplicants'] = 'Maximum applicants must be a number'
        else:
            opportunity.max_applicants = None

    if errors:
        return jsonify({'errors': errors}), 400

    # Update opportunity
    try:
        db.session.commit()
        return jsonify({
            'message': 'Opportunity updated successfully',
            'opportunity': opportunity.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update opportunity'}), 500

def delete_opportunity(opportunity_id):
    """
    US-2.6: Delete an Opportunity
    Delete an opportunity (only by creator admin)
    """
    admin_id = session.get('admin_id')

    opportunity = Opportunity.query.filter_by(
        id=opportunity_id,
        admin_id=admin_id
    ).first()

    if not opportunity:
        return jsonify({'error': 'Opportunity not found'}), 404

    try:
        db.session.delete(opportunity)
        db.session.commit()
        return jsonify({'message': 'Opportunity deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete opportunity'}), 500