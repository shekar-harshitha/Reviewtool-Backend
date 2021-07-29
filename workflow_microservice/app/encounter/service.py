# -*- coding: utf-8 -*-
"""app.encounter.service.py

This module contains the business logic for encounters.
"""
import sys
from dataclasses import dataclass, field, asdict
from typing import List
from marshmallow import ValidationError
from logger import BaseLogger
from app.authentication.models import get_user_v2
from app.errors import EntityNotFound
from app.label.service import (
    generate_label,
    Label,
    get_id_for_label_name,
)
from app.label.models import is_valid_label_id, get_id_for_label_by_label_name
from app.medical_record.service import MedicalRecord, get_medical_record_by_id
from app.encounter.constants import (
    PAGE_NUMBER,
    VALUE,
)
from app.encounter.models import (
    add_encounter,
    get_encounter_dao_by_id,
    get_encounter_daos_by_medical_record_id,
    update_encounter_dao
)
from app.label_position.service import (
    get_label_positions, map_label_position_to_label,
    generate_label_position, add_label_position, update_label_position, get_label_position,
    map_label_to_label_position, get_labels_positions_boundary
)
from app.label_position import constants as lp_const
from app import passthrough
from app.service import service_wrapper
from app.utils.general_utils.general_utils import human_name_parser, string_to_date_parser, \
    remove_non_alphabetic_chars_from_string

logger = BaseLogger('Encounter Service')


@dataclass
class Encounter:
    """Encounter Object"""
    _id: str
    medical_record_id: str
    is_valid: str = field(default=None)
    confidence_score: float = field(default=0)
    # The below keys are populated when we call the get_current_status method
    state_id: str = field(default=-1)
    assigned_id: str = field(default=-1)
    # The below keys are populated when we call the get_vr_details method
    vr_details: dict = field(default=dict)
    # The below keys are populated when we call the get_vr_report_data method
    vr_report: dict = field(default=dict)


    def get_current_status(self):
        """Get Current Status of Encounter"""
        from app.encounter_status.service import get_encounter_status_by_encounter_id, \
            add_or_update_encounter_status
        from app.workflow.models import workflow_id_from_workflow_collection
        current_encounter_status = get_encounter_status_by_encounter_id(
            self._id,
            raise_exception=False
        )

        # hack to check if encounter has status if it does not create it.
        if current_encounter_status is None:
            new_workflow_id = workflow_id_from_workflow_collection("New")["_id"]
            # hack for old data if this method fails retry.
            workflow_status = add_or_update_encounter_status(new_workflow_id, self._id)
            assert (str(workflow_status["state_history"][0]["state"]) == str(new_workflow_id))
            workflow_id = new_workflow_id
        else:
            workflow_id = current_encounter_status.get_current_state().state

        self.state_id = workflow_id
        return self

    def get_vr_details(self):
        """Get encounter VR details Current Status of Encounter"""
        medical_record = get_medical_record_by_id(self.medical_record_id)
        self.vr_details = get_vr_meta_data(self, medical_record)
        return self

    def get_vr_report_data(self):
        """Get encounter VR Report details Current Status of Encounter"""
        from app.reporting.service import get_vr_report_entry_by_encounter_id

        self.vr_report = get_vr_report_entry_by_encounter_id(self._id, raise_exception=False)
        return self


def generate_encounter(
    medical_record_id: str,
    is_valid: str = None,
    _id: str = -1,
    **kwargs
) -> Encounter:
    """Generate Encounter"""
    return Encounter(
        medical_record_id=medical_record_id,
        is_valid=is_valid,
        _id=_id,
        **kwargs
    )


def conditionally_insert_created_by(label_positions: List[dict] or dict, user_id: str) -> List[dict] or dict:
    """If user_id is passed check if labels have a created by field
    and add field from username if they don't

    Args:
        label_positions: the labels to insert the username into
        user_id: the user id to get the created_by field from

    Returns:
        labels with possibly the created by field inserted in
    """
    if user_id:
        username = get_user_v2(user_id)['username']
        if type(label_positions) == list:
            for label in label_positions:
                for location in label['locations']:
                    if not location.get('created_by'):
                        location['created_by'] = username
        else:
            for location in label_positions['locations']:
                if not location.get('created_by'):
                    location['created_by'] = username
    return label_positions


