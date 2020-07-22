from bson.objectid import ObjectId
import constants as const
import patient.constants as patients_const
from manage import microservice_db
from patient.constants import SIGNED_URL_KEY
from manage import microservice_db
from logger import PatientLogger as logger
import datetime
from bson import ObjectId
from bson.objectid import ObjectId
from flask import jsonify, make_response
from flask_api import status
from openpyxl import Workbook, load_workbook
import os
from config import Config
import boto3


def is_global_metadata(key_arg):
    """
    This function queries the global metadata collection in microservice db
    to check if metadata exist or not

    Arguments:
        key_arg {objectID} -- This is object ID of global metadata collection
        entry
    Return:
        bool -- true if global metadata entry exist otherwise false
    """
    try:
        global_entry = \
            microservice_db[const.GLOBAL_METADATA_COLLECTION].find_one(key_arg)
        return global_entry
    except Exception as identifier:
        logger.error("Invalid attribute: " + key_arg)
        return False


def is_local_metadata(key_arg):
    """
    This function queries the local metadata collection in microservice db
    to check if metadata exist or not

    Arguments:
        key_arg {objectID} -- This is object ID of global metadata collection
        entry
    Return:
        bool -- true if local metadata entry exist otherwise false
    """
    try:
        local_entry = \
            microservice_db[const.LOCAL_METADATA_COLLECTION].find_one(key_arg)
        return local_entry
    except Exception as identifier:
        logger.error("Invalid attribute: " + key_arg)
        return False


def is_patient(query):
    """
    This will check if patient exist against the patient_id or not
    :param query: query to filter
    :return: patient entry or false
    """
    try:
        patient_entry = \
            microservice_db[const.PATIENT_COLLECTION].find_one(
                query)
        return patient_entry
    except Exception as identifier:
        logger.error(str(identifier))
        return False


def add_patient_data(data):
    """
    This function adds a patient entry in patient
    collection.

    Arguments:
        data -- file name of patient,
                year when the file was uploaded,
                s3 path for file
    Return:
        objectID -- patient ID for the added entry
    """
    try:
        patient_data = microservice_db[const.PATIENT_COLLECTION].insert_one(
            data)
        return patient_data.inserted_id
    except Exception as e:
        logger.error("Invalid attributes")
        return None


def update_local_metadata(spec, document, upsert, projection):
    """
    This function updates the patient id in local metadata
    collection.

    Arguments:
        spec -- query to filter
        document -- fields to update/insert
        upsert -- upsert flag
        projection -- which fields to display

    Returns:
        objectID -- local metadata ID for the updated entry
    """
    try:
        local_metadata = \
            microservice_db[const.LOCAL_METADATA_COLLECTION]. \
                find_one_and_update(spec, document,
                                    projection=projection,
                                    upsert=upsert,
                                    return_document=True)
        return local_metadata
    except Exception as e:
        logger.error("Invalid attributes")
        return None


def update_global_metadata(query, document):
    """
    This function adds the patient id in global metadata collection's
    list of patients

    Arguments:
        query -- query to filter
        document -- fields to update/insert
    Return:
        bool -- true if everything went well otherwise false
    """
    try:
        global_metadata = \
            microservice_db[const.GLOBAL_METADATA_COLLECTION].update_one(
                query, document)
        return global_metadata
    except Exception as identifier:
        logger.error("Invalid attributes")
        return False


def add_patient_record_data(data):
    """
    This function adds a patient record entry in patient record
    collection.

    Arguments:
        data -- patient_object_id
    Return:
        objectID -- patient record ID for the added entry
    """
    try:
        patient_record_data = \
            microservice_db[const.PATIENT_RECORD_COLLECTION].insert_one(data)
        return patient_record_data.inserted_id
    except Exception as e:
        logger.error("Invalid attributes")
        return None


