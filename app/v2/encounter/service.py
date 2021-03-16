# -*- coding: utf-8 -*-
"""v2.encounter.service.py

This module contains the business logic for encounters.
"""
from dataclasses import dataclass, field, asdict
from typing import List
import datetime
import re

from dateutil import parser

from v2.attestation.service import (
    Attestation,
    generate_attestation,
    update_icd_label_attestation,
    delete_icd_label_attestation,
    add_icd_label_attestation
)
from v2.errors import EntityNotFound
from v2.label.service import (
    generate_label,
    Label,
    get_id_for_label_name, LabelLocation,
)
from v2.label.models import is_valid_label_id, get_id_for_label_by_label_name
from v2.medical_record.service import MedicalRecord, get_medical_record_by_id
from v2.encounter.constants import (
    NOT_FOUND,
    PAGE_NUMBER,
    VALUE, PAGE_ID
)
from v2.encounter import encounter_v2_logger
from v2.encounter.models import (
    add_encounter,
    get_encounter_dao_by_id,
    get_encounter_daos_by_medical_record_id,
    update_encounter_dao
)
from v2 import passthrough


@dataclass
class Position:
    """Encounter Position Object"""
    start_page: Label
    end_page: Label


@dataclass
class Encounter:
    """Encounter Object"""
    _id: str
    medical_record_id: str
    positions: Position
    is_valid: str = field(default=None)
    vr_recognition_labels: List[Label] = field(default_factory=list)
    vr_attestations: List[Attestation] = field(default_factory=list)
    icd_recognition_labels: List[Label] = field(default_factory=list)
    icd_attestations: List[Attestation] = field(default_factory=list)
    confidence_score: float = field(default=0)
    # The below keys are populated when we call the get_current_status method
    state_id: str = field(default=-1)
    assigned_id: str = field(default=-1)
    # The below keys are populated when we call the get_vr_details method
    vr_details: dict = field(default=dict)
    # The below keys are populated when we call the get_vr_report_data method
    vr_report: dict = field(default=dict)

    @property
    def get_position_page_id(self) -> (str, str):
        """Get position for current Encounter.

        Returns:
            (start OCRPage id, end OCRPage id)
        """
        positions = self.positions
        start_page_id = positions.start_page["locations"][0]['page_id']
        end_page_id = positions.end_page['locations'][0]['page_id']

        return start_page_id, end_page_id

    def get_position(self) -> Position:
        """Get position"""
        positions = self.positions

        return positions

    def get_labels(self, is_icd_labels: bool) -> List[Label]:
        """Get Labels

        Args:
            is_icd_labels: Boolean for getting icd labels

        Returns:
            List of Labels
        """
        if is_icd_labels:
            return self.icd_recognition_labels

        return self.vr_recognition_labels

    def get_valid_labels(self, is_icd_labels: bool):
        """Get valid Labels

        Args:
            is_icd_labels: Boolean for getting icd labels

        Returns:
            List of Labels
        """
        labels = self.get_labels(is_icd_labels)

        return list(filter(lambda label:  (not label.deleted and label.is_valid != 'no'), labels))

    def update_is_valid(self, is_valid: str) -> str:
        """Update is valid"""
        self.is_valid = is_valid
        return self.is_valid

    def get_label(self, label_id, is_icd_label: bool = False) -> Label:
        if is_icd_label:
            labels = self.icd_recognition_labels
        else:
            labels = self.vr_recognition_labels

        print('labels:::',labels)

        try:
            requested_label = next(
                label for label in labels
                if not label.deleted and (str(label.label_id) == str(label_id))
            )
        except StopIteration:
            raise EntityNotFound(f'label_id: {label_id} does not exist for encounter: {self._id}')

        return requested_label

    def update_labels(self, labels: List[Label], is_icd_label: bool = False) -> bool:
        """Update Encounters labels"""
        if is_icd_label:
            labels_to_update = self.icd_recognition_labels
        else:
            labels_to_update = self.vr_recognition_labels

        labels_to_update.extend(labels)

        return True

    def update_labels_location(self, locations: LabelLocation, label_id: str, is_icd_label: bool = False) -> bool:
        """Update a single label location on an Encounter"""
        if is_icd_label:
            labels_to_update = self.icd_recognition_labels
        else:
            labels_to_update = self.vr_recognition_labels

        label_to_update = next(
            label_to_update
            for label_to_update
            in labels_to_update
            if label_to_update.label_id == label_id
        )

        if label_to_update:
            # delete all locations
            for location in label_to_update.locations:
                location.deleted = True

            # add new label
            label_to_update.locations.insert(0, locations)
        else:
            EntityNotFound(f'label_id {label_id} does not exit for encounter {self._id}.'
                           f'Nothing to update.')

        return True

    def get_current_status(self):
        """Get Current Status of Encounter"""
        from v2.encounter_status.service import get_encounter_status_by_encounter_id, \
            add_or_update_encounter_status
        from workflow.models import workflow_id_from_workflow_collection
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
        from v2.reporting.service import get_vr_report_entry_by_encounter_id

        self.vr_report = get_vr_report_entry_by_encounter_id(self._id, raise_exception=False)
        return self


