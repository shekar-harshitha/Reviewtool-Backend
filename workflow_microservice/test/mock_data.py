

# all the setup mock data for test
from datetime import datetime

mock_data = {

    # a sample admin user
    'sample_admin_user':{
        "audit_frequency": "0%",
        "email": "qa_admin@mailinator.com",
        "name": "qa admin",
        "role": "Admin",
        "status": "Active",
        "type": "Admin",
        "username": "qa_admin",  # used as removal tag
        "password": "qa_admin"  # note password needs to be hashed when inserting to DB
    },

    # a sample coder user
    'sample_coder_user': {
        "audit_frequency": "0%",
        "email": "qa_coder@mailinator.com",
        "name": "qa coder",
        "role": "RA Code",
        "status": "Active",
        "type": "Reviewer",
        "username": "qa_coder",  # used as removal tag
        "password": "qa_coder"  # note password needs to be hashed when inserting to DB
    },

    # a sample batch for test batch data
    'sample_batch': {
        'plan': 'Commercial',
        'priority': 'Low',
        'customer': 'iQuarticQualityAssurance',  # used as removal tag
        'provider': 'Customer',
        'batch_name': 'iQuarticQualityAssurance_Commercial_Customer_2018_20210401_2121',
        'year': 2018,
        'type': '',
        'medical_records': [],
        'metadata': None,
        'time_stamp': datetime.strptime('20210312','%Y%m%d')
    },

    # sample batch status attached to the above batch
    'sample_batch_status': {
        'batch_id': '{BATCH_ID}',
        'state_history': [
            {
                'state': '{WORKFLOW_ID}',
                'time_stamp': '{timestamp}'
            },
            {
                'state': '{WORKFLOW_ID}',
                'time_stamp': '{timestamp}'
            },
        ]
    },

    # sample medical records attached to above batch
    'sample_medical_records': [
        {
            'medical_record_name': 'iQuarticQualityAssurance_Commercial_Customer_2018_20210401_2121_Edited.pdf',
            'file_name': 'Edited.pdf',
            's3_url': '',
            'batch_id': None,
            'record_content': [],
            'comment': '',
            'priority': 'low',
            'reject': False,
            'error': None,
            'confidence_score': 0.975,
            'state_id': '60283a03e62e71c3799344c9',
            'assigned_id': None,
            'time_stamp': datetime.strptime('20210312','%Y%m%d'),
            'total_pages': 4,
        },
        {
            'medical_record_name': 'iQuarticQualityAssurance_Commercial_Customer_2018_20210401_2121_Edited2.pdf',
            'file_name': 'Edited2.pdf',
            's3_url': '',
            'batch_id': None,
            'record_content': [],
            'comment': '',
            'priority': 'low',
            'reject': False,
            'error': None,
            'confidence_score': 0.992,
            'state_id': '60283a03e62e71c3799344ab',
            'assigned_id': None,
            'time_stamp': datetime.strptime('20210312','%Y%m%d'),
            'total_pages': 4,
        }
    ],

    # sample comments attached to above medical record
    'sample_comments': [
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'type': 'TESTING2',
            'comment': 'Testing 1234',
            'user_id': '{USER_ID}',
            'time_stamp': datetime.strptime('20210312', '%Y%m%d')
        },
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'type': 'TESTING',
            'comment': 'Testing 123',
            'user_id': '{USER_ID}',
            'time_stamp': datetime.strptime('20210312','%Y%m%d')
        }
    ],

    # sample medical record status (attached to first medical record)
    'sample_medical_record_status': {
        'medical_record_id': '{MEDICAL_RECORD_ID}',
        'state_history': [
            {
                'state': '{WORKFLOW_ID}',
                'time_stamp': '{timestamp}'
            },
            {
                'state': '{WORKFLOW_ID}',
                'time_stamp': '{timestamp}'
            },
        ]
    },

    # sample OCRs attached to a medical record (attached to first medical record)
    'sample_ocrs': [
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc test performed', # used as removal tag
            'html_content': 'TestingInc test performed', # used as removal tag
            'page_number': 1
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 2', # used as removal tag
            'html_content': 'TestingInc regression test performed 2', # used as removal tag
            'page_number': 2
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 3', # used as removal tag
            'html_content': 'TestingInc regression test performed 3', # used as removal tag
            'page_number': 3
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 4', # used as removal tag
            'html_content': 'TestingInc regression test performed 4', # used as removal tag
            'page_number': 4
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 5', # used as removal tag
            'html_content': 'TestingInc regression test performed 5', # used as removal tag
            'page_number': 5
        }
    ],

    # sample labels which will be used by our sample encounter below
    'sample_labels': [
        {
            'label': 'TestingLabel_1', # used as removal tag
            'description': 'this is a mock label'
        },
        {
            'label': 'TestingLabel_2', # used as removal tag
            'description': 'this is another mock label'
        }
    ],

    # sample encounters related to above (first) medical record
    'sample_encounters': [
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'is_valid': 'yes',
            'confidence_score': 0.123 # used as removal tag
        },
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'is_valid': 'yes',
            'confidence_score': 0.123 # used as removal tag
        }
    ],

    # sample label positions
    # and populated in 'PAGE_ID' with the above OCR labels and LABEL_ID
    # and populated with labels ids and 'ICD_ID' populated with comercialModelMapping id
    'sample_label_positions': [
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{LABEL_ID}',
            'service': 'vr',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': 'v1',
                    'deleted': True
                },{
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': 'v1',
                    'deleted': True
                },{
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': 'mick',
                    'deleted': False
                },{
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': 'v1',
                    'deleted': False
                },{
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': 'v1',
                    'deleted': False
                },
            ],
            'is_valid': 'yes',
            'deleted': False,
            'boundary':None,
            'time_stamp': '{TIME_STAMP}'
        },
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{ICD_ID}',
            'service': 'icd',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': 'app',
                    'deleted': False
                }
            ],
            'is_valid': 'yes',
            'deleted': False,
            'boundary':None,
            'time_stamp': '{TIME_STAMP}'
        },
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{START_PAGE_LABEL_ID}',
            'service': 'vr',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': 1,
                    'end_idx': 2,
                    'deleted': False,
                    'value':'v3'
                }
            ],
            'deleted': False,
            'is_valid': 'yes',
            'boundary':'start_page',
            'time_stamp': '{TIME_STAMP}'
        },
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{END_PAGE_LABEL_ID}',
            'service': 'vr',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': 1,
                    'end_idx': 2,
                    'deleted': False,
                    'value':'v4'
                }
            ],
            'deleted': False,
            'is_valid': 'yes',
            'boundary':'end_page',
            'time_stamp':'{TIME_STAMP}'
        }

    ],

    # sample encounter status connected to above (first) encounter and a chosen workflow
    # and a current timestamp
    'sample_encounter_status': {
        'encounter_id': '{ENCOUNTER_ID}',
        'state_history': [
            {
                'state': '{WORKFLOW_ID}',
                'time_stamp': '{timestamp}'
            },
            {
                'state': '{WORKFLOW_ID}',
                'time_stamp': '{timestamp}'
            },
        ]
    },

    # sample attestations with chosen user and first encounter from above encounters
    # also including label from one of the labels above
    'sample_attestations': [
        {
            "user_id": '{USER_ID}',
            "phase": "step-1",
            "entity_id": '{ENCOUNTER_ID}',
            "type": "visit-recognition-validation",
            "labels": [
                {
                    "label_id": '{LABEL_ID}',
                    "locations": [
                        {
                            "page_id": '{PAGE_ID}',
                            "start_idx": 37,
                            "end_idx": 49,
                            "value": "Testing Inc Attestation 1",
                            "deleted": False
                        }
                    ],
                    "deleted": False,
                    "is_valid": None
                }
            ],
            "encounter_ids": [],
            "comment": "Mock attestation 1",
            "reason": "any reason"
        },
        {
            "user_id": '{USER_ID}',
            "phase": "step-2",
            "entity_id": '{ENCOUNTER_ID}',
            "type": "final-review",
            "labels": [
                {
                    "label_id": '{LABEL_ID}',
                    "locations": [
                        {
                            "page_id": '{PAGE_ID}',
                            "start_idx": 50,
                            "end_idx": 60,
                            "value": "Testing Inc Attestation 2",
                            "deleted": False
                        }
                    ],
                    "deleted": False,
                    "is_valid": None
                }
            ],
            "encounter_ids": [],
            "comment": "Mock attestation 2",
            "reason": "any reason 2"
        }
    ],

    # sample VR, ICD, and Reject reports added

    # sample vr report attached to mock batch and first medical record id and first encounter_id
    'sample_vr_report': {
        "batch_id": '{BATCH_ID}',
        "medical_record_id": '{MEDICAL_RECORD_ID}',
        "encounter_id": '{ENCOUNTER_ID}',
        "status": "In Progress",
        "file_name": "{MEDICAL_RECORD_NAME}",
        "page_count": "",
        "patient_name": "Tester",
        "patient_name_page": "",
        "patient_name_matches": "",
        "patient_date_of_birth": "",
        "patient_date_of_birth_page": "",
        "patient_date_of_birth_matches": "",
        "patient_provider_name": "",
        "patient_provider_name_page": "",
        "patient_provider_credential": "",
        "patient_provider_credential_page": "",
        "patient_provider_credential_matches": "",
        "patient_provider_signature": "",
        "patient_provider_signature_page": "",
        "patient_provider_signature_present": "",
        "patient_dos": "05/24/2018",
        "patient_dos_page": ""
    },

    # sample reject report attached to mock batch and first medical record id
    'sample_reject_report': {
        "batch_id": '{BATCH_ID}',
        "medical_record_id": '{MEDICAL_RECORD_ID}',
        "file_name": "{MEDICAL_RECORD_NAME}",
        "page_count": 5,
        "reason": "no reason...just test",
        "validated": False,
        "submitted": False,
    },

    # sample icd report attached to mock batch and first medical record id and first encounter_id
    'sample_icd_report': {
        "batch_id": '{BATCH_ID}',
        "medical_record_id": '{MEDICAL_RECORD_ID}',
        "encounter_id": '{ENCOUNTER_ID}',
        "file_name": "{MEDICAL_RECORD_NAME}",
        "hcc_found": True,
        "hhs_cc": 2,
        "plan": "Commercial",
        "hcc_v21": None,
        "hcc_v22": None,
        "hcc_v23": None,
        "hcc_v24": None,
        "hcc_v05": None,
        "icd_code": "A021",
        "icd_code_page": 1,
        "status": "Complete"
    }
}