def get_ids(patient_id, page_number):
    get_ids_pipeline = [
        {'$unwind': '$' + patients_const.RECORDCONTENT},
        {'$match': {patients_const._ID: ObjectId(patient_id),
                    patients_const.RECORDCONTENT_PAGE: int(page_number)}},
        {'$unwind': '$' + patients_const.RECORDCONTENT_EDITHISTORY},
        {'$match': {
            patients_const.RECORDCONTENT_EDITHISTORY_DELETED: {'$ne': True}}},
        {'$sort': {patients_const.RECORDCONTENT_EDITHISTORY_TIMESTAMP: -1}},
        {'$project': {
            patients_const._ID: 0,
            patients_const.CURRENT_PAGE_ID: '$' + patients_const.RECORDCONTENT_PAGEID,
            patients_const.HISTORY_PAGE_ID: '$' + patients_const.RECORDCONTENT_EDITHISTORY_VALUE,
            patients_const.SERVICE: '$' + patients_const.RECORDCONTENT_EDITHISTORY_SERVICE
        }}
    ]
    result = list(
        microservice_db[const.PATIENT_COLLECTION].aggregate(get_ids_pipeline))
    return result


def update_ids(result, patient_id, page_number):
    if len(result) != 0:
        current_page_id = result[0][patients_const.CURRENT_PAGE_ID]
        history_page_id = result[0][patients_const.HISTORY_PAGE_ID]
        service = result[0][patients_const.SERVICE]
        microservice_db[const.PATIENT_COLLECTION].update_one(
            {patients_const._ID: ObjectId(patient_id),
             patients_const.RECORDCONTENT_PAGE: int(page_number),
             patients_const.RECORDCONTENT_EDITHISTORY_VALUE: ObjectId(
                 history_page_id)},
            {"$set": {
                patients_const.RECORDCONTENT + '.$.' + patients_const.PAGEID: ObjectId(
                    history_page_id),
                patients_const.RECORDCONTENT_EDITHISTORY_ELE2_VALUE: ObjectId(
                    current_page_id),
                patients_const.RECORDCONTENT_EDITHISTORY_ELE2_SERVICE: service,
                patients_const.RECORDCONTENT_EDITHISTORY_ELE2_TIMESTAMP: datetime.datetime.now(),
                patients_const.RECORDCONTENT_EDITHISTORY_ELE2_DELETED: True
            }},
            upsert=False,
            array_filters=[
                {patients_const.ELE2_VALUE: ObjectId(history_page_id)}]
        )


def get_previous_page(request, patient_id, page_number):
    """This function use `get_ids`
        return the current page_id on the basis of timestamp.
        After getting the id's it update the `page_id's` in `patient collection`


    Arguments:
        patient_id {[type]} -- ObjectId
        page_number {[type]} -- The page_number at which the user currently present
    """
    try:
        # Fetch id's
        result = get_ids(patient_id, page_number)
        # Update id's
        update_ids(result, patient_id, page_number)

        # This pipeline filter the `patients collection` and get the updated or the previous id on the basis of
        # `edithistory` of page
        get_page_id = [
            {'$unwind': '$' + patients_const.RECORDCONTENT},
            {'$match': {patients_const._ID: ObjectId(patient_id),
                        patients_const.RECORDCONTENT_PAGE: int(page_number)}},
            {'$project': {
                patients_const._ID: 0,
                patients_const.FIND_PAGE_ID: '$' + patients_const.RECORDCONTENT_PAGEID,
            }}
        ]
        result = list(
            microservice_db[const.PATIENT_COLLECTION].aggregate(get_page_id))

        find_page_id = result[0][patients_const.FIND_PAGE_ID]

        for x in microservice_db[const.PAGE_COLLECTION].find(
                {patients_const._ID: ObjectId(find_page_id)},
                {patients_const.CONTENT: 1, patients_const._ID: 0}):
            resp = x
        return resp
    except Exception as e:
        logger.error(e)
        return None


def is_patient(key_arg):
    """
    This will check if patient exist against the patient_id or not
    :param key_arg: key value pair for patient's object id
    :return: bool
    """
    patient_entry = \
        microservice_db[const.PATIENT_COLLECTION].find_one(
            key_arg
        )
    return patient_entry


def get_current_page_id(pipeline):
    """
    This function will get the current page id from patient collection
    :param pipeline: pipeline to execute
    :return: objectID
    """
    current_page_id = microservice_db[const.PATIENT_COLLECTION].aggregate(
        pipeline
    )
    return list(current_page_id)[0][patients_const.PAGEID]


def get_page_text(key_arg):
    """
    This function will return the page text for the given page ID
    :param key_arg: key value pair for page's object id
    :return: page text
    """
    page_text = microservice_db[const.PAGE_COLLECTION].find_one(
        key_arg
    )[patients_const.CONTENT]
    return page_text


