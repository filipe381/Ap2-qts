pipeline {
  agent any
  options {
    timestamps()
  }
  environment {
    // O login_test.py ja usa localhost:5173 e resolve "localhost" para o host
    // automaticamente em modo Grid (Origin valida na API). Basta apontar o
    // navegador remoto. As dependencias do Selenium ja vem na imagem do Jenkins.
    SELENIUM_REMOTE_URL = 'http://selenium:4444/wd/hub'
    LOGIN_EMAIL = 'admin@ibmec.br'
    LOGIN_PASSWORD = 'admin123'
  }
  stages {
    stage('Prepare') {
      steps {
        sh 'rm -rf selenium'
        sh 'cp -r /workspace/selenium .'
      }
    }
    stage('Run') {
      steps {
        dir('selenium') {
          sh 'python3 login_test.py'
        }
      }
    }
    stage('Collect Video') {
      steps {
        sh 'sleep 5'
        sh '''
          mkdir -p selenium/videos
          cp /workspace/selenium/videos/*.mp4 selenium/videos/ 2>/dev/null || echo "No video file found yet"
          ls -la selenium/videos/ || true
        '''
      }
    }
  }
  post {
    always {
      junit allowEmptyResults: true, testResults: 'selenium/test-reports/*.xml'
      archiveArtifacts artifacts: 'selenium/test-reports/**, selenium/videos/*.mp4', allowEmptyArchive: true
    }
  }
}