def generate_encounter(
    medical_record_id: str,
    positions: dict,
    vr_recognition_labels: List[dict] = None,
    is_valid: str = None,
    vr_attestations: List[dict] = None,
    icd_recognition_labels: List[dict] = None,
    icd_attestations: List[dict] = None,
    _id: str = -1,
    **kwargs
) -> Encounter:
    """Generate Encounter"""
    if not vr_recognition_labels:
        vr_recognition_labels = []

    if not vr_attestations:
        vr_attestations = []

    if not icd_recognition_labels:
        icd_recognition_labels = []

    if not icd_attestations:
        icd_attestations = []

    return Encounter(
        medical_record_id=medical_record_id,
        positions=Position(**positions),
        is_valid=is_valid,
        vr_recognition_labels=[generate_label(**label) for label in vr_recognition_labels],
        vr_attestations=[generate_attestation(**attestation) for attestation in vr_attestations],
        icd_recognition_labels=[generate_label(**label) for label in icd_recognition_labels],
        icd_attestations=[generate_attestation(**attestation) for attestation in icd_attestations],
        _id=_id,
        **kwargs
    )



def create_encounter(
    medical_record_id: str,
    confidence_score: float,
    vr_recognition_labels: List[dict] = list
) -> dict:
    """Create an encounter.

    Create an encounter for a given medical record.

    From vr_recognition_labels provided encounter_start_page and encounter_end_page must be
    present.
    Encounter start and encounter end must be present in any encounter created.
    Encounter Positions encounter_start_page and encounter_end_page must be populated.

    Args:
        medical_record_id: MedicalRecord id
        vr_recognition_labels: list of labels for vr_recognition

    Returns:
        dict - representation of an encounter.

    TODO: 23209 clean up exception handling
    """
    from workflow.models import workflow_id_from_workflow_collection
    from v2.encounter_status.service import add_or_update_encounter_status
    from v2.reporting.service import create_vr_report_entry
    ( workflow_id_from_workflow_collection,
        add_or_update_encounter_status,
        create_vr_report_entry
    ) = passthrough(workflow_id_from_workflow_collection,add_or_update_encounter_status,create_vr_report_entry)

    medical_record = get_medical_record_by_id(medical_record_id)

    validated_labels, encounter_start_page_label, encounter_end_page_label = \
        validate_encounter_label(
            vr_recognition_labels,
            medical_record_id,
            False,
            True
        )

    if not encounter_end_page_label or not encounter_start_page_label:
        encounter_v2_logger.exception(
            "start and end labels must be present in vr_recognition_labels"
        )
        raise Exception("start and end labels must be present in vr_recognition_labels")

    encounter_id = add_encounter(
        medical_record._id,
        confidence_score,
        asdict(encounter_start_page_label),
        asdict(encounter_end_page_label),
        [asdict(label) for label in validated_labels]
    )

    if encounter_id:
        encounter = get_encounter_by_id(encounter_id)
        # set encounter status to New
        workflow_id = workflow_id_from_workflow_collection("New")["_id"]
        encounter_status = add_or_update_encounter_status(workflow_id, encounter_id)
        return asdict(encounter)

    raise Exception(f'Encounter was not added.')


