import random 
from datetime import datetime , timedelta 
from  database import get_session
from models import Building, Sensor, Reading

def seed():
    session = get_session()

    # 1. Nettoyage 
    ### On supprime les ancinnes données pour repartir à neuf 
    session.query(Reading).delete()
    session.query(Sensor).delete()
    session.query(Building).delete()

    # 2. Création des Batiments 

    buildings = [
        Building(name = "Tour Horizon" , city = "Paris"),
        Building(name = "Eco-Lab", city = "Lyon"),
        Building(name = "Data Center Sud", city = "Marseille")
    ]
    session.add_all(buildings)
    session.flush() # pour récupérer les IDs générés par la base de données sans valider definitivement 

    # 3. Création des Capteurs pour chaque batiment 

    sensors = []
    for b in buildings:
        ## On creer un capteur d'électricité et un capteur d'eau pour chaque bâtiment
        S1 = Sensor(name = f"Elec {b.name}" , type = "Electricité", building_id = b.id)
        S2 = Sensor(name = f"Eau {b.name}" , type = "Eau" , building_id = b.id)
        sensors.extend([S1, S2]) # cela veut dire : sensors.append(S1) + sensors.append(S2)

        session.add_all([S1,S2])
        session.flush() # pour récupérer les IDs des capteurs avant de créer les relevés


    ## 4. Generation des relevés de (1 an de données par capteur)
    print("Génération des relevés en cours (Cela peut prendre quelques secondes...)")

    readings = [] # une liste pour stocker tous les relevés avant de les insérer en une seule fois (plus rapide que d'insérer un par un)
    now = datetime.now() 

    for s in sensors: 
        # On va creer un relevé par jour pour chaque capteur pendant 365 jours
        for i in range(365): 
            date_releve = now - timedelta(days=i) # on recule de i jours à partir de maintenant

            ## Logique : la consommation est plus élévée en semaine (random entre 50 et 100) 
            ## et plus basse le weekend (random entre 10 et 30)

            if date_releve.weekday() < 5: # 0 à 4 sont les jours de semaine
                valeur = round(random.uniform(50.0, 100.0), 2) # une valeur aléatoire entre 50 et 100 avec 2 décimales
            
            else : 
                valeur = round(random.uniform(10.0, 30.0), 2) # une valeur aléatoire entre 10 et 30 avec 2 décimales

            readings.append(Reading(value = valeur , timestamp = date_releve , sensor_id = s.id))

    session.add_all(readings) # on ajoute tous les relevés à la session

    # On valide le tout d'un coup 
    session.commit()
    session.close() # on ferme la session pour libérer les ressources
    print(f"✅ Terminé ! 3 batiments , {len(sensors)} capteurs et {len(readings)} relevés ont été insérés dans la base de données.")

if __name__ == "__main__":
    seed()