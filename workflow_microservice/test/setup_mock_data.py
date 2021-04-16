from pymongo import MongoClient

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
        static_labels = [{'label': 'New'}, {'label': 'OCR in Progress'}, {'label': 'Submitted'}]
        mongodb_client[tc.COLLECTIONS['workflows']].insert_many(static_labels)
        # insert icd static data
        static_icd = [{'description': 'Salmonella sepsis', 'icd_code': 'A021', 'cc': 2, 'year': '2016'}]
        mongodb_client['commercialModelMapping'].insert_many(static_icd)
        # insert static label data
        static_labels = [
            {"label": "Encounter_Start", "description": "Where the date of service/visit begins."},
            {"label": "Encounter_End", "description": "Where the date of service/visit ends."}
        ]
        mongodb_client[tc.COLLECTIONS['labels']].insert_many(static_labels)
    mock_meta_data = MockMetaData()
    # insert user data
    # inserting admin user
    qa_admin_user = mock_data['sample_admin_user']
    qa_admin_pw = qa_admin_user['password']
    qa_admin_user['password'] = get_encrypted_password(qa_admin_pw)
    qa_admin_user['_id'] = mongodb_client[tc.COLLECTIONS['users']].insert_one(qa_admin_user).inserted_id
    qa_admin_user['password'] = qa_admin_pw
    mock_meta_data.qa_admin_user = qa_admin_user
    ####################### inserting coder user #######################
    qa_coder_user = mock_data['sample_coder_user']
    qa_coder_pw = qa_coder_user['password']
    qa_coder_user['password'] = get_encrypted_password(qa_coder_pw)
    qa_coder_user['_id'] = mongodb_client[tc.COLLECTIONS['users']].insert_one(qa_coder_user).inserted_id
    qa_coder_user['password'] = qa_coder_pw
    mock_meta_data.qa_coder_user = qa_coder_user
    ########################### insert batch data ######################
    batch_doc = mock_data['sample_batch']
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
    mock_meta_data.batch_status_id = mongodb_client[tc.COLLECTIONS['batch_status']] \
        .insert_one(batch_status_doc).inserted_id
    mock_meta_data.batch_status = batch_status_doc
    mock_meta_data.batch_status_labels = batch_status_labels
    ################ insert (2) medical records both related to above batch ###################
    inserted_mr_ids = []
    inserted_mrs = []
    for mr_record in mock_data['sample_medical_records']:
        mr_record['batch_id'] = mock_meta_data.batch_id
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
        state_hist['state'] = mongodb_client['workflows'].find_one({'label': label})['_id']
        state_hist['time_stamp'] = datetime.now() + timedelta(seconds=iter)
        iter += 1
    mock_meta_data.mr_status_id = \
        mongodb_client[tc.COLLECTIONS['medical_record_status']].insert_one(mr_status_doc).inserted_id
    mock_meta_data.mr_status = mr_status_doc
    mock_meta_data.mr_status_labels = mr_status_labels
    ################## insert comments data into first medical record inserted ###############
    inserted_comment_ids = []
    inserted_comments = []
    comments_mr_id = inserted_mr_ids[0]
    for comment_doc in mock_data['sample_comments']:
        comment_doc['medical_record_id'] = comments_mr_id
        comment_doc['user_id'] = qa_admin_user['_id']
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
        # creating encounter in DB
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
    mock_meta_data.vr_report_id = mongodb_client[tc.COLLECTIONS['reporting_vr']] \
        .insert_one(vr_report_doc).inserted_id
    mock_meta_data.vr_report = vr_report_doc
    ########################### inserting mock ICD reporting #######################
    icd_report_doc = mock_data['sample_icd_report']
    icd_report_doc['batch_id'] = mock_meta_data.batch_id
    icd_report_doc['medical_record_id'] = mock_meta_data.mr_ids[0]
    icd_report_doc['encounter_id'] = mock_meta_data.encounter_ids[0]
    mock_meta_data.icd_report_id = mongodb_client[
        tc.COLLECTIONS['reporting_icd']
    ].insert_one(icd_report_doc).inserted_id
    mock_meta_data.icd_report = icd_report_doc
    ######################## inserting mock reject reporting #####################
    reject_report_doc = mock_data['sample_reject_report']
    reject_report_doc['batch_id'] = mock_meta_data.batch_id
    reject_report_doc['medical_record_id'] = mock_meta_data.mr_ids[0]
    reject_report_doc['file_name'] = inserted_mrs[0]['medical_record_name']
    mock_meta_data.reject_report_id = mongodb_client[
        tc.COLLECTIONS['reporting_reject']
    ].insert_one(reject_report_doc).inserted_id
    mock_meta_data.reject_report = reject_report_doc
    # return insertion data
    return mock_meta_data