def remove_non_alphabetic_chars_from_string(string_to_parse: str) -> str:
    """Removes non alphabetic chars from a string"""
    regex = re.compile("[^a-zA-Z ]")
    # First parameter is the replacement, second parameter is your input string
    return regex.sub('', string_to_parse)


def string_to_date_parser(string: str) -> str:
    """Removes non alphabetic chars from a string"""
    formatted_string = string
    try:
        formatted_string = datetime.date.strftime(parser.parse(string), "%m/%d/%Y")
    except ValueError as e:
        encounter_v2_logger.exception(f'Unable to parse date {string} due to: {e}')

    return formatted_string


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
    patient_name_data = get_label_data(encounter, "Patient_Name")
    patient_dob_data = get_label_data(encounter, "Patient_DOB")
    patient_provider_name_data = get_label_data(encounter, "Provider_Name")
    patient_provider_credential_data = get_label_data(encounter, "Provider_Credential")
    patient_provider_signature_data = get_label_data(encounter, "Provider_Signature")
    patient_dos_data = get_label_data(encounter, "DOS")
    vr_service_data = {
        "batch_id": medical_record.batch_id,
        "medical_record_id": medical_record._id,
        "file_name": medical_record.medical_record_name,
        "page_count": medical_record.total_pages,
        "patient_name": remove_non_alphabetic_chars_from_string(patient_name_data[VALUE]),
        "patient_name_page": patient_name_data[PAGE_NUMBER],
        "patient_date_of_birth": string_to_date_parser(patient_dob_data[VALUE]),
        "patient_date_of_birth_page": patient_dob_data[PAGE_NUMBER],
        "patient_provider_name":
            remove_non_alphabetic_chars_from_string(patient_provider_name_data[VALUE]),
        "patient_provider_name_page": patient_provider_name_data[PAGE_NUMBER],
        "patient_provider_credential":
            remove_non_alphabetic_chars_from_string(patient_provider_credential_data[VALUE]),
        "patient_provider_credential_page": patient_provider_credential_data[PAGE_NUMBER],
        "patient_provider_signature":
            remove_non_alphabetic_chars_from_string(patient_provider_signature_data[VALUE]),
        "patient_provider_signature_page": patient_provider_signature_data[PAGE_NUMBER],
        "patient_dos": string_to_date_parser(patient_dos_data[VALUE]),
        "patient_dos_page": patient_dos_data[PAGE_NUMBER]
    }
    return vr_service_data


def get_icd_meta_data(encounter: Encounter, medical_record: MedicalRecord) -> List:
    """Get ICD Service meta data from Encounter

    Args:
        encounter: Encounter to extract data from
        medical_record: MedicalRecord  to extract data from

    Returns:
        dict
    """
    from v2.ocr.service import get_ocr_page_number
    from v2.icd_model_mapping.service import get_icd_meta_data_by_id
    (get_ocr_page_number,
     get_icd_meta_data_by_id) = passthrough(get_ocr_page_number, get_icd_meta_data_by_id)

    icd_service_data = []
    icd_labels = encounter.get_valid_labels(is_icd_labels=True)

    for icd_label in icd_labels:
        # TODO select active or highest confidence locations
        current_location = icd_label.locations[0]
        # get ocr page number
        ocr_page_number = get_ocr_page_number(current_location.page_id)
        icd_label_meta_data = get_icd_meta_data_by_id(icd_label.label_id)
        icd_code = icd_label_meta_data.icd_code
        cc = icd_label_meta_data.cc
        hcc_found = True

        data = {
            "batch_id": medical_record.batch_id,
            "medical_record_id": medical_record._id,
            "file_name": medical_record.medical_record_name,
            "icd_code": icd_code,
            "icd_code_page": ocr_page_number,
            "hhs_cc": cc,
            "hcc_found": hcc_found,
        }

        icd_service_data.append(data)

    return icd_service_data


