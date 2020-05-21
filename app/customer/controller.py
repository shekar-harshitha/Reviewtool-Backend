from flask import request, Blueprint
from flask_jwt_extended import jwt_required
# import constants as const
# from customer.views import get_customer_data
from flask_api import status
from flask import jsonify


customer = Blueprint("customer", __name__)


@customer.route("/customer-data/<customer_object_id>", methods=["GET"])
def get_customer(customer_object_id):
    """
        This API will return customer data 
    
    Returns:
        JSON -- Customer data
    """
    return get_customer_data(customer_object_id)

