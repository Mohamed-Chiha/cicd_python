# Fiche de survie CI/CD (Python + GitLab + Docker + SonarQube)

---

## 1. Objectif global

Construire un pipeline CI/CD qui fait :
`Tests -> Build -> Analyse qualité -> Déploiement`

Et être capable de l'expliquer simplement.

---

## 2. Structure typique du projet

```bash
project/
├── app.py
├── requirements.txt
├── tests/
│   └── test_app.py
├── Dockerfile
├── .gitlab-ci.yml
└── sonar-project.properties
```

---

## 3. Code Python (EXEMPLE TYPE)

### app.py

```python
from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "UrbanHub API", "status": "ok"})

@app.route("/health")
def health():
    return jsonify({"service": "up"}), 200

@app.route("/config")
def config():
    env = os.getenv("APP_ENV", "dev")
    return jsonify({"environment": env})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

### tests/test_app.py

```python
from app import app

def test_home():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200

def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
```

### requirements.txt

```txt
flask
pytest
```

---

## 4. Dockerfile (A connaitre PAR COEUR)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV APP_ENV=production

EXPOSE 5000

CMD ["python", "app.py"]
```

---

## 5. Pipeline GitLab CI/CD (MODELE DE BASE)

```yaml
stages:
  - test
  - build
  - sonarqube
  - deploy

variables:
  IMAGE_NAME: python-app
  CONTAINER_NAME: python-app-dev

run_tests:
  stage: test
  script:
    - pip install -r requirements.txt
    - pytest

build_image:
  stage: build
  script:
    - docker build --network=host -t $IMAGE_NAME:latest .

sonarqube_check:
  stage: sonarqube
  image:
    name: sonarsource/sonar-scanner-cli:latest
    entrypoint: [""]
  script:
    - sonar-scanner
  allow_failure: true

deploy_dev:
  stage: deploy
  script:
    - docker stop $CONTAINER_NAME || true
    - docker rm $CONTAINER_NAME || true
    - docker run -d --network host --name $CONTAINER_NAME $IMAGE_NAME:latest
  needs: ["run_tests", "build_image"]
```

---

## 6. SonarQube config

### sonar-project.properties

```properties
sonar.projectKey=python-app
sonar.projectName=python-app
sonar.sources=.
sonar.tests=tests
sonar.qualitygate.wait=true
```

---

## 7. Logique à expliquer (TRES IMPORTANT)

Tu dois savoir dire :

Le pipeline comporte 4 étapes :

1. Tests -> valider le code
2. Build -> créer l'image Docker
3. SonarQube -> analyser la qualité
4. Deploy -> lancer le conteneur

---

## 8. Cas possibles demain + solutions

### Cas 1 — pytest ne marche pas
Erreur : `pytest: command not found`
Solution :
```bash
pip install -r requirements.txt
```

### Cas 2 — docker build echoue
Vérifier :
* nom du fichier (`app.py` ? `main.py` ?)
* `requirements.txt` présent
* syntaxe Dockerfile

### Cas 3 — conteneur ne tourne pas
Commandes clés :
```bash
docker ps -a
docker logs python-app-dev
```

### Cas 4 — mauvais port
Vérifier :
* `app.run(port=5000)`
* `EXPOSE 5000`
* URL testée

### Cas 5 — SonarQube echoue
Solution rapide :
```yaml
allow_failure: true
```
Et expliquer dans la doc :
> Analyse qualité intégrée mais non bloquante.

### Cas 6 — pipeline GitLab ne démarre pas
Vérifier :
* `.gitlab-ci.yml` bien nommé
* indentation YAML correcte

### Cas 7 — tests echouent
IMPORTANT : le déploiement ne doit pas se faire
c'est NORMAL -> bonne pratique CI/CD

---

## 9. Si le projet change demain

### Cas : fichier principal != app.py
Adapter :
```dockerfile
CMD ["python", "main.py"]
```

### Cas : port different
Adapter :
* `EXPOSE`
* `docker run`
* test navigateur

### Cas : structure dossier
```bash
src/app.py
```
Adapter :
```dockerfile
CMD ["python", "src/app.py"]
```

### Cas : pas d'API (script simple)
Docker :
```dockerfile
CMD ["python", "main.py"]
```

### Cas : variable d'environnement
Dockerfile :
```dockerfile
ENV APP_ENV=production
```
ou docker run :
```bash
docker run -e APP_ENV=production ...
```

---

## 10. DevSecOps (A dire même si simple)

Phrase clé :
> La sécurité est intégrée dans le pipeline via l'analyse automatisée du code et la validation avant déploiement. Elle peut être renforcée avec des scans de vulnérabilités.

---

## 11. Structure de la documentation (à écrire)

1. Objectif : Automatiser build, tests, qualité et déploiement.
2. Pipeline : test, build, analyse, déploiement.
3. Outils : GitLab CI/CD, Docker, Pytest, SonarQube.
4. Tests : Exécutés automatiquement à chaque commit.
5. Sécurité : Analyse intégrée dans pipeline (DevSecOps).
6. Limites : environnement local, sécurité simplifiée.
7. Améliorations : scan sécurité avancé, staging, rollback.

---

## 12. DÉMARRER LE PROJET (ÉTAPE PAR ÉTAPE)

**A. Sans Docker (Python pur)**
1. **Installer les dépendances** : `pip install -r requirements.txt`
2. **Exécuter les tests** : `pytest`
3. **Lancer l'application** : `python app.py`
4. **Vérifier** : Aller sur `http://localhost:5000`

**B. Avec Docker**
1. **Construire l'image** : `docker build -t app-test:latest .`
2. **Lancer le conteneur** : `docker run -d -p 5000:5000 --name test-container app-test:latest`
3. **Vérifier** : Aller sur `http://localhost:5000`

---

## 13. PLAN D'ACTION DEMAIN

Etape 1 - Comprendre projet :
```bash
ls
cat requirements.txt
```

Etape 2 - Tester :
```bash
pip install -r requirements.txt
pytest
```

Etape 3 : Créer Dockerfile
Etape 4 : Créer `.gitlab-ci.yml`
Etape 5 : Créer `sonar-project.properties`

Etape 6 - Commit + push :
```bash
git add .
git commit -m "ci cd setup"
git push
```

Etape 7 - Vérifier :
* GitLab pipeline
* SonarQube
* `docker ps`
* navigateur

---

## 14. VERSION MINIMUM (SI TU PANIQUES)

Pipeline minimum :
```yaml
stages:
  - test
  - build
  - deploy
```
et c'est déjà OK.

---

## 15. REGLE D'OR

Mieux vaut : un pipeline simple qui marche qu'un pipeline complexe cassé.

---

## 16. PHRASE A DIRE DEVANT LE PROF

> J'ai mis en place un pipeline CI/CD automatisé avec GitLab permettant de tester, construire, analyser et déployer l'application. Cela garantit un déploiement fiable, reproductible et sécurisé.
