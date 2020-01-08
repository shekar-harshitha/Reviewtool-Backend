import json
import requests
from datetime import datetime
import xml.etree.ElementTree as etree
from bson.objectid import ObjectId
from flask import make_response, jsonify
from flask_api import status

import constants as microservice_constants
import nlp.constants as app_constants
import nlp.models as models
from logger import NLPLogger as logger
from save_page.views import invoke_parser, process_encounters
from workflow.views import get_workflow_id
from workflow.constants import WORKFLOW_OBJECT_ID


from bson import ObjectId
from nlp.kinesis_producer.src.kinesis_producer import \
    KinesisProducer
from config import Config
from logger import KinesisProducerLogger
from save_page.views import get_patient_entry
from local_metadata.views import getConfigurations,\
    update_local_metadata_with_service


# INVOKE NLP API
def invoke_nlp_api_view(request, patient_object_id):
    """
    This will produce the message to kinesis status stream based on recieved data
    :param patient_object_id: patient's collection object id
    :return: json, status_code
    """
    validate_object_id_response = validate_object_id(patient_object_id, microservice_constants.PATIENT_COLLECTION)
    if (validate_object_id_response != microservice_constants.VALID):
        return validate_object_id_response

    if request.data == b"" or request.data == b"{}":
        logger.error(microservice_constants.REQUEST_BODY_EMPTY[microservice_constants.MESSAGE])
        return make_response(microservice_constants.REQUEST_BODY_EMPTY, status.HTTP_400_BAD_REQUEST)
    
    payload = json.loads(request.data)

    try:
        file_name = payload[app_constants.FILE_NAME]
        if file_name == "":
            logger.error(microservice_constants.PARAM_INVALID[microservice_constants.MESSAGE])
            return make_response(microservice_constants.PARAM_INVALID, status.HTTP_404_NOT_FOUND)

        if app_constants.TOTAL_PAGES not in payload:
            logger.info(app_constants.TOTALPAGES_PDFPAGES_NOT_AVAILLABLE_IN_REQUEST_BODY)
            logger.info(app_constants.GETTING_PDF_PAGES_FROM_DB)

            total_pages = str(models.get_patient_pdf_page(ObjectId(patient_object_id)))
            logger.info(app_constants.PDF_PAGES_GOT_FROM_DB + total_pages)
        else:
            logger.info(app_constants.TOTALPAGES_PDFPAGES_IS_AVAILLABLE_IN_REQUEST_BODY)

            total_pages = str(payload[app_constants.TOTAL_PAGES])
            logger.info(app_constants.TOTALPAGES_PDFPAGES_GOT_FROM_REQUEST_BODY + total_pages)

        if total_pages == "" or total_pages == app_constants.NONE:
            logger.error(app_constants.NO_VALID_TOTALPAGES_PDFPAGES_IN_REQUEST_BODY_OR_DB)
            logger.error(microservice_constants.PARAM_INVALID[microservice_constants.MESSAGE])
            return make_response(microservice_constants.PARAM_INVALID, status.HTTP_404_NOT_FOUND)

    except Exception as e:
        logger.error(str(e) + app_constants.NOT_FOUND)
        return make_response(
            {app_constants.ERROR: str(e) + app_constants.NOT_FOUND}, status.HTTP_404_NOT_FOUND
        )
    
    state_id = get_workflow_id(app_constants.READY_FOR_NLP)[0].get_data()
    state_id = json.loads(state_id)[WORKFLOW_OBJECT_ID]

    logger.info(app_constants.STATE_ID_GOT_FOR_DATA_PAYLOAD + state_id)

    try:
        #Kinesis Producer
        kinesis_status_producer = KinesisProducer(
            stream_name=Config.KINESIS_STREAM_NAME,
            logger=KinesisProducerLogger
        )

        # Kinesis Producer - put record on Kinesis Status Stream.
        data = {
            app_constants.PATIENT_OBJECT_ID: patient_object_id,
            app_constants.PATIENT_ID: file_name,
            app_constants.TOTAL_PAGES: total_pages,
            app_constants.STATE: state_id,
            app_constants.CALLER: app_constants.REVIEW
        }
        partition_key = data[app_constants.PATIENT_OBJECT_ID]

        logger.info(app_constants.DATA_PAYLOAD_TO_BE_SENT_TO_KINESIS_STATUS_STREAM + str(data))
        logger.info(app_constants.PARTITION_KEY_TO_BE_SENT_TO_KINESIS_STATUS_STREAM + partition_key)
        
        put_record_response = kinesis_status_producer.put_record(
            partition_key=partition_key,
            data=data
        )

    except Exception as e:
        logger.error(str(e))
        return make_response(
            {microservice_constants.ERROR: str(e)}, status.HTTP_404_NOT_FOUND
        )
    
    logger.info(app_constants.NLP_API_INVOKED_SUCCESSFULLY)

    return (
        jsonify({microservice_constants.MESSAGE: app_constants.NLP_API_INVOKED_SUCCESSFULLY}),
        status.HTTP_200_OK,
    )


