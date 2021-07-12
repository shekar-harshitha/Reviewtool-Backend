import unittest
# system under test imports
from unittest.mock import patch, MagicMock

from bson import ObjectId

from app.login_configurations.views import get_users, get_stages, get_user_colors, get_configurations, \
    login_configurations
from config import Config
from test.test_helper import set_logger, random_data_gen

sut_config = Config()


class TestLoginConfigurationsViews(unittest.TestCase):

    log = set_logger("Login Configurations Views Tests")


    @classmethod
    def setUpClass(cls):
        cls.log.info("setting up login configurations views tests")

    @patch('app.login_configurations.views.get_all_users')
    def test_get_users(self, mock_get_all_users):
        # arrange:
        mock_get_all_users_return = [
            {
                '_id': random_data_gen(str),
                'username': random_data_gen(str),
                'name': random_data_gen(str),
                'status': random_data_gen(str)
            },
            {
                '_id': random_data_gen(str),
                'username': random_data_gen(str),
                'name': random_data_gen(str),
                'status': random_data_gen(str)
            },
        ]
        mock_get_all_users.return_value = mock_get_all_users_return
        # act:
        resp = get_users()
        # assert:
        for a in mock_get_all_users_return:
            a['id'] = a['_id']
            a.pop('_id')
        for expected, actual in zip(mock_get_all_users_return, resp):
            self.assertEqual(expected, actual)

    @patch('app.login_configurations.views.get_colors')
    def test_get_user_colors(self, mock_get_colors):
        # arrange:
        user_id = ObjectId()
        mock_get_colors_return = [
            {'_id': random_data_gen(str), 'tag': random_data_gen(str), 'color': random_data_gen(str)},
            {'_id': random_data_gen(str), 'tag': random_data_gen(str), 'color': random_data_gen(str)}
        ]
        mock_get_colors.return_value = mock_get_colors_return
        # act:
        resp = get_user_colors(user_id)
        # assert:
        mock_get_colors.assert_called_once_with({'user_id': user_id})
        for a in mock_get_colors_return:
            a['id'] = a['_id']
            a.pop('_id')
        for expected, actual in zip(mock_get_colors_return, resp):
            self.assertEqual(expected, actual)

    @patch('app.login_configurations.views.get_all_stages')
    def test_get_stages(self, mock_get_all_stages):
        # arrange:
        mock_all_stages_return = [
            {'_id': random_data_gen(str), 'label': random_data_gen(str)},
            {'_id': random_data_gen(str), 'label': random_data_gen(str)}
        ]
        mock_get_all_stages.return_value = mock_all_stages_return
        # act:
        resp = get_stages()
        # assert:
        for a in mock_all_stages_return:
            a['id'] = a['_id']
            a.pop('_id')
        for expected, actual in zip(mock_all_stages_return, resp):
            self.assertEqual(expected, actual)

    @patch('app.login_configurations.views.get_service_configurations')
    def test_get_service_configurations(self, mock_get_service_configurations):
        # arrange:
        service = random_data_gen(str)
        mock_get_service_configurations_return = {'configurations': {'a': 1}}
        mock_get_service_configurations.return_value = mock_get_service_configurations_return
        # act:
        resp = get_configurations(service)
        # assert:
        mock_get_service_configurations.assert_called_once_with({'service': service})
        self.assertListEqual([mock_get_service_configurations_return['configurations']], resp)

    @patch('app.login_configurations.views.get_users')
    @patch('app.login_configurations.views.get_stages')
    @patch('app.login_configurations.views.get_user_colors')
    @patch('app.login_configurations.views.get_all_labels_meta_data')
    @patch('app.login_configurations.views.get_configurations')
    @patch('app.login_configurations.views.get_user')
    def test_login_configurations(
            self,
            mock_get_user,
            mock_get_configurations,
            mock_get_all_labels_meta_data,
            mock_get_user_colors,
            mock_get_stages,
            mock_get_users,
    ):
        # arrange:
        user_id = ObjectId()
        mock_get_user_ret = 'user'
        mock_get_user.return_value = mock_get_user_ret
        mock_get_users_ret = [{'status': 'Active'}]
        mock_get_users.return_value = mock_get_users_ret
        # other configs
        mock_get_configurations_ret = random_data_gen(dict)
        mock_get_configurations.return_value = mock_get_configurations_ret
        mock_get_all_labels_meta_data_ret = random_data_gen(dict)
        mock_get_all_labels_meta_data.return_value = mock_get_all_labels_meta_data_ret
        mock_get_user_colors_ret = random_data_gen(dict)
        mock_get_user_colors.return_value = mock_get_user_colors_ret
        mock_get_stages_ret = random_data_gen(dict)
        mock_get_stages.return_value = mock_get_stages_ret
        # act:
        resp, _ = login_configurations(user_id)
        # assert:
        self.assertDictEqual(
            {
                "vrLabels": mock_get_all_labels_meta_data_ret,
                'Users': mock_get_users_ret,
                'Stages': mock_get_stages_ret,
                'Colors': mock_get_user_colors_ret,
                'Configurations': mock_get_configurations_ret
            },
            resp.json
        )

    @classmethod
    def tearDownClass(cls):
        cls.log.info("tearing down login configurations views tests")



if __name__ == '__main__':
    unittest.main()