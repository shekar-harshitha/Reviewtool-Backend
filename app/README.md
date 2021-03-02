# Workflow MicroService

The Workflow microservice (or WFM) exposes several API endpoints that essentially focus on providing workflow related features for medical records that need to be processed by Medical Coders via the review tool.
While the Review Tool is the primary consumer for WFM, other services such as OCR & NLP also make use of endpoints to save & fetch data.

The WFM is currently the only microservice that accesses the underlying storage layer (MongoDB)

# Deployment
You will need python3.7 to run this Project. Following are the steps which you need to execute for running Workflow MicroService.

- git clone "\<GIT PROJECT URL\>"
- Then change directory and move to \<ProjectDir\>/app folder using cd command. So if your directory name is Workflow_Microservice, you will do
```javascript
cd Workflow_Microservice/app
```
- Here you will run following command to install all the dependencies of this Project.
```javascript
pip3 install -r requirements.txt
```
- Then you need to put local values in Project's [config.py](https://newwaveio.visualstudio.com/iQuartic/_git/Workflow-Microservice?version=GBdevelopment&path=%2Fapp%2Fconfig.py) file in the \<ProjectDir\>/app directory.
- After everything is done, you need to run python3 manage.py run, and this will start the MicroService Flask Server.
- To execute tests, you need to run python3 manage.py test


# Running Locally

### Steps to run locally to run locally:
1) Obtain a .env file with all the needed environmental args to run the project and place under /Workflow-Microservice/app/
2) Run the following in your terminal:
```commandline
cd app
pip install -r requirements.txt
python manage.py run
```
3) In the browser navigate to http://localhost:5000/swagger to see and test the API


# Testing the API 
There are both API and unit tests for this project.<br>

API tests are under the /tests subdirectory within each module. Here we use unittest framework
and requests library to perform end to end request testing and running assertions against the
expected responses. To run API test you can run the following from cmd:
```commandline
cd app
python manage.py apitests
```
Note there are the follow arguments which we could run tests with:
-   file_pattern (-f): specify a specific file pattern for test files to run (defaults to '\*test_\*.py')
-   stop_on_fail (-s): if set test suite execution stops on first failure
-   verbosity (-v): setting verbose level on tests (default is 2)
-   generate_report (-g): if set, generates the unittest framework html report detailing test suite execution results

Unit tests are under the /tests subdirectory within each module. Here we tests service, views, and models
from each module (currently focused on the authentication and v2/**/ modules). Tests are ran using the
unittest framework. To run unit tests execute the following from the CMD:
```commandline
cd app
python manage.py unittests
```
Note there are the follow arguments which we could run tests with:
-   test_module (-t): specify a specific module to run tests against rather than all modules
-   file_pattern (-f): specify a specific file pattern for test files to run (defaults to '\*test_\*.py')
-   stop_on_fail (-s): if set test suite execution stops on first failure
-   verbosity (-v): setting verbose level on tests (default is 2)
-   generate_report (-g): if set, generates the unittest framework html report detailing test suite execution results
-   cover (-c): if set, coverage is recorded while running the tests and reported in the output
-   write_coverage_report (-w): if set, coverage html report is written to test output directory


# MicroService Flask Server Code Structure
 - app
    - <sub_module> - APIs categorized into futher sub-apps/sub-modules
        - tests - contains the test cases
            - unit_tests/
                - test_<sub_module>_service.py - contains the test cases for services
                - test_<sub_module>_models.py - contains the test cases for models
                - test_<sub_module>_views.py - contains the test cases for views
            - api_tests/            
                - test_<module>_api.py - contains api test cases for module
        - constants.py - constants specific to sub-module
        - controller.py - routing
        - models.py - CRUD operations on storage layer (MongoDB)
        - views.py - business logic
        - service.py - business logic
    - .env - local environment file (EXCLUDED FROM .gitignore (DON'T PUSH TO REMOTE)) containing project configs 
    - .coveragerc - python converage configuration file    
    - config.py - all the configuration in the form of stubs based on environment, which would be set by CI/CD pipeline
    - constants.py - constants common to all sub-modules
    - logger.py - logger classes
    - manage.py - set up the flask env/app, set up the prefix routing for the APIs and creates a connection with storage layer
    - requirements.txt - contains the names and versions of all the python packages that are being used in whole code.
    - tests/ - contains common test files and test output(untracked)