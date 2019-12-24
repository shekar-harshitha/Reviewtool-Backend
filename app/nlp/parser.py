"""
This is a Parser to find ICD codes and Encounter in given text.
"""
import re
import xml.etree.ElementTree as ET

import nlp.constants as app_constants


def remove_text_tag(str_with_text: str) -> str:
    """
    [summary]

    :param str_with_text: [description]
    :type str_with_text: str
    :return: [description]
    :rtype: str
    """

    xml_str_no_text_tags = re.sub(
        app_constants.TEXT_TAG_REGEX,
        app_constants.EMPTY_STRING,
        str_with_text
    )

    return xml_str_no_text_tags


def parse_codes(tree) -> dict:
    """
    [summary]

    :param tree: [description]
    :type tree: [type]
    :return: [description]
    :rtype: dict
    """
    dos_boundaries_dict = {}

    # Finding DOS Boundaries.
    for dos_boundary in tree.iter(app_constants.DOS_BOUNDARY_TAG):
        dos_boundary_dict = {}
        dos_boundary_id = dos_boundary.attrib[
            app_constants.DOS_BOUNDARY_ID_ATTRIB
        ]

        # Looking for interesting children of DOS Boundary.
        for child in dos_boundary.iter():

            # DOS Boundary children that exist in codes list e.g. ICD Code.
            if child.tag == app_constants.CODE_TAG:
                dos_boundary_dict[app_constants.CODE_TAG] = child.attrib
                dos_boundaries_dict[app_constants.TEXT] = child.text

            # DOS Boundary that matches specified DOS tag.
            if child.tag == app_constants.DOS_TAG:
                dos_text = re.search(
                    app_constants.DATE_REGEX,
                    child.text.strip()
                ).group()

                dos_boundary_dict[app_constants.DOS_TAG] = dos_text

        dos_boundaries_dict[dos_boundary_id] = dos_boundary_dict

    return dos_boundaries_dict


def parse_name_dob(tree) -> dict:
    """
    [summary]

    :param tree: [description]
    :type tree: [type]
    :return: [description]
    :rtype: dict
    """
    patient_info_dict = {}

    # Finding out patient name (assuming first instance of patient name is
    # the correct one)
    for dos_boundary in tree.iter(app_constants.DOS_BOUNDARY_TAG):
        patient_info_dict[app_constants.DOS_BOUNDARY_TAG] = dos_boundary \
            .attrib['id']

        for patient_name_tags in dos_boundary.iter(app_constants
                                                   .PATIENT_NAME_TAG):
            patient_name = patient_name_tags.text
            patient_info_dict[app_constants.PATIENT_NAME_TAG] = patient_name
            break

        # Finding out patient dob (assuming first instance of patient name is
        # the correct one)
        for dob_tags in dos_boundary.iter(app_constants.DOS_TAG):
            dob_text = re.search(
                app_constants.DATE_REGEX,
                dob_tags.text.strip()
            ).group()
            patient_info_dict[app_constants.DOB_TAG] = dob_text
            break
        break

    return patient_info_dict


def parse_xml_codes(xml_str: str) -> tuple:
    """
    [summary]

    :param xml_str: [description]
    :type xml_str: str
    :return: [description]
    :rtype: tuple
    """

    # Replacing text tags.
    xml_str_no_text_tags = remove_text_tag(xml_str)

    # Adding 'document' enclosing tags.
    xml_str_complete = app_constants.DOCUMENT_TAG + \
        xml_str_no_text_tags + \
        app_constants.DOCUMENT_CLOSE_TAG

    # Parsing XML.
    tree = ET.fromstring(xml_str_complete)

    dos_boundary_dict = parse_codes(tree)
    patient_info_dict = parse_name_dob(tree)

    return dos_boundary_dict, patient_info_dict
