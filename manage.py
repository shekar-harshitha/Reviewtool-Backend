import os
import unittest

from flask import Flask
from flask_bcrypt import Bcrypt
from flask_script import Manager
from pymongo import MongoClient

import constants as const
from config import config_by_env


def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object(config_by_env[config_name])
    mongo_client = MongoClient(app.config.get(const.MONGO_IP), app.config.get(const.MONGO_PORT))
    return app, mongo_client


app, mongo = create_app('dev')

db = mongo[app.config.get(const.MONGO_DB)]
app.app_context().push()
manager = Manager(app)
bcrypt = Bcrypt(app)


@manager.command
def run():
    app.run(debug=app.config.get(const.DEBUG), host=app.config.get(const.HOST_IP), port=app.config.get(const.HOST_PORT))


@manager.command
def test():
    """Runs the unit tests."""
    tests = unittest.TestLoader().discover('tests', pattern='test*.py')
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    if result.wasSuccessful():
        return 0
    return 1


if __name__ == '__main__':
    from authentication.controller import *
    from login_configurations.controller import *
    manager.run()
