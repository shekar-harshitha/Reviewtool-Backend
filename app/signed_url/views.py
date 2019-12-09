from flask import jsonify, make_response
from flask_api import status
import boto3
from botocore.client import Config as botocore_config

import signed_url.constants as const
from signed_url.models import get_s3_url
from config import Config as config
from logger import SignedURLLogger as logger


def get_aws_signed_url(s3_url):
    """
    This function generates a signed url to get the specific object on the s3 bucket valid only
    till the specified expiration
    :param s3_url: url for the specific object on the s3 bucket
    :return: signed s3 url for chart PDF
    """
    presigned_url = ""
    try:
        s3 = boto3.client(const.FUNCTION_PARAM_S3, config=botocore_config(signature_version=const.FUNCTION_PARAM_SIGV4))
        presigned_url = s3.generate_presigned_url(const.REQUEST_TYPE_GET_OBJECT,
                                                  Params={
                                                      const.FUNCTION_PARAM_BUCKET: const.BUCKET_NAME,
                                                      const.FUNCTION_PARAM_KEY: s3_url
                                                  },
                                                  ExpiresIn=config.S3_SIGNED_URL_EXPIRATION)

    except Exception as e:
        logger.error(str(e))
    finally:
        return presigned_url


def signed_url(patient_id):
    """
    This function calls the get_aws_signed_url method if the given patient_id exists in mongodb
    :param: patient id
    :return: response object with signed s3 url for chart PDF or error in case given patient_id does not exist.
    """
    if patient_id == const.EMPTY_STRING:
        logger.error(const.ERROR_INVALID_PATIENT_ID)
        return make_response(jsonify({const.ERROR: const.ERROR_INVALID_PATIENT_ID}))
    s3_url = get_s3_url(patient_id)
    if s3_url:
        presigned_url = ""
        if config.PROVIDER == const.PROVIDER_AWS:
            s3_url = s3_url.replace('s3://', '')
            presigned_url = get_aws_signed_url(s3_url)
        """
        elif config.PROVIDER == const.PROVIDER_AZURE:
            presigned_url = get_azure_signed_url(patient_id)
        """

        if presigned_url:
            resp = {
                const.RESP_PARAM_S3_URL: presigned_url
            }

            return jsonify(resp), status.HTTP_200_OK

    logger.error(const.INVALID_PARAMETERS)
    return make_response(const.INVALID_PARAMETERS, status.HTTP_404_NOT_FOUND)