@service_wrapper(logger=logger, msg='Create Encounter', details=['medical_record_id', 'confidence_score', 'user_id'])
def create_encounter(
    medical_record_id: str,
    confidence_score: float,
    label_positions: List[dict] = list,
    user_id: str = None,
) -> dict:
    """Create an encounter.

    Create an encounter for a given medical record.

    From labels_positions provided encounter_start_page and encounter_end_page must be
    present.
    Encounter start and encounter end must be present in any encounter created.
    Encounter Positions encounter_start_page and encounter_end_page must be populated.

    Args:
        medical_record_id: MedicalRecord id
        confidence_score: confidence_score
        label_positions: label_positions
        user_id: user id string

    Returns:
        dict - representation of an encounter.

    TODO: 23209 clean up exception handling
    """
    from app.workflow.models import workflow_id_from_workflow_collection
    from app.encounter_status.service import add_or_update_encounter_status
    from app.reporting.service import create_vr_report_entry
    from app.label_position.service import save_create_encounter_label_locations
    ( workflow_id_from_workflow_collection,
        add_or_update_encounter_status,
        create_vr_report_entry,
        save_create_encounter_label_locations
    ) = passthrough(workflow_id_from_workflow_collection,add_or_update_encounter_status,create_vr_report_entry, save_create_encounter_label_locations)

    medical_record = get_medical_record_by_id(medical_record_id)

    label_positions = conditionally_insert_created_by(label_positions, user_id)

    # remove label_name and update label_id from vr_recognition_labels
    for vr_label in label_positions:
        if "label_name" in vr_label:
            vr_label["label_id"] = get_id_for_label_by_label_name(vr_label["label_name"])
            del vr_label["label_name"]
        elif "label_id" not in vr_label:
            raise ValidationError("All label locations require a label_name or a label_id key")

    # validating encounter label positions
    validated_labels, encounter_start_page_label, encounter_end_page_label = (
        validate_encounter_label(
            label_positions,
            medical_record_id,
            False,
            True
        ))

    # raise exception if there is no start of end page lable for new encounter
    if not encounter_end_page_label or not encounter_start_page_label:
        logger.exception(
            "start and end labels must be present in vr_recognition_labels"
        )
        raise Exception("start and end labels must be present in vr_recognition_labels")

    # creating encounter document in DB
    encounter_id = add_encounter(
        medical_record._id,
        confidence_score
    )

    # add label positions position docs for this encounter
    save_create_encounter_label_locations(
        medical_record._id,
        encounter_id,
        encounter_start_page_label,
        encounter_end_page_label,
        validated_labels,
    )

    # creating initial encounter_status doc for this encounter
    if encounter_id:
        encounter = get_encounter_by_id(encounter_id)
        # set encounter status to New
        workflow_id = workflow_id_from_workflow_collection("New")["_id"]
        encounter_status = add_or_update_encounter_status(workflow_id, encounter_id)
        return asdict(encounter)

    raise Exception(f'Encounter was not added.')


