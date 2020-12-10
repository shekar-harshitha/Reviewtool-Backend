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
            	echo "Updating Configs"
                sh "sed -i 's@<APP_WORKFLOW_SECRET_KEY>@$APP_WORKFLOW_SECRET_KEY@g' app/config.py"
                sh "sed -i 's@<APP_WORKFLOW_RESET_PASSWORD_KEY>@$APP_WORKFLOW_RESET_PASSWORD_KEY@g' app/config.py"
                sh "sed -i 's@\"<MICROSERVICE_PORT_MONGODB>\"@$MICROSERVICE_PORT_MONGODB@g' app/config.py"
                sh "sed -i 's@<APP_MONGODB_DB_NAME>@$APP_MONGODB_DB_NAME@g' app/config.py"
                // sh "sed -i 's@<WORKFLOW_REVIEWTOOL_DB_NAME>@$WORKFLOW_REVIEWTOOL_DB_NAME@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_HOST_PORT>\"@$APP_WORKFLOW_HOST_PORT@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_TOKEN_EXPIRY_TIME>\"@$APP_WORKFLOW_TOKEN_EXPIRY_TIME@g' app/config.py"
                sh "sed -i 's@<APP_WORKFLOW_MAIL_SERVER>@$APP_WORKFLOW_MAIL_SERVER@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_MAIL_PORT>\"@$APP_WORKFLOW_MAIL_PORT@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_MAIL_USE_TLS>\"@$APP_WORKFLOW_MAIL_USE_TLS@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_MAIL_USE_SSL>\"@$APP_WORKFLOW_MAIL_USE_SSL@g' app/config.py"
                sh "sed -i 's+<APP_WORKFLOW_MAIL_USERNAME>+$APP_WORKFLOW_MAIL_USERNAME+g' app/config.py"
                sh "sed -i 's+<APP_WORKFLOW_MAIL_SENDER>+$APP_WORKFLOW_MAIL_SENDER+g' app/config.py"
                sh "sed -i 's+<APP_WORKFLOW_MAIL_PASSWORD>+$APP_WORKFLOW_MAIL_PASSWORD+g' app/config.py"
                sh "sed -i 's@<APP_WORKFLOW_CLOUD_PLATFORM>@$APP_WORKFLOW_CLOUD_PLATFORM@g' app/config.py"
                sh "sed -i 's@<APP_AWS_ACCESS_KEY>@$APP_AWS_ACCESS_KEY@g' app/config.py"
                sh "sed -i 's@<APP_AWS_SECRET_KEY>@$APP_AWS_SECRET_KEY@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION>\"@$APP_WORKFLOW_S3_SIGNED_URL_EXPIRATION@g' app/config.py"
                sh "sed -i 's@\"<APP_WORKFLOW_LOG_LEVEL>\"@$APP_WORKFLOW_LOG_LEVEL@g' app/config.py"
                sh "sed -i 's@<TF_API_GATEWAY_URL_WORKFLOW>@$TF_API_GATEWAY_URL_WORKFLOW@g' app/config.py"
                sh "sed -i 's@<MICROSERVICE_HOSTNAME_MONGODB>@$MICROSERVICE_HOSTNAME_MONGODB@g' app/config.py"
                sh "sed -i 's@<MICROSERVICE_HOSTNAME_REVIEW_TOOL>@$MICROSERVICE_HOSTNAME_REVIEW_TOOL@g' app/config.py"
                sh "sed -i 's@<MICROSERVICE_PORT_REVIEW_TOOL>@$MICROSERVICE_PORT_REVIEW_TOOL@g' app/config.py"
                sh "sed -i 's@<ENV>@$ENV@g' app/config.py"
                sh "sed -i 's@<SFTP_BUCKET_NAME>@$SFTP_BUCKET_NAME@g' app/config.py"
                sh "sed -i 's@<TF_API_GATEWAY_URL_KINESIS>@$TF_API_GATEWAY_URL_KINESIS@g' app/config.py"
                sh "sed -i 's@<KINESIS_STREAM_NAME>@$KINESIS_STREAM_NAME@g' app/config.py"
                sh "cat app/config.py"
                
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
                    if (env.ENV == 'uat5') {
                        echo 'uat5'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id 4ftv5femo4 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-uat5.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id 4ftv5femo4 --stage-name uat5"
                    } else if (env.ENV == 'uat4') {
                        echo 'uat4'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id ejnul6cm5i --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-uat4.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id ejnul6cm5i --stage-name uat4"
                    } else if (env.ENV == 'uat2') {
                        echo 'uat2'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id xf1yjx5jk9 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-uat2.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id xf1yjx5jk9 --stage-name uat2"
                    } else if (env.ENV == 'dev') {
                        echo 'dev'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id 4r30909v0e --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-dev.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id 4r30909v0e --stage-name dev"
                   } else if (env.ENV == 'test') {
                        echo 'test'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id slmzt61nyf --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-test.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id slmzt61nyf --stage-name test"
                    } else if (env.ENV == 'sit') {
                        echo 'sit'
                        sh "aws apigateway --region us-east-1 put-rest-api --rest-api-id fwlflik2k4 --mode overwrite --body 'file://./devops/apigateway/OpenAPI3-sit.json'"
                        sh "aws apigateway --region us-east-1 create-deployment --rest-api-id fwlflik2k4 --stage-name sit"    
                    } else {
                        echo 'uat not found '
                        exit(1);
                    }
                }
            }
       }
   }
}
