from bson.objectid import ObjectId


qa_admin_user = {
    "account_created": "02/22/2021, 23:42",
    "audit_frequency": "0%",
    "email": "qa.admin@mailinator.com",
    "full_name": "qa admin",
    "role": "Admin",
    "status": "Active",
    "type": "Admin",
    "user_id": "60344163c8e4273278c93d2e",
    "username": "qa_admin",
    "password": "qa_admin",
    "password_hashed":"$2b$12$HHwtkhFKQA/vHhcODnJcquD/CSYsodoMKvijMnRiIyw0JPTdD.7.y"
}

qa_coder_user = {
    "account_created": "02/22/2021, 23:49",
    "audit_frequency": "0%",
    "email": "qa.coder@mailinator.com",
    "full_name": "qa coder",
    "role": "RA Code",
    "status": "Active",
    "type": "Reviewer",
    "user_id": "603442fac8e4273278c93d2f",
    "username": "qa_coder",
    "password": "qa_coder",
    "password_hashed":"$2b$12$VUt.XmffTLsajljiXjF1F.D1Z1rOE4pTMuTULQGUsirzhEonqAB1G"
}

sample_test_users = {
    "test_coder":{
         "email":"tester.coder@mailinator.com",
         "audit_frequency":"0%",
         "name":"tests coder",
         "role":"RA Code",
         "status":"Active",
         "type":"Reviewer",
         "username":"tester_coder",
     }
}

mock_data = {

    'sample_batch':{
        'plan': 'Commercial',
        'priority': 'Low',
        'customer': 'TestingInc',
        'provider': 'Customer',
        'batch_name': 'TestingInc__Commercial_Customer_2018',
        'year': 2018,
        'type': '',
        'medical_records': [],
        'metadata': None
    },

    'sample_medical_records':[
        {
            'medical_record_name': 'QA__1_2018-01-10_Edited.pdf',
            's3_url': '',
            'batch_id': None,
            'record_content': [],
            'comment': '',
            'priority': 'low',
            'reject': False,
            'error': None,
            'confidence_score': 0.975,
            'state_id': '60283a03e62e71c3799344c9',
            'assigned_id': None
        },
        {
            'medical_record_name': 'QA__2_2018-01-10_Edited.pdf',
            's3_url': '',
            'batch_id': None,
            'record_content': [],
            'comment': '',
            'priority': 'low',
            'reject': False,
            'error': None,
            'confidence_score': 0.992,
            'state_id': '60283a03e62e71c3799344ab',
            'assigned_id': None
        }
    ],

    'sample_ocrs': [
        {
            'medical_record_id':'{ID}',
            'content':'TestingInc tests performed',
            'page_number':1
        },
        {
            'medical_record_id':'{ID}',
            'content':'TestingInc regression tests performed 2',
            'page_number':2
        },
        {
            'medical_record_id':'{ID}',
            'content':'TestingInc regression tests performed 3',
            'page_number':3
        },
        {
            'medical_record_id':'{ID}',
            'content':'TestingInc regression tests performed 4',
            'page_number':4
        },
        {
            'medical_record_id':'{ID}',
            'content':'TestingInc regression tests performed 5',
            'page_number':5
        }
    ],

    'sample_labels':[
        {
            'label':'TestingLabel_1',
            'description':'this is a mock label'
        },
        {
            'label':'TestingLabel_2',
            'description':'this is another mock label'
        }
    ],

    'sample_encounters':[
        {
            'medical_record_id':'{ID}',
            'positions':{
                'start_page':{
                    'label_id':'{ID}',
                    'locations':[
                        {
                            'page_id': '{ID}',
                            'start_idx': 1,
                            'end_idx': 2
                        }
                    ],
                    'deleted':False,
                    'is_valid':None
                },
                'end_page':{
                    'label_id':'{ID}',
                    'locations':[
                        {
                            'page_id': '{ID}',
                            'start_idx': 1,
                            'end_idx': 2
                        }
                    ],
                    'deleted':False,
                    'is_valid':None
                }
            },
            'is_valid':'yes',
            'vr_recognition_labels':[],
            'vr_attestations':[],
            'icd_recognition_labels':[],
            'icd_attestations':[],
            'confidence_score':0.123
        }
    ]
}

sample_insert_batch = {
    'plan': 'Commercial',
    'priority': 'High',
    'customer': 'TestingInc_inserted',
    'provider': 'Customer',
    'year': 2018,
    'type': ''
}

sample_medical_record_insert = {
    'medicalRecordName': 'QA__3_2018-01-10_Edited.pdf',
    's3Url': 'sample s3 location',
    'batchId': '{BATCH_ID}'
}

sample_ocr_insert = {
    'medicalRecordId':'',
    'content':'TestingInc testing post method',
    'pageNumber':22
}

sample_encounter_insert = {
    'medicalRecordId':'{ID}',
    'confidenceScore':0.123,
    'vrRecognitionLabels':[
        {
            'labelId':'{ID}',
            'locations':[
                {
                    'pageId': '{ID}',
                    'startIdx': 1,
                    'endIdx': 2
                }
            ],
            'deleted':False,
            'isValid':'yes'
        },
        {
            'labelId':'{ID}',
            'locations':[
                {
                    'pageId': '{ID}',
                    'startIdx': 1,
                    'endIdx': 2
                }
            ],
            'deleted':False,
            'isValid':'yes'
        }
    ]
}
