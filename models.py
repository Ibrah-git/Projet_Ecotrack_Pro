from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

# 1. On crée la classe de base. 
# Toutes nos tables vont hériter de cette base pour que SQLAlchemy les reconnaisse. 
Base = declarative_base()

# 2. On définit nos modèles de données (tables) en créant des classes qui héritent de Base.
class Building(Base):
    """Represente un batiment (ex: siège social , magasin, entrepôt, etc.)"""
    __tablename__="buildings"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)

    ## Relation : un batiment possède plusieurs capteurs 
    # 'back_populates' permet de retrouver le bâtiment depuis le capteur et inversement
    sensors = relationship("Sensor", back_populates="building")

class Sensor(Base): 
    """Represente un capteur Specifique (Compteur electrique , Débitmètre, etc.)"""
    __tablename__="sensors"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)  # ex: 'electricity', 'water', etc.
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False) ## le liens physique 

    ## Relation : un capteur appartient à un seul bâtiment
    building = relationship("Building", back_populates="sensors")
    readings = relationship("Reading", back_populates="sensor")

class Reading(Base):
    """La table de données (Big Data) : elle contient les relevées de tout les consommations """
    __tablename__= "readings"
    id = Column(Integer, primary_key=True)
    value = Column(Float, nullable=False)  # la valeur de la consommation
    timestamp = Column(DateTime , server_default=func.now())  # la date et l'heure du relevé seront mis automatiquement à l'heure actuelle lors de l'insertion par PostgreSQL
    sensor_id = Column(Integer , ForeignKey("sensors.id")) ## le liens physique

    ## Relation : une lecture appartient à un seul capteur
    sensor = relationship("Sensor", back_populates="readings")

print("✅ Modèles de données définis avec succès !")