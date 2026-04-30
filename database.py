import os 
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv 

# Charger les variables d'environnement à partir du fichier .env
# cela permet d'extraire la variable DATABASE_URL sans l'exposer dans le code
load_dotenv()

## On recupère l'URL de la base de données à partir des variables d'environnement 
DATABASE_URL = os.getenv("DATABASE_URL") 

### Creation de l'engine SQLAlchemy pour se connecter à la base de données PostgreSQL & il gère la communication a la base de données et permet d'exécuter des requêtes SQL.
engine = create_engine(DATABASE_URL) 

### Creation d'une session SQLAlchemy pour interagir avec la base de données. On ne travail pas directement avec la base de données, mais plutôt avec une session qui gère les transactions et les opérations de la base de données.

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
def get_session():
    """ Fonction utilitaire pour ouvrir une nouvelle session de travail.
    On l'utilisera chaque fois qu'on voudra lire ou écrire des données.
    """
    return SessionLocal()