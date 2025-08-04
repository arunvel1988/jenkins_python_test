pipeline {
  agent {
    kubernetes {
      label 'flask-k8s-agent'
      yaml """
apiVersion: v1
kind: Pod
spec:
  volumes:
    - name: source
      emptyDir: {}
    - name: varlibcontainers
      emptyDir: {}
  containers:
    - name: git
      image: alpine/git
      command: [ "sleep" ]
      args: [ "9999" ]
      volumeMounts:
        - name: source
          mountPath: /src

    - name: python
      image: python:3.11
      command: [ "sleep" ]
      args: [ "9999" ]
      volumeMounts:
        - name: source
          mountPath: /src

    - name: buildah
      image: quay.io/buildah/stable:v1.35
      command: [ "sleep" ]
      args: [ "9999" ]
      securityContext:
        privileged: true
      volumeMounts:
        - name: source
          mountPath: /src
        - name: varlibcontainers
          mountPath: /var/lib/containers
  restartPolicy: Never
"""
    }
  }

  parameters {
    string(name: 'GIT_REPO', defaultValue: 'https://github.com/arunvel1988/flask-k8s-pipeline.git', description: 'Git repo URL for the Flask microservice')
    string(name: 'IMAGE_NAME', defaultValue: 'docker.io/arunvel1988/flask-k8s-app', description: 'Docker image name')
    string(name: 'DEPLOYMENT_NAME', defaultValue: 'flask-api', description: 'K8s Deployment name')
    string(name: 'K8S_NAMESPACE', defaultValue: 'default', description: 'Kubernetes Namespace')
    string(name: 'DOCKER_USER', defaultValue: 'arunvel1988', description: 'Docker Hub Username')
    password(name: 'DOCKER_PWD', defaultValue: '', description: 'Docker Hub Password')
  }

  environment {
    TAG = "${new Date().format('yyyyMMddHHmmss')}"
  }

  stages {
    stage('Clone Source') {
      steps {
        container('git') {
          sh "git clone ${params.GIT_REPO} /src/app"
        }
      }
    }

    stage('Run Unit Tests') {
      steps {
        container('python') {
          sh '''
            cd /src/app
            pip install -r requirements.txt
            pytest tests/
          '''
        }
      }
    }

    stage('Build & Push Image') {
      steps {
        container('buildah') {
          sh """
            echo "${params.DOCKER_PWD}" | buildah login -u "${params.DOCKER_USER}" --password-stdin docker.io

            cd /src/app

            buildah bud -t ${params.IMAGE_NAME}:${TAG} .
            buildah push ${params.IMAGE_NAME}:${TAG}
          """
        }
      }
    }

    stage('Deploy to Kubernetes') {
      steps {
        container('buildah') {
          sh """
            cd /src/app/k8s
            sed -i "s|image: .*|image: ${params.IMAGE_NAME}:${TAG}|" dep.yml
            kubectl -n ${params.K8S_NAMESPACE} apply -f dep.yml
            kubectl -n ${params.K8S_NAMESPACE} rollout status deployment/${params.DEPLOYMENT_NAME}
          """
        }
      }
    }

    stage('Post-Deployment Smoke Test') {
      steps {
        container('buildah') {
          script {
            sleep 10
            def nodeIp = sh(script: "kubectl get nodes -o jsonpath='{.items[0].status.addresses[0].address}'", returnStdout: true).trim()
            def response = sh(script: "curl -s -o /dev/null -w \"%{http_code}\" http://${nodeIp}:30007/", returnStdout: true).trim()
            if (response != "200") {
              error("Post-deployment check failed with HTTP code ${response}")
            } else {
              echo "✅ Post-deployment check successful with HTTP 200"
            }
          }
        }
      }
    }
  }

  post {
    success {
      echo '✅ Pipeline succeeded!'
    }
    failure {
      echo '❌ Pipeline failed.'
    }
  }
}
