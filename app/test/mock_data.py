

# all the setup mock data for test
mock_data = {

    # a sample admin user
    'sample_admin_user':{
        "audit_frequency": "0%",
        "email": "qa_admin@mailinator.com",
        "name": "qa admin",
        "role": "Admin",
        "status": "Active",
        "type": "Admin",
        "username": "qa_admin", # used as removal tag
        "password":"qa_admin" # note password needs to be hashed when inserting to DB
    },

    # a sample coder user
    'sample_coder_user': {
        "audit_frequency": "0%",
        "email": "qa_coder@mailinator.com",
        "name": "qa coder",
        "role": "RA Code",
        "status": "Active",
        "type": "Reviewer",
        "username": "qa_coder", # used as removal tag
        "password":"qa_coder" # note password needs to be hashed when inserting to DB
    },

    # a sample batch for test batch data
    'sample_batch': {
        'plan': 'Commercial',
        'priority': 'Low',
        'customer': 'TestingInc', # used as removal tag
        'provider': 'Customer',
        'batch_name': 'TestingInc__Commercial_Customer_2018',
        'year': 2018,
        'type': '',
        'medical_records': [],
        'metadata': None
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
            'medical_record_name': 'QA__1_2018-01-10_Edited.pdf', # used as removal tag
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
            'medical_record_name': 'QA__2_2018-01-10_Edited.pdf', # used as removal tag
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
            'page_number': 1
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 2', # used as removal tag
            'page_number': 2
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 3', # used as removal tag
            'page_number': 3
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 4', # used as removal tag
            'page_number': 4
        },
        {
            'medical_record_id': '{ID}',
            'content': 'TestingInc regression test performed 5', # used as removal tag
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
    # and populated in 'positions' with the above OCR labels and label IDs
    # and populated with 'vr_recognition_labels' and 'icd_recognition_labels' with
    # label label ids and icd mapping label ids respectively and OCRs for both
    'sample_encounters': [
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'positions': {
                'start_page': {
                    'label_id': '{LABEL_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': 1,
                            'end_idx': 2
                        }
                    ],
                    'deleted': False,
                    'is_valid': None
                },
                'end_page': {
                    'label_id': '{LABEL_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': 1,
                            'end_idx': 2
                        }
                    ],
                    'deleted': False,
                    'is_valid': None
                }
            },
            'is_valid': 'yes',
            'vr_recognition_labels': [
                {
                    'label_id': '{LABEL_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': '3',
                            'end_idx': '4',
                            'value': '',
                            'deleted': False
                        }
                    ],
                    'is_valid': 'yes',
                    'deleted': False
                }
            ],
            'vr_attestations': [],
            'icd_recognition_labels': [
                {
                    'label_id': '{ICD_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': '3',
                            'end_idx': '4',
                            'value': '',
                            'deleted': False
                        }
                    ],
                    'is_valid': 'yes',
                    'deleted': False
                }
            ],
            'icd_attestations': [],
            'confidence_score': 0.123 # used as removal tag
        },
        {
            'medical_record_id': '{MEDICAL_RECORD_ID}',
            'positions': {
                'start_page': {
                    'label_id': '{LABEL_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': 1,
                            'end_idx': 2
                        }
                    ],
                    'deleted': False,
                    'is_valid': None
                },
                'end_page': {
                    'label_id': '{LABEL_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': 1,
                            'end_idx': 2
                        }
                    ],
                    'deleted': False,
                    'is_valid': None
                }
            },
            'is_valid': 'yes',
            'vr_recognition_labels': [
                {
                    'label_id': '{LABEL_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': '3',
                            'end_idx': '4',
                            'value': '',
                            'deleted': False
                        }
                    ],
                    'is_valid': 'yes',
                    'deleted': False
                }
            ],
            'vr_attestations': [],
            'icd_recognition_labels': [
                {
                    'label_id': '{ICD_ID}',
                    'locations': [
                        {
                            'page_id': '{PAGE_ID}',
                            'start_idx': '3',
                            'end_idx': '4',
                            'value': '',
                            'deleted': False
                        }
                    ],
                    'is_valid': 'yes',
                    'deleted': False
                }
            ],
            'icd_attestations': [],
            'confidence_score': 0.123 # used as removal tag
        }
    ],

    # sample label positions
    'sample_label_positions': [
        {
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{LABEL_ID}',
            'service': 'vr',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': '',
                    'deleted': False
                }
            ],
            'is_valid': 'no',
            'deleted': True,
            'boundary':None,
            'time_stamp': '{TIME_STAMP}'
        },
        {
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{ICD_ID}',
            'service': 'icd',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': '3',
                    'end_idx': '4',
                    'value': '',
                    'deleted': False
                }
            ],
            'is_valid': 'yes',
            'deleted': False,
            'boundary':None,
            'time_stamp': '{TIME_STAMP}'
        },
        {
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{START_PAGE_LABEL_ID}',
            'service': 'vr',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': 1,
                    'end_idx': 2
                }
            ],
            'deleted': False,
            'is_valid': None,
            'boundary':'start_page',
            'time_stamp': '{TIME_STAMP}'
        },
        {
            'encounter_id': '{ENCOUNTER_ID}',
            'label_id': '{END_PAGE_LABEL_ID}',
            'service': 'vr',
            'locations': [
                {
                    'page_id': '{PAGE_ID}',
                    'start_idx': 1,
                    'end_idx': 2
                }
            ],
            'deleted': False,
            'is_valid': None,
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
            "reason": ""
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
            "reason": ""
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
    },

    # sample icd report attached to mock batch and first medical record id and first encounter_id
    'sample_icd_report': {
        "batch_id": '{BATCH_ID}',
        "medical_record_id": '{MEDICAL_RECORD_ID}',
        "encounter_id": '{ENCOUNTER_ID}',
        "file_name": "{MEDICAL_RECORD_NAME}",
        "hcc_found": True,
        "hhs_cc": 2,
        "icd_code": "A021",
        "icd_code_page": 1,
        "status": "Complete"
    }
}