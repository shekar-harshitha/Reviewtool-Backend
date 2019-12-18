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
DOS_BOUNDARY_ID = 'dosBoundaryId'
START_PAGE_ID = 'startPageId'
PATIENT_MSID = 'patientObjectId'
POSITIONS_LIST = 'positions'
SET_FUNCTION = '$set'
ENCOUNTER_ID = 'encounterId'
# models
