from bson import ObjectId
from pymongo import MongoClient
import constants as const
from test import constants as tc
from test.mock_data import mock_data
from datetime import datetime, timedelta
from test.test_helper import get_encrypted_password


class MockMetaData:
    # users
    qa_admin_user = None
    qa_coder_user = None
    # batch
    batch_id = None
    batch = None
    # batch status
    batch_status_id = None
    batch_status = None
    batch_status_labels = None
    # medical records
    mr_ids = None
    mrs = None
    # medical records status
    mr_status_id = None
    mr_status = None
    mr_status_labels = None
    # ocrs
    ocr_ids = None
    ocrs = None
    ocrs_mr_id = None
    # labels
    label_ids = None
    labels = None
    # encounters
    encounter_ids = None
    encounters = None
    encounter_mr_id = None
    # label position
    label_positions = None
    label_position_ids = None
    # medical records status
    encounter_status_id = None
    encounter_status = None
    encounter_status_labels = None
    # attestations
    attestation_ids = None
    attestations = None
    attestation_user_id = None
    attestation_mr_id = None
    attestation_encounter_ids = None
    attestation_label_id = None
    attestation_page_id = None
    # reporting
    vr_report_id = None
    vr_report = None
    reject_report_id = None
    reject_report = None
    icd_report_id = None
    icd_report = None
    # static label IDs
    salmonela_icd_label_id = None
    # comments
    comment_ids = None
    comments = None
    comments_mr_id = None


