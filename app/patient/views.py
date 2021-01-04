from ocr.views import check_patient_reference
import json
import re

from botocore.client import Config as botocore_config
from bson.objectid import ObjectId
from flask import jsonify, make_response, Request
from flask_api import status
from global_metadata.views import get_customer_data
from constants import *
from patient.constants import *
import patient.models as models
from logger import PatientLogger as logger
from config import Config as config
from openpyxl import Workbook, load_workbook
import os
import boto3


def add_patient_data(request: Request):
    """
        Adds patient data to patient collection, local meta data collection
        and global meta data collection.
        Creates a relation with patient status collection.

    Arguments:
        request {JSON} -- arguments to add in patient collection
    Returns:
        JSON -- Patient collection object ID
    """

    if request.data == b"" or request.data == b"{}":
        logger.error("Request body is empty.")
        return make_response(REQUEST_BODY_EMPTY, status.HTTP_404_NOT_FOUND)

    payload = json.loads(request.data)

    # check for all the values
    try:
        global_metadata_id = payload[GLOBAL_METADATA_ID]
        local_metadata_id = payload[LOCAL_METADATA_ID]
        patient_id = payload[PATIENT_ID]
        year = payload[YEAR]
        s3_url = payload[S3_URL]
    except Exception as e:
        logger.error(str(e) + NOT_FOUND)
        return make_response(
            {ERROR: str(e) + NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )

    # check if against all the values we already have entries
    is_metadata_available = check_metadata_references(global_metadata_id,
                                                      local_metadata_id)
    if is_metadata_available == GLOBAL_ENTRY_INVALID:
        logger.error("Invalid Global MetaData ID provided.")
        return make_response(GLOBAL_ENTRY_INVALID, status.HTTP_404_NOT_FOUND)
    elif is_metadata_available == LOCAL_ENTRY_INVALID:
        logger.error("Invalid Local MetaData ID provided.")
        return make_response(LOCAL_ENTRY_INVALID, status.HTTP_404_NOT_FOUND)
    elif is_metadata_available == PATIENT_ATTRIBUTES_INVALID:
        logger.error("Invalid attributes")
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)

    # check if patient already exist
    is_patient, patient_object_id = check_patient_entry(patient_id, int(year))
    if not is_patient:
        logger.error(PATIENT_ALREADY_EXIST)
        return make_response(
            {
                MONGO_ID: str(patient_object_id),
                MESSAGE: PATIENT_ALREADY_EXIST
            },
            status.HTTP_400_BAD_REQUEST)

    # add patient entry in patient collection
    patient_object_id = add_patients(patient_id, ObjectId(global_metadata_id),
                                     ObjectId(local_metadata_id), int(year),
                                     s3_url)
    if not patient_object_id:
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)

    # update local metadata entry in local metadata collection
    local_metadata_object_id = update_local_metadata(local_metadata_id,
                                                     patient_object_id)
    if not local_metadata_object_id:
        return make_response(LOCAL_UPDATE_FAILED, status.HTTP_400_BAD_REQUEST)

    # add patient object id in global metadata collection
    global_meta_data_object_id = update_global_metadata(global_metadata_id,
                                                        patient_object_id)
    if not global_meta_data_object_id:
        return make_response(GLOBAL_UPDATE_FAILED, status.HTTP_400_BAD_REQUEST)

    # # add an entry with patient object id in patient record collection
    patient_record_object_id = add_patient_record_status(patient_object_id)
    if not patient_record_object_id:
        return make_response(PATIENT_STATUS_FAILED, status.HTTP_400_BAD_REQUEST)

    resp = {PATIENT_ID: str(patient_object_id)}
    return jsonify(resp), status.HTTP_200_OK


def check_metadata_references(global_metadata_id, local_metadata_id):
    """
    This function check whether we have the references for
    the provided patient id.

    :param global_metadata_id: this is global metadata object id
    :param local_metadata_id: this is local metadata object id
    :return: Error msg or true
    """
    try:
        global_object_id = ObjectId(global_metadata_id)
        local_object_id = ObjectId(local_metadata_id)
    except Exception as e:
        return PATIENT_ATTRIBUTES_INVALID

    global_entry_exist = models.is_global_metadata(
        {MONGO_ID: global_object_id})
    if not global_entry_exist:
        return GLOBAL_ENTRY_INVALID

    local_entry_exist = models.is_local_metadata(
        {MONGO_ID: local_object_id}
    )
    if not local_entry_exist:
        return LOCAL_ENTRY_INVALID
    return True


