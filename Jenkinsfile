
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        PYTHONPATH = '.'
    }

    stages {

        stage('Initialize') {
            steps {
                script {
                    echo "Branch: ${env.BRANCH_NAME}"
                    echo "Build Number: ${env.BUILD_NUMBER}"

                    def branchConfig = [
                        'dev': [
                            env: 'dev',
                            minReplicas: '1',
                            disallowed: ''
                        ],
                        'qa': [
                            env: 'qa',
                            minReplicas: '1',
                            disallowed: ''
                        ],
                        'staging': [
                            env: 'staging',
                            minReplicas: '2',
                            disallowed: 'DEBUG'
                        ],
                        'main': [
                            env: 'prod',
                            minReplicas: '2',
                            disallowed: 'DEBUG'
                        ]
                    ]

                    def config = branchConfig[env.BRANCH_NAME]

                    if (config == null) {
                        error "Unsupported branch: ${env.BRANCH_NAME}"
                    }

                    env.EXPECTED_ENV = config.env
                    env.MIN_REPLICAS = config.minReplicas
                    env.DISALLOWED_LEVELS = config.disallowed

                    echo "Selected Environment: ${env.EXPECTED_ENV}"
                    echo "Minimum Replicas: ${env.MIN_REPLICAS}"
                }
            }
        }

        stage('Initialize Python') {
            steps {
                sh '''
                    set -e

                    python3 --version

                    test -f app/__init__.py
                    test -f app/service.py
                    test -f scripts/pipeline_runner.py
                    test -f config/env.json

                    echo "Python project validation successful"
                '''
            }
        }

        stage('Validate and Test') {
            steps {
                sh '''
                    set -e

                    python3 scripts/pipeline_runner.py \
                        "${BRANCH_NAME}" \
                        "${EXPECTED_ENV}" \
                        "${BUILD_NUMBER}" \
                        "${MIN_REPLICAS}" \
                        "${DISALLOWED_LEVELS}"
                '''
            }
        }

        stage('Archive Report') {
            steps {
                archiveArtifacts(
                    artifacts: "report-${BRANCH_NAME}-${BUILD_NUMBER}.json",
                    fingerprint: true
                )
            }
        }
    }

    post {
        success {
            echo "BUILD SUCCESSFUL for ${env.BRANCH_NAME}"
            echo "Environment: ${env.EXPECTED_ENV}"
        }

        failure {
            echo "BUILD FAILED for ${env.BRANCH_NAME}"
        }

        always {
            echo "Pipeline execution completed."
            echo "Branch: ${env.BRANCH_NAME}"
            echo "Build: ${env.BUILD_NUMBER}"
        }
    }
}
