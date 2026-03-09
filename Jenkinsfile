pipeline {
    agent any

    environment {
        ECR_REGISTRY = '242201272267.dkr.ecr.ap-southeast-1.amazonaws.com'
        ECR_REPOSITORY = 'immersio-ai'
    }

    stages {
        stage('Trigger Auto Deploy') {
            steps {
                script {
                    def gitRepo = scm.getUserRemoteConfigs()[0].getUrl()
                    
                    if (env.GIT_BRANCH == 'origin/dev') {
                        build job: 'auto-ops/immersio-dev', parameters: [
                            string(name: 'ecr_repository', value: ECR_REPOSITORY),
                            string(name: 'git_repo', value: gitRepo),
                            string(name: 'branch_name', value: "dev"),
                        ]
                    } 

                    if (env.GIT_BRANCH == 'origin/release') {
                        build job: 'auto-ops/immersio-staging', parameters: [
                            string(name: 'ecr_repository', value: ECR_REPOSITORY),
                            string(name: 'git_repo', value: gitRepo),
                            string(name: 'branch_name', value: "release"),
                        ]
                    } 

                    if (env.GIT_BRANCH == 'origin/main') {
                        build job: 'auto-ops/immersio-prod', parameters: [
                            string(name: 'ecr_repository', value: ECR_REPOSITORY),
                            string(name: 'git_repo', value: gitRepo),
                            string(name: 'branch_name', value: "main"),
                        ]
                    } 
                }
            }
        }
    }
}