def check_patient_entry(patient_id, year):
    """
    This function will check whether patient collection have an entry against
    provided patient id and year

    :param year: year in which patient file was uploaded
    :param patient_id: patient id (file name)
    :return: bool
    """

    is_patient = models.is_patient(
        {PATIENT_ID: patient_id, YEAR: year}
    )
    if not is_patient:
        return True, None
    return False, is_patient[MONGO_ID]


def add_patients(patient_id, global_object_id, local_object_id, year, s3_url):
    """
    This function adds patient's data to patients collection

    :param local_object_id: local meta data object id
    :param global_object_id: global meta data object id
    :param patient_id: this is the patient's collection object id
    :param year: this is the year when the file was uploaded
    :param s3_url: this is the s3_url where the file is uploaded
    :return: patient_object_id or false
    """
    patient_object_id = models.add_patient_data(
        {
            PATIENT_ID: patient_id,
            GLOBAL_METADATA_ID: global_object_id,
            LOCAL_METADATA_ID: local_object_id,
            YEAR: year,
            S3_URL: s3_url
        }
    )
    if not patient_object_id:
        return False
    return patient_object_id


def update_local_metadata(local_metadata_id, patient_object_id):
    """
    This function updates local metadata with patient id

    :param local_metadata_id: this is local metadata object id
    :param patient_object_id: this is global metadata object id
    :return: bool
    """
    local_metadata_object_id = models.update_local_metadata(
        {MONGO_ID: ObjectId(local_metadata_id)},
        {
            "$set": {PATIENT_ID: patient_object_id}
        },
        False,
        {MONGO_ID: 1}
    )
    if not local_metadata_object_id:
        return False
    return True


def update_global_metadata(global_metadata_id, patient_object_id):
    """
    This function updates global metadata with patientID

    :param global_metadata_id: this is the global metadata object id
    :param patient_object_id: this is the local metadata object id
    :return: bool
    """
    global_meta_data_object_id = models.update_global_metadata(
        {MONGO_ID: ObjectId(global_metadata_id)},
        {'$push': {GLOBAL_PATIENT_LIST: {PATIENT_OBJECT_ID: patient_object_id}}}
    )
    if not global_meta_data_object_id:
        return False
    return True


def add_patient_record_status(patient_object_id):
    """
    This function adds a entry in patient record status collection with
    patientID

    :param patient_object_id: this is patient's object id
    :return: bool
    """
    patient_record_object_id = models.add_patient_record_data(
        {PATIENT_MSID: patient_object_id}
    )
    if not patient_record_object_id:
        return False
    return True


def get_page(request, patient_id, page_number):
    """[summary]

    Arguments:
        request  -- [description]
        patient_id  -- [description]
        page_number  -- [description]

    Returns:
        [type] -- [description]
    """
    #    is_patient = check_patient_reference(patient_id)
    #     if not is_patient:
    #         logger.error("Invalid attribute: " + patient_id)
    #         return make_response(PATIENT_ATTRIBUTES_INVALID,
    #                              status.HTTP_404_NOT_FOUND)

    result = models.get_previous_page(request, patient_id, page_number)
    if not result:
        logger.error(PATIENT_ATTRIBUTES_INVALID)
        return make_response(PATIENT_ATTRIBUTES_INVALID,
                             status.HTTP_400_BAD_REQUEST)
    return jsonify(result), status.HTTP_200_OK


def check_patient_reference(patient_id):
    """
    This function will check whether patient collection have an entry against
    provided patient object id
    :param patient_id: value for patient's object id
    :return: bool
    """

    is_patient = ""

    try:
        is_patient = models.is_patient(
            {
                MONGO_ID: patient_id
            }
        )
        if not is_patient:
            logger.error(ERROR_INVALID_PATIENT_ID)
    except Exception as identifier:
        logger.error(str(identifier) + NOT_FOUND)
    finally:
        return is_patient


def get_current_page_id(patient_object_id, page_number):
    """
    This will get the current page id for the given page number
    :param patient_object_id: value for patient's object id
    :param page_number: updated page number
    :return: current_page_id or empty string
    """

    if check_patient_reference(patient_object_id):
        try:
            pipeline = [
                {AGGREGATE_UNWIND: AGGREGATE_RECORD_CONTENT},
                {AGGREGATE_MATCH: {MONGO_ID: patient_object_id,
                                   RECORD_CONTENT_PAGE: int(page_number)}},
                {
                    AGGREGATE_PROJECT: {
                        PAGE_ID: AGGREGATE_RECORD_PAGE_ID
                    }
                }
            ]
            current_page_id = models.get_current_page_id(pipeline)
            return current_page_id
        # pylint: disable=broad-except
        except Exception as identifier:
            logger.error(str(identifier))

    return EMPTY_STRING