# STANDARD FUNCTION
def validate_object_id(str_id, collection):
    if not str_id or str_id == "":
        logger.error(microservice_constants.PARAM_UNAVAILABLE[microservice_constants.MESSAGE])
        return make_response(microservice_constants.PARAM_UNAVAILABLE,
                             status.HTTP_404_NOT_FOUND)

    object_id = make_object_id(str_id)
    if not object_id:
        return make_response(
            {
                microservice_constants.MESSAGE:
                    collection + ": " + microservice_constants.INVALID_OBJECT_ID[microservice_constants.MESSAGE]
            },
            status.HTTP_400_BAD_REQUEST
        )

    is_object_exist = \
        check_entity_reference(object_id, collection)

    if not is_object_exist:
        logger.error(
            collection+microservice_constants.DATA_NOT_EXISTS[microservice_constants.MESSAGE]
        )
        return make_response(
            {
                microservice_constants.MESSAGE:
                    collection + ": " + microservice_constants.DATA_NOT_EXISTS[microservice_constants.MESSAGE]
            },
            status.HTTP_404_NOT_FOUND
        )

    return microservice_constants.VALID


# STANDARD FUNCTION
def make_object_id(str_id):
    """
    This function converts string to an object id
    :param str_id: str to convert
    :return: object
    """
    try:
        object_id = ObjectId(str_id)
        return object_id
    except Exception as identifier:
        logger.error(str(identifier))
        return None


# STANDARD FUNCTION
def check_entity_reference(object_id, collection_name):
    """
    This function will check whether collection has an entry against
    provided patient object id

    :param collection_name: collection to check
    :param object_id: collection object id
    :return: bool
    """

    is_entry = models.is_entry_exist(
        query={microservice_constants.MONGO_ID: object_id},
        collection_name=collection_name
    )
    return is_entry


