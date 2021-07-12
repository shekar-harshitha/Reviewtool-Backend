pipeline {
    agent any
    environment { 
        ECR_REPO    = "${env.ENV}-${env.TEAM}-workflow-microservice"
        IMAGE_TAG   = "master-${env.BUILD_NUMBER}"
    }
    
    stages { 

        // stage('Clone') {
        //     steps {
        //         git branch: 'master',
        //           credentialsId: '7bdf7414-065b-483c-9335-fb1d60981f65',
        //           url: 'https://newwaveio.visualstudio.com/iQuartic/_git/Workflow-Microservice'
        //     }
        // }

        stage('Setup parameters') {
            steps {
                script {
                    properties([
                        parameters([
                            string(
                                name: 'BRANCH',
                                description: 'Specify the branch you would like to build from (default is "main")',
                                defaultValue: 'main'
                            ),
                            booleanParam(
                                name: 'RUN_UNIT_TESTS',
                                description: 'Choosing whether we would like to run Unit Tests or not',
                                defaultValue: false
                            ),
                            booleanParam(
                                name: 'RUN_API_TESTS',
                                description: 'Choosing whether we would like to run API Tests or not',
                                defaultValue: false
                            ),
                            booleanParam(
                                name: 'SCAN_CODE',
                                description: 'Choosing whether we would like to use SonarScanner or not',
                                defaultValue: false
                            )
                        ])
                    ])
                }
            }
        }

        stage('Configuration') {
            environment {
                SFTP_BUCKET_NAME        = "${env.ENV}-${env.TEAM}-${env.TF_SFTP_BUCKET}"
                KINESIS_STREAM_NAME     = "${env.ENV}-${env.TEAM}-${env.TF_KINESIS_DATA_STREAM_STATUS}"
                MICROSERVICE_PORT_MONGODB      = "27017"
                APP_WORKFLOW_MAIL_PORT         = "587"
                MICROSERVICE_PORT_REVIEW_TOOL  = "80"
            }

            steps {
            	echo "Creating .env file with Jenkins environment variables"
                sh "echo 'APP_WORKFLOW_SECRET_KEY=$APP_WORKFLOW_SECRET_KEY' > workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_RESET_PASSWORD_KEY=$APP_WORKFLOW_RESET_PASSWORD_KEY' >> workflow_microservice/.env"
                sh "echo 'MICROSERVICE_PORT_MONGODB=$MICROSERVICE_PORT_MONGODB' >> workflow_microservice/.env"
                sh "echo 'APP_MONGODB_DB_NAME=$APP_MONGODB_DB_NAME' >> workflow_microservice/.env"
                // sh "echo 'WORKFLOW_REVIEWTOOL_DB_NAME=$WORKFLOW_REVIEWTOOL_DB_NAME' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_HOST_PORT=$APP_WORKFLOW_HOST_PORT' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_TOKEN_EXPIRY_TIME=$APP_WORKFLOW_TOKEN_EXPIRY_TIME' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_REFRESH_TOKEN_EXPIRY_TIME=$APP_WORKFLOW_REFRESH_TOKEN_EXPIRY_TIME' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_SERVER=$APP_WORKFLOW_MAIL_SERVER' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_PORT=$APP_WORKFLOW_MAIL_PORT' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_USE_TLS=$APP_WORKFLOW_MAIL_USE_TLS' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_USE_SSL=$APP_WORKFLOW_MAIL_USE_SSL' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_USERNAME=$APP_WORKFLOW_MAIL_USERNAME' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_SENDER=$APP_WORKFLOW_MAIL_SENDER' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_MAIL_PASSWORD=$APP_WORKFLOW_MAIL_PASSWORD' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_CLOUD_PLATFORM=$APP_WORKFLOW_CLOUD_PLATFORM' >> workflow_microservice/.env"
                sh "echo 'APP_AWS_ACCESS_KEY=$APP_AWS_ACCESS_KEY' >> workflow_microservice/.env"
                sh "echo 'APP_AWS_SECRET_KEY=$APP_AWS_SECRET_KEY' >> workflow_microservice/.env"
                sh "echo 'APP_AWS_ENVIRONMENT_BUCKET=$APP_AWS_ENVIRONMENT_BUCKET' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION=$APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION' >> workflow_microservice/.env"
                sh "echo 'APP_WORKFLOW_LOG_LEVEL=$APP_WORKFLOW_LOG_LEVEL' >> workflow_microservice/.env"
                sh "echo 'TF_API_GATEWAY_URL_WORKFLOW=$TF_API_GATEWAY_URL_WORKFLOW' >> workflow_microservice/.env"
                sh "echo 'MICROSERVICE_HOSTNAME_MONGODB=$MICROSERVICE_HOSTNAME_MONGODB' >> workflow_microservice/.env"
                sh "echo 'MICROSERVICE_HOSTNAME_REVIEW_TOOL=$MICROSERVICE_HOSTNAME_REVIEW_TOOL' >> workflow_microservice/.env"
                sh "echo 'MICROSERVICE_PORT_REVIEW_TOOL=$MICROSERVICE_PORT_REVIEW_TOOL' >> workflow_microservice/.env"
                sh "echo 'ENV=$ENV' >> workflow_microservice/.env"
                sh "echo 'SFTP_BUCKET_NAME=$SFTP_BUCKET_NAME' >> workflow_microservice/.env"
                sh "echo 'TF_API_GATEWAY_URL_KINESIS=$TF_API_GATEWAY_URL_KINESIS' >> workflow_microservice/.env"
                sh "echo 'KINESIS_STREAM_NAME=$KINESIS_STREAM_NAME' >> workflow_microservice/.env"
                sh "echo 'AWS_ENVIRONMENT_BUCKET=$APP_AWS_ENVIRONMENT_BUCKET' >> workflow_microservice/.env"
                sh "echo 'EASYOCR_INSTANCE_API_KEY=$EASYOCR_INSTANCE_API_KEY' >> workflow_microservice/.env"
                sh "echo 'ACTIVATE_LEGACY_RULES=$ACTIVATE_LEGACY_RULES' >> workflow_microservice/.env"
                sh "echo 'ACTIVATE_ICD_MODEL=$ACTIVATE_ICD_MODEL' >> workflow_microservice/.env"
                sh "echo 'MONGO_INITDB_ROOT_USER=$MONGO_INITDB_ROOT_USER' >> workflow_microservice/.env"
                sh "cat workflow_microservice/.env"
            }
        }

        stage('Build') {
            steps {
                echo "Building Docker"
                sh 'ECR=$(aws ecr get-login --no-include-email --region $AWS_REGION) && $ECR'
                sh 'docker build -t $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:$IMAGE_TAG .'
                sh 'docker push $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:$IMAGE_TAG'
            }
        }

        stage('Tests') {
            steps {
                script {
                    if (params.RUN_UNIT_TESTS || params.RUN_API_TESTS) {
                        // container cleanup
                        sh 'docker stop workflow_microservice_tests || true && docker rm workflow_microservice_tests || true'
                        // create container
                        sh 'mkdir -p ${WORKSPACE}/output/ && chmod -R 777 ${WORKSPACE}/output/ || true'
                        sh '''DOCKER_IMAGE_ID=$(docker images --filter=reference=$AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:$IMAGE_TAG --format "{{.ID}}")\
                            && docker run -d \
                            --name workflow_microservice_tests \
                            -v ${WORKSPACE}/output/:/usr/src/workflow_microservice/test/output/ \
                            -e MICROSERVICE_HOSTNAME_MONGODB="$MICROSERVICE_HOSTNAME_MONGODB_TEST" \
                            -e EXECUTING_UNIT_TESTS="True" \
                            ${DOCKER_IMAGE_ID}'''
                        sh 'docker exec workflow_microservice_tests pip3 install -r requirements_test.txt'
                        // execute tests
                        if(params.RUN_UNIT_TESTS){
                            sh 'echo "Running Unit test..."'
                            sh 'echo "Running Unit Tests command"'
                            sh 'docker exec workflow_microservice_tests coverage run manage.py test -t="unit_tests"'
                            sh 'docker exec workflow_microservice_tests coverage report'
                            sh 'docker exec workflow_microservice_tests coverage xml'
                            sh "sed 's@/usr/src/@./@g' ${WORKSPACE}/output/unit_tests_with_coverage_report.xml > ${WORKSPACE}/workflow_microservice/coverage_report.xml"
                        }
                        if(params.RUN_API_TESTS){
                            sh 'echo "Waiting ten seconds for API to start up..."'
                            sh 'sleep 10'
                            sh 'echo "Running API Tests command"'
                            sh 'docker exec workflow_microservice_tests python manage.py test -t="api_tests"'
                        }
                        // container cleanup
                        sh 'docker stop workflow_microservice_tests || true && docker rm workflow_microservice_tests || true'
                    }
                }
            }
        }

        stage('Code Quality Check via SonarQube') {
            steps {
                script {
                    if (params.SCAN_CODE) {
                        def scannerHome = tool 'SonarScanner';
                        withSonarQubeEnv('SonarCloud') {
                            sh """${scannerHome}/bin/sonar-scanner \
                                -Dsonar.host.url=https://sonarcloud.io \
                                -Dsonar.login=8f7ae3861f3b2d17c4ad11dbf1a86149280d354b \
                                -Dsonar.organization=newwaveio \
                                -Dsonar.projectName=iq-workflow \
                                -Dsonar.projectVersion=${env.BUILD_NUMBER} \
                                -Dsonar.projectKey=iq-workflow \
                                -Dsonar.python.coverage.reportPaths=workflow_microservice/coverage_report.xml \
                                -Dsonar.branch.name=${params.BRANCH} \
                                -Dsonar.sources=workflow_microservice/app/ \
                                -Dsonar.coverage.exclusions=./workflow_microservice/*.py,./workflow_microservice/test/**,**/__init__.py,**/controller.py,**/schema.py,**/constants.py \
                                -Dsonar.language=py \
                                -Dsonar.tests=workflow_microservice/test/"""
                        }
                    }
                }
           }
        }

        stage('Deploy k8s') {
            environment { 
                MICROSERVICE_PORT_WORKFLOW     = "5000"
                MICROSERVICE_PORT_WORKFLOW_NLB = "30010"
            }
            steps {
            	echo "Deploying"
                sh "sed -i 's@<ACCOUNT>@$AWS_ACCOUNT@g' devops/k8s/deployment.yaml"
                sh "sed -i 's@<REGION>@$AWS_REGION@g' devops/k8s/deployment.yaml"
                sh "sed -i 's@<REPO>@$ECR_REPO@g' devops/k8s/deployment.yaml"
                sh "sed -i 's@<TAG>@$IMAGE_TAG@g' devops/k8s/deployment.yaml"
                sh "sed -i 's@<MICROSERVICE_PORT_WORKFLOW>@$MICROSERVICE_PORT_WORKFLOW@g' devops/k8s/service.yaml"
                sh "sed -i 's@<MICROSERVICE_PORT_WORKFLOW_NLB>@$MICROSERVICE_PORT_WORKFLOW_NLB@g' devops/k8s/service.yaml"
                sh "kubectl apply -f devops/k8s/ -n $ENV"
                sh "kubectl rollout status deployment/workflow-microservice-deployment -n $ENV"
                sh "sleep 30"
                sh "kubectl rollout status deployment/workflow-microservice-deployment --timeout=30s -n $ENV"
            }
        }

        stage('Update ApiGateway') {
 
            steps {
            	echo "Deploying"
                script {
                    if (env.ENV == 'uat') {
                        echo 'uat'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id bqd0a3sjo5 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-uat.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id bqd0a3sjo5 --stage-name uat"
                    } else if (env.ENV == 'prod') {
                        echo 'prod'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id m8vud5s2t2 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-prod.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id m8vud5s2t2 --stage-name prod"
                    } else if (env.ENV == 'prod1') {
                        echo 'prod1'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id 1wz0q5taj9 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-prod1.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id 1wz0q5taj9 --stage-name prod1"
                    } else if (env.ENV == 'prod2') {
                        echo 'prod2'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id ux9fwel8g9 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-prod2.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id ux9fwel8g9 --stage-name prod2"
                    } else if (env.ENV == 'prod-gpu') {
                        echo 'prod-gpu'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id b63s9k6qth --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-prod-gpu.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id b63s9k6qth --stage-name prod-gpu"
                    } else if (env.ENV == 'dev') {
                        echo 'dev'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id 7m4ve3e5d2 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-dev.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id 7m4ve3e5d2 --stage-name dev"
                   } else if (env.ENV == 'test') {
                        echo 'test'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id ladtoji8oa --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-test.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id ladtoji8oa --stage-name test"
                    } else if (env.ENV == 'sit') {
                        echo 'sit'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id ae7qmjcyii --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-sit.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id ae7qmjcyii --stage-name sit"    
                    } else {
                        echo 'uat not found '
                        exit(1);
                    }
                }
            }
       }
   }
}