def setupMockData(mongodb_client, using_fake=False):
    """
    Inserts all iQuartic Data needed for test
    Args:
        param1: this is the mongodb client to interact with DB
        param2: this is to specify if we are setting up with mongomock,
            a fake mongodb database for testing
    Returns:
        MockMetaData object for accessing stored mock data
    Notes:
        - creates two users one admin and one coder
        - creates only one batch with a batch status of new and ocr in progress
        - creates two medical records attached to that batch status with only the first MR having MR status
    """
    if using_fake:
        # if using fake need to add additional static data
        # insert workflow static data
        static_labels = [
            {'label': 'New'},
            {'label': 'OCR in Progress'},
            {'label': 'Submitted'},
            {'label': 'Complete'},
            {'label': 'Rejected'}
        ]
        mongodb_client[tc.COLLECTIONS['workflows']].insert_many(static_labels)
        # insert icd static data
        static_icd = [
            {
                'description': 'Salmonella sepsis',
                'icd_code': 'A021',
                'cc': 2,
                'year': '2016',
                'plan': 'Commercial',
                'v21': None,
                'v22': None,
                'v23': None,
                'v24': None,
                'v05': None
            }
        ]
        mongodb_client['commercialModelMapping'].insert_many(static_icd)
        # insert static label data
        static_labels = [
            {"label": "Encounter_Start", "description": "Where the date of service/visit begins."},
            {"label": "Encounter_End", "description": "Where the date of service/visit ends."},
            {"label": "Patient_Name", "description": "Name of patient documented."}
        ]
        mongodb_client[tc.COLLECTIONS['labels']].insert_many(static_labels)
    mock_meta_data = MockMetaData()
    # insert user data
    # inserting admin user
    qa_admin_user = mock_data['sample_admin_user']
    qa_admin_pw = qa_admin_user['password']
    qa_admin_user['password'] = get_encrypted_password(qa_admin_pw)
    qa_admin_user.pop('_id', None)
    qa_admin_user['_id'] = mongodb_client[tc.COLLECTIONS['users']].insert_one(qa_admin_user).inserted_id
    qa_admin_user['password'] = qa_admin_pw
    mock_meta_data.qa_admin_user = qa_admin_user
    ####################### inserting coder user #######################
    qa_coder_user = mock_data['sample_coder_user']
    qa_coder_pw = qa_coder_user['password']
    qa_coder_user['password'] = get_encrypted_password(qa_coder_pw)
    qa_coder_user.pop('_id', None)
    qa_coder_user['_id'] = mongodb_client[tc.COLLECTIONS['users']].insert_one(qa_coder_user).inserted_id
    qa_coder_user['password'] = qa_coder_pw
    mock_meta_data.qa_coder_user = qa_coder_user
    ########################### insert batch data ######################
    batch_doc = mock_data['sample_batch']
    batch_doc.pop('_id', None)
    inserted_batch_id = mongodb_client[tc.COLLECTIONS['batches']].insert_one(batch_doc).inserted_id
    mock_meta_data.batch_id = inserted_batch_id
    mock_meta_data.batch = batch_doc
    ################## insert single batch status doc related to above batch ###############
    batch_status_doc = mock_data['sample_batch_status']
    batch_status_doc['batch_id'] = mock_meta_data.batch_id
    iter = 0
    batch_status_labels = ['OCR in Progress', 'New']
    for label, state_hist in zip(batch_status_labels, batch_status_doc['state_history']):
        state_hist['state'] = mongodb_client['workflows'].find_one({'label': label})['_id']
        state_hist['time_stamp'] = datetime.now() + timedelta(seconds=iter)
        iter += 1
    batch_status_doc.pop('_id', None)
    mock_meta_data.batch_status_id = mongodb_client[tc.COLLECTIONS['batch_status']] \
        .insert_one(batch_status_doc).inserted_id
    mock_meta_data.batch_status = batch_status_doc
    mock_meta_data.batch_status_labels = batch_status_labels
    ################ insert (2) medical records both related to above batch ###################
    inserted_mr_ids = []
    inserted_mrs = []
    for mr_record in mock_data['sample_medical_records']:
        mr_record['batch_id'] = mock_meta_data.batch_id
        mr_record.pop('_id', None)
        inserted_mr_ids.append(mongodb_client[tc.COLLECTIONS['medical_records']].insert_one(mr_record).inserted_id)
        inserted_mrs.append(mr_record)
    mongodb_client[
        tc.COLLECTIONS['batches']
    ].update_one({'_id': inserted_batch_id},{"$set": {'medical_records': inserted_mr_ids}})
    mock_meta_data.mr_ids = inserted_mr_ids
    mock_meta_data.mrs = inserted_mrs
    ################## insert medical record status data into first medical record inserted ###############
    mr_status_doc = mock_data['sample_medical_record_status']
    mr_status_doc['medical_record_id'] = mock_meta_data.mr_ids[0]
    mr_status_labels = ['New', 'OCR in Progress']
    iter = 0
    for label, state_hist in zip(mr_status_labels, mr_status_doc['state_history']):
        state_id = mongodb_client['workflows'].find_one({'label': label})['_id']
        state_hist['state'] = state_id
        state_hist['time_stamp'] = datetime.now() + timedelta(seconds=iter)
        iter += 1
    mr_status_doc.pop('_id', None)
    mock_meta_data.mr_status_id = \
        mongodb_client[tc.COLLECTIONS['medical_record_status']].insert_one(mr_status_doc).inserted_id
    mock_meta_data.mr_status = mr_status_doc
    mock_meta_data.mr_status_labels = mr_status_labels
    # update mr state_ids
    mr1_state_id = mr_status_doc['state_history'][0]['state']
    mongodb_client[tc.COLLECTIONS['medical_records']].update_one(
        {'_id': mock_meta_data.mr_ids[0]}, {'$set': {'state_id': mr1_state_id}}
    )
    mock_meta_data.mrs[0]['state_id'] = mr1_state_id
    mr2_state_id = mongodb_client['workflows'].find_one({'label': 'OCR in Progress'})['_id']
    mongodb_client[tc.COLLECTIONS['medical_records']].update_one(
        {'_id': mock_meta_data.mr_ids[1]}, {'$set': {'state_id': mr2_state_id}}
    )
    mock_meta_data.mrs[1]['state_id'] = mr2_state_id
    ################## insert comments data into first medical record inserted ###############
    inserted_comment_ids = []
    inserted_comments = []
    comments_mr_id = inserted_mr_ids[0]
    for comment_doc in mock_data['sample_comments']:
        comment_doc['medical_record_id'] = comments_mr_id
        comment_doc['user_id'] = qa_admin_user['_id']
        comment_doc.pop('_id', None)
        inserted_comment_ids.append(mongodb_client[tc.COLLECTIONS['comments']].insert_one(comment_doc).inserted_id)
        inserted_comments.append(comment_doc)
    mock_meta_data.comment_ids = inserted_comment_ids
    mock_meta_data.comments = inserted_comments
    mock_meta_data.comments_mr_id = comments_mr_id
    ############################# insert ocr ########################
    inserted_ocr_ids = []
    inserted_ocrs = []
    ocrs_mr_id = inserted_mr_ids[0]
    for ocr_doc in mock_data['sample_ocrs']:
        ocr_doc['medical_record_id'] = ocrs_mr_id
        ocr_doc.pop('_id', None)
        inserted_ocr_ids.append(mongodb_client[tc.COLLECTIONS['ocr']].insert_one(ocr_doc).inserted_id)
        inserted_ocrs.append(ocr_doc)
    mongodb_client[tc.COLLECTIONS['medical_records']] \
        .update_one({'_id': ocrs_mr_id}, {"$set": {'record_content': inserted_ocr_ids}})
    mock_meta_data.ocr_ids = inserted_ocr_ids
    mock_meta_data.ocrs = inserted_ocrs
    mock_meta_data.ocrs_mr_id = ocrs_mr_id
    ############################### insert labels ###########################
    inserted_label_ids = []
    inserted_labels = []
    for label_doc in mock_data['sample_labels']:
        label_doc.pop('_id', None)
        inserted_label_ids.append(mongodb_client[tc.COLLECTIONS['labels']].insert_one(label_doc).inserted_id)
        inserted_labels.append(label_doc)
    mock_meta_data.label_ids = inserted_label_ids
    mock_meta_data.labels = inserted_label_ids
    ################################ insert encounters ##############################
    inserted_encounter_ids = []
    inserted_encounters = []
    encounter_mr_id = inserted_mr_ids[0]
    for encounter_doc in mock_data['sample_encounters']:
        encounter_doc['medical_record_id'] = encounter_mr_id
        encounter_doc.pop('_id', None)
        # creating encounter in DB
        encounter_doc.pop('_id', None)
        inserted_encounter_ids.append(
            mongodb_client[tc.COLLECTIONS['encounters']].insert_one(encounter_doc).inserted_id)
        inserted_encounters.append(encounter_doc)
    mock_meta_data.encounter_ids = inserted_encounter_ids
    mock_meta_data.encounters = inserted_encounters
    mock_meta_data.encounter_mr_id = encounter_mr_id
    ######################### insert label position #######################
    # inserting encounter start and end page labels and locations of labels
    mock_meta_data.encounter_start_page_label_id = mongodb_client[tc.COLLECTIONS['labels']].find_one(
        {'label': 'Encounter_Start'})['_id']
    mock_meta_data.encounter_end_page_label_id = mongodb_client[tc.COLLECTIONS['labels']].find_one(
        {'label': 'Encounter_End'})['_id']
    # setup inserted label positions
    inserted_label_positions_ids = []
    inserted_label_positions = []
    mock_meta_data.salmonela_icd_label_id = mongodb_client['commercialModelMapping'] \
        .find_one({'description': 'Salmonella sepsis'})['_id']
    for i, lp_doc in enumerate(mock_data['sample_label_positions']):
        lp_doc['medical_record_id'] = mock_meta_data.encounter_mr_id
        for encounter_id in mock_meta_data.encounter_ids:
            lp_doc['encounter_id'] = encounter_id
            lp_label_id_tag = lp_doc['label_id']
            # add label ID
            if lp_label_id_tag == '{LABEL_ID}':
                lp_doc['label_id'] = mock_meta_data.label_ids[0]
            elif lp_label_id_tag == '{ICD_ID}':
                lp_doc['label_id'] = mock_meta_data.salmonela_icd_label_id
            elif lp_label_id_tag == '{START_PAGE_LABEL_ID}':
                lp_doc['label_id'] = mock_meta_data.encounter_start_page_label_id
            elif lp_label_id_tag == '{END_PAGE_LABEL_ID}':
                lp_doc['label_id'] = mock_meta_data.encounter_end_page_label_id
            lp_doc['time_stamp'] = datetime.strptime('20210312', '%Y%m%d')
            for i, loc in enumerate(lp_doc['locations']):
                loc['page_id'] = mock_meta_data.ocr_ids[int(i / 2)]
                loc['time_stamp'] = datetime.strptime('20210314', '%Y%m%d')
            # creating encounter in DB
            lp_doc.pop('_id', None)
            inserted_label_positions_ids.append(
                mongodb_client[tc.COLLECTIONS['label_position']].insert_one(lp_doc).inserted_id)
            inserted_label_positions.append(lp_doc)
            del lp_doc['_id']
    mock_meta_data.label_position_ids = inserted_label_positions_ids
    mock_meta_data.label_positions = inserted_label_positions
    ######################### insert encounter status data ##########################
    encounter_status_doc = mock_data['sample_encounter_status']
    encounter_status_doc['encounter_id'] = mock_meta_data.encounter_ids[0]
    encounter_status_labels = ['New', 'OCR in Progress']
    iter = 0
    for label, state_hist in zip(encounter_status_labels, encounter_status_doc['state_history']):
        state_hist['state'] = mongodb_client['workflows'].find_one({'label': label})['_id']
        state_hist['time_stamp'] = datetime.now() + timedelta(seconds=iter)
        iter += 1
    encounter_status_doc.pop('_id', None)
    encounter_status_doc.pop('_id', None)
    mock_meta_data.encounter_status_id = mongodb_client[tc.COLLECTIONS['encounter_status']] \
        .insert_one(encounter_status_doc).inserted_id
    mock_meta_data.encounter_status = encounter_status_doc
    mock_meta_data.encounter_status_labels = encounter_status_labels
    ########################### inserting mock attestations ###########################
    inserted_attestation_ids = []
    inserted_attestations = []
    mock_meta_data.attestation_mr_id = mock_meta_data.mr_ids[0]
    mock_meta_data.attestation_user_id = mock_meta_data.qa_admin_user['_id']
    mock_meta_data.attestation_label_id = mock_meta_data.label_ids[0]
    mock_meta_data.attestation_page_id = mock_meta_data.ocr_ids[0]
    for attestation_doc in mock_data['sample_attestations']:
        attestation_doc['user_id'] = mock_meta_data.attestation_user_id
        attestation_doc['entity_id'] = mock_meta_data.attestation_mr_id
        attestation_doc['labels'][0]['label_id'] = mock_meta_data.attestation_label_id
        attestation_doc['labels'][0]['locations'][0]['page_id'] = mock_meta_data.attestation_page_id
        attestation_doc.pop('_id', None)
        inserted_attestation_ids.append(
            mongodb_client[tc.COLLECTIONS['attestations']].insert_one(attestation_doc).inserted_id)
        inserted_attestations.append(attestation_doc)
    mock_meta_data.attestation_ids = inserted_attestation_ids
    mock_meta_data.attestations = inserted_attestations
    ############################ inserting mock VR reporting ########################
    vr_report_doc = mock_data['sample_vr_report']
    vr_report_doc['batch_id'] = mock_meta_data.batch_id
    vr_report_doc['medical_record_id'] = mock_meta_data.mr_ids[0]
    vr_report_doc['file_name'] = inserted_mrs[0]['medical_record_name']
    vr_report_doc['encounter_id'] = mock_meta_data.encounter_ids[0]
    vr_report_doc.pop('_id', None)
    mock_meta_data.vr_report_id = mongodb_client[tc.COLLECTIONS['reporting_vr']] \
        .insert_one(vr_report_doc).inserted_id
    mock_meta_data.vr_report = vr_report_doc
    ########################### inserting mock ICD reporting #######################
    icd_report_doc = mock_data['sample_icd_report']
    icd_report_doc['batch_id'] = mock_meta_data.batch_id
    icd_report_doc['medical_record_id'] = mock_meta_data.mr_ids[0]
    icd_report_doc['encounter_id'] = mock_meta_data.encounter_ids[0]
    icd_report_doc.pop('_id', None)
    mock_meta_data.icd_report_id = mongodb_client[
        tc.COLLECTIONS['reporting_icd']
    ].insert_one(icd_report_doc).inserted_id
    mock_meta_data.icd_report = icd_report_doc
    ######################## inserting mock reject reporting #####################
    reject_report_doc = mock_data['sample_reject_report']
    reject_report_doc['batch_id'] = mock_meta_data.batch_id
    reject_report_doc['medical_record_id'] = mock_meta_data.mr_ids[0]
    reject_report_doc['file_name'] = inserted_mrs[0]['medical_record_name']
    reject_report_doc.pop('_id', None)
    mock_meta_data.reject_report_id = mongodb_client[
        tc.COLLECTIONS['reporting_reject']
    ].insert_one(reject_report_doc).inserted_id
    mock_meta_data.reject_report = reject_report_doc
    # return insertion data
    return mock_meta_data


