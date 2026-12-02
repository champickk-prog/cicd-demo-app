
pipeline {
    agent any

    parameters {
        string(
            name: 'REPO_URL',
            defaultValue: 'https://github.com/champickk-prog/cicd-demo-app.git',
            description: 'HTTPS URL of your GitHub Fork'
        )
        string(
            name: 'GIT_BRANCH',
            defaultValue: 'master',
            description: 'Git branch to build'
        )
        booleanParam(
            name: 'RUN_TESTS',
            defaultValue: true,
            description: 'Run unit tests'
        )
        booleanParam(
            name: 'DEPLOY',
            defaultValue: false,
            description: 'Deploy application using Ansible'
        )
        string(
            name: 'APP_PORT',
            defaultValue: '18080',
            description: 'External application port'
        )
    }

    environment {
        GIT_SHA = ''
        SHORT_SHA = ''
        IMAGE_TAG = ''
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()

                git branch: "${params.GIT_BRANCH}",
                    url: "${params.REPO_URL}"

                script {
		    def commitSha = sh(
		        returnStdout: true,
		        script: 'git rev-parse HEAD'
		    ).trim()

		    if (!commitSha) {
		        error('Unable to get Git commit SHA')
		    }

		    env.GIT_SHA = commitSha
		    env.SHORT_SHA = commitSha.substring(0, 7)

		    echo "Branch: ${params.GIT_BRANCH}"
		    echo "Commit SHA: ${commitSha}"
		    echo "Build number: ${env.BUILD_NUMBER}"
		}
            }
        }

        stage('Validate') {
            steps {
                script {
                    if (!params.REPO_URL?.trim()) {
                        error('REPO_URL must not be empty')
                    }

                    if (!params.GIT_BRANCH?.trim()) {
                        error('GIT_BRANCH must not be empty')
                    }

                    if (!(params.APP_PORT ==~ /[0-9]+/)) {
                        error('APP_PORT must be an integer')
                    }

                    int port = params.APP_PORT.toInteger()

                    if (port < 1024 || port > 65535) {
                        error('APP_PORT must be between 1024 and 65535')
                    }

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('DEPLOY cannot be true when RUN_TESTS is false')
                    }
                }

                sh '''
                    for f in README.md requirements.txt Dockerfile .dockerignore Jenkinsfile ansible/deploy.yml src/calculator.py src/http_app.py; do
                        [ -f "$f" ] || {
                            echo "ERROR: file $f not found"
                            exit 1
                        }
                    done

                    for d in src tests ansible; do
                        [ -d "$d" ] || {
                            echo "ERROR: directory $d not found"
                            exit 1
                        }
                    done

                    echo "Project structure is OK"
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { return params.RUN_TESTS }
            }
            steps {
                sh '''
                    .venv/bin/coverage run -m unittest discover -s tests -v
                    .venv/bin/coverage xml -o coverage.xml
                '''
            }
        }

        stage('Build Image') {
    steps {
        script {
            def shortSha = sh(
                returnStdout: true,
                script: 'git rev-parse --short=7 HEAD'
            ).trim()

            def imageTag = "student-app:${env.BUILD_NUMBER}-${shortSha}"

            env.IMAGE_TAG = imageTag

            echo "Docker image: ${imageTag}"

            sh "docker build -t '${imageTag}' ."
        }
    }
}

        stage('Deploy') {
    when {
        expression { return params.DEPLOY }
    }
    steps {
        sh '''
            SHORT_SHA=$(git rev-parse --short=7 HEAD)
            IMAGE_TAG="student-app:${BUILD_NUMBER}-${SHORT_SHA}"

            echo "Deploying Docker image: ${IMAGE_TAG}"

            ansible-playbook ansible/deploy.yml \
                -e "app_port=${APP_PORT}" \
                -e "image_name=${IMAGE_TAG}"
        '''
    }
}

        stage('Verify') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh '''
                    curl --fail --silent --show-error \
                        "http://127.0.0.1:${APP_PORT}/health"
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline finished SUCCESSFULLY'
        }

        failure {
            echo 'Pipeline FAILED'
        }

        always {
            script {
                writeFile(
                    file: 'build-info.txt',
                    text: """Build number: ${env.BUILD_NUMBER}
Branch: ${params.GIT_BRANCH}
Commit SHA: ${env.GIT_SHA}
Docker image: ${env.IMAGE_TAG}
Build result: ${currentBuild.currentResult}
"""
                )
            }

            archiveArtifacts(
                artifacts: 'build-info.txt,coverage.xml',
                allowEmptyArchive: true,
                fingerprint: true
            )
        }
    }
}

