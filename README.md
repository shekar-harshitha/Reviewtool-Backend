
Update apigateway 
------------------

    aws --profile iq --region us-east-1 apigateway get-deployments --rest-api-id 79jdbw8qq6

    aws --profile iq --region us-east-1 apigateway put-rest-api --rest-api-id 79jdbw8qq6 --mode overwrite --body 'file:///home/me/work-toptal/iquartic/Workflow-Microservice/apigateway/OpenAPI3.json'

    aws --profile iq --region us-east-1 apigateway update-deployment --rest-api-id 79jdbw8qq6 --deployment-id 7ox7ey --patch-operations op='replace',path='/description',value='newDescription'

    aws --profile iq --region us-east-1 apigateway create-deployment --rest-api-id 79jdbw8qq6 --stage-name dev 

Test api 
----------

    TOKEN=$(curl -s -X POST -H 'Accept: application/json' -H 'Content-Type: application/json' -H 'Authorization:Basic b2xpdmVyOm9saXZlcg==' https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/auth/login | jq -r '.token')

    curl -H 'Accept: application/json' -H "Authorization: Bearer ${TOKEN}" https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/patient-status/get-chart/5e20781cdae810c4a25325a2


    TOKEN=$(curl -s -X POST -H 'Accept: application/json' -H 'Content-Type: application/json' -H 'Authorization: Basic cGF1bDpwYXVs' https://xf1yjx5jk9.execute-api.us-east-1.amazonaws.com/uat2/auth/login | jq -r '.token')

    curl -H 'Accept: application/json' -H "Authorization: Bearer ${TOKEN}" https://xf1yjx5jk9.execute-api.us-east-1.amazonaws.com/uat2/patient/get-pages/5e20781cdae810c4a25325a2

Update mongo
-------------

    kubectl exec -it mongo-db-deployment-5bc4b4f4ff-mgh49 /bin/bash -n uat2 
    mongo < ./devops/mongodb/user.js
    mongo < ./devops/mongodb/user.js


Import from file 
--------------------

    wget https://customer-iquartic.s3.amazonaws.com/Mongoimport/modelMappings.json
    kubectl cp modelMappings.json mongo-db-deployment-6dc759d459-dlr5v:/modelMappings.json -n uat4
    kubectl cp modelMappings.json mongo-db-deployment-5bc4b4f4ff-mgh49:/modelMappings.json -n uat2

    kubectl exec -it mongo-db-deployment-5bc4b4f4ff-mgh49 /bin/bash -n uat2

    mongoimport --collection=modelMappings --db=iquartic --jsonArray --file=modelMappings.json

Build local 
---------------

    docker build -t app .
    docker run -it app 
