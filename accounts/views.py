from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from accounts.forms import RegistrationForm, LoginForm
from config import User, db, limiter
import pyotp
from flask_login import login_user, logout_user, current_user, login_required

accounts_bp = Blueprint('accounts', __name__, template_folder='templates')


@accounts_bp.route('/registration', methods=['GET', 'POST'])
def registration():
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if the user already exists
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists', category="danger")
            return render_template('accounts/registration.html', form=form)

        # Create a new user
        new_user = User(
            email=form.email.data,
            firstname=form.firstname.data,
            lastname=form.lastname.data,
            phone=form.phone.data,
            password=form.password.data
        )

        # Debug: Check the generated MFA key before committing
        print(f"Generated MFA Key: {new_user.mfa_key}")

        # Add and commit the new user to the database
        db.session.add(new_user)
        db.session.commit()

        # Debug: Check if the user has been successfully added
        added_user = User.query.filter_by(email=form.email.data).first()
        print(f"User added: {added_user.email if added_user else 'No user found'}")
        print(f"MFA Key after commit: {added_user.mfa_key if added_user else 'No key found'}")

        # Redirect to MFA setup page with MFA key
        flash('Account Created. Please set up MFA before logging in.', category='success')
        return redirect(url_for('accounts.mfa_setup', mfa_key=new_user.mfa_key))

    return render_template('accounts/registration.html', form=form)


@accounts_bp.route('/mfa_setup', methods=['GET'])
def mfa_setup():
    mfa_key = request.args.get('mfa_key')
    user = User.query.filter_by(mfa_key=mfa_key).first()

    if not user:
        print("Debug: No user found with the provided MFA key")
        flash('Invalid MFA setup request.', 'danger')
        return redirect(url_for('accounts.registration'))

    # Debug: User found, attempting to set mfa_enabled
    print(f"Debug: User found for MFA setup with email {user.email}")
    user.mfa_enabled = True

    try:
        # Commit to the database
        db.session.add(user)  # Explicitly add the user object before committing
        db.session.commit()  # Attempt to commit the change to the database
        print(f"Debug: Successfully set mfa_enabled to True for user {user.email}")
    except Exception as e:
        print(f"Debug: Failed to commit mfa_enabled update - {str(e)}")
        db.session.rollback()

    # Verify if the mfa_enabled was really updated
    verified_user = User.query.filter_by(email=user.email).first()
    print(f"Debug: Verification - mfa_enabled value is {verified_user.mfa_enabled}")

    mfa_uri = user.get_totp_uri()
    return render_template('accounts/mfa_setup.html', mfa_key=mfa_key, mfa_uri=mfa_uri)





@accounts_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("20 per minute")
def login():
    MAX_ATTEMPTS = 3
    form = LoginForm()

    # Initialize session attempts if not already set
    if 'login_attempts' not in session:
        session['login_attempts'] = 0

    # Check if the account is locked
    if session['login_attempts'] >= MAX_ATTEMPTS:
        flash('Your account is locked due to too many failed login attempts. Please unlock your account.', 'danger')
        return render_template('accounts/locked.html')

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        # Handle failed login
        if not user or not user.verify_password(form.password.data):
            session['login_attempts'] += 1
            remaining_attempts = MAX_ATTEMPTS - session['login_attempts']
            if remaining_attempts > 0:
                flash(f'Invalid email or password. {remaining_attempts} attempts remaining.', 'danger')
            else:
                flash('Your account is locked due to too many failed login attempts.', 'danger')
            return redirect(url_for('accounts.login'))

        # If MFA is enabled, verify the MFA PIN
        if user.mfa_enabled:
            totp = pyotp.TOTP(user.mfa_key)
            if not totp.verify(form.mfa_pin.data):
                flash('Invalid MFA PIN. Please try again.', 'danger')
                return redirect(url_for('accounts.login'))

        # Login the user (Flask-Login)
        login_user(user)
        flash('Successfully logged in!', 'success')
        return redirect(url_for('posts.posts'))

    return render_template('accounts/login.html', form=form)



@accounts_bp.route('/logout')
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('accounts.login'))




@accounts_bp.route('/unlock', methods=['GET'])
def unlock():
    session['login_attempts'] = 0
    flash('Your account has been unlocked. Please try logging in again.', 'success')
    return redirect(url_for('accounts.login'))



@accounts_bp.route('/account')
@login_required  # Restrict access to authenticated users
def account():
    # Fetch the user's posts
    user_posts = current_user.posts  # Fetch posts created by the user
    return render_template('accounts/account.html', user=current_user, posts=user_posts)