def add_nlp_data(request, patient_id):
    """
    This function will verify and add nlp data to page and patient
    collection while maintaining the edit history.

    :param request: params to add
    :param patient_id: patient_id
    :return: JSON
    """
    if not request.data:
        logger.error(app_constants.REQUEST_BODY_EMPTY)
        return make_response({microservice_constants.MESSAGE: app_constants.REQUEST_BODY_EMPTY}
                             , status.HTTP_400_BAD_REQUEST)

    if not patient_id:
        logger.error(app_constants.PATIENT_ID_EMPTY)
        return make_response({microservice_constants.MESSAGE: app_constants.PATIENT_ID_EMPTY},
                             status.HTTP_400_BAD_REQUEST)

    payload = json.loads(request.data)
    try:
        page_number = payload[app_constants.PAGE_NUMBER]
        page_text = payload[app_constants.PAGE_TEXT]
    except Exception as e:
        logger.error(str(e) + app_constants.NOT_FOUND)
        return make_response({microservice_constants.MESSAGE: str(e) + app_constants.NOT_FOUND},
                             status.HTTP_404_NOT_FOUND
                             )

    # check if the patient entry exist
    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as e:
        logger.error(app_constants.ATTRIBUTES_INVALID)
        return make_response(
            jsonify({
                microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID
            }), status.HTTP_400_BAD_REQUEST
        )

    is_patient = check_patient_reference(patient_object_id)
    if not is_patient:
        logger.error(app_constants.ATTRIBUTES_INVALID + patient_id)
        return make_response({microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID},
                             status.HTTP_400_BAD_REQUEST)

    # sync local metadata
    patient_entry = check_entity_reference(
        patient_object_id, microservice_constants.PATIENT_COLLECTION
    )
    try:
        localMetadataID = patient_entry[app_constants.LOCAL_METADATA_KEY]
    except Exception as identifier:
        logger.error(str(identifier))
        return make_response(app_constants.LOCAL_METADATA_ATTRIBUTE_NOT_FOUND,
                             status.HTTP_404_NOT_FOUND)

    configs, version = getConfigurations(
        app_constants.NLP_CONFIGURATION_SERVICE_NAME)

    update_local_metadata_with_service(
        app_constants.NLP_CONFIGURATION_SERVICE_NAME,
        configs, localMetadataID, version)

    # get current page id
    current_page_id = get_current_page_id(patient_object_id, page_number)
    if not current_page_id:
        logger.error(app_constants.ATTRIBUTES_INVALID + str(page_number))
        return make_response({microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID},
                             status.HTTP_400_BAD_REQUEST)

    # add page data to page collection
    page_object_id = add_page(datetime.now(), patient_object_id, page_text)
    if not page_object_id:
        logger.error(app_constants.ATTRIBUTES_INVALID)
        return make_response({microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID},
                             status.HTTP_400_BAD_REQUEST)

    query_update_page_id = update_page_id(patient_object_id, current_page_id,
                                          page_object_id, datetime.now())
    if not query_update_page_id:
        logger.error(app_constants.ATTRIBUTES_INVALID)
        return make_response({microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID},
                             status.HTTP_400_BAD_REQUEST)
    try:
        dos_boundary_dict, patient_info_dict, providers_dict = invoke_parser(
            page_text, int(page_number)
        )

        if dos_boundary_dict:
            _ = process_encounters(
                patient_object_id,
                page_object_id,
                int(page_number),
                dos_boundary_dict,
                patient_info_dict,
                providers_dict
            )
    except etree.ParseError as e:
        logger.error(e)
    pages_updated = models.update_page_positions(patient_object_id,
                                                 current_page_id,
                                                 page_object_id, logger
                                                 )
    if not pages_updated:
        logger.error(app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST)
        return make_response(
            {
                microservice_constants.MESSAGE:
                    app_constants.ERROR_LOGGER_MESSAGE_POSITIONS_LIST
            },
            status.HTTP_400_BAD_REQUEST)
    return make_response(
        {
            microservice_constants.MESSAGE: app_constants.SUCCESS_MESSAGE
        }, status.HTTP_200_OK)


def check_patient_reference(patient_id):
    """
    This function will check whether patient collection have an entry against
    provided patient object id

    :param patient_id: patient collection object id
    :return: bool
    """

    is_patient = models.is_patient(
        {app_constants.MONGO_ID: patient_id}
    )
    if not is_patient:
        return False
    return True


def add_page(time_stamp, patient_id, page_text):
    """
    This function adds page data to page collection


    :param time_stamp: current data_time when the entry is added
    :param patient_id: this is the patient's collection object id
    :param page_text: content of page
    :return: page_id or false
    """
    page_object_id = models.add_page_data(
        {
            app_constants.TIME_STAMP: time_stamp,
            app_constants.PATIENT_ID: patient_id,
            app_constants.CONTENT: page_text
        }
    )
    if not page_object_id:
        return False
    return page_object_id


