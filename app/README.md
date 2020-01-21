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
- Then you need to copy your local config.py file and replace it with the Project's config.py file in the \<ProjectDir\>/app directory.
- [Your local config.py will look like this.](https://newwaveio.visualstudio.com/iQuartic/_git/Workflow-Microservice?version=GBdevelopment&path=%2Fapp%2Fconfig.py)
- After everything is done, you need to run python3 manage.py run, and this will start the MicroService Flask Server.
- To execute tests, you need to run python3 manage.py test

# MicroService Flask Server Code Structure
 - app
     - <sub_module> - APIs categorized into futher sub-apps/sub-modules
         - tests - contains the test cases
             - test_<sub_module>_constants.py - constants related to test
             - test_<sub_module>_data.py - helping methods to execute tests
             - test_<sub_module>.py - contains the test cases
         - constants.py - constants specific to sub-module
         - controller.py - routing
         - models.py - CRUD operations on storage layer (MongoDB)
         - views.py - business logic
     - config.py - all the configuration in the form of stubs based on environment, which would be set by CI/CD pipeline
     - constants.py - constants common to all sub-modules
     - logger.py - logger classes
     - manage.py - set up the flask env/app, set up the prefix routing for the APIs and creates a connection with storage layer
     - requirements.txt - contains the names and versions of all the python packages that are being used in whole code.