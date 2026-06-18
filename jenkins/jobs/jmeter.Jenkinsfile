pipeline {
  agent any
  options {
    timestamps()
    ansiColor('xterm')
  }
  environment {
    // Frontend Research Stars publicado no host; InfluxDB e um container na rede.
    APP_HOST = 'host.docker.internal'
    APP_PORT = '5173'
    INFLUX_HOST = 'influxdb'
  }
  stages {
    stage('Prepare') {
      steps {
        sh 'rm -rf results.jtl html-report Script_jmeter.jmx'
        sh 'cp /workspace/Script_jmeter.jmx .'
      }
    }
    stage('Run JMeter') {
      steps {
        sh '''
          jmeter -n \
            -t Script_jmeter.jmx \
            -Jprotocol=http \
            -Jhost=${APP_HOST} \
            -Jport=${APP_PORT} \
            -Jpath=/login \
            -JinfluxHost=${INFLUX_HOST} \
            -l results.jtl \
            -e -o html-report
        '''
      }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'results.jtl, html-report/**', allowEmptyArchive: true
      publishHTML(target: [
        reportName: 'JMeter HTML',
        reportDir: 'html-report',
        reportFiles: 'index.html',
        keepAll: true,
        alwaysLinkToLastBuild: true,
        allowMissing: true
      ])
      perfReport sourceDataFiles: 'results.jtl', errorFailedThreshold: 5
    }
  }
}
