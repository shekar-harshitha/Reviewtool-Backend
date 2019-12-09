from flask import request, Blueprint
from save_page.views import save_page_data
import constants as const

save_page = Blueprint("save_page", __name__)


@save_page.route("/add-page", methods=[const.PUT])
def add_page():
    """
    This API will save the new page in pateint collection
    :return: JSON
    """
    return save_page_data(request)