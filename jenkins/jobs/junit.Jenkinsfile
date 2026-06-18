pipeline {
  agent any
  options {
    timestamps()
  }
  environment {
    JAVA_HOME = '/opt/java/jdk-22'
    PATH = "${JAVA_HOME}/bin:${PATH}"
    // A API Research Stars roda no host (porta 8080); host.docker.internal
    // resolve o host a partir do container do Jenkins.
    API_BASE_URL = 'http://host.docker.internal:8080/api/v1'
  }
  stages {
    stage('Prepare') {
      steps {
        sh 'rm -rf apiTest'
        sh 'cp -r /workspace/apiTest .'
      }
    }
    stage('Test') {
      steps {
        dir('apiTest') {
          sh 'mvn -B -ntp test'
        }
      }
    }
  }
  post {
    always {
      junit allowEmptyResults: true, testResults: 'apiTest/target/surefire-reports/*.xml'
      archiveArtifacts artifacts: 'apiTest/target/surefire-reports/**', allowEmptyArchive: true
    }
  }
}
