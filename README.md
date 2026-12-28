# CSC418 Lab Final - Containerised CI with Jenkins and Docker

Assignment Submission Portal (Flask). Data is stored in `DATA_DIR`, and the port is set by `PORT`.

- Repository: https://github.com/iusamatalat/csc418-lab-final
- Docker Hub: https://hub.docker.com/r/iusamatalat/submission-portal/tags

## Method 1: Dockerfile
Port 5000 must be free.
```
docker build -t submission-portal:v1 .
docker run -d --name portal -p 5000:5000 -v portal-data:/app/data submission-portal:v1
docker run --rm submission-portal:v1 python -m pytest -v
docker rm -f portal
```

## Method 2: Docker Compose
```
docker compose up -d --build
docker compose run --rm --build tests
docker compose down
```
`docker compose down` keeps the data. `docker compose down -v` deletes the volume and all submissions.

## Command mapping
| Dockerfile method | Compose |
|---|---|
| docker build | build: |
| docker run -p | ports: with docker compose up -d |
| -v portal-data:/app/data | volumes: |
| docker run (tests) | docker compose run (tests service) |

## Jenkins
```
docker build -t jenkins-final:v1 jenkins
docker run -d --name jenkins-final --restart unless-stopped -p 8080:8080 --group-add 0 -v jenkins-final-home:/var/jenkins_home -v /var/run/docker.sock:/var/run/docker.sock jenkins-final:v1
```
Create a Pipeline job from SCM (branch main, `Jenkinsfile`) with the GitHub hook trigger. Add a username/password credential with ID `dockerhub-creds`. Point a GitHub push webhook to `<public-url>/github-webhook/`.

Pipeline: Docker Check, Build, Test with Docker, Test with Compose, Deploy, Push Image, Health Check.
