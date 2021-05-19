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
            yield json_util.dumps(prev_release) + ', '
            prev_release = release
        # Now yield the last iteration without comma but with the closing brackets
        yield json_util.dumps(prev_release) + ']'
    return Response(stream_with_context(wrapper()), mimetype='application/json')