def get_current_page_id(patient_object_id, page_number):
    """
    This will get the current page id for the given page number
    :param patient_object_id: patient's collection object id
    :param page_number: updated page number
    :return: current_page_id or false
    """
    pipeline = [
        {app_constants.AGGREGATE_UNWIND: app_constants.AGGREGATE_RECORD_CONTENT},
        {app_constants.AGGREGATE_MATCH: {app_constants.MONGO_ID: patient_object_id,
                                         app_constants.RECORD_CONTENT_PAGE: int(page_number)}},
        {
            app_constants.AGGREGATE_PROJECT: {
                app_constants.PAGE_ID: app_constants.AGGREGATE_RECORD_PAGE_ID
            }
        }
    ]

    current_page_id = models.get_current_page_id(pipeline)
    if not current_page_id:
        return False
    return current_page_id[app_constants.INDEX][app_constants.PAGE_ID]


def update_page_id(patient_object_id, current_page_id, new_page_id, time_stamp):
    """
    This will update the current page id to new page id in recordContent and
    add a new entry to edit history in patient collection
    :param time_stamp: time_stamp to add with entry
    :param patient_object_id: the object id of patient object in
    Patient Collection
    :param current_page_id: the current pageId in recordContent in Patient
    Collection
    :param new_page_id: the object id of the new page added into
    the Page collection
    :return: bool
    """
    update_page_id_edit_history = \
        models.update_page_id(patient_object_id, current_page_id,
                              new_page_id, time_stamp)
    if not update_page_id_edit_history:
        return False
    return True


def call_save_nlp(patient_object_id, page_number, api_number):
    class MockRequest:
        """
        This class is used to mock flask request.
        """
        def dos_json(self, payload):

            self.data = json.dumps(payload)
    try:
        payload = {
            app_constants.PAGE_NUMBER: int(page_number)
        }

        if int(api_number) == 1:
            payload[app_constants.PAGE_TEXT] = app_constants.PAGE_CONTENT_DATES
        elif int(api_number) == 2:
            payload[app_constants.PAGE_TEXT] = app_constants.PAGE_CONTENT_CODES

        request_mock = MockRequest()
        request_mock.dos_json(payload)
        # request_mock = requests
        # request_mock.data = json.dumps(payload)
        add_nlp_data(request_mock, str(patient_object_id))
        return True
    except Exception as identifier:
        logger.error(str(identifier))
        return False


def mock_invoke_npl_service(patient_id, api_number):
    """
    This API will invoke save nlp api method
    :param patient_id: str value of patientId object
    :param api_number: int to represent which API is being called
    :return:
    """
    # check if the patient entry exist
    try:
        patient_object_id = ObjectId(patient_id)
    except Exception as e:
        logger.error(app_constants.ATTRIBUTES_INVALID)
        return make_response(
            jsonify({
                microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID
            }), status.HTTP_400_BAD_REQUEST
        )

    is_patient = check_patient_reference(patient_object_id)
    if is_patient:
        page_number = models.get_single_page_number(patient_object_id)
        if page_number is not None:
            save_nlp_value = call_save_nlp(patient_object_id, page_number, api_number)
            if save_nlp_value:
                return make_response(
                    {
                        microservice_constants.MESSAGE: "Save NLP called successfully"
                    }
                ), status.HTTP_200_OK

    logger.error(app_constants.ATTRIBUTES_INVALID + patient_id)
    return make_response({
        microservice_constants.MESSAGE: app_constants.ATTRIBUTES_INVALID},
        status.HTTP_400_BAD_REQUEST)


def mock_ping_service():
    return make_response(
        {
            microservice_constants.MESSAGE: "Succeed"
        }
    ), status.HTTP_200_OK