def get_label_data(encounter: Encounter, label_name: str, is_icd_code: bool = False) -> dict:
    """Get Label data from encounter and handle exception.

    Args:
        encounter: Encounter to extract Label data
        label_name: Label data to extract
        is_icd_code: is this an icd code

    Returns:
        dict data for label
    """
    from v2.ocr.service import get_ocr_page_number
    (get_ocr_page_number) = passthrough(get_ocr_page_number)

    label_id = get_id_for_label_name(label_name)
    label_data = {
        PAGE_NUMBER: NOT_FOUND,
        VALUE: NOT_FOUND
    }

    try:
        # Get label and find first valid location
        label_meta_data = encounter.get_label(label_id, is_icd_code)
        location_value = NOT_FOUND
        location_page_id = NOT_FOUND
        location_page = NOT_FOUND

        # If label has no human in the loop action or
        # is valid is `yes` is the only time we populate the label data.
        if (label_meta_data.is_valid != 'no' or
            label_meta_data.is_valid is None or
            label_meta_data.is_valid == 'yes'):
            for location in label_meta_data.locations:
                if location.deleted:
                    continue

                location_value = location.value
                location_page = location.page_id

        # get ocr page number
        if location_page_id:
            location_page = get_ocr_page_number(location_page_id)

        # set value and label meta data
        label_data = {
            **label_data, **asdict(label_meta_data),
            VALUE: location_value,
            PAGE_NUMBER: str(location_page) if str(location_page) else NOT_FOUND
        }
    except EntityNotFound:
        encounter_v2_logger.warning(
            f"Unable to get VR data for label {label_name} on encounter {encounter._id}"
        )

    return label_data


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


def get_encounters_by_medical_record_id(
    medical_record_id: str,
    get_status: bool = False,
    get_details: bool = False,
    get_vr_report_data: bool = False,
    filter_non_valid: bool = False,
    return_raw: bool = False
) -> List[dict or Encounter]:
    """Get Encounters for a given MedicalRecord id.

    Args:
        medical_record_id: MedicalRecord id
        get_status: get encounter status
        get_details: get encounter vr service details
        get_vr_report_data: get vr output report
        filter_non_valid: Remove encounters with False is_valid filed
        return_raw: should return MedicalRecord as raw dict

    Returns:
        list of Encounters belonging to a given MedicalRecord.
    """
    medical_record = get_medical_record_by_id(medical_record_id)

    raw_encounters = get_encounter_daos_by_medical_record_id(medical_record._id)

    encounters = []
    for encounter in raw_encounters:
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

        if return_raw:
            encounters.append(asdict(new_encounter))
        else:
            encounters.append(new_encounter)

    return encounters


def update_encounter_validation(
        encounter_id: str,
        is_valid: str,
        label_id: str = None,
        is_icd_label: bool = False
) -> Encounter:
    """Update is_valid field for the encounter or label of a given Encounter if label_id is present.

    Args:
        encounter_id: Encounter id
        is_valid: value for is_valid
        label_id: default None, id for Label to update
        is_icd_label: defaults False, True when label_id is for ICD labels.

    Returns:
        True if encounter was updated.

    """
    encounter = get_encounter_by_id(encounter_id)
    if label_id:
        encounters_label = encounter.get_label(label_id, is_icd_label)
        encounters_label.update_is_valid(is_valid)
    else:
        encounter.update_is_valid(is_valid)

    encounter_updated = update_encounter(encounter)
    return asdict(encounter_updated)


