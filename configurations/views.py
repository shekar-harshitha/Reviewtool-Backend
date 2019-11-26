from flask import jsonify
from flask_api import status

import configurations.constants as const
from configurations.models import get_service_configurations


def get_configurations_view(request, service):
    """
    This function returns all the configurations of a given service or a specifically requested configuration value
    of a service
    :param request: the request object
    :param service: the name of the service
    :return: json response,status
    """
    service_configurations = get_service_configurations(service)

    if service_configurations:
        config_key = request.args.get("key")
        if config_key:
            configurations = service_configurations[const.CONFIGURATION_COLLECTION]
            try:
                config_value = configurations[config_key]
            except Exception as e:
                return (
                    jsonify({"Error": const.ERROR_MESSAGE_KEY + str(e)}),
                    status.HTTP_404_NOT_FOUND,
                )
            return (
                jsonify({config_key: config_value, "message": const.SUCCESS_MESSAGE}),
                status.HTTP_200_OK,
            )
        else:
            response = [
                {
                    "configurations": service_configurations[
                        const.CONFIGURATION_COLLECTION
                    ],
                    "message": const.SUCCESS_MESSAGE,
                }
            ]
            return jsonify(response), status.HTTP_200_OK
    else:
        return (
            jsonify({"error": const.ERROR_MESSAGE_SERVICE + service}),
            status.HTTP_404_NOT_FOUND,
        )
