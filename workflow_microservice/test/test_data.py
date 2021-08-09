# keep unused import/s


sample_test_users = {
    "test_coder":{
         "email":"tester.coder@mailinator.com",
         "audit_frequency":"0%",
         "name":"test coder",
         "role":"RA Code",
         "status":"Active",
         "type":"Reviewer",
         "username":"tester_coder",
    }
}

sample_insert_batch = {
    'plan': 'Commercial',
    'priority': 'High',
    'customer': 'iQuarticQualityAssurance__inserted',
    'provider': 'Customer',
    'year': 2018,
    'type': ''
}

sample_medical_record_insert = {
    'fileName': 'iQuarticQuality__3_2018-01-10_Edited.pdf',
    's3Url': 'sample s3 location',
    'batchId': '{BATCH_ID}',
    'totalPages': 20,
}

sample_ocr_insert = {
    'medicalRecordId':'',
    'content':'TestingInc test post method',
    'html_content':'TestingInc test post method',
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

sample_encounter_label_insert = {
    'labelId':'{Label_ID}',
    'locations':[
        {
            'pageId': '{Page_ID}',
            'startIdx': '23',
            'endIdx': '24',
            'value': 'sample_encounter_label_insert',
            'deleted': False
        }
    ],
    'isValid':'yes',
    'deleted':False
}

sample_encounter_labels_inserts = [
    (
        'VR',
        [
            {
                'labelId':'{Label_ID}',
                'locations':[
                    {
                        'pageId': '{Page_ID}',
                        'startIdx': '3',
                        'endIdx': '4',
                        'value': '',
                        'deleted': False
                    }
                ],
                'isValid':'yes',
                'deleted':False
            }
        ]
    ),
    (
        'ICD',
        [
            {
                'labelId':'{ICD_ID}',
                'locations':[
                    {
                        'pageId': '{Page_ID}',
                        'startIdx': '3',
                        'endIdx': '4',
                        'value': '',
                        'deleted': False
                    }
                ],
                'isValid':'yes',
                'deleted':False
            }
        ]
    )
]


secure_enpoints = [
    ("/auth/get-users",'get', 'coder', False),
    ("/auth/get-users",'get', 'admin', True),
    ("/auth/get-users",'get', None, False),

    ("/auth/get-user/<user_id>",'get', 'coder', False),
    ("/auth/get-user/<user_id>",'get', 'admin', True),
    ("/auth/get-user/<user_id>",'get', None, False),

    ("/auth/add-user",'post', 'coder', False),
    ("/auth/add-user",'post', 'admin', True),
    ("/auth/add-user",'post', None, False),

    ("/auth/edit-user/<user_id>",'put', 'coder', False),
    ("/auth/edit-user/<user_id>",'put', 'admin', True),
    ("/auth/edit-user/<user_id>",'put', None, False),

    ("/auth/remove-user/<user_id>",'put', 'coder', False),
    ("/auth/remove-user/<user_id>",'put', 'admin', True),
    ("/auth/remove-user/<user_id>",'put', None, False),

    ("/auth/change-password",'put', 'coder', True),
    ("/auth/change-password",'put', 'admin', True),
    ("/auth/change-password",'put', None, False),
]

