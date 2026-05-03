# EcoTrack Pro

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.56.0-orange.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-%3E%3D10-4178be.svg)


## Présentation

**EcoTrack Pro** est un tableau de bord analytique développé avec Streamlit pour superviser la consommation énergétique d'un parc de bâtiments. Il combine une architecture basée sur PostgreSQL, SQLAlchemy, Pandas et Plotly pour proposer des analyses dynamiques, des recommandations opérationnelles et des exports de données.


## Table des matières

- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Initialisation de la base de données](#initialisation-de-la-base-de-données)
- [Exécution](#exécution)
- [Bonnes pratiques](#bonnes-pratiques)
- [Améliorations possibles](#améliorations-possibles)


## Fonctionnalités

- 🔌 Récupération des données depuis PostgreSQL via SQLAlchemy
- 🧭 Filtrage multi-dimensionnel : ville, bâtiment, type d'énergie et période
- 📊 KPI stratégiques et tableau de bord interactif
- 📈 Visualisations Plotly : treemap, pie chart, bar chart, line chart, sunburst
- 🧠 Analyse avancée : comparaison semaine/weekend, top 5 des pics, tendances mensuelles
- 💡 Recommandations opérationnelles et insights prédictifs
- 🚨 Détection d'anomalies de consommation
- 📁 Export CSV et Excel des données filtrées
- 🌙 Mode clair / sombre pour une expérience utilisateur plus confortable


## Architecture

| Fichier | Rôle |
| --- | --- |
| `app.py` | Version principale du dashboard Streamlit |
| `app1.py` | Version avancée avec onglet `Insights` et analyses supplémentaires |
| `analyse.py` | Fonctions métier pour l'analyse des données |
| `database.py` | Connexion SQLAlchemy à PostgreSQL |
| `models.py` | Modèles ORM SQLAlchemy : `Building`, `Sensor`, `Reading` |
| `init_db.py` | Création des tables PostgreSQL |
| `seed_data.py` | Génération et insertion de données de test |
| `verification_data.py` | Scripts de contrôle qualité et vérification de données |
| `requirements.txt` | Dépendances Python du projet |


## Installation

1. Cloner le dépôt :

```bash
git clone https://github.com/Ibrah-git/Projet_Ecotrack_Pro.git
cd Projet_Ecotrack_Pro
```

2. Créer un environnement virtuel :

```bash
python -m venv venv
```

3. Activer l'environnement :

```bash
venv\Scripts\Activate.ps1  # Windows PowerShell
```

4. Installer les dépendances :

```bash
pip install -r requirements.txt
```


## Configuration

Créer un fichier `.env` à la racine du projet avec la variable suivante :

```bash
DATABASE_URL=postgresql://user:password@host:port/database
```

> Assure-toi que PostgreSQL est lancé et que la base de données est accessible.


## Initialisation de la base de données

1. Créer les tables SQL :

```bash
python init_db.py
```

2. Injecter des données de test :

```bash
python seed_data.py
```


## Exécution

Lancer l'application Streamlit complète :

```bash
streamlit run app1.py
```

Ou exécuter la version standard :

```bash
streamlit run app.py
```


## Bonnes pratiques

- 🔎 Vérifie la période sélectionnée avant d’exporter des rapports
- 🧾 Utilise les options de filtre pour améliorer la pertinence des analyses
- ⚠️ Si la connexion échoue, contrôle `DATABASE_URL` et l’état de PostgreSQL
- 📦 Pour un déploiement, conserve les secrets hors du dépôt (fichier `.env` ajouté à `.gitignore`)


## Améliorations possibles

- Authentification et gestion des utilisateurs
- API REST pour l’accès aux données
- Déploiement Dockerisé ou hébergement Cloud
- Prévisions plus avancées et analyses de tendances basées sur modèles


## Auteur

Projet scolaire réalisé dans le cadre de la supervision énergétique.