def get_pages_text(patient_id):
    pipeline = [{'$match': {patients_const._ID: ObjectId(patient_id)}},
                {'$unwind': '$' + patients_const.RECORDCONTENT},
                {'$lookup':
                     {'from': const.PAGE_COLLECTION,
                      patients_const.LOCALFIELD: patients_const.RECORDCONTENT_PAGEID,
                      patients_const.FORIEGN_FILED: patients_const._ID,
                      'as': 'page_detail'
                      }},
                {'$unwind':'$page_detail'},
                {'$project':
                     {'_id': 0,
                      'page_id': {"$toString":"$_id"},
                      'page': '$' + patients_const.RECORDCONTENT_PAGE,
                      'content': '$page_detail.content',
                      'page_id':{"$toString":"$page_detail._id"},
                      }
                 }]
    rs = list(microservice_db[const.PATIENT_COLLECTION].aggregate(pipeline))
    if len(rs) > 0:
        return rs
    return None


def get_s3_url(patient_id):
    """
    This will check if patient exist against the patient_id or not
    :param patient_id: value for patient's object id
    :return: bool
    """
    patient_entry = \
        microservice_db[const.PATIENT_COLLECTION].find_one(
            {
                const.MONGO_ID: ObjectId(patient_id)
            },
            {
                const.MONGO_ID: 0, SIGNED_URL_KEY: 1
            }
        )
    if patient_entry and SIGNED_URL_KEY in patient_entry:
        return patient_entry[SIGNED_URL_KEY]

    return False


def check_ocr_status_patients(file_name, year):
    """ This function hit `patient`
        and check whether file is exist for the
        given year.

    Arguments:
        file_name {[String]} -- [Name of file]
        year {[String]} -- [year]
    """
    try:
        result = microservice_db[const.PATIENT_COLLECTION].find_one(
            {
                patients_const.PATIENT_ID: file_name,
                patients_const.YEAR: int(year)
            },
            {
                const.MONGO_ID: 1
            }
        )
        return result
    except AttributeError as identifier:
        logger.error(str(identifier))
        return None


