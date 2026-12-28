pipeline {
    agent any
    triggers { githubPush() }
    options { disableConcurrentBuilds() }
    environment {
        IMAGE_TAG = "${env.BUILD_NUMBER}"
        IMAGE = "submission-portal:${env.BUILD_NUMBER}"
    }
    stages {
        stage('Docker Check') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }
        stage('Build') {
            steps {
                sh 'rm -rf reports && mkdir reports'
                sh 'docker build -t $IMAGE .'
            }
        }
        stage('Test with Docker') {
            steps {
                sh 'docker run --name test-docker-$BUILD_NUMBER $IMAGE python -m pytest -v --junitxml=/tmp/docker.xml'
            }
            post {
                always {
                    sh 'docker cp test-docker-$BUILD_NUMBER:/tmp/docker.xml reports/docker.xml || true'
                    sh 'docker rm -f test-docker-$BUILD_NUMBER || true'
                }
            }
        }
        stage('Test with Compose') {
            steps {
                sh 'docker compose run --name test-compose-$BUILD_NUMBER tests python -m pytest -v --junitxml=/tmp/compose.xml'
            }
            post {
                always {
                    sh 'docker cp test-compose-$BUILD_NUMBER:/tmp/compose.xml reports/compose.xml || true'
                    sh 'docker rm -f test-compose-$BUILD_NUMBER || true'
                }
            }
        }
        stage('Deploy') {
            steps {
                sh 'docker compose up -d --no-build portal'
                sh 'docker compose ps'
            }
        }
        stage('Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        TAG=$(git rev-parse HEAD)
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        docker tag "$IMAGE" "$DH_USER/submission-portal:$TAG"
                        docker push "$DH_USER/submission-portal:$TAG"
                    '''
                }
            }
            post {
                always {
                    sh 'docker logout'
                }
            }
        }
        stage('Health Check') {
            steps {
                sh 'docker compose up -d --no-build --wait --wait-timeout 60 portal'
                sh 'curl --fail --retry 10 --retry-delay 3 --retry-all-errors http://host.docker.internal:5000/health'
                sh 'docker compose ps'
            }
        }
    }
    post {
        always {
            junit testResults: 'reports/*.xml', allowEmptyResults: true
        }
    }
}
