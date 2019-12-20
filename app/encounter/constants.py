# controller
BLUEPRINT_NAME = 'encounter'

# views
REQUEST_BODY_EMPTY = {'message': 'Request body is empty'}
INVALID_PATIENT_OBJECT_ID = {'message': 'Invalid patient object id is provided'}
INVALID_PAGE_OBJECT_ID = {'message': 'Invalid page object id is provided'}
PATIENT_DATA_NOT_EXIST = {'message': 'Patient entry does not exist against '
                                     'provided patient object id '}

PAGE_ENTRY_NOT_EXIST = {'message': 'Page entry does not exist against '
                                   'provided page object id '}
ENCOUNTER_ENTRY_NOT_CREATED = {
    'message': 'Encounter entry is not created'
}
ENCOUNTER_ENTRY_CREATED = {
    'message': 'Encounter entry upserted'
}
INVALID_ENCOUNTER_OBJECT_ID = {'message': 'Invalid encounter object id is '
                                          'provided'}
ENCOUNTER_DATA_NOT_EXIST = {'message': 'Encounter entry does not exist against '
                                       'provided encounter object id '}
ENCOUNTER_END_PAGE_NOT_ADDED = {
    'message': 'Encounter end page entry is not created'
}
ENCOUNTER_END_PAGE_UPDATED = {
    'message': 'Encounter end page entry is updated'
}
DOS_BOUNDARY_ID = 'dosBoundaryId'
START_PAGE_ID = 'startPageId'
PATIENT_MSID = 'patientMSID'
POSITIONS_LIST = 'positions'
SET_FUNCTION = '$set'
ENCOUNTER_ID = 'encounterId'
END_PAGE_ID = 'endPageId'
POSITION_END_PAGE = 'positions.endPageId'

INVALID_OBJECT_ID = 'Invalid object id'
ENTRY_NOT_EXIST = 'Entry does not exist in collection'
ICDS_ID = 'icds._id'
ICDS_DELETED = 'icds.$.deleted'
ENCOUNTER_ID_DELETED = {'Encounter_id':'deleted'}
ENCOUNTER_ID_NOT_EXIST = {'Error':'Encounter_id or Encounter_icd_id does not exist'}
# models
