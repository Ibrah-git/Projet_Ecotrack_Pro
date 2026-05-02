import pandas as pd 
from database import engine 

def recuperer_donnees_completes():
    """
    Cette fonction va executer une requette SQL pour recuperer les données des trois tables (buildings, sensors, readings) en les joignant correctement."""
    requette_sql = """
    SELECT 
        b.name AS batiment,
        b.city AS ville,
        s.name AS capteur,
        s.type AS type_energie,
        r.value AS consommation,
        r.timestamp AS date_heure
    FROM readings r
    JOIN sensors s ON r.sensor_id = s.id
    JOIN buildings b ON s.building_id = b.id
    ORDER BY r.timestamp DESC; """ 

    # On utilise pandas pour executer la requette SQL et stocker le résultat dans un DataFrame
    df = pd.read_sql(requette_sql, engine)
    return df 

if __name__ == "__main__":
    df_complet = recuperer_donnees_completes()
    print("="*60)
    print(f"---Apercu des 5 premières lignes--- : {df_complet.head()}")
    print("="*60)
    print(f"---Informations sur le DataFrame--- : {df_complet.info()}")
    print("="*60)
    print(f"---Types de données--- : {df_complet.dtypes}")
    print("="*60)
    print(f"---Nombre de valeurs manquantes--- : {df_complet.isna().sum()}")
    print("="*60)
    print(f"---Pourcentage de valeurs manquantes--- : {df_complet.isna().sum()/len(df_complet)*100}")
    print("="*60)
    print(f"---Statistiques descriptives--- : {df_complet.describe()}")