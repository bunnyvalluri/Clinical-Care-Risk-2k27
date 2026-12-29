from functools import wraps
from flask import flash, redirect, session, url_for


def login_required(role="user"):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if role == "admin" and not session.get("admin"):
                flash("Please sign in as Admin to continue.", "warning")
                return redirect(url_for("admin_login"))
            if role == "user" and not session.get("user_id"):
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("login"))
            return fn(*args, **kwargs)

        return wrapper

    return decorator
