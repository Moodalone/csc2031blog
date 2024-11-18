from flask import Blueprint, render_template, flash, redirect, url_for, session
from accounts.forms import RegistrationForm, LoginForm
from config import User, db, limiter


accounts_bp = Blueprint('accounts', __name__, template_folder='templates')


@accounts_bp.route('/registration', methods=['GET', 'POST'])
def registration():
    form = RegistrationForm()
    if form.validate_on_submit():

        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists', category="danger")
            return render_template('accounts/registration.html', form=form)

        new_user = User(email=form.email.data,
                        firstname=form.firstname.data,
                        lastname=form.lastname.data,
                        phone=form.phone.data,
                        password=form.password.data,
                        )
        db.session.add(new_user)
        db.session.commit()

        flash('Account Created', category='success')
        return redirect(url_for('accounts.login'))

    return render_template('accounts/registration.html', form=form)


@accounts_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("20 per minute")  # Apply rate limit: 3 requests per minute
def login():
    MAX_ATTEMPTS = 3
    form = LoginForm()

    # Initialize session attempts if not already set
    if 'login_attempts' not in session:
        session['login_attempts'] = 0

    # Check if the account is locked
    if session['login_attempts'] >= MAX_ATTEMPTS:
        flash('Your account is locked due to too many failed login attempts. Please unlock your account.', 'danger')
        return render_template('accounts/locked.html')  # Locked account page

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

        # Reset attempts on successful login
        session['login_attempts'] = 0
        flash('Successfully logged in!', 'success')
        return redirect(url_for('posts.posts'))

    return render_template('accounts/login.html', form=form)





@accounts_bp.route('/unlock', methods=['GET'])
def unlock():
    session['login_attempts'] = 0
    flash('Your account has been unlocked. Please try logging in again.', 'success')
    return redirect(url_for('accounts.login'))



@accounts_bp.route('/account')
def account():
    return render_template('accounts/account.html')
