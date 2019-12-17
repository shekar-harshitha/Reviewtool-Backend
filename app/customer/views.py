import json
import boto3
from flask import jsonify, make_response
from flask_api import status
from constants import *
from customer.constants import *
import customer.models as models
from logger import CustomerLogger as logger
from config import Config as config


def get_customer_data(customer_object_id):
    """
        Get customers data against customer object Id
    """
    try:
        customer_data = models.data_from_customer_collection(customer_object_id)
    except Exception as e:
        return make_response(
            {ERROR: str(e)}, status.HTTP_404_NOT_FOUND
        )
    if customer_data is not None:
        return jsonify(customer_data) , status.HTTP_200_OK
    return make_response(
            {NOT_FOUND: CUSTOMER_ID_NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )
    

