import re
from sys import getsizeof

from botocore.client import Config as botocore_config
from flask import jsonify, make_response, Request
from flask_api import status
import constants as const
from app.utils.aws_utils import aws_constants as aws_const
from app.utils.general_utils.general_utils import generator_to_string
from logger import BaseLogger
from config import Config as config
import boto3


logger = BaseLogger('AWS Utils - S3')


def check_if_file_exist_in_s3(s3_bucket, s3_key):
    """
    This method will ping the s3 bucket to check of the file actually exists there
    :param s3_bucket: string value for s3 bucket name
    :param s3_key: string value for s3 file path in bucket
    :return: api_response
    """
    try:
        s3 = boto3.resource(aws_const.FUNCTION_PARAM_S3)
        s3.Object(s3_bucket, s3_key).load()
        return None
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                const.MESSAGE: aws_const.FILE_NOT_FOUND
            }
        ), status.HTTP_400_BAD_REQUEST


def get_bucket_and_key(s3_url):
    """
    This method will return the s3_bucket and s3_file_key if the url is correct or it will return the error response
    :param s3_url: String value for s3 url
    :return: s3_bucket, s3_key, api_response
    """
    try:
        s3_url_tokens = s3_url.split("/")
        regular_expression_to_find_s3_key_appended = "".join(
            [
                s3_url_tokens[0],
                "//",
                s3_url_tokens[1],
                s3_url_tokens[2],
                "/",
                aws_const.REGULAR_EXPRESSION_TO_FIND_S3_KEY
            ]
        )
        s3_key = re.search(regular_expression_to_find_s3_key_appended,
                           s3_url).group(1)
        s3_bucket = s3_url_tokens[2]
        return s3_bucket, s3_key, None
    except Exception as identifier:
        logger.error(str(identifier))
        return None, None, make_response(
            {
                const.MESSAGE: aws_const.FILE_NOT_FOUND
            }
        ), status.HTTP_400_BAD_REQUEST


def get_aws_signed_url(s3_bucket, s3_key, return_url=False):
    """
    This function generates a signed url to get the specific object on the s3 bucket valid only
    till the specified expiration
    :param s3_bucket: s3 bucket for file in string
    :param s3_key: s3 key for file in string
    :param return_url: return url and not response
    :return: response with signed s3 url for chart PDF or error in response
    """
    try:
        s3 = boto3.client(
            aws_const.FUNCTION_PARAM_S3,
            config=botocore_config(
                signature_version=aws_const.FUNCTION_PARAM_SIGV4
            )
        )
        presigned_url = s3.generate_presigned_url(aws_const.REQUEST_TYPE_GET_OBJECT,
                                                  Params={
                                                      aws_const.FUNCTION_PARAM_BUCKET: s3_bucket,
                                                      aws_const.FUNCTION_PARAM_KEY: s3_key
                                                  },
                                                  ExpiresIn=config.S3_SIGNED_URL_EXPIRATION)
        resp = {
            aws_const.RESP_PARAM_S3_URL: presigned_url
        }
        if return_url:
            return presigned_url
        return jsonify(resp), status.HTTP_200_OK
    except Exception as identifier:
        logger.error(str(identifier) + aws_const.ERROR_SIGNING_URL)
        return make_response(aws_const.ERROR_SIGNING_URL, status.HTTP_404_NOT_FOUND)


def upload_generator_to_s3(s3_bucket, s3_key, gen_obj, transform_type='basic'):
    try:
        # create S3 client
        s3_client = boto3.client(
            aws_const.FUNCTION_PARAM_S3,
            aws_access_key_id=config.AWS_ACCESS_KEY,
            aws_secret_access_key=config.AWS_SECRET_KEY,
            config=botocore_config(
                signature_version=aws_const.FUNCTION_PARAM_SIGV4
            )
        )
        # create multipart upload
        multipart_upload = s3_client.create_multipart_upload(Bucket=s3_bucket, Key=s3_key)
        parts_info = {'Parts': []}
        # exhaust data in generator and upload to S3 in chunks
        chunk = ''
        part_number = 1
        for item in generator_to_string(gen_obj, transform_type):
            chunk += item
            if getsizeof(chunk.encode()) > 10*1000000:  # 10 megabytes
                # uploading chunk
                logger.info(
                    f'uploading chunk: Part: {part_number}, Size {round(getsizeof(chunk.encode())/1000000, 2)}MB'
                )
                part_info = s3_client.upload_part(
                    Bucket=s3_bucket,
                    Key=s3_key,
                    PartNumber=part_number,
                    UploadId=multipart_upload['UploadId'],
                    Body=chunk.encode()
                )
                parts_info['Parts'].append({'PartNumber': part_number, 'ETag': part_info['ETag']})
                chunk = ''
                part_number += 1
        # uploading final remaining chunk
        logger.info(
            f'uploading final chunk: Part: {part_number}, Size: {round(getsizeof(chunk.encode()) / 1000000, 2)}MB'
        )
        part_info = s3_client.upload_part(
            Bucket=s3_bucket,
            Key=s3_key,
            PartNumber=part_number + 1,
            UploadId=multipart_upload['UploadId'],
            Body=chunk.encode()
        )
        parts_info['Parts'].append({'PartNumber': part_number + 1, 'ETag': part_info['ETag']})
        # completing multipart upload
        result = s3_client.complete_multipart_upload(
            Bucket=s3_bucket,
            Key=s3_key,
            UploadId=multipart_upload['UploadId'],
            MultipartUpload=parts_info
        )
    except Exception as e:
        logger.exception(str(e))
        raise Exception(e)