@service_wrapper(logger=logger, msg='Get VR Metadata', details=['encounter._id', 'medical_record._id'])
def get_vr_meta_data(encounter: Encounter, medical_record: MedicalRecord) -> dict:
    """get VR Service meta data from Encounter collection with formatted values

    batch_id: Batch Id
    medical_record_id: MedicalRecord Id
    file_name: MR pdf name
    page_count: MR page count
    patient_name: patient's name
    patient_name_page: page number patient's name was identified on
    patient_date_of_birth: patient's date of birth
    patient_date_of_birth_page: page number patient's date of birth was identified on
    patient_provider_name: patient's provider name
    patient_provider_name_page: page number patient's provider name was identified on
    patient_provider_credential: patient's provider credential
    patient_provider_credential_page: page number patient's provider credential was identified on
    patient_provider_signature: patient's provider signature
    patient_provider_signature_page: page number patient's provider signature was identified on
    patient_dos: encounter dos
    patient_dos_page: str = encounter start page number

    Args:
        encounter: Encounter to extract data from
        medical_record: MedicalRecord to extract data from

    Returns:
        dict representation of above fields
    """
    patient_name_data = get_label_position_data(encounter._id, "Patient_Name")
    patient_dob_data =  get_label_position_data(encounter._id, "Patient_DOB")
    patient_provider_name_data =  get_label_position_data(encounter._id, "Provider_Name")
    patient_provider_credential_data =  get_label_position_data(encounter._id, "Provider_Credential")
    patient_provider_signature_data =  get_label_position_data(encounter._id, "Provider_Signature")
    patient_dos_data =  get_label_position_data(encounter._id, "DOS")
    vr_service_data = {
        "batch_id": medical_record.batch_id,
        "medical_record_id": medical_record._id,
        "file_name": medical_record.file_name,
        "page_count": medical_record.total_pages,
        "patient_name": human_name_parser(patient_name_data[VALUE]),
        "patient_name_page": patient_name_data[PAGE_NUMBER],
        "patient_date_of_birth": string_to_date_parser(patient_dob_data[VALUE]),
        "patient_date_of_birth_page": patient_dob_data[PAGE_NUMBER],
        "patient_provider_name":
            human_name_parser(patient_provider_name_data[VALUE]),
        "patient_provider_name_page": patient_provider_name_data[PAGE_NUMBER],
        "patient_provider_credential":
            remove_non_alphabetic_chars_from_string(patient_provider_credential_data[VALUE]),
        "patient_provider_credential_page": patient_provider_credential_data[PAGE_NUMBER],
        "patient_provider_signature":
            "N" if patient_provider_signature_data[VALUE] == lp_const.NOT_FOUND else "Y",
        "patient_provider_signature_page": patient_provider_signature_data[PAGE_NUMBER],
        "patient_dos": string_to_date_parser(patient_dos_data[VALUE]),
        "patient_dos_page": patient_dos_data[PAGE_NUMBER]
    }
    return vr_service_data


@service_wrapper(logger=logger, msg='Get ICD Metadata', details=['encounter._id', 'medical_record._id'])
def get_icd_meta_data(encounter: Encounter, medical_record: MedicalRecord) -> List:
    """Get ICD Service meta data from Encounter

    Args:
        encounter: Encounter to extract data from
        medical_record: MedicalRecord  to extract data from

    Returns:
        dict
    """
    from app.ocr.service import get_ocr_page_number
    from app.icd_model_mapping.service import get_icd_meta_data_by_id
    (get_ocr_page_number,
     get_icd_meta_data_by_id) = passthrough(get_ocr_page_number, get_icd_meta_data_by_id)

    icd_service_data = []
    icd_labels = get_label_positions(
        encounter_id=encounter._id,
        service=lp_const.ICD_SERVICE,
        is_valid='yes',
        deleted=False
    )

    for icd_label in icd_labels:
        # TODO select active or highest confidence locations
        current_location = icd_label.locations[0]
        # get ocr page number
        ocr_page_number = get_ocr_page_number(current_location.page_id)+1
        icd_label_meta_data = get_icd_meta_data_by_id(icd_label.label_id)
        icd_code = icd_label_meta_data.icd_code
        plan = icd_label_meta_data.plan
        cc = icd_label_meta_data.cc
        v21 = icd_label_meta_data.v21
        v22 = icd_label_meta_data.v22
        v23 = icd_label_meta_data.v23
        v24 = icd_label_meta_data.v24
        v05 = icd_label_meta_data.v05
        hcc_found = True

        data = {
            "batch_id": medical_record.batch_id,
            "medical_record_id": medical_record._id,
            "file_name": medical_record.file_name,
            "icd_code": icd_code,
            "icd_code_page": ocr_page_number,
            "plan": plan,
            "hhs_cc": cc,
            "hcc_v21": v21,
            "hcc_v22": v22,
            "hcc_v23": v23,
            "hcc_v24": v24,
            "hcc_v05": v05,
            "hcc_found": hcc_found
        }

        icd_service_data.append(data)

    return icd_service_data


