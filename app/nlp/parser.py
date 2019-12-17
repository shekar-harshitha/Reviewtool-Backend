"""This is a Parser to find ICD codes and Encounter in given text.
"""

import pprint

import re
import xml.etree.ElementTree as ET

import config
import constants as const


def remove_text_tag(str_with_text: str) -> str:
    """[summary]

    Arguments:
        str_with_text {str} -- [description]

    Returns:
        str -- [description]
    """

    xml_str_no_text_tags = re.sub(
        '<text(\s*font_bg=(\'|")(\s*\d{1,3}\s*,){2}\s*\d{1,3}\s*(\'|"))?>',
        '',
        str_with_text
    )
    xml_str_no_text_tags = xml_str_no_text_tags.replace('</text>', '')

    return xml_str_no_text_tags

def parse_xml_codes(xml_str: str) -> dict:
    """[summary]

    Arguments:
        xml_str {str} -- [description]

    Returns:
        dict -- [description]
    """

    # DOS Strings
    re_out = re.search(
        '<' + const.DOS_BOUNDARY + ' id=.*>(.*?)</' + const.DOS_BOUNDARY + '>',
        xml_str,
        re.M | re.S
    )

    # Replacing text tags.
    xml_str_no_text_tags = remove_text_tag(re_out.group())

    # Adding 'root' enclosing tags.
    xml_str_complete = '<document>' + xml_str_no_text_tags + '</document>'

    # Parsing XML.
    tree = ET.fromstring(xml_str_complete)

    codes_dict = {}

    for i in tree.findall(const.DOS_BOUNDARY):
        codes_dict[i.attrib['id']] = []
        for u in i.iter():
            if u.tag in const.CODES:
                codes_dict[i.attrib['id']].append({u.tag: u.attrib['code']})
            if u.tag == const.DOS:
                attribute_dict = u.attrib
                attribute_dict.update(
                    {
                        'date': re.search(
                            '\d{1,2}/\d{1,2}/\d{2,4}',
                            u.text.strip()
                        ).group()
                    }
                )

                codes_dict[i.attrib['id']].append({'dos': attribute_dict})

    return codes_dict


if __name__ == "__main__":
    # Reading the XML content.
    with open('cool.xml', 'r') as f:
        xml_str = f.read()
        output_uno = parse_xml_codes(xml_str)

        pprint.pprint(output_uno)
