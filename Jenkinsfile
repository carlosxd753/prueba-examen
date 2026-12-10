pipeline {
  agent any
  parameters { booleanParam(name: 'APPLY', defaultValue: false, description: 'Aplicar cambios') }
  stages {
    stage('Build') { steps { sh 'docker build -t netauto:$BUILD_NUMBER .' } }
    stage('Test') {
      steps {
        sh 'docker run --rm --entrypoint sh netauto:$BUILD_NUMBER -c "flake8 --max-line-length 90 app tests && python -m pytest -q"'
      }
    }
    stage('Reporte') {
      steps {
        withCredentials([file(credentialsId: 'netauto-env', variable: 'ENV_FILE')]) {
          sh 'docker run --name rep-$BUILD_NUMBER --env-file $ENV_FILE netauto:$BUILD_NUMBER report'
        }
      }
      post {
        always {
          sh 'docker cp rep-$BUILD_NUMBER:/srv/reports . ; docker rm -f rep-$BUILD_NUMBER'
          archiveArtifacts artifacts: 'reports/*.csv', allowEmptyArchive: true
        }
      }
    }
    stage('Despliegue') {
      when { expression { params.APPLY } }
      steps {
        withCredentials([file(credentialsId: 'netauto-env', variable: 'ENV_FILE')]) {
          sh 'docker run --rm --env-file $ENV_FILE netauto:$BUILD_NUMBER configure --apply'
          sh 'docker run --rm --env-file $ENV_FILE -e ANSIBLE_HOST_KEY_CHECKING=False --entrypoint ansible-playbook netauto:$BUILD_NUMBER -i ansible/inventory.yml ansible/playbook.yml'
        }
      }
    }
  }
}
