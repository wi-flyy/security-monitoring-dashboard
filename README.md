# SuiviSec

Application web interne de suivi des cas de sécurité de l'information, développée dans le cadre d'un stage de cybersécurité chez **Sonelgaz**.

L'entreprise dispose déjà de son propre firewall et système de détection. SuiviSec ne remplace pas ces outils : il centralise les cas confirmés (connexions suspectes, tentatives de phishing, incidents techniques), les relie aux employés et aux actifs concernés, et fournit un tableau de bord avec des statistiques mensuelles et annuelles.

## Fonctionnalités

- **Authentification** via Active Directory (LDAP), avec un mode développement local
- **Tableau de bord** : cartes de statistiques et graphiques (alertes par mois, répartition par type, incidents par statut)
- **Alertes de sécurité** : enregistrement, modification et suppression des cas (phishing, connexions suspectes), liés à un employé
- **Incidents techniques** : suivi des incidents liés aux actifs de l'infrastructure (serveurs, applications, équipements réseau)
- **Employés (AD)** : annuaire des employés, ajout manuel ou import en masse depuis un fichier CSV (export Active Directory / PowerShell)
- **Passeports de sécurité** : consultation du niveau de sensibilisation à la sécurité de l'information par employé, avec recherche instantanée
- **Actifs** : gestion des ressources techniques de l'entreprise
- **Paramètres** : profil, informations sur l'application, statistiques de la base de données

## Stack technique

| Composant | Technologie |
|---|---|
| Langage | Python 3 |
| Framework web | Flask |
| ORM | Flask-SQLAlchemy |
| Migrations | Flask-Migrate |
| Authentification | Flask-Login + LDAP (ldap3) |
| Formulaires | Flask-WTF |
| Base de données | SQL Server |
| Import de données | Pandas |
| Frontend | Jinja2, Bootstrap, Bootstrap Icons |
| Graphiques | Chart.js |

## Structure du projet

```
SuiviRSSI/
├── app/
│   ├── __init__.py        # Application factory (Flask, DB, LoginManager, Blueprints)
│   ├── models.py           # Modèles SQLAlchemy (AD, Alerte, Passeport, Actif, Incident)
│   ├── routes.py            # Routes de l'application
│   ├── auth.py               # Authentification LDAP
│   ├── forms.py               # Formulaires (Flask-WTF)
│   ├── templates/              # Templates HTML (Jinja2)
│   └── static/                  # CSS, JS, images (dont le logo)
├── migrations/                    # Migrations de base de données (Flask-Migrate)
├── config.py                       # Configuration de l'application
├── run.py                           # Point d'entrée de l'application
├── seed_data.py                      # Script d'insertion de données de test
├── requirements.txt                   # Dépendances Python
└── .env                                 # Variables d'environnement (non versionné)
```

## Installation

### 1. Cloner le dépôt

```bash
git clone <url-du-repo>
cd SuiviRSSI
```

### 2. Créer et activer un environnement virtuel

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Crée un fichier `.env` à la racine du projet :

```
SECRET_KEY=change-moi
DATABASE_URL=mssql+pyodbc://utilisateur:motdepasse@serveur/nom_base?driver=ODBC+Driver+18+for+SQL+Server
LDAP_SERVER=
LDAP_DOMAIN=
FLASK_ENV=development
```

> En `FLASK_ENV=development`, l'authentification bascule en mode test (`test` / `test`) si aucun serveur LDAP n'est accessible.

### 5. Appliquer les migrations de base de données

```bash
flask db upgrade
```

### 6. (Optionnel) Insérer des données de test

```bash
python seed_data.py
```

### 7. Lancer l'application

```bash
python run.py
```

L'application est accessible sur [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Modèle de données

- **AD** — annuaire des employés (importé via CSV)
- **Alerte** — cas de sécurité, liée à un employé (`AD`)
- **Passeport** — niveau de sensibilisation sécurité d'un employé, liée à `AD`
- **Actif** — ressource technique de l'entreprise
- **Incident** — incident technique, lié à un `Actif`

## Import des employés

La page **Employés → Importer un CSV** accepte un export Active Directory (via PowerShell) contenant au minimum les colonnes équivalentes à Nom, Prénom et Email. Les noms de colonnes courants (`Surname`, `GivenName`, `SamAccountName`, `mail`...) sont reconnus automatiquement, indépendamment de la casse ou de l'ordre des colonnes.

## Déploiement en production

Le serveur de développement Flask (`python run.py`) n'est pas conçu pour la production. Utiliser un serveur WSGI dédié :

```bash
pip install waitress
waitress-serve --port=5000 run:app
```

## Auteur

Projet réalisé par **Ferdj Wissam** dans le cadre d'un stage de cybersécurité au sein de **Sonelgaz**, 2026.