@service_wrapper(logger=logger, msg='Get Label Position Data', details=['encounter_id', 'label_name'])
def get_label_position_data(encounter_id: str, label_name: str) -> dict or None:
    """
    Get Label data from encounter and handle exception.
    Args:
        encounter_id: Encounter to extract Label data
        label_name: Label data to extract
        is_icd_code: is this an icd code
    Returns:
        dict data for label
    """
    from app.ocr.service import get_ocr_page_number
    (get_ocr_page_number) = passthrough(get_ocr_page_number)

    label_position_data = {
        lp_const.PAGE_NUMBER: lp_const.NOT_FOUND,
        lp_const.VALUE: lp_const.NOT_FOUND
    }
    location_object_value = location_value = location_page_id = location_page = lp_const.NOT_FOUND
    try:
        # db calls
        label_id = get_id_for_label_name(label_name)
        label_meta_data = get_label_position(encounter_id=encounter_id, label_id=label_id, deleted=False)
        # Get label and find first valid location
        # If label has no human in the loop action or
        # is valid is `yes` is the only time we populate the label data.
        if label_meta_data.is_valid != 'no':
            for location in label_meta_data.locations:
                # if location is not deleted grab location value and page id
                if not location.deleted:
                    location_object_value = location
                    location_value = location.value
                    location_page_id = location.page_id
                    break
        # get ocr page number
        if location_page_id:
            location_page = get_ocr_page_number(location_page_id)
        # set value and label meta data
        label_position_data = {
            **label_position_data,
            **asdict(label_meta_data),
            'valid_location': location_object_value,
            lp_const.VALUE: location_value,
            lp_const.PAGE_NUMBER: str(location_page) if str(location_page) else lp_const.NOT_FOUND
        }
    except EntityNotFound:
        logger.warning(f"Unable to get VR data", details={'label_name': label_name, 'encounter_id': encounter_id})

    return label_position_data


@service_wrapper(logger=logger, msg='Get Encounter By Id', details=['_id'])
def get_encounter_by_id(
    _id: str,
    return_raw: bool = False,
    get_status: bool = False,
    get_vr_details: bool = False
) -> Encounter or dict:
    """Get encounter by id.

    Args:
        _id: Encounter id
        return_raw: return as dict
        get_status: get status of encounter
        get_vr_details: get vr details from vr data store

    Returns:
        Encounter
    """
    encounter_raw = get_encounter_dao_by_id(_id)
    if not encounter_raw:
        raise EntityNotFound(f"Encounter id: {_id} does not exist")

    encounter = generate_encounter(**encounter_raw)

    if get_status:
        encounter.get_current_status()

    if get_vr_details:
        encounter.get_vr_details()

    if return_raw:
        return asdict(encounter)

    return encounter


