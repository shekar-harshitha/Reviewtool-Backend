import re
import datetime
import sys
from collections import Generator
from parser import ParserError

from bson import json_util
from dateutil import parser
from nameparser import HumanName

from app.utils.general_utils import general_utils_logger


def remove_non_alphabetic_chars_from_string(string_to_parse: str) -> str:
    """Removes non alphabetic chars from a string"""
    regex = re.compile("[^a-zA-Z ]")
    # First parameter is the replacement, second parameter is your input string
    return regex.sub('', string_to_parse)


def human_name_parser(string_to_parse: str) -> str:
    """Parses a human name from a string"""
    if len(string_to_parse) == 0:
        return string_to_parse
    # remove possible middle initials
    string_to_parse = f" {string_to_parse} "
    possible_middle_initials = re.findall(r"[ ,][A-Z]{1}[ ,]", string_to_parse)
    # remove middle initials
    for mi in possible_middle_initials:
        if mi.count(',') > 1:
            replace_val = ', '
        else:
            replace_val = ' '
        string_to_parse = string_to_parse.replace(mi,replace_val)
    # using name parser library
    hn = HumanName(string_to_parse)
    # if found middle initial above put back in
    if len(possible_middle_initials) > 0:
        hn.middle = re.compile("[^A-Z]").sub('', possible_middle_initials[0])
    # create name string from library object
    full_name = ''
    if hn.first != '':
        full_name += f"{hn.first} "
    if hn.middle != '':
        full_name += f"{hn.middle} "
    if hn.last != '':
        full_name += f"{hn.last} "
    if len(full_name) > 1 and full_name[-1] == ' ':
        full_name = full_name[0:-1]
    # remove any non alphabetic chars
    full_name = re.compile("[^a-zA-Z ]").sub('', full_name)
    return full_name


def string_to_date_parser(string: str, date_format: str = "%m/%d/%Y") -> str:
    """Removes non alphabetic chars from a string"""
    formatted_string = string
    try:
        # parsing string for edge cases:
        formatted_string = space_commas(formatted_string)
        # date utils parser
        formatted_string = datetime.date.strftime(parser.parse(formatted_string), date_format)
    except (ValueError, TypeError) as e:
        pass
        # general_utils_logger.exception(f'Unable to parse date {string} due to: {e}')
    except ParserError as e:
        # general_utils_logger.info(f'Unable to parse date {string} due to: {e}')
        pass
    return formatted_string


def space_commas(text):
    """adds space after commas if not there"""
    spaced_text = ''
    for i in range(len(text)):
        if 0 < i < (len(text) + 1) and text[i - 1] == ',' and not(text[i].isspace()):
            spaced_text += ' '
        spaced_text += text[i]
    return spaced_text


def snake_to_camel(_str):
    """snake_case to camelCase"""
    parts = iter(_str.split("_"))
    return next(parts) + "".join(i.title() for i in parts)


def camel_to_snake(name: str):
    """
    camelCase to snake_case

    source: https://stackoverflow.com/a/1176023/7591001
    """
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()


def parse_int_for_sorting(value: any) -> int:
    """Parse int for sorting. Defaults to max Int size"""
    output = sys.maxsize
    try:
        output = int(value)
    except Exception:
        pass
    return output


def generator_to_string(gen_obj: Generator, transform_type: str = 'basic'):
    try:
        prev_release = next(gen_obj)  # get first result
    except StopIteration:
        # StopIteration here means the length was zero, so yield a valid releases doc and stop
        yield '[]'
        raise StopIteration
    # We have some releases. First, yield the opening json
    yield '['
    # Iterate over the releases
    for release in gen_obj:
        yield generator_to_string_transform(prev_release, transform_type) + ', '
        prev_release = release
    # Now yield the last iteration without comma but with the closing brackets
    yield generator_to_string_transform(prev_release, transform_type) + ']'


def generator_to_string_transform(val, transform_type):
    """Transforms input into output using a specified transformation

    Args:
        val: the input value we want to transform
        transform_type: the transform type we want to apply

    Returns:
        the result of the transform type to the input value
    """
    if transform_type == 'basic':
        return json_util.dumps(val)
    if transform_type == 'ds-data-transform':
        val['recordName'] = val.get('recordName').rsplit('.', 1)[0]
        return json_util.dumps(val)
