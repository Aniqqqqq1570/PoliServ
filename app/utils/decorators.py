
from functools import wraps
from flask import redirect, url_for, abort
from flask_login import current_user


def role_required(*roles):
    def decorator(function):
        @wraps(function)
        def decorated_function(*args, **kwargs):

            # Jika belum login, arahkan ke halaman login
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))

            # Periksa role pengguna
            if current_user.role not in roles:
                abort(403)

            return function(*args, **kwargs)

        return decorated_function

    return decorator