@service_wrapper(logger=logger, msg='Get Encounters By Medical Record Id', details=['medical_record_id'])
def get_encounters_by_medical_record_id(
    medical_record_id: str,
    get_status: bool = False,
    get_details: bool = False,
    get_vr_report_data: bool = False,
    filter_non_valid: bool = False,
    sort_by_location: bool = False,
    return_raw: bool = False
) -> List[dict or Encounter]:
    """Get Encounters for a given MedicalRecord id.

    Sort encounters by encounter start page number and location.

    Args:
        medical_record_id: MedicalRecord id
        get_status: get encounter status
        get_details: get encounter vr service details
        get_vr_report_data: get vr output report
        filter_non_valid: Remove encounters with False is_valid filed
        sort_by_location: sort encounter by location
        return_raw: should return MedicalRecord as raw dict

    Returns:
        list of Encounters belonging to a given MedicalRecord.
    """
    medical_record = get_medical_record_by_id(medical_record_id)

    raw_encounters = get_encounter_daos_by_medical_record_id(medical_record._id)
    encounter_label_meta_data_by_id = {}
    encounters = []
    for encounter in raw_encounters:
        # get all label meta data
        new_encounter = generate_encounter(**encounter)

        if filter_non_valid:
            if new_encounter.is_valid == 'no':
                continue

        if get_status:
            new_encounter.get_current_status()

        if get_details:
            new_encounter.get_vr_details()

        if get_vr_report_data:
            new_encounter.get_vr_report_data()

        # find encounter boundaries locations for all encounters.
        if sort_by_location:
            encounter_id = new_encounter._id
            encounter_label_meta_data_by_id[encounter_id] = {
                "start": get_label_position_data(
                    encounter_id=encounter_id, label_name="Encounter_Start"),
                "end": get_label_position_data(
                    encounter_id=encounter_id, label_name="Encounter_End"),
            }

        encounters.append(new_encounter)

    if sort_by_location:
        def get_value_from_encounter_label_meta_data_by_id(
                value: str,
                local_encounter_id: str,
                local_encounter_label_meta_data_by_id: dict
        ):
            """Get value from label meta data

            Args:
                value: value user is looking for
                local_encounter_id: encounter id to get value from
                local_encounter_label_meta_data_by_id: label Meta Data by encounter id

            Returns:
                value
            """
            encounter_boundaries = local_encounter_label_meta_data_by_id[local_encounter_id]
            encounter_start_boundaries = encounter_boundaries["start"]
            if value == "page_number":
                # get page number encounter ends on
                value = encounter_start_boundaries["page_number"]
                return int(value or sys.maxsize)
            if value == "encounter_start":
                # get end idx for encounter start
                valid_location = encounter_start_boundaries["valid_location"]
                return int(valid_location.end_idx if valid_location else sys.maxsize)

        # sort encounter based on page number and nested location
        encounters = sorted(
            encounters,
            key=lambda r: (
                get_value_from_encounter_label_meta_data_by_id("page_number", r._id, encounter_label_meta_data_by_id),
                get_value_from_encounter_label_meta_data_by_id("encounter_start", r._id, encounter_label_meta_data_by_id)
            )
        )

    if return_raw:
        return [asdict(encounter) for encounter in encounters]

    return encounters


@service_wrapper(logger=logger, msg='Get Encounter Validation', details=['encounter_id', 'is_valid', 'label_id'])
def update_encounter_validation(
        encounter_id: str,
        is_valid: str,
        label_id: str = None
) -> bool:
    """Update is_valid field for the encounter or label of a given Encounter if label_id is present.

    Args:
        encounter_id: Encounter id
        is_valid: value for is_valid
        label_id: default None, id for Label to update

    Returns:
        True if encounter or label was updated was updated.

    """
    encounter = get_encounter_by_id(encounter_id)
    if label_id:
        encounters_label = get_label_position(encounter_id=encounter_id,label_id=label_id)
        encounters_label.is_valid = is_valid
        # view next location
        # delete all
        update_label_position(encounters_label)
    else:
        encounter.is_valid = is_valid
        update_encounter(encounter)
        # get boundary label positions and update the is  valid field to {is_valid}
        boundaries = get_labels_positions_boundary(encounter_id=encounter._id)
        boundaries.start_page.is_valid = is_valid
        boundaries.end_page.is_valid = is_valid
        update_label_position(boundaries.start_page)
        update_label_position(boundaries.end_page)

    return True


