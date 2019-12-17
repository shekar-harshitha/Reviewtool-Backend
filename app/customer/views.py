import json
import boto3
from flask import jsonify, make_response
from flask_api import status
from constants import *
from customer.constants import *
import customer.models as models
from logger import CustomerLogger as logger
from config import Config as config


def get_customer_data(request, customer_object_id):
    """
        Get customers data against customer object Id
    """
    try:
        customer_data = models.data_from_customer_collection(customer_object_id)
    except Exception as e:
        logger.error(str(e) + CUSTOMER_ID_NOT_FOUND)
        return CUSTOMER_ID_NOT_FOUND, status.HTTP_404_NOT_FOUND
    return jsonify(customer_data) , status.HTTP_200_OK
    

