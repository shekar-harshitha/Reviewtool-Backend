pipeline {
    agent any
    environment { 
        ECR_REPO    = "${env.ENV}-${env.TEAM}-${env.ECR_WORKFLOW}"
        IMAGE_TAG   = "${env.BUILD_NUMBER}"
    }
    
    stages { 
        stage('Configuration') {
            steps {
			
            	echo "Updating Configs"
                sh "sed -i 's@<WORKFLOW_SECRET_KEY>@$WORKFLOW_SECRET_KEY@g' app/config.py"
                sh "sed -i 's@<WORKFLOW_RESET_PASSWORD_KEY>@$WORKFLOW_RESET_PASSWORD_KEY@g' app/config.py"
                sh "sed -i \"s@'<WORKFLOW_MONGO_PORT>'@$MICROSERVICE_PORT_MONGODB@g\" app/config.py"
                sh "sed -i 's@<WORKFLOW_MICROSERVICE_DB_NAME>@$WORKFLOW_MICROSERVICE_DB_NAME@g' app/config.py"
                // sh "sed -i 's@<WORKFLOW_REVIEWTOOL_DB_NAME>@$WORKFLOW_REVIEWTOOL_DB_NAME@g' app/config.py"
                sh "sed -i \"s@'<WORKFLOW_HOST_PORT>'@$WORKFLOW_HOST_PORT@g\" app/config.py"
                sh "sed -i \"s@'<WORKFLOW_TOKEN_EXPIRY_TIME>'@$WORKFLOW_TOKEN_EXPIRY_TIME@g\" app/config.py"
                sh "sed -i 's@<WORKFLOW_MAIL_SERVER>@$WORKFLOW_MAIL_SERVER@g' app/config.py"
                sh "sed -i \"s@'<WORKFLOW_MAIL_PORT>'@$WORKFLOW_MAIL_PORT@g\" app/config.py"
                sh "sed -i 's+<WORKFLOW_MAIL_USERNAME>+$WORKFLOW_MAIL_USERNAME+g' app/config.py"
                sh "sed -i 's+<WORKFLOW_MAIL_SENDER>+$WORKFLOW_MAIL_SENDER+g' app/config.py"
                sh "sed -i 's+<WORKFLOW_MAIL_PASSWORD>+$WORKFLOW_MAIL_PASSWORD+g' app/config.py"
                sh "sed -i 's@<MONGO_DB_IP>@$MICROSERVICE_HOSTNAME_MONGODB@g' app/config.py"
                sh "sed -i 's@<API_GATEWAY_URL>@$API_GATEWAY_URL@g' app/config.py"
                sh "sed -i 's@<API_GATEWAY_STAGE>@$ENV@g' app/config.py"        //Need to check
                sh "sed -i 's@<HOMEPAGE_URL>@$HOMEPAGE_URL@g' app/config.py"
                sh "sed -i 's@<CLOUD_PLATFORM>@$WORKFLOW_CLOUD_PLATFORM@g' app/config.py"
                sh "sed -i \"s@'<S3_SIGNED_URL_EXPIRATION>'@$WORKFLOW_S3_SIGNED_URL_EXPIRATION@g\" app/config.py"
                sh "sed -i 's@<ENV>@$ENV@g' Dockerfile"
                sh "sed -i \"s@'<LOG_LEVEL>'@$WORKFLOW_LOG_LEVEL@g\" app/config.py"
                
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
                
        stage('Deploy') {
            steps {
            	echo "Deploying"
                sh "sed -i 's@ACCOUNT@$AWS_ACCOUNT@g' kubernetes_scripts/workflow-microservice-deployment.yaml"
                sh "sed -i 's@REGION@$AWS_REGION@g' kubernetes_scripts/workflow-microservice-deployment.yaml"
                sh "sed -i 's@REPO@$ECR_REPO@g' kubernetes_scripts/workflow-microservice-deployment.yaml"
                sh "sed -i 's@TAG@$IMAGE_TAG@g' kubernetes_scripts/workflow-microservice-deployment.yaml"
                sh 'kubectl apply -f kubernetes_scripts/ -n $ENV'          }
        }
    }
}
