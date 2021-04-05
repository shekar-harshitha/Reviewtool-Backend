"""
Here we have our End to End and Unit Tests:

- in the root directory of test/ we have the common test helper constant and static test data files
- in addition in the root directory of test/ we have the api_test/ and unit_tests/ dirs
    containing our e2e and unit tests
- api_tests are all stored in flat directory with file name of test_{module name}_api.py
- unit_tests are all stored in a directory tree modeled after the workflow_microservice source code
    NOTE: currently we can't have the same directory name in a root source module the same in
        test or there will be an import error in the test so these root directories under unit_test
        are named {module_name}_test (ie. module source dir -> app/batch/; module test dir -> v2_test/batch/).
            NOTE: this can be solved by refactoring the application to the following structure:
                - manager.py (and other root files
                - workflow_microservice/
                - test/

"""