def make_report_of_patient(patient_id, customer_name, customer_id):
    """[summary]

    Arguments:
        patient_id : String -- patient id from patients collections
        customer_name : String -- customer name from customer collection
        customer_id : String-- customer id against which reports will be saved
    """
    # Pipeline this will create charts against patient id
    report_pipeline = [{patients_const.LOOKUP:
        {
            'from': const.ENCOUNTER_COLLECTION,
            patients_const.LOCALFIELD: patients_const.MONGO_ID,
            patients_const.FORIEGN_FILED: patients_const.PATIENT_MSID,
            'as': patients_const.OCR_CHARTS
        }},
        {
            '$unwind':
                {
                    patients_const.PATH: "$" + patients_const.OCR_CHARTS,
                    patients_const.PRESERVENULLANDEMPTYARRAYS: True
                }},
        {'$unwind':
            {
                patients_const.PATH: "$" + patients_const.OCR_CHARTS_ICDS,
                patients_const.PRESERVENULLANDEMPTYARRAYS: True
            }},
        {'$match':
             {patients_const.OCR_CHARTS_PATIENTMSID:
                  {'$eq': ObjectId(patient_id)}
              }
         },
        # {'$match':
        #  {patients_const.OCR_CHARTS_ICDS_DELETED:
        #   {'$ne': True}}},
        {patients_const.PROJECT:
            {
                const.MONGO_ID: 0,
                patients_const.ENCOUNTER_ID: '$' + patients_const.OCR_CHARTS_ID,
                patients_const.DELETED: {patients_const.IF_NULL: ['$' + patients_const.OCR_CHARTS_ICDS_DELETED, None]},
                patients_const.FILENAME:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.PATIENT_ID, None]
                    },
                patients_const.PAGECOUNT:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.PDF_PAGES, None]
                    },
                patients_const.YEAR:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.YEAR, None]},
                patients_const.PATIENT_NAME:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_PATIENTNAME, None]
                    },
                patients_const.PATIENT_NAME_MATCH:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_ATTESTATION_PATIENTNAME, None]
                    },
                patients_const.PATIENT_DOB:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.OCR_CHARTS_DOB, None]
                    },
                patients_const.PATIENT_DOB_MATCH:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_ATTESTATION_PATIENTDOB, None]
                    },
                patients_const.PROVIDER:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.OCR_CHARTS_PROVIDER, None]
                    },
                patients_const.SIG_PRESENT:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_ATTESTATION_CLINICIANSIGNATURE, None]
                    },
                patients_const.CREDENTIALS_PRESENT:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_ATTESTATION_CREDENTIALS, None]
                    },
                patients_const.DATE_OF_SERVICE:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.OCR_CHARTS_DOS, None]
                    },
                patients_const.HCC_FOUND:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_ATTESTATION_HCCPRESENT, None]
                    },
                patients_const.ICD_DX_CODE:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.OCR_CHARTS_ICDS_ICD, '']
                    },
                patients_const.HCC_CATEGORY:
                    {
                        patients_const.IF_NULL:
                            ['$' + patients_const.OCR_CHARTS_ICDS_HCC, '']
                    },
                patients_const.STATUS:
                    {
                        patients_const.IF_NULL: [
                            '$' + patients_const.OCR_CHARTS_ICDS_STATUS, None]
                    }
            }}
    ]

    charts = list(
        microservice_db[const.PATIENT_COLLECTION].aggregate(report_pipeline))
    return_charts = []
    # Get the ids of charts whcih have status rejected
    worlflow_ids = microservice_db[const.STAGES_COLLECTION].find(
        {patients_const.LABEL:
             {'$in': [patients_const.REJECTED_STAGES_LIST]}},
        {const.MONGO_ID: 1}
    )
    worlflow_id = []
    encounter_id = []
    for _id in worlflow_ids:
        worlflow_id.append(_id[const.MONGO_ID])
    null_dict = {}

    if len(charts) > 0:
        flag_encounter_id = None
        for state in charts:
            if state[patients_const.ENCOUNTER_ID] != flag_encounter_id:
                flag_encounter_id = state[patients_const.ENCOUNTER_ID]
                flag = True
            rejected = state[patients_const.STATUS] in worlflow_id
            if rejected or state[patients_const.DELETED]:
                if (state[patients_const.DELETED] or rejected) and not flag:
                    continue

                if (state[patients_const.DELETED] or rejected) and flag:
                    flag = False

                del state[patients_const.DELETED]
                del state[patients_const.STATUS]
                state[patients_const.ICD_DX_CODE] = ''
                state[patients_const.HCC_CATEGORY] = ''
                null_dict[state[patients_const.ENCOUNTER_ID]] = state
            else:
                return_charts.append(state)

        for chart in return_charts:
            if chart[patients_const.ENCOUNTER_ID] in null_dict:
                del null_dict[chart[patients_const.ENCOUNTER_ID]]

        for key in null_dict.keys():
            return_charts.append(null_dict[key])

        return return_charts
    else:

        return_charts = microservice_db[const.PATIENT_COLLECTION].find_one(
            {const.MONGO_ID: ObjectId(patient_id)},
            {patients_const.PATIENT_ID: 1,
             patients_const.PDF_PAGES: 1, patients_const.YEAR: 1}
        )
        file_name = return_charts.get(patients_const.PATIENT_ID)
        page_count = return_charts.get(patients_const.PDF_PAGES)
        year = return_charts.get(patients_const.YEAR)
        keys = {
            patients_const.FILENAME: file_name,
            patients_const.PAGECOUNT: page_count,
            patients_const.PATIENT_NAME: None,
            patients_const.PATIENT_NAME_MATCH: None,
            patients_const.PATIENT_DOB: None,
            patients_const.PATIENT_DOB_MATCH: None,
            patients_const.PROVIDER: None,
            patients_const.SIG_PRESENT: None,
            patients_const.CREDENTIALS_PRESENT: None,
            patients_const.DATE_OF_SERVICE: None,
            patients_const.HCC_FOUND: None,
            patients_const.ICD_DX_CODE: '',
            patients_const.HCC_CATEGORY: '',
            patients_const.YEAR: year
        }
        return [keys]


#GET PATIENT INFO FROM PATIENT ID
def get_patient(key_arg):
    """
    This function search for the patient in patient collection and return the json data

    :param: key_arg
    :return: json 
    """
    patient = microservice_db[const.PATIENT_COLLECTION].find_one(key_arg)
    return patient