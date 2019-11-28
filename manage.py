import logging
import os
import unittest

import logging as log
import logging.handlers as handlers
from datetime import datetime

from flask import Flask, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_script import Manager
from pymongo import MongoClient
from flask_api import status

import constants as const
from config import config_by_env


def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object(config_by_env[config_name])
    mongo_client = MongoClient(
        app.config.get(const.MONGO_IP), app.config.get(const.MONGO_PORT)
    )
    logging.basicConfig(filename=app.config.get(const.LOG_FILE_NAME), level=logging.DEBUG,
                        format=app.config.get(const.LOG_FORMAT))
    logger = logging.getLogger(__name__)
    return app, mongo_client, logger


app, mongo,logger = create_app(os.environ.get(const.ENV))

# Initialize Database
db = mongo[app.config.get(const.MONGO_DB)]

# Initialize JWT Manager
app.config["JWT_SECRET_KEY"] = const.SECRET_KEY
jwt = JWTManager(app)

# Initialize Flask Bcrypt
bcrypt = Bcrypt(app)

# Initialize Flask Manager
manager = Manager(app)

app.app_context().push()
current_date = datetime.now().strftime("%m_%d_%Y")
handler = handlers.RotatingFileHandler(f"{const.LOG_FILENAME}_{current_date}.log")
handler.setFormatter(log.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
app.logger.handlers = [handler]


@jwt.invalid_token_loader
def my_invalid_token_callback(invalid_token) -> (str, int):
    """
    :param invalid_token:

    This functions overrides the default behavior of JWT and returns user friendly response against
    an invalid token.

    :return json_response, status:
    """

    app.logger.error(
        f"Workflow - Authentication - Invalid Token provided by user."
        f" Please check your token and try again."
    )
    return jsonify(const.INVALID_TOKEN), status.HTTP_401_UNAUTHORIZED


@jwt.expired_token_loader
def expired_token_callback(expired_token: str) -> (str, int):
    """
       :param expired_token:

       This functions overrides the default behavior of JWT and returns user friendly response against
       an expired token.

       :return json_response, status:
    """
    app.logger.error(
        f"Workflow - Authentication - Token has expired for user with id {expired_token['identity']}. "
        f"Please re login and get a new token..."
    )
    return jsonify(const.TOKEN_EXPIRED), status.HTTP_401_UNAUTHORIZED


@manager.command
def run():
    """
    Main Function that starts the Flask App.
    """
    app.run(
        debug=app.config.get(const.DEBUG),
        host=app.config.get(const.HOST_IP),
        port=app.config.get(const.HOST_PORT),
    )


@manager.command
def test():
    """
    Runs all test Cases with this manager command
    """
    tests = unittest.TestLoader().discover("tests", pattern="test*.py")
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    if result.wasSuccessful():
        return 0
    return 1


if __name__ == "__main__":
    """
    Register all the Apps Routes and Run Flask Manager against provided parameters.
    """
    from authentication import controller as authentication_contoller
    from login_configurations import controller as login_configuration_controller
    from configurations import controller as configuration_controller

    # Initialize Routes
    app.register_blueprint(authentication_contoller.auth, url_prefix="/auth")
    app.register_blueprint(login_configuration_controller.auth, url_prefix="/user-config")
    app.register_blueprint(configuration_controller.config, url_prefix="/config")

    manager.run()