def get_all_pages_text(patient_id):
    """
    This method will get all pages text for the given patient id
    param patient_id" patient's collection object id
    """

    rs = models.get_pages_text(patient_id)
    if not rs:
        return make_response(PAGE_NOT_FOUND, status.HTTP_404_NOT_FOUND)

    return make_response(jsonify(rs), status.HTTP_200_OK)


def get_current_page_text(patient_id, page_number):
    """
    This method will get the current page text for the given patient id and
     page number
    :param patient_id: patient's collection object id
    :param page_number: page number for the text required
    :return: JSON
    """

    page_id = get_current_page_id(ObjectId(patient_id), page_number)
    if page_id:
        try:
            page_text = models.get_page_text(
                {
                    MONGO_ID: page_id
                }
            )

            resp = {
                PAGE_ID: str(page_id),
                PAGE_TEXT: page_text
            }

            return jsonify(resp), status.HTTP_200_OK

        # pylint: disable=broad-except
        except Exception as identifier:
            logger.error(str(identifier))
    else:
        logger.error(PAGE_NOT_FOUND)

    return make_response(PAGE_NOT_FOUND, status.HTTP_404_NOT_FOUND)


def check_if_file_exist_in_s3(s3_bucket, s3_key):
    """
    This method will ping the s3 bucket to check of the file actually exists there
    :param s3_bucket: string value for s3 bucket name
    :param s3_key: string value for s3 file path in bucket
    :return: api_response
    """
    try:
        s3 = boto3.resource(FUNCTION_PARAM_S3)
        s3.Object(s3_bucket, s3_key).load()
        return None
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                MESSAGE: FILE_NOT_FOUND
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
                REGULAR_EXPRESSION_TO_FIND_S3_KEY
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
                MESSAGE: FILE_NOT_FOUND
            }
        ), status.HTTP_400_BAD_REQUEST