@service_wrapper(logger=logger, msg='Update Encounter Labels', details=['encounter_id', 'service'])
def update_encounter_labels(
    encounter_id: str,
    service: str,
    labels: list,
    user_id: str = None,
    prevent_duplicates: bool = False,
) -> str:
    """Update Labels for Encounter.

    Args:
        encounter_id: Encounter id
        service: name of service requesting update
        labels: labels to update for Encounter
        user_id: user_id to conditionally generate created_by field from
        prevent_duplicates: will throw if a new label is added where an existing valid label already exists

    Returns:
        List of upserted label ids for encounter
    """
    service = service.lower()
    is_icd_labels = service == lp_const.ICD_SERVICE
    encounter = get_encounter_by_id(encounter_id)

    labels = conditionally_insert_created_by(labels, user_id)

    # remove label_name and update label_id from vr_recognition_labels
    if not is_icd_labels:
        for vr_label in labels:
            if "label_name" in vr_label:
                vr_label["label_id"] = get_id_for_label_by_label_name(vr_label["label_name"])
                del vr_label["label_name"]
            elif "label_id" not in vr_label:
                raise ValidationError("All label locations require a label_name or a label_id key")

    # should only update non boundary labels
    validated_labels, _, _ = validate_encounter_label(
        labels,
        encounter.medical_record_id,
        is_icd_labels,
        False
    )

    # map from labels to label_positions
    new_labels = [
        map_label_to_label_position(
            label,
            medical_record_id=encounter.medical_record_id,
            encounter_id=encounter_id,
            service=service
        )
        for label in validated_labels]

    # get list of current labels for this encounter
    current_labels = get_label_positions(
        encounter_id=encounter_id,
        service=service
    )
    current_label_ids = [label.label_id for label in current_labels]

    # return list of labels upserted
    upserted_labels = []
    # loop through labels to see if they already exist for encounter
    for new_label in new_labels:
        new_label_id = new_label.label_id
        # check if encounter already has this label by label id
        # updating existing label_position to prepend the first location of the new label_position
        # if there is a already a label_position with this new label_id
        if new_label_id in current_label_ids:
            current_label = next(filter(lambda c: c.label_id == new_label_id, current_labels))
            # if there is already a valid label position for an existing label, throw if preventing duplicates
            if (not (current_label.is_valid == 'no')) and prevent_duplicates:
                error_msg = 'Label Already Exists for Encounter'
                logger.error(
                    error_msg,
                    details={'label_id': new_label_id, 'encounter_id': encounter_id, 'service': service}
                )
                raise ValidationError(error_msg)
            else:
                new_label_location = new_label.locations[0]
                current_label.locations.insert(0, new_label_location)
                current_label.deleted = False
                if user_id:
                    current_label.is_valid = 'yes'
                update_label_position(label_position=current_label)
                upserted_labels.append(current_label)
        # if new label does not already exist we will add a new one here
        else:
            add_label_position(label_position=new_label)
            upserted_labels.append(new_label)

    # return list of upserted label IDs for encounter
    return encounter_id


@service_wrapper(logger=logger, msg='Update Encounter', details=['encounter._id'])
def update_encounter(encounter: Encounter) -> Encounter:
    """Update MedicalRecord

    Returns:
        Updated MedicalRecord
    """
    raw_encounter = asdict(encounter)
    encounter_id = update_encounter_dao(raw_encounter)

    if not encounter_id:
        logger.info(f"No changes made to Encounter with id {raw_encounter['_id']}")

    return get_encounter_by_id(raw_encounter['_id'])


