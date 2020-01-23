from flask import jsonify
from flask_api import status

import configurations.constants as const
from configurations.models import get_service_configurations
from constants import CONFIGURATION_COLLECTION
from logger import ConfigurationsLogger as logger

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
        config_key = request.args.get(const.KEY)
        if config_key:
            configurations = service_configurations[CONFIGURATION_COLLECTION]
            try:
                config_value = configurations[config_key]
            except Exception as e:
                logger.error(const.ERROR_MESSAGE_KEY + str(e))
                return (
                    jsonify({const.ERROR: const.ERROR_MESSAGE_KEY + str(e)}),
                    status.HTTP_404_NOT_FOUND,
                )
            logger.info('successfully returned config value')
            return (
                jsonify({config_key: config_value}),
                status.HTTP_200_OK,
            )
        else:
            response = [
                {
                    const.KEY_CONFIGURATIONS: service_configurations[
                        CONFIGURATION_COLLECTION
                    ],
                }
            ]
            logger.info('successfully returned service configs')
            return jsonify(response), status.HTTP_200_OK
    else:
        logger.error(const.ERROR_MESSAGE_SERVICE)
        return (
            jsonify({const.ERROR: const.ERROR_MESSAGE_SERVICE + service}),
            status.HTTP_404_NOT_FOUND,
        )
