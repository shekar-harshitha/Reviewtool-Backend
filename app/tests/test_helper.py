# tests helper methods
from datetime import timedelta
from flask_jwt_extended import create_access_token
from pymongo import MongoClient
import requests
import tests.constants as test_const
import tests.test_data as test_data
from requests.auth import HTTPBasicAuth
from manage import bcrypt
import authentication.constants as auth_const
import jwt
from config import Config
sut_config = Config()


def get_mongodb_client():
    mongo_client = MongoClient(sut_config.MONGO_IP, sut_config.MONGO_PORT)
    mongodb_client = mongo_client[sut_config.MICROSERVICE_DB]
    return mongodb_client


def get_encrypted_password(password):
    return bcrypt.generate_password_hash(password).decode(auth_const.UTF_8)

def check_password_hash(hashed_password, password):
    return bcrypt.check_password_hash(hashed_password, password)


def get_jwt_token(username,password):
    resp = requests.post(url=test_const.HOST_SERVER + test_const.AUTH_PATHS['login'],auth=HTTPBasicAuth(username, password))
    # decode JWT token using secret key and HS256 algorithm
    jwt_token = resp.json().get('token')
    return jwt_token


def get_auth(username, password):
    jwt_token = get_jwt_token(username,password)
    auth = {'Authorization': 'Bearer {}'.format(jwt_token)}
    return auth


def create_jwt(payload, secret, algorithm="HS256"):
    return  jwt.encode(payload, secret, algorithm=algorithm)


def create_auth(username, claims, token_expire_delta):
    mongodb_client = get_mongodb_client()
    user = mongodb_client['users'].find_one({"username": username})
    token = create_access_token(
        identity=str(user["_id"]),
        user_claims=claims,
        expires_delta=timedelta(seconds=token_expire_delta),
    )
    auth = {'Authorization': 'Bearer {}'.format(token)}
    return auth


def setupMockData(mongodb_client):
    insert_data = MockMetaData()
    # insert tests data
    inserted_id = mongodb_client[test_const.COLLECTIONS['batches']].insert_one(
        test_data.mock_data['sample_batch']).inserted_id
    insert_data.inserted_batch_id = inserted_id
    # insert medical records
    inserted_mr_ids = []
    for mr_record in test_data.mock_data['sample_medical_records']:
        mr_record['batch_id'] = inserted_id
        inserted_mr_ids.append(mongodb_client[test_const.COLLECTIONS['medical_records']].insert_one(mr_record).inserted_id)
    mongodb_client[test_const.COLLECTIONS['batches']].update_one({'_id': inserted_id},{"$set": {'medical_records': inserted_mr_ids}})
    insert_data.inserted_mr_ids = inserted_mr_ids
    # insert ocr
    inserted_ocr_ids = []
    insert_data.ocrs_mr_id = ocrs_mr_id = inserted_mr_ids[0]
    for ocr_record in test_data.mock_data['sample_ocrs']:
        ocr_record['medical_record_id'] = ocrs_mr_id
        inserted_ocr_ids.append(mongodb_client[test_const.COLLECTIONS['ocr']].insert_one(ocr_record).inserted_id)
    mongodb_client[test_const.COLLECTIONS['medical_records']].update_one({'_id': ocrs_mr_id},{"$set": {'record_content': inserted_ocr_ids}})
    insert_data.inserted_ocr_ids = inserted_ocr_ids
    # insert labels
    inserted_label_ids = []
    for label_record in test_data.mock_data['sample_labels']:
        inserted_label_ids.append(mongodb_client[test_const.COLLECTIONS['labels']].insert_one(label_record).inserted_id)
    insert_data.inserted_label_ids = inserted_label_ids
    # insert encounters
    inserted_encounter_ids = []
    insert_data.encounter_mr_id = encounter_mr_id = inserted_mr_ids[0]
    insert_data.encounter_start_page_label_id = encounter_start_page_label_id = inserted_label_ids[0]
    insert_data.encounter_start_page_locations_ids = encounter_start_page_locations_ids = [inserted_ocr_ids[0]]
    insert_data.encounter_end_page_label_id = encounter_end_page_label_id = inserted_label_ids[-1]
    insert_data.encounter_end_page_locations_ids = encounter_end_page_locations_ids = [inserted_ocr_ids[-1]]
    for encounter_record in test_data.mock_data['sample_encounters']:
        encounter_record['medical_record_id'] = encounter_mr_id
        encounter_record['positions']['start_page']['label_id'] = encounter_start_page_label_id
        encounter_record['positions']['start_page']['locations'][0]['page_id'] = encounter_start_page_locations_ids[0]
        encounter_record['positions']['end_page']['label_id'] = encounter_end_page_label_id
        encounter_record['positions']['end_page']['locations'][0]['page_id'] = encounter_end_page_locations_ids[0]
        inserted_encounter_ids.append(mongodb_client[test_const.COLLECTIONS['encounters']].insert_one(encounter_record).inserted_id)
    insert_data.inserted_encounter_ids = inserted_encounter_ids
    # return insertion data
    return insert_data


def tearDownMockData(mongodb_client):
    # remove tests data
    # remove batches with specific tag
    mongodb_client[test_const.COLLECTIONS['batches']].delete_many({'customer': {'$regex': '^TestingInc'}})
    # remove medical records with specific tag
    mongodb_client[test_const.COLLECTIONS['medical_records']].delete_many({'medical_record_name': {'$regex': '^QA__'}})
    # remove ocr with specific tag
    mongodb_client[test_const.COLLECTIONS['ocr']].delete_many({'content': {'$regex': '^TestingInc '}})
    # remove labels with specific tag
    mongodb_client[test_const.COLLECTIONS['labels']].delete_many({'label': {'$regex': '^TestingLabel_'}})
    # remove encounters with specific tag
    mongodb_client[test_const.COLLECTIONS['encounters']].delete_many({'confidence_score': 0.123})


def request_cmd(method, **kwargs):
    if(method.lower() == 'get'):
        return requests.get(**kwargs)
    elif(method.lower() == 'post'):
        return requests.post(**kwargs)
    elif(method.lower() == 'put'):
        return requests.put(**kwargs)
    elif(method.lower() == 'delete'):
        return requests.delete(**kwargs)
    else:
        return None


def parameterized_test_name(testcase_func, _param_num, param):
    return f"{testcase_func}_{_param_num}_{param}"


class MockMetaData:
    # batch
    inserted_batch_id = None
    # medical records
    inserted_mr_ids = None
    # ocrs
    inserted_ocr_ids = None
    ocrs_mr_id = None
    # labels
    inserted_label_ids = None
    # encounters
    inserted_encounter_ids = None
    encounter_mr_id = None
    encounter_start_page_label_id = None
    encounter_start_page_locations_ids = None
    encounter_end_page_label_id = None
    encounter_end_page_locations_ids = None