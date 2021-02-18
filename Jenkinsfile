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
                sh "echo APP_WORKFLOW_SECRET_KEY=\"${env.APP_WORKFLOW_SECRET_KEY}\"" > "app/.env"
                sh "echo APP_WORKFLOW_RESET_PASSWORD_KEY=\"${env.APP_WORKFLOW_RESET_PASSWORD_KEY}\"" >> "app/.env"
                sh "echo MICROSERVICE_PORT_MONGODB=\"${env.MICROSERVICE_PORT_MONGODB}\"" >> "app/.env"
                echo "APP_MONGODB_DB_NAME=\"${env.APP_MONGODB_DB_NAME}\"" >> "app/.env"
                // sh "echo WORKFLOW_REVIEWTOOL_DB_NAME=\"${env.WORKFLOW_REVIEWTOOL_DB_NAME}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_HOST_PORT=\"${env.APP_WORKFLOW_HOST_PORT}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_TOKEN_EXPIRY_TIME=\"${env.APP_WORKFLOW_TOKEN_EXPIRY_TIME}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_SERVER=\"${env.APP_WORKFLOW_MAIL_SERVER}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_PORT=\"${env.APP_WORKFLOW_MAIL_PORT}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_USE_TLS=\"${env.APP_WORKFLOW_MAIL_USE_TLS}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_USE_SSL=\"${env.APP_WORKFLOW_MAIL_USE_SSL}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_USERNAME=\"${env.APP_WORKFLOW_MAIL_USERNAME}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_SENDER=\"${env.APP_WORKFLOW_MAIL_SENDER}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_MAIL_PASSWORD=\"${env.APP_WORKFLOW_MAIL_PASSWORD}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_CLOUD_PLATFORM=\"${env.APP_WORKFLOW_CLOUD_PLATFORM}\"" >> "app/.env"
                sh "echo APP_AWS_ACCESS_KEY=\"${env.APP_AWS_ACCESS_KEY}\"" >> "app/.env"
                sh "echo APP_AWS_SECRET_KEY=\"${env.APP_AWS_SECRET_KEY}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION=\"${env.APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION}\"" >> "app/.env"
                sh "echo APP_WORKFLOW_LOG_LEVEL=\"${env.APP_WORKFLOW_LOG_LEVEL}\"" >> "app/.env"
                sh "echo TF_API_GATEWAY_URL_WORKFLOW=\"${env.TF_API_GATEWAY_URL_WORKFLOW}\"" >> "app/.env"
                sh "echo MICROSERVICE_HOSTNAME_MONGODB=\"${env.MICROSERVICE_HOSTNAME_MONGODB}\"" >> "app/.env"
                sh "echo MICROSERVICE_HOSTNAME_REVIEW_TOOL=\"${env.MICROSERVICE_HOSTNAME_REVIEW_TOOL}\"" >> "app/.env"
                sh "echo MICROSERVICE_PORT_REVIEW_TOOL=\"${env.MICROSERVICE_PORT_REVIEW_TOOL}\"" >> "app/.env"
                sh "echo ENV=\"${env.ENV}\"" >> "app/.env"
                sh "echo SFTP_BUCKET_NAME=\"${env.SFTP_BUCKET_NAME}\"" >> "app/.env"
                sh "echo TF_API_GATEWAY_URL_KINESIS=\"${env.TF_API_GATEWAY_URL_KINESIS}\"" >> "app/.env"
                sh "echo KINESIS_STREAM_NAME=\"${env.KINESIS_STREAM_NAME}\"" >> "app/.env"
                sh "cat app/.env"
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
                    } else if (env.ENV == 'uat4') {
                        echo 'uat4'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id ejnul6cm5i --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-uat4.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id ejnul6cm5i --stage-name uat4"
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
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id 4u1f8frb6e --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-sit.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id 4u1f8frb6e --stage-name sit"    
                    } else {
                        echo 'uat not found '
                        exit(1);
                    }
                }
            }
       }
   }
}