def tearDownMockData(mongodb_client):
    # removal regex
    removal_tag = '^iQuarticQualityAssurance'
    # remove test data
    deleted_user_ids = [
        u['_id'] for u in
        mongodb_client[tc.COLLECTIONS['users']].find({'username': {'$in': ['qa_coder', 'qa_admin']}})
    ]
    mongodb_client[tc.COLLECTIONS['users']].delete_many({'username': {'$in': ['qa_coder', 'qa_admin']}})
    # remove batches with specific tag
    deleted_batches_ids = [
        b['_id'] for b in
        mongodb_client[tc.COLLECTIONS['batches']].find({'batch_name': {'$regex': removal_tag}})
    ]
    mongodb_client[tc.COLLECTIONS['batches']].delete_many({'batch_name': {'$regex': removal_tag}})
    mongodb_client[tc.COLLECTIONS['batches_history']].delete_many({'batch_name': {'$regex': removal_tag}})
    # remove batch statuses where connected to removed batches
    mongodb_client[tc.COLLECTIONS['batch_status']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    mongodb_client[tc.COLLECTIONS['batch_status_history']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    # remove medical records with specific tag
    deleted_medical_record_ids = [
        mr['_id'] for mr in
        mongodb_client[tc.COLLECTIONS['medical_records']].find({'medical_record_name': {'$regex': removal_tag}})
    ]
    mongodb_client[tc.COLLECTIONS['medical_records']].delete_many({'medical_record_name': {'$regex': removal_tag}})
    mongodb_client[
        tc.COLLECTIONS['medical_records_history']
    ].delete_many({'medical_record_name': {'$regex': removal_tag}})
    # remove medical records statuses where connected to removed medical records
    mongodb_client[
        tc.COLLECTIONS['medical_record_status']
    ].delete_many({'medical_record_id': {'$in': deleted_medical_record_ids}})
    mongodb_client[
        tc.COLLECTIONS['medical_record_status_history']
    ].delete_many({'medical_record_id': {'$in': deleted_medical_record_ids}})
    # remove comments where connected to removed medical records
    mongodb_client[
        tc.COLLECTIONS['comments']
    ].delete_many({'medical_record_id': {'$in': deleted_medical_record_ids}})
    mongodb_client[
        tc.COLLECTIONS['comments_history']
    ].delete_many({'medical_record_id': {'$in': deleted_medical_record_ids}})
    # remove ocr with specific tag
    mongodb_client[tc.COLLECTIONS['ocr']].delete_many({'content': {'$regex': '^TestingInc '}})
    mongodb_client[tc.COLLECTIONS['ocr_history']].delete_many({'content': {'$regex': '^TestingInc '}})
    # remove labels with specific tag
    mongodb_client[tc.COLLECTIONS['labels']].delete_many({'label': {'$regex': '^TestingLabel_'}})
    # remove encounters with specific tag
    deleted_encounter_ids = [
        e['_id'] for e in
        mongodb_client[tc.COLLECTIONS['encounters']].find({'confidence_score': 0.123})
    ]
    mongodb_client[tc.COLLECTIONS['encounters']].delete_many({'confidence_score': 0.123})
    mongodb_client[tc.COLLECTIONS['encounters_history']].delete_many({'confidence_score': 0.123})
    # remove encounter statuses where connected to removed encounter
    mongodb_client[tc.COLLECTIONS['encounter_status']].delete_many({'encounter_id': {'$in': deleted_encounter_ids}})
    mongodb_client[
        tc.COLLECTIONS['encounter_status_history']
    ].delete_many({'encounter_id': {'$in': deleted_encounter_ids}})
    # remove attestations related to our test users
    mongodb_client[tc.COLLECTIONS['attestations']].delete_many({'user_id': {'$in': deleted_user_ids}})
    mongodb_client[tc.COLLECTIONS['attestations_history']].delete_many({'user_id': {'$in': deleted_user_ids}})
    # removing reports related to our batch id
    mongodb_client[tc.COLLECTIONS['reporting_vr']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    mongodb_client[tc.COLLECTIONS['reporting_icd']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    mongodb_client[tc.COLLECTIONS['reporting_reject']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    mongodb_client[tc.COLLECTIONS['reporting_vr_history']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    mongodb_client[tc.COLLECTIONS['reporting_icd_history']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    mongodb_client[tc.COLLECTIONS['reporting_reject_history']].delete_many({'batch_id': {'$in': deleted_batches_ids}})
    # remove from label positions
    mongodb_client[tc.COLLECTIONS['label_position']].delete_many({'encounter_id': {'$in': deleted_encounter_ids}})
    mongodb_client[
        tc.COLLECTIONS['label_position_history']
    ].delete_many({'encounter_id': {'$in': deleted_encounter_ids}})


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
