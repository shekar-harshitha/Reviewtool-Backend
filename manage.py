import os
import unittest

from flask import Flask
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_script import Manager
from pymongo import MongoClient


import constants as const
from config import config_by_env


def create_app(config_name):
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_by_env[config_name])
    mongo_client = MongoClient(
        app.config.get(const.MONGO_IP), app.config.get(const.MONGO_PORT)
    )
    return app, mongo_client


app, mongo = create_app(os.environ.get(const.ENV))
app.app_context().push()

# Initialize Database
db = mongo[app.config.get(const.MONGO_DB)]

# Initialize Flask Manager
manager = Manager(app)

# Initialize Flask Bcrypt
bcrypt = Bcrypt(app)

# Initialize JWT Manager
app.config["JWT_SECRET_KEY"] = const.SECRET_KEY
app.config["JWT_BLACKLIST_TOKEN_CHECKS"] = ["access"]
jwt = JWTManager(app)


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

    # Initialize Routes
    app.register_blueprint(authentication_contoller.auth, url_prefix="/auth")
    app.register_blueprint(login_configuration_controller.auth)

    manager.run()
