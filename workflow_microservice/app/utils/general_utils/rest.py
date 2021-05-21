from collections import Generator
from bson import json_util
from flask import Response, stream_with_context


def generator_response(releases: Generator):
    """Streams large responses from generator in json format
        creates (and expects) a list of objects

    Args:
        releases: a mongodb generator of list of objects

    Returns:
        HTTP streamed response of JSON list of objects
    """
    def wrapper():
        try:
            prev_release = next(releases)  # get first result
        except StopIteration:
            # StopIteration here means the length was zero, so yield a valid releases doc and stop
            yield '[]'
            raise StopIteration
        # We have some releases. First, yield the opening json
        yield '['
        # Iterate over the releases
        for release in releases:
            yield transform(prev_release, 'ds-data-transform') + ', '
            prev_release = release
        # Now yield the last iteration without comma but with the closing brackets
        yield transform(prev_release, 'ds-data-transform') + ']'
    return Response(stream_with_context(wrapper()), mimetype='application/json')


def transform(val, transform_type):
    """Transforms input into output using a specified transformation

    Args:
        val: the input value we want to transform
        transform_type: the transform type we want to apply

    Returns:
        the result of the transform type to the input value
    """
    if transform_type == 'ds-data-transform':
        val['recordName'] = val.get('recordName').rsplit('.', 1)[0]
        return json_util.dumps(val)
