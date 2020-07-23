
Update apigateway 
------------------

    aws --profile iq --region us-east-1 apigateway get-deployments --rest-api-id 79jdbw8qq6

    aws --profile iq --region us-east-1 apigateway put-rest-api --rest-api-id 79jdbw8qq6 --mode overwrite --body 'file:///home/me/work-toptal/iquartic/Workflow-Microservice/apigateway/OpenAPI3.json'

    aws --profile iq --region us-east-1 apigateway update-deployment --rest-api-id 79jdbw8qq6 --deployment-id 7ox7ey --patch-operations op='replace',path='/description',value='newDescription'

    aws --profile iq --region us-east-1 apigateway create-deployment --rest-api-id 79jdbw8qq6 --stage-name dev 

Test api 
----------

    TOKEN=$(curl -s -X POST -H 'Accept: application/json' -H 'Content-Type: application/json' -H 'Authorization:Basic b2xpdmVyOm9saXZlcg==' https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/auth/login | jq -r '.token')

    curl -H 'Accept: application/json' -H "Authorization: Bearer ${TOKEN}" https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/encounter/show-pages/5f08a59ca62f8f0cfb99b8dc

    encounter_id
    

    curl -H 'Accept: application/json' -H "Authorization: Bearer ${TOKEN}" https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/patient/get-pdf/5ea88d951e920bf81ee41774

    curl -v -X POST  -H "Authorization: Bearer ${TOKEN}" https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/mapping/add_mapping \
        --form 'files=@/home/me/Desktop/Commercial-Model-Mappings.xlsx' \
        --form 'model_type=Medicare' \
        --form 'year=FY2020' \
        --form 'valid_from=10/01/2020' \
        --form 'valid_until=09/30/2020'
    
    curl -H 'Accept: application/json' -H "Authorization: Bearer ${TOKEN}" https://ejnul6cm5i.execute-api.us-east-1.amazonaws.com/uat4/patient/get-pdf/5ea88d951e920bf81ee41774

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


Dump / Restore
---------------

    uat2$ mongoexport -d iquartic -c patientRecordStatus -o patientRecordStatus.json --jsonArray
    uat2$ kubectl cp  mongo-db-deployment-5bc4b4f4ff-mgh49:/patientRecordStatus.json patietRecordStatus.json -n uat2
    uat2$ aws s3 cp patientRecordStatus.json s3://customer-iquartic/patientRecordStatus.json
    
    uat4$ wget https://customer-iquartic.s3.amazonaws.com/patientRecordStatus.json
    uat4$ kubectl cp patientRecordStatus.json mongo-db-deployment-6dc759d459-dlr5v:/patientRecordStatus.json -n uat4
    uat4$ kubectl exec -it mongo-db-deployment-6dc759d459-dlr5v /bin/bash -n uat4 
    uat4$ mongoimport --collection=patientRecordStatus --db=iquartic --jsonArray --file=patientRecordStatus.json

    uat2$ mongoexport -d iquartic -c pages -o pages.json --jsonArray
    uat2$ kubectl cp  mongo-db-deployment-5bc4b4f4ff-mgh49:/pages.json pages.json -n uat2
    uat2$ aws s3 cp pages.json s3://customer-iquartic/pages.json

    uat4$ wget https://customer-iquartic.s3.amazonaws.com/pages.json
    uat4$ kubectl cp pages.json mongo-db-deployment-6dc759d459-dlr5v:/pages.json -n uat4
    uat4$ kubectl exec -it mongo-db-deployment-6dc759d459-dlr5v /bin/bash -n uat4 
    uat4$ mongoimport --collection=pages --db=iquartic --jsonArray --file=pages.json

Mongo Profiling
-----------

    { "_id" : ObjectId("5e5682a3c09dc1f3ceef0f08") }      
    use iquartic
    db.setProfilingLevel(2)
    db.system.profile.find()


Test s3
--------

    aws configure set default.s3.signature_version v4

    aws s3 cp s3://uat4-iquartic-sftp-s3-bucket/home/5e8a6ddedb1031ac2e224dbd/2020/Allen_H51603302_2018-06-01_2018-06-22.pdf Allen_H51603302_2018-06-01_2018-06-22.pdf