from database import engine 
from models import Base

def create_tables(): 
    """
    Cette fonction utilise l'Engine (la connexion) pour envoyer les ordres
    SQL de création basés sur les classes définies dans models.py.
    """
    print("Tentative de connexion à PostgreSQL...")
    
    try:
        # Base.metadata contient toutes les informations de tes classes (Building, Sensor, etc.)
        # .create_all(engine) compare ce qui existe en base avec tes modèles et crée le manque.
        Base.metadata.create_all(bind=engine)
        print("✅ Succès : Les tables 'buildings', 'sensors' et 'readings' ont été créées !")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création de la base : {e}")

if __name__ == "__main__":
    create_tables()