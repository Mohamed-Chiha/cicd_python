# RESUME CI/CD (1 PAGE)

## 1. PIPELINE DE BASE (.gitlab-ci.yml)
```yaml
stages: [test, build, sonarqube, deploy]
variables: { IMAGE_NAME: "app", CONTAINER_NAME: "app-dev" }

test:
  stage: test
  script: [pip install -r requirements.txt, pytest]

build:
  stage: build
  script: [docker build --network=host -t $IMAGE_NAME:latest .]

sonar:
  stage: sonarqube
  image: { name: sonarsource/sonar-scanner-cli:latest, entrypoint: [""] }
  script: [sonar-scanner]
  allow_failure: true

deploy:
  stage: deploy
  script:
    - docker stop $CONTAINER_NAME || true
    - docker rm $CONTAINER_NAME || true
    - docker run -d --network host --name $CONTAINER_NAME $IMAGE_NAME:latest
  needs: ["test", "build"]
```

## 2. DOCKERFILE ESSENTIEL
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 3. SONARQUBE (sonar-project.properties)
```properties
sonar.projectKey=python-app
sonar.projectName=python-app
sonar.sources=.
sonar.tests=tests
sonar.qualitygate.wait=true
```

## 4. RESOLUTION DES PROBLEMES (TROUBLESHOOTING)
* pytest introuvable: `pip install -r requirements.txt`
* build Docker echoue: verifier syntaxe, le port `EXPOSE`, et `CMD`
* Conteneur HS: `docker ps -a` puis `docker logs app-dev`
* SonarQube bloque: Ajouter `allow_failure: true` dans le job Sonar.
* Tests fail: Le deploiment s'arrete. C'est le comportement attendu.

## 5. DÉMARRER EN LOCAL (PAR ORDRE)
**Cas 1 : En Python**
1. `pip install -r requirements.txt` (Dépendances)
2. `pytest` (Tests)
3. `python app.py` (Lancement) -> `http://localhost:5000`

**Cas 2 : Via Docker**
1. `docker build -t app .` (Build)
2. `docker run -d -p 5000:5000 app` (Lancement) -> `http://localhost:5000`

## 6. MOTS CLES POUR L'ORAL
* Objectif: Tester, Construire, Analyser, Deployer.
* DevSecOps: Analyse automatisée et blocage en cas d'echec des tests.
* Fiabilite: Processus reproductible a chaque modification de code.