def update_encounter_labels(
    encounter_id: str,
    service: str,
    labels: list,
) -> Encounter:
    """Update Labels on Encounter.

    Args:
        encounter_id: Encounter id
        service: name of service requesting update
        labels: labels to update on Encounter

    Returns:
        updated encounter id
    """
    is_icd_labels = service == 'ICD'
    encounter = get_encounter_by_id(encounter_id)
    validated_labels, _, _ = validate_encounter_label(
        labels,
        encounter.medical_record_id,
        is_icd_labels,
        False
    )
    validated_label_ids = [label.label_id for label in validated_labels]

    label_not_found = True

    # get encounters current labels
    for encounters_label in encounter.get_labels(is_icd_labels):
        label_id = encounters_label.label_id

        # check if label exist is list of valid
        if str(encounters_label.label_id) in validated_label_ids:

            if encounters_label.is_valid == 'no':
                label_not_found = False
                label_location = list(filter(
                    lambda current_label: str(current_label.label_id) == str(label_id),
                    validated_labels
                ))[0].locations[0]
                encounter.update_labels_location(label_location, label_id, is_icd_labels)
                encounters_label.is_valid = 'yes'
            else:
                raise Exception(f'Label with the id :{label_id} already exist in Encounter with '
                                f'the id:{encounter_id} for {service} service')

    if label_not_found:
        # push all labels directly into encounter collection
        encounter.update_labels(validated_labels, is_icd_labels)

    encounter_updated = update_encounter(encounter)
    return asdict(encounter_updated)


def update_encounter(encounter: Encounter) -> Encounter:
    """Update MedicalRecord

    Returns:
        Updated MedicalRecord
    """
    raw_encounter = asdict(encounter)
    encounter_id = update_encounter_dao(raw_encounter)

    if not encounter_id:
        encounter_v2_logger.info(f"no changes made to Encounter with id {raw_encounter['_id']}")

    return get_encounter_by_id(raw_encounter['_id'])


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
    from v2.ocr.models import is_valid_ocr_page_id, is_page_linked_to_medical_record

    encounter_start_id = None
    encounter_end_id = None
    validated_labels = []
    encounter_start_page_label = None
    encounter_end_page_label = None

    if encounter_boundaries:
        encounter_start_id = get_id_for_label_by_label_name("Encounter_Start")
        encounter_end_id = get_id_for_label_by_label_name("Encounter_End")

    # Validate Label
    for label in labels:
        """TODO: 23209 if a label id shows up twice in this list raise exception"""
        label_id = label["label_id"]

        label_locations = label["locations"]
        if is_icd_labels:
            from v2.icd_model_mapping.service import get_icd_meta_data_by_id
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

        # validate Label Location
        for location in label_locations:
            page_id = location["page_id"]
            valid_page_id = (
                page_id
                if is_valid_ocr_page_id(page_id, raise_exception=True)
                else None
            )
            if not is_page_linked_to_medical_record(valid_page_id, medical_record_id):
                encounter_v2_logger.exception(
                    f'page:{valid_page_id} does not belong to MedicalRecord:'
                    + f'{medical_record_id}'
                )
                raise Exception

        validate_schema = generate_label(
            valid_label_id,
            label_locations,
            deleted=False,
        )

        validated_labels.append(
            validate_schema
        )

        if encounter_boundaries:
            if valid_label_id == encounter_start_id:
                encounter_start_page_label = validate_schema

            if valid_label_id == encounter_end_id:
                encounter_end_page_label = validate_schema

    return validated_labels, encounter_start_page_label, encounter_end_page_label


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
    encounter = get_encounter_by_id(encounter_id)
    vr_label = encounter.get_label(label_id)

    return vr_label