def object_id_validation(object_id):
    """
    This method validates the object_id passed is a valid object_id
    :param object_id: string value of ObjectId of patient
    :return: api response
    """
    try:
        ObjectId(object_id)
        return None
    except Exception as identifier:
        logger.error(str(identifier) + ERROR_INVALID_PATIENT_ID)
        return make_response(
            {
                MESSAGE: ERROR_INVALID_PATIENT_ID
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
            FUNCTION_PARAM_S3,
            config=botocore_config(
                signature_version=FUNCTION_PARAM_SIGV4
            )
        )
        presigned_url = s3.generate_presigned_url(REQUEST_TYPE_GET_OBJECT,
                                                  Params={
                                                      FUNCTION_PARAM_BUCKET: s3_bucket,
                                                      FUNCTION_PARAM_KEY: s3_key
                                                  },
                                                  ExpiresIn=config.S3_SIGNED_URL_EXPIRATION)

        resp = {
            RESP_PARAM_S3_URL: presigned_url
        }
        if return_url:
            return presigned_url
        return jsonify(resp), status.HTTP_200_OK

    except Exception as identifier:
        logger.error(str(identifier) + ERROR_SIGNING_URL)
        return make_response(ERROR_SIGNING_URL, status.HTTP_404_NOT_FOUND)


def signed_url(patient_id):
    """
    This function calls the get_aws_signed_url method if the given patient_id exists in mongodb
    :param: patient id
    :return: response object with signed s3 url for chart PDF or error in case given patient_id does not exist.
    """
    try:
        api_response = object_id_validation(patient_id)
        if not api_response:
            s3_url = models.get_s3_url(patient_id)
            if not s3_url:
                logger.error(FILE_NOT_FOUND)
                return make_response(
                    {
                        MESSAGE: FILE_NOT_FOUND
                    }, status.HTTP_404_NOT_FOUND
                )

            s3_bucket, s3_key, api_response = get_bucket_and_key(s3_url)

            if not api_response:
                if config.PROVIDER == PROVIDER_AWS:
                    api_response = check_if_file_exist_in_s3(s3_bucket, s3_key)

                    if not api_response:
                        api_response = get_aws_signed_url(s3_bucket, s3_key)
                """
                elif config.PROVIDER == PROVIDER_AZURE:
                    presigned_url = get_azure_signed_url(patient_id)
                """
        return api_response
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(INTERNAL_ERROR_FOUND, status.HTTP_404_NOT_FOUND)


def ocr_status(file_name, year):
    """ This function will check the `file_name` and
        `year` in the `patients` collection

    Arguments:
        file_name {[String]} -- [Name of the file]
        year {[String]} -- [year of file]
    """
    try:
        result = models.check_ocr_status_patients(file_name, year)
        if result:
            return_dict = {
                IS_OCR_PERFORMED: "true"
            }
            return jsonify(return_dict), status.HTTP_200_OK
        return make_response(
            {
                IS_OCR_PERFORMED: "false"
            }, status.HTTP_200_OK
        )
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(
            {
                ERROR: INTERNAL_ERROR
            }, status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def create_excel(return_charts, customer_name, customer_id):
    if config.PROVIDER == PROVIDER_AWS:
        if return_charts:
            # Check file exist in s3:
            s3 = boto3.resource(S3)
            bucket_name = config.SFTP_BUCKET
            bucket = s3.Bucket(bucket_name)
            filename_check = customer_name + '_' + \
                             str(return_charts[0][YEAR]
                                 ) + XLSX
            key = HOME + customer_id + \
                  REPORTS + filename_check
            objs = list(bucket.objects.filter(Prefix=key))
            if len(objs) > 0 and objs[0].key == key:
                s3.Bucket(bucket_name).download_file(
                    key, TEMP_XLSX)
                filename = TEMP_XLSX
                wb = load_workbook(filename=filename)
            else:
                filename = customer_name + '_' + \
                           str(return_charts[0][YEAR]
                               ) + XLSX
                wb = Workbook()
                sheets = wb.sheetnames
                if SHEET in sheets:
                    remove_sheet = wb[SHEET]
                    wb.remove(remove_sheet)
            # Sheet title
            sheet_title = return_charts[0][FILENAME]
            sheets = wb.sheetnames
            if sheet_title in sheets:
                # remove_sheet = wb['Sheet']
                os.remove(filename)
                return make_response(REPORT_ALREDY_EXIST, status.HTTP_200_OK)
                # wb.remove(remove_sheet)
            sheet = wb.create_sheet(title=sheet_title)

            row = 1
            col = 0

            header = True

            keys = [
                FILENAME,
                PAGECOUNT,
                PATIENT_NAME,
                PATIENT_NAME_MATCH,
                PATIENT_DOB,
                PATIENT_DOB_MATCH,
                PROVIDER,
                SIG_PRESENT,
                CREDENTIALS_PRESENT,
                DATE_OF_SERVICE,
                HCC_FOUND,
                ICD_DX_CODE,
                HCC_CATEGORY
            ]

            for d in return_charts:
                for key in keys:
                    col += 1
                    if header:
                        sheet.cell(row, col, key)

                    value = d[key]

                    if value is None:
                        value = NULL

                    sheet.cell(row + 1, col, value)
                row += 1
                col = 0
                header = False

            wb.save(filename=filename)
            if filename == TEMP_XLSX:
                filename = filename_check
                upload_key = HOME + customer_id + REPORTS + filename
                s3.Bucket(bucket_name).upload_file(
                    TEMP_XLSX, upload_key)
                os.remove(TEMP_XLSX)
            else:
                upload_key = HOME + customer_id + REPORTS + filename
                s3.Bucket(bucket_name).upload_file(filename, upload_key)
                os.remove(filename)
            return make_response(SUCCESS, status.HTTP_200_OK)
        else:
            return make_response(NO_RECORD_FOUND, status.HTTP_200_OK)
    """
    elif config.PROVIDER == PROVIDER_AZURE:
        presigned_url = get_azure_signed_url(patient_id)
    """


def make_report(patient_id):
    """[summary]

    Arguments:
        patient_id {[string]} -- [patient object id]
    """
    customer_repsonse = get_customer_data(patient_id)
    if type(customer_repsonse) == tuple:
        customer_repsonse = json.loads(customer_repsonse[0].get_data())
        customer_name = customer_repsonse.get(CUSTOMER_NAME)
        customer_id = customer_repsonse.get(MONGO_ID)
        # if 'customerName' in customer_repsonse:
        #     print(customer_repsonse["customerName"])
        if customer_name:
            return_charts = models.make_report_of_patient(
                patient_id, customer_name, customer_id)
            #############
            if return_charts:
                respone = create_excel(return_charts, customer_name, customer_id)
                return respone
            else:
                return make_response(NO_RECORD_FOUND, status.HTTP_200_OK)
        else:
            return make_response(customer_repsonse, status.HTTP_400_BAD_REQUEST)
