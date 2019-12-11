import constants as const
from patient.constants import PAGE_ID
from patient.constants import CONTENT
from manage import microservice_db, reviewtool_db
from logger import PatientLogger as logger
import datetime
from bson import ObjectId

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
        logger.error("Invalid attribute: "+key_arg)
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
        logger.error("Invalid attribute: "+key_arg)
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
            microservice_db[const.LOCAL_METADATA_COLLECTION].\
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


def get_previous_page(request, patientId, pageNumber):
    """[summary]

    Arguments:
        request {[type]} -- [description]
        patientId {[type]} -- [description]
        pageNumber {[type]} -- [description]
    """
    pipeline1 = [
        {'$unwind': '$recordContent'},
        {'$match': {'_id': ObjectId(patientId), 'recordContent.page': int(pageNumber)}},
        {'$unwind': '$recordContent.editHistory'},
        {'$match': {'recordContent.editHistory.deleted': {'$ne': True}}},
        {'$sort': {'recordContent.editHistory.timeStamp': -1}},
        {'$project': {
            '_id': 0,
            'current_page_id': '$recordContent.pageId',
            'history_page_id': '$recordContent.editHistory.value',
            'service': '$recordContent.editHistory.service'
        }}
    ]
    result = list(microservice_db['patients'].aggregate(pipeline1))

    if len(result) != 0:
        current_page_id = result[0]['current_page_id']

        history_page_id = result[0]['history_page_id']
        service = result[0]['service']

        # print('current', result[0]['current_page_id'])
        # print('previous', result[0]['history_page_id'])

        microservice_db['patients'].update_one(
            {'_id': ObjectId(patientId), "recordContent.page": int(pageNumber),
             'recordContent.editHistory.value': ObjectId(history_page_id)},
            {"$set": {"recordContent.$.pageId": ObjectId(history_page_id),
                      'recordContent.$.editHistory.$[ele2].value': ObjectId(current_page_id),
                      'recordContent.$.editHistory.$[ele2].service': service,
                      'recordContent.$.editHistory.$[ele2].timeStamp': datetime.datetime.now(),
                      'recordContent.$.editHistory.$[ele2].deleted': True
                      }},
            upsert=False,
            array_filters=[{'ele2.value': ObjectId(history_page_id)}]
        )
    pipeline2 = [
        {'$unwind': '$recordContent'},
        {'$match': {'_id': ObjectId(patientId), 'recordContent.page': int(pageNumber)}},
        {'$project': {
            '_id': 0,
            'find_page_id': '$recordContent.pageId',
        }}
    ]
    result = list(microservice_db['patients'].aggregate(pipeline2))
    find_page_id = result[0]['find_page_id']
    print(find_page_id)
    for x in microservice_db['pages'].find({'_id': ObjectId(find_page_id)}, {'content': 1, '_id': 0}):
        resp = x
        return resp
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
    return list(current_page_id)[0][PAGE_ID]


def get_page_text(key_arg):
    """
    This function will return the page text for the given page ID
    :param key_arg: key value pair for page's object id
    :return: page text
    """
    page_text = microservice_db[const.PAGE_COLLECTION].find_one(
        key_arg
    )[CONTENT]
    return page_text