@service_wrapper(
    logger=logger,
    msg='Validate Encounter Labels',
    details=['medical_record_id', 'is_icd_labels', 'encounter_boundaries']
)
def validate_encounter_label(
    labels: list,
    medical_record_id: str,
    is_icd_labels: bool,
    encounter_boundaries: bool = True
) -> (List[Label], str, str):
    """Validate Labels for an Encounter

    Args:
        labels: list of raw Labels to Validate
        medical_record_id: Medical Record id for Encounter
        is_icd_labels: Validation for ICD labels
        encounter_boundaries: default True Should encounter boundaries be present

    Returns:
        (List of Validated Labels, Encounter Start Label, Encounter End Label)
    """
    from app.ocr.models import is_valid_ocr_page_id, is_page_linked_to_medical_record

    encounter_start_id = None
    encounter_end_id = None
    validated_labels = []
    encounter_start_page_label = None
    encounter_end_page_label = None
    label_ids_found = set()

    if encounter_boundaries:
        encounter_start_id = get_id_for_label_by_label_name("Encounter_Start")
        encounter_end_id = get_id_for_label_by_label_name("Encounter_End")

    # Validate Label
    for label in labels:
        """TODO: 23209 if a label id shows up twice in this list raise exception"""
        label_id = label["label_id"]

        label_locations = label["locations"]
        # validate label id
        if is_icd_labels:
            from app.icd_model_mapping.service import get_icd_meta_data_by_id
            valid_label_id = (
                label_id
                if get_icd_meta_data_by_id(label_id)
                else None
            )
        else:
            valid_label_id = (
                label_id
                if is_valid_label_id(label_id, raise_exception=True)
                else None
            )

        if label_id not in label_ids_found:
            label_ids_found.add(label_id)
        else:
            logger.warning(f'Label {label_id} Already Exists; Add the location to the existing label position.')
            continue

        # validate Label Location
        for location in label_locations:
            page_id = location["page_id"]
            valid_page_id = (
                page_id
                if is_valid_ocr_page_id(page_id, raise_exception=True)
                else None
            )
            if not is_page_linked_to_medical_record(valid_page_id, medical_record_id):
                msg = 'OCR Page Does not Belong to a Medical Record'
                logger.error(
                    msg,
                    details={'page_id': valid_page_id, 'medical_record_id': medical_record_id},
                    exc_info=False
                )
                raise ValidationError(msg)

        validate_schema = generate_label(
            valid_label_id,
            label_locations,
            deleted=False,
        )

        if encounter_boundaries:
            if valid_label_id == encounter_start_id:
                encounter_start_page_label = validate_schema
            elif valid_label_id == encounter_end_id:
                encounter_end_page_label = validate_schema
            else:
                validated_labels.append(
                    validate_schema
                )
        else:
            validated_labels.append(
                validate_schema
            )

    if encounter_boundaries:
        if not encounter_start_page_label or not encounter_end_page_label:
            raise ValidationError("all encounters require an encounter start and end")

    return validated_labels, encounter_start_page_label, encounter_end_page_label


@service_wrapper(logger=logger, msg='Get Label Data By Encounter Id', details=['encounter_id', 'label_id'])
def get_label_data_by_encounter_id(
    encounter_id,
    label_id,
) -> dict:
    """Get Encounters label data.

    Args:
        encounter_id: Encounter Id
        label_id: VR LabelMetaData id

    Returns:
        Location as dict
    """
    vr_label = get_label_position(encounter_id=encounter_id,label_id=label_id)
    return asdict(map_label_position_to_label(vr_label))


@service_wrapper(
    logger=logger,
    msg='Delete ICD Label on Encounter',
    details=['encounter_id', 'label_id', 'user_id', 'reason', 'comment']
)
def delete_icd_label_on_encounter(
    encounter_id,
    label_id,
    user_id,
    reason,
    comment,
):
    """(DEPRECATED)Delete ICD Label Position
    Validate IDs [User, ICD_Label, Encounter]

    Args:
        encounter_id: Encounter id
        label_id: ICD label id
        user_id: User id
        reason: user select enum of reasons
        comment: user entered comment

    Returns:
        whether deleted successfully
    """
    from app.authentication.models import is_valid_user_id
    from app.icd_model_mapping.service import get_icd_meta_data_by_id
    from app.attestation.service import delete_icd_label_attestation

    # validate user_id, icd_label, and label in encounter
    is_valid_user_id(user_id, raise_exception=True)
    get_icd_meta_data_by_id(label_id)
    label_position_to_delete = get_label_position(
        encounter_id=encounter_id,
        label_id=label_id,
        deleted=False,
        raise_exception=True
    )

    # create deleted icd attestation
    delete_icd_label_attestation(
        entity_id=encounter_id,
        user_id=user_id,
        label=map_label_position_to_label(label_position_to_delete),
        reason=reason,
        comment=comment
    )
    # update label position with soft deleted label
    label_position_to_delete.deleted = True
    update_label_position(label_position_to_delete)


