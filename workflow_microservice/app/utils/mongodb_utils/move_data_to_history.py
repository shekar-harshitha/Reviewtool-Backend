from bson import ObjectId

from app.attestation.constants import ATTESTATION_COLLECTION
from app.batch_status.constants import BATCH_STATUS_COLLECTION
from app.encounter.constants import ENCOUNTERS_COLLECTION
from app.encounter_status.constants import ENCOUNTER_STATUS_COLLECTION
from app.label_position.constants import LABEL_POSITION_COLLECTION
from app.medical_record.constants import MEDICAL_RECORD_COLLECTION
from app.medical_record_status.constants import MEDICAL_RECORD_STATUS_COLLECTION
from app.ocr.constants import PAGES_COLLECTION
from app.reporting.constants import REPORTING_ICD_COLLECTION, REPORTING_REJECT_COLLECTION, REPORTING_VR_COLLECTION
from constants import BATCHES_COLLECTION, COMMENTS_COLLECTION
from manage import microservice_db as db
from app.utils.mongodb_utils import mongodb_utils_logger


class CollectedIds:
    batch_id = None
    medical_record_ids = []
    encounter_ids = []


def batches_filter(ids: CollectedIds):
    return {'_id': ids.batch_id}


def filter_by_batch_id(ids: CollectedIds):
    return {'batch_id': ids.batch_id}


def filter_by_medical_record_ids(ids: CollectedIds):
    return {'$or': [
        {'medical_record_id': {'$in': ids.medical_record_ids}},
        {'previous_medical_record_id': {'$in': ids.medical_record_ids}},
    ]}


def filter_by_encounter_ids(ids: CollectedIds):
    return {'encounter_id': {'$in': ids.encounter_ids}}


def attestation_filter(ids: CollectedIds):
    entity_ids = []
    entity_ids.extend(ids.medical_record_ids)
    entity_ids.extend(ids.encounter_ids)
    return {'entity_id': {'$in': entity_ids}}


collections_to_move = [
    {'current_collection': ATTESTATION_COLLECTION, 'filter': attestation_filter, 'limit': 1000},
    {'current_collection': BATCHES_COLLECTION, 'filter': batches_filter, 'limit': 1000},
    {'current_collection': BATCH_STATUS_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
    {'current_collection': COMMENTS_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
    {'current_collection': ENCOUNTERS_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
    {'current_collection': ENCOUNTER_STATUS_COLLECTION, 'filter': filter_by_encounter_ids, 'limit': 1000},
    {'current_collection': LABEL_POSITION_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
    {'current_collection': PAGES_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
    {'current_collection': MEDICAL_RECORD_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
    {'current_collection': MEDICAL_RECORD_STATUS_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
    {'current_collection': REPORTING_ICD_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
    {'current_collection': REPORTING_REJECT_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
    {'current_collection': REPORTING_VR_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
]


def remove_data_keys_dots(data):
    """Removes dots (ie '.') from data keys as MongoDB won't allow this

    Args:
        data: original data

    Returns: data without dots in keys
    """
    if type(data) == list:
        new_data = []
        # apply to each item in list
        for data_i in list(data):
            new_data.append(remove_data_keys_dots(data_i))
        return new_data
    elif type(data) == dict:
        # replace any dots in keys and apply to each value
        new_data = {}
        for key, value in data.items():
            new_data[key.replace('.', '')] = remove_data_keys_dots(value)
        return new_data
    else:
        return data


def move_current_data_to_history(batch_id: str) -> dict:
    """Move all operational documents related to a batchId from current to history collections

    Args:
        batch_id: the batch id from which to move data against

    Returns:
        dict: the current and history IDs for each moved collection
    """
    batch_id = ObjectId(batch_id)
    moved_docs = {}
    try:
        # populate the ids
        collected_ids = CollectedIds()
        collected_ids.batch_id = batch_id
        mrs = db['patients'].find({'batch_id': batch_id}, {'_id': 1})
        collected_ids.medical_record_ids = [mr['_id'] for mr in mrs]
        es = db['encounters'].find({'medical_record_id': {'$in': collected_ids.medical_record_ids}})
        collected_ids.encounter_ids = [e['_id'] for e in es]
        # move through each collection to move history data
        for ctm in collections_to_move:
            # get current and history collection, limit, and filter
            current_collection = ctm['current_collection']
            history_collection = f"{current_collection}History"
            limit = ctm.get('limit', 1000)
            db_filter = ctm['filter'](collected_ids)
            moved_docs[current_collection] = []
            # for high scalability iterating over the documents by the limit count until no more documents are read
            doc_count = 1
            iter_count = 0 # in case of infinite loop break out at 1 million
            while doc_count != 0 and iter_count < 1000000:
                iter_count += 1
                # get the documents to move using db_filter
                docs = list(db[current_collection].find(db_filter).limit(limit))
                doc_count = len(docs)
                if doc_count == 0:
                    break
                docs_ids = [doc['_id'] for doc in docs]
                moved_docs[current_collection].extend(docs_ids)
                # first insert documents into history then remove documents from current
                if ctm.get('current_collection') == BATCHES_COLLECTION:
                    docs = remove_data_keys_dots(docs)
                db[history_collection].insert_many(docs)
                db[current_collection].delete_many({'_id': {'$in': docs_ids}})
    except Exception as e:
        mongodb_utils_logger.error(f'Unable to successfully move batch data to history for batch ID {str(batch_id)}')
        mongodb_utils_logger.error(str(e))
    return moved_docs
