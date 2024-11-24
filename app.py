from config import app, role_required
from flask import render_template


@app.route('/')
def index():
    return render_template('home/index.html')


@app.errorhandler(429)
def ratelimit_error(e):
    return render_template('errors/rate_limit.html'), 429

@app.route('/admin-dashboard')
@role_required('admin')
def admin_dashboard():
    return "Welcome to the admin dashboard!"


if __name__ == '__main__':
    app.run()