def tearDownMockData(mongodb_client):
    # removal regex
    removal_tag = '^iQuarticQualityAssurance'
    # remove created users
    mongodb_client[tc.COLLECTIONS['users']].delete_many({'username': {'$in': ['qa_coder', 'qa_admin']}})
    # remove created users containing TESTER in name
    mongodb_client[tc.COLLECTIONS['users']].delete_many({'username': {'$regex': 'TESTER'}})
    # remove batches with specific tag
    deleted_batches_ids = [
        b['_id'] for b in
        mongodb_client[tc.COLLECTIONS['batches']].find({'batch_name': {'$regex': removal_tag}})
    ]
    # remove associated batch data
    for deleted_batches_id in deleted_batches_ids:
        delete_batch_data(mongodb_client, batch_id=deleted_batches_id)


def delete_batch_data(
        db,
        customer=None,
        provider=None,
        batch_name=None,
        batch_id=None,
        execute=True,
        delete_history=True
):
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
        {'current_collection': const.ATTESTATION_COLLECTION, 'filter': attestation_filter, 'limit': 1000},
        {'current_collection': const.BATCHES_COLLECTION, 'filter': batches_filter, 'limit': 1000},
        {'current_collection': const.BATCH_STATUS_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
        {'current_collection': const.COMMENTS_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
        {'current_collection': const.ENCOUNTER_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
        {'current_collection': const.ENCOUNTER_STATUS_COLLECTION, 'filter': filter_by_encounter_ids, 'limit': 1000},
        {'current_collection': const.LABEL_POSITION_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
        {'current_collection': const.PAGE_COLLECTION, 'filter': filter_by_medical_record_ids, 'limit': 1000},
        {'current_collection': const.MEDICAL_RECORDS_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
        {'current_collection': const.MEDICAL_RECORD_STATUS_COLLECTION, 'filter': filter_by_medical_record_ids,
         'limit': 1000},
        {'current_collection': const.REPORTING_ICD_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
        {'current_collection': const.REPORTING_REJECT_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
        {'current_collection': const.REPORTING_VR_COLLECTION, 'filter': filter_by_batch_id, 'limit': 1000},
    ]

    def delete_batch_data(batch_id: str, execute=False, history=False) -> dict:
        """Delete all operational documents related to a batchId from current or history collection

            Args:
                batch_id: the batch id from which to move data against
                execute: to actually delete the documents
                history: if we are executing against current or history

            Returns:
                dict: the current or history IDs for all documents deleted sorted by collection
            """
        batch_id = ObjectId(batch_id)
        deleted_docs = {}
        try:
            # populate the ids
            collected_ids = CollectedIds()
            collected_ids.batch_id = batch_id
            # getting full list of medical records by batch id
            if history:
                MR_COL = f"{const.MEDICAL_RECORDS_COLLECTION}History"
                E_COL = f"{const.ENCOUNTER_COLLECTION}History"
            else:
                MR_COL = const.MEDICAL_RECORDS_COLLECTION
                E_COL = const.ENCOUNTER_COLLECTION
            collected_ids.medical_record_ids = db[MR_COL].find({'batch_id': batch_id}).distinct('_id')
            collected_ids.encounter_ids = db[E_COL] \
                .find({'medical_record_id': {'$in': collected_ids.medical_record_ids}}).distinct('_id')
            # move through each collection to move history data
            for ctd in collections_to_move:
                # get current and history collection, limit, and filter
                if history:
                    collection = f"{ctd['current_collection']}History"
                else:
                    collection = ctd['current_collection']
                limit = ctd.get('limit', 1000)
                db_filter = ctd['filter'](collected_ids)
                deleted_docs[collection] = []
                # for high scalability iterating over the documents by the limit count until no more documents are read
                iteration = 0
                while True:
                    # get the documents to move using db_filter
                    if execute:
                        docs = list(db[collection].find(db_filter).limit(limit))
                    else:
                        docs = list(db[collection].find(db_filter).skip(iteration * limit).limit(limit))
                    doc_count = len(docs)
                    if doc_count == 0:
                        break
                    docs_ids = [doc['_id'] for doc in docs]
                    deleted_docs[collection].extend(docs_ids)
                    # DELETING DOCUMENTS HERE
                    if execute:
                        db[collection].delete_many({'_id': {'$in': docs_ids}})
                    # update iter
                    iteration += 1
        except Exception as e:
            print(f'Unable to successfully delete batch data for batch ID {str(batch_id)}')
            print(str(e))
            raise e
        return deleted_docs

    # get used arguments
    batch_filter = {}
    if customer:
        batch_filter['customer'] = customer
    if provider:
        batch_filter['provider'] = provider
    if batch_name:
        batch_filter['batch_name'] = batch_name
    if batch_id:
        batch_filter['_id'] = ObjectId(batch_id)

    # Deleting from Current Collection
    # print('Using the following Batch Filter to Delete Batch Data from Current:\n' + str(batch_filter))
    batch_ids = db[const.BATCHES_COLLECTION].find(batch_filter).distinct('_id')
    # print(f'Identified the following {len(batch_ids)} batches to delete from Current:\n{str(list(batch_ids))}')
    for batch_id in batch_ids:
        # print(f'Deleting Data For Batch Id from Current: {batch_id}')
        delete_batch_data_result = delete_batch_data(batch_id=batch_id, execute=execute, history=False)
        # print(f'Delete batch {batch_id}  from Current data result:\n{delete_batch_data_result}')

    # Deleting from History Collection
    if delete_history:
        # print('Using the following Batch Filter to Delete Batch Data from History:\n' + str(batch_filter))
        batch_ids = db[f'{const.BATCHES_COLLECTION}History'].find(batch_filter).distinct('_id')
        # print(f'Identified the following {len(batch_ids)} batches to delete from History:\n{str(list(batch_ids))}')
        for batch_id in batch_ids:
            # print(f'Deleting Data For Batch Id in History: {batch_id}')
            delete_batch_data_result = delete_batch_data(batch_id=batch_id, execute=execute, history=True)
            # print(f'Delete batch {batch_id} from History data result:\n{delete_batch_data_result}')


def resetMockData(mongodb_client):
    tearDownMockData(mongodb_client)
    return setupMockData(mongodb_client)


def add_start_end_to_encounter(mongodb_client, mock_data, encounter):
    encounter_id = encounter['_id']
    encounter = mock_data.encounters[0]
    encouter_start_label_id = \
        mongodb_client[tc.COLLECTIONS['labels']].find_one({'label': 'Encounter_Start'})['_id']
    vr_start_encounter = {
        'label_id': encouter_start_label_id,
        'locations': [
            {'page_id': mock_data.ocr_ids[0],
             'start_idx': '3',
             'end_idx': '4',
             'value': '',
             'deleted': False}]}
    encounter['vr_recognition_labels'].insert(0, vr_start_encounter)
    encouter_end_label_id = mongodb_client[tc.COLLECTIONS['labels']].find_one({'label': 'Encounter_End'})['_id']
    vr_end_encounter = {
        'label_id': encouter_end_label_id,
        'locations': [
            {'page_id': mock_data.ocr_ids[0],
             'start_idx': '9',
             'end_idx': '10',
             'value': '',
             'deleted': False}]}
    encounter['vr_recognition_labels'].append(vr_end_encounter)
    mongodb_client[tc.COLLECTIONS['encounters']] \
        .update_one({'_id': encounter_id}, {'$set': {'vr_recognition_labels': encounter['vr_recognition_labels']}})


def setup_high_scale(scale: int, mock_data: MockMetaData, mongodb_client: MongoClient):
    chunk_size = 1000
    inserted_ids = {
        'batches': [],
        'medical_records': [],
        'encounters': [],
        'attestations': [],
        'comments': [],
    }
    # sample batch
    sample_batch = mock_data.batch.copy()
    del sample_batch['_id']
    # sample medical record
    sample_medical_record = mock_data.mrs[0].copy()
    del sample_medical_record['_id']
    # sample encounter
    sample_encounter = mock_data.encounters[0].copy()
    del sample_encounter['_id']
    # sample attestation
    sample_attestation = mock_data.attestations[0].copy()
    del sample_attestation['_id']
    i = 0
    # sample comment
    sample_comment = mock_data.comments[0].copy()
    del sample_comment['_id']
    i = 0
    # replicating and inserting sample data
    while i * chunk_size < scale:
        i += 1
        if i < 5:  # only add up to 5 batches to shorten time for removing batch data
            # batches
            batches = [sample_batch.copy() for i in range(chunk_size)]
            inserted_ids['batches'].extend(mongodb_client['batches'].insert_many(batches).inserted_ids)
        # medical records
        medical_records = [sample_medical_record.copy() for i in range(chunk_size)]
        inserted_ids['medical_records'].extend(mongodb_client['patients'].insert_many(medical_records).inserted_ids)
        # encounters
        encounters = [sample_encounter.copy() for i in range(chunk_size)]
        inserted_ids['encounters'].extend(mongodb_client['encounters'].insert_many(encounters).inserted_ids)
        # attestations
        attestations = [sample_attestation.copy() for i in range(chunk_size)]
        inserted_ids['attestations'].extend(mongodb_client['attestation'].insert_many(attestations).inserted_ids)
        # comments
        comments = [sample_comment.copy() for i in range(chunk_size)]
        inserted_ids['comments'].extend(mongodb_client['comments'].insert_many(comments).inserted_ids)
    return inserted_ids


def teardown_high_scale(inserted_ids: dict, mongodb_client: MongoClient):
    chunk_size = 1000
    i = 0
    while i * chunk_size < len(inserted_ids['batches']):
        chunk_ids = inserted_ids['batches'][i * chunk_size: min(len(inserted_ids['batches']), (i + 1) * chunk_size)]
        mongodb_client['batches'].delete_many({'_id': {'$in': chunk_ids}})
        i += 1
    while i * chunk_size < len(inserted_ids['medical_records']):
        chunk_ids = inserted_ids['medical_records'][
                    i * chunk_size: min(len(inserted_ids['medical_records']), (i + 1) * chunk_size)]
        mongodb_client['patients'].delete_many({'_id': {'$in': chunk_ids}})
        i += 1
    while i * chunk_size < len(inserted_ids['encounters']):
        chunk_ids = inserted_ids['encounters'][
                    i * chunk_size: min(len(inserted_ids['encounters']), (i + 1) * chunk_size)]
        mongodb_client['encounters'].delete_many({'_id': {'$in': chunk_ids}})
        i += 1
    while i * chunk_size < len(inserted_ids['attestations']):
        chunk_ids = inserted_ids['attestations'][
                    i * chunk_size: min(len(inserted_ids['attestations']), (i + 1) * chunk_size)]
        mongodb_client['attestation'].delete_many({'_id': {'$in': chunk_ids}})
        i += 1
    while i * chunk_size < len(inserted_ids['comments']):
        chunk_ids = inserted_ids['comments'][
                    i * chunk_size: min(len(inserted_ids['comments']), (i + 1) * chunk_size)]
        mongodb_client['comments'].delete_many({'_id': {'$in': chunk_ids}})
        i += 1