def get_position_by_encounter_id(
    encounter_id: str,
) -> dict:
    """Get Encounter's Position.

    Args:
        encounter_id: Encounter Id

    Returns:
        Position as dict
    """
    encounter = get_encounter_by_id(encounter_id)
    position = encounter.get_position()

    return position


def delete_icd_label_on_encounter(
    encounter_id,
    label_id,
    user_id,
    reason,
    comment,
) -> dict:
    """Delete ICD Label on encounter

    Validate ids [User, ICD_Label, Encounter]

    Args:
        encounter_id: Encounter id
        label_id: ICD label id
        user_id: User id
        reason: user select enum of reasons
        comment: user entered comment

    Returns:
        Encounter
    """
    from authentication.models import is_valid_user_id
    from v2.icd_model_mapping.service import get_icd_meta_data_by_id

    encounter = get_encounter_by_id(encounter_id)

    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    icd_label = get_icd_meta_data_by_id(label_id)
    label_to_delete = encounter.get_label(icd_label._id, is_icd_label=True)

    # create deleted icd attestation
    deleted_icd_label_attestation = delete_icd_label_attestation(
        entity_id=encounter._id,
        user_id=valid_user_id,
        label=label_to_delete,
        reason=reason,
        comment=comment
    )

    # update encounter with soft deleted label
    deleted_label = label_to_delete.update_deleted(True)
    update_encounter(encounter)
    return encounter


def delete_icd_label_location_on_encounter(
    encounter_id: str,
    label_id: str,
    location: dict,
) -> dict:
    """Delete Location on Encounter ICD Label

    Args:
        encounter_id: Encounter id
        label_id: Label id
        location: raw Location dict

    Returns:
        Encounter
    """
    from v2.icd_model_mapping.service import get_icd_meta_data_by_id

    encounter = get_encounter_by_id(encounter_id)

    icd_label = get_icd_meta_data_by_id(label_id)
    label_to_delete = encounter.get_label(icd_label._id, is_icd_label=True)
    for _location in label_to_delete.locations:
        # if location is deleted ignore it
        if _location.deleted:
            continue

        # check if location should be deleted
        if location['value'] == _location.value:
            _location.deleted = True
            break

    update_encounter(encounter)
    return asdict(encounter)


def update_icd_label_on_encounter(
    encounter_id,
    current_label_id,
    user_id,
    label,
) -> dict:
    """Update ICD Code on previous label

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
    from authentication.models import is_valid_user_id

    encounter = get_encounter_by_id(encounter_id)

    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    label_to_delete = encounter.get_label(current_label_id, is_icd_label=True)

    # create deleted icd attestation
    edit_icd_label_attestation = update_icd_label_attestation(
        entity_id=encounter._id,
        user_id=valid_user_id,
        label=label_to_delete,
    )

    # update encounter with soft deleted label
    deleted_label = label_to_delete.update_deleted(True)
    _label = generate_label(**label)
    encounter.update_labels([_label], is_icd_label=True)
    update_encounter(encounter)
    return encounter


def add_icd_label_on_encounter(
    encounter_id,
    user_id,
    label,
) -> dict:
    """Create ICD Code label on Encounter

    1) Create Add ICD Label Attestation
    3) Create a New ICD Label

    Args:
        encounter_id: Encounter Id
        user_id: User id for user making request
        label: label data to add to Encounter.

    Returns:
        Encounter
    """
    from authentication.models import is_valid_user_id

    encounter = get_encounter_by_id(encounter_id)

    valid_user_id = (
        user_id
        if is_valid_user_id(user_id, raise_exception=True)
        else None
    )

    new_label = generate_label(**label)


    # create add icd attestation
    attestation = add_icd_label_attestation(
        entity_id=encounter._id,
        user_id=valid_user_id,
        label=new_label,
    )

    # update encounter with soft deleted label
    encounter.update_labels([new_label], is_icd_label=True)
    update_encounter(encounter)
    return encounter