def delete_icd_label_location_on_encounter(
    encounter_id: str,
    label_id: str,
    location: dict,
):
    """(DEPRECATED)
    Delete Location on Encounter ICD Label
    Args:
        encounter_id: Encounter id
        label_id: Label id
        location: raw Location dict
    """
    label_to_delete = get_label_position(
        encounter_id=encounter_id,
        label_id=label_id,
        service=lp_const.ICD_SERVICE,
        raise_exception=True
    )

    for _location in label_to_delete.locations:
        # if location is deleted ignore it
        if _location.deleted:
            continue

        # check if location should be deleted
        if location['value'] == _location.value:
            _location.deleted = True
            break

    # update label position against DB
    update_label_position(label_to_delete)


@service_wrapper(
    logger=logger,
    msg='Update ICD Label on Encounter',
    details=['encounter_id', 'current_label_id', 'user_id']
)
def update_icd_label_on_encounter(
    encounter_id: str,
    current_label_id: str,
    user_id: str,
    label: dict,
) -> dict or None:
    """(DEPRECATED)Update ICD Code on previous label

    1) Create Edit ICD Label Attestation
    2) Soft Delete previous Label
    3) Create a New ICD Label

    Args:
        encounter_id: Encounter Id
        current_label_id: Label Id we will replace on Encounter
        user_id: User id for user making request
        label: label data to update previous one.

    Returns:
        Encounter
    """
    from app.attestation.service import update_icd_label_attestation
    from app.authentication.models import is_valid_user_id

    encounter = get_encounter_by_id(encounter_id)

    is_valid_user_id(user_id, raise_exception=True)
    label_position_to_delete = get_label_position(
        encounter_id=encounter_id,
        label_id=current_label_id,
        service=lp_const.ICD_SERVICE,
        raise_exception=True
    )

    # create deleted icd attestation
    update_icd_label_attestation(
        entity_id=encounter_id,
        user_id=user_id,
        label=map_label_position_to_label(label_position_to_delete)
    )

    # update encounter with soft deleted label
    label_position_to_delete.deleted = True
    update_label_position(label_position_to_delete)

    label = conditionally_insert_created_by(label, user_id)

    # create new label for this encounter
    new_label_position = generate_label_position(
        **label,
        medical_record_id=encounter.medical_record_id,
        encounter_id=encounter_id,
        boundary=None,
        service=lp_const.ICD_SERVICE
    )
    add_label_position(new_label_position)


@service_wrapper(
    logger=logger,
    msg='Add ICD Label on Encounter',
    details=['encounter_id', 'user_id']
)
def add_icd_label_on_encounter(
    encounter_id: str,
    user_id: str,
    label: dict,
) -> dict or None:
    """(DEPRECATED)Create ICD Code label on Encounter

    1) Create Add ICD Label Attestation
    2) Create a New ICD Label

    Args:
        encounter_id: Encounter Id
        user_id: User id for user making request
        label_position: label_position data to add for Encounter.
    """
    from app.authentication.models import is_valid_user_id
    from app.attestation.service import add_icd_label_attestation

    encounter = get_encounter_by_id(encounter_id)

    is_valid_user_id(user_id, raise_exception=True)

    label = conditionally_insert_created_by(label, user_id)

    new_label_position = generate_label_position(
        **label,
        medical_record_id=encounter.medical_record_id,
        encounter_id=encounter_id,
        boundary=None,
        service=lp_const.ICD_SERVICE
    )

    # create add icd attestation
    add_icd_label_attestation(
        entity_id=encounter_id,
        user_id=user_id,
        label=map_label_position_to_label(new_label_position),
    )

    # add new label position
    add_label_position(new_label_position)