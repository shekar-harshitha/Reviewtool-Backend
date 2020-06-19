BATCH_NAME = "batch_name"
BATCH_ID = "batchID"
STATUS = "status"
RECEIVED = "received_at"
TOTAL_CHARTS = "total_charts"
TOTAL_PAGES = "total_pages"
TYPE = "type"
PRIORITY = "priority"
BATCHES_DB = "batches"
MONGO_ID = "_id"
NUMBER_PAGES = "numberOfPages"
PATIENTS = "patients"
PDFPAGES = "pdfPages"
RECORDCONTENT = "recordContent"
EDITHISTORY = "editHistory"
<<<<<<< HEAD
TIMESTAMP = "timeStamp"
=======
TIMESTAMP = "timeStamp" 
>>>>>>> dd30d40aa2347e0182a813c1d01fa87a3bcb4bc6
CREATED_DATE = "created_date"

LOOKUP = "$lookup"
UNWIND = "$unwind"
ADDFIELDS = "$addFields"
SIZE = "$size"
SUM = "$sum"
PROJECT = "$project"
SORT = "$sort"
GROUP = "$group"
FIRST = "$first"
LOCAL_FIELD = "localField"
FOREIGN_FIELD = "foreignField"
MAX = "$max"
MATCH = "$match"

PATIENTS = "patients"
PATIENT_OBJECT_ID = "patientObjectId"
CHARTS = "charts"

CREATE_BATCH_WHITELIST = [STATUS, RECEIVED, TOTAL_CHARTS, TOTAL_PAGES, TYPE, PRIORITY]
CREATE_BATCH_MANDATORY_LIST = [STATUS, TOTAL_CHARTS, TOTAL_PAGES, TYPE, PRIORITY]
EDIT_BATCH_WHITELIST = [STATUS, TYPE, PRIORITY]
CUSTOMER_ID_NOT_FOUND = " customer id not found "
INVALID_CUSTOMER_OBJECT_ID = " invalid customer object id "
TYPE_LIST = ["HCC", "RxHCC", "Commercial", "-"]
PRIORITY_LIST = ["High", "Medium", "Low", "-"]
STATUS_LIST = ["Not Started", "In Progress", "Complete"]
CHART_NOT_FOUND = "chart not found"

BATCH_ID_NOT_FOUND = "Batch ID is not found in the collection"

NO_REQUIRED_FIELD = "Required Value missed"