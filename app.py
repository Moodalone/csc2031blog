from config import app, role_required
from flask import render_template, abort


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



@app.errorhandler(403)
def forbidden_error(error):
    return render_template('errors/403.html', error=error), 403

# Error handler for 400 - Bad Request
@app.errorhandler(400)
def bad_request_error(error):
    return render_template('errors/400.html'), 400

# Error handler for 404 - Not Found
@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

# Error handler for 500 - Internal Server Error
@app.errorhandler(500)
def internal_server_error(error):
    return render_template('errors/500.html'), 500


print("SQLALCHEMY_DATABASE_URI:", app.config['SQLALCHEMY_DATABASE_URI'])


if __name__ == '__main__':
    app.run()