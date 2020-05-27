from functools import wraps
from flask import Flask, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_claims


# Customize jwt admin decorator
def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt_claims()
        if claims['type'] != 'Admin':
            return jsonify(msg='Admins only!'), 403
        else:
            return fn(*args, **kwargs)
    return wrapper