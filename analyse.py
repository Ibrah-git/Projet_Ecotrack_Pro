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

    # Convertion de la colonne date_heure en datetime pour que python comprenne 
    df['date_heure'] = pd.to_datetime(df['date_heure'])

    return df 

# --- ANALYSE DES DONNEES ---
# Maintenant que nous avons notre DataFrame complet, nous pouvons faire des analyses dessus.

# --- ANALYSE 1 : Consommation totale par ville ---

def analyser_consommation_par_ville(df):
    """
    Cette fonction va calculer la consommation totale par ville """
    conso_ville = df.groupby('ville')['consommation'].sum().reset_index().sort_values(by='consommation', ascending=False)
    print("\n" + "="*60)
    print("\n--- CONSOMMATION TOTALE PAR VILLE ---")
    print("\n" + "="*60)
    print(f"Consommation totale en energie pour chaque ville :\n{conso_ville}")
    return conso_ville

# --- ANALYSE 2 : Consommation totale par bâtiment ---

def analyser_consommation_par_batiment(df):
    """
    Cette fonction va calculer la consommation totale par bâtiment """
    conso_batiment = df.groupby('batiment')['consommation'].sum().reset_index().sort_values(by='consommation', ascending=False)
    print("\n" + "="*60)
    print("\n--- CONSOMMATION TOTALE PAR BATIMENT ---")
    print("\n" + "="*60)
    print(f"Consommation totale en energie pour chaque bâtiment :\n{conso_batiment}")
    return conso_batiment

# --- ANALYSE 3 : Consommation par type d'énergie (électricité vs eau) ---
def analyser_consommation_par_type_energie(df):
    """
    Cette fonction va calculer pour chaque type d'energie quelle est la conso totale """

    conso_type_engie = df.groupby('type_energie')['consommation'].sum().reset_index().sort_values(by='consommation', ascending=False)
    print("\n" + "="*60)
    print("\n--- CONSOMMATION TOTALE PAR TYPE D'ÉNERGIE ---")
    print("\n" + "="*60)
    print(f"Consommation totale en energie pour chaque type d'energie :\n{conso_type_engie}")
    return conso_type_engie

# --- ANALYSE 4 : Evolution de la consommation dans le temps (par mois) ---
def analyser_evolution_consommation(df): 
    """
    Cette fonction va czlculer la consommation totale par mois pour voir l'evolution au fil du temps """
    evolu_conso = df.groupby(df['date_heure'].dt.to_period('M'))['consommation'].sum().reset_index()
    evolu_conso['date_heure'] = evolu_conso['date_heure'].dt.to_timestamp() # pour convertir la période en timestamp classique
    print("\n" + "="*60)
    print("\n--- ÉVOLUTION DE LA CONSOMMATION DANS LE TEMPS ---")
    print("\n" + "="*60)
    print(f"Évolution de la consommation par mois :\n{evolu_conso}")
    return evolu_conso

# --- ANALYSE 5 : Top 5 des pic de consommation detecté 
def analyser_top_pic_conso(df):
    """
    Cette fonction va identifier les 5 relevés de consommation les plus élevés pour détecter les pics de consommation """
    top_pic = df.sort_values(by='consommation', ascending=False).head(5)
    print("\n" + "="*60)
    print("\n--- TOP 5 DES PIC DE CONSOMMATION ---")
    print("\n" + "="*60)
    print(f"Les 5 relevés de consommation les plus élevés :\n{top_pic}")
    return top_pic

# --- ANALYSE 6 : Comparaison Semaine vs Weekend ---
def analyser_comparaison_semaine_weekend(df):
    """
    Cette fonction va comparer la consommation moyenne en semaine vs le weekend pour voir s'il y a une différence significative """
    df['jour_semaine'] = df['date_heure'].dt.weekday # 0 à 4 sont les jours de semaine et 5,6 sont le weekend
    conso_semaine = df[df['jour_semaine']<5]['consommation'].mean()
    conso_weekend = df[df['jour_semaine']>=5]['consommation'].mean()
    print("\n" + "="*60)
    print("\n--- COMPARAISON SEMAINE VS WEEKEND ---")
    print("\n" + "="*60)
    print(f"Consommation moyenne en semaine : {conso_semaine}")
    print(f"Consommation moyenne le weekend : {conso_weekend}")
    return conso_semaine, conso_weekend

# --- ANALYSE 7 : Consommation moyenne par capteur ---
def analyser_conso_moyenne_par_capteur(df):
    """
    Cette fonction va calculer la consommation moyenne pour chaque capteur pour identifier les capteurs les plus energivores """
    conso_moy_capt = round(df.groupby('capteur')['consommation'].mean().reset_index().sort_values(by='consommation', ascending=False), 2)
    print("\n" + "="*60)
    print("\n--- CONSOMMATION MOYENNE PAR CAPTEUR ---")
    print("\n" + "="*60)
    print(f"Consommation moyenne pour chaque capteur :\n{conso_moy_capt}")
    return conso_moy_capt

# --- Export des résultats d'analyse dans des fichiers CSV ---
def exporter_donnee_csv(df, nom_fichier="rapport_consommation.csv"):
    """
    Cette fonction va exporter un DataFrame d'analyse dans un fichier CSV pour pouvoir le partager ou l'utiliser dans d'autres outils (Excel, PowerBI, etc.) """
    try:
        df.to_csv(nom_fichier, index=False, encoding='utf-8-sig')
        print(f"✅ Rapport exporté avec succès : {nom_fichier}")
    except Exception as e:
        print(f"❌ Erreur lors de l'export CSV : {e}")


if __name__ == "__main__":
    # 1. Récupérer les données complètes
    df_complet = recuperer_donnees_completes()
    print("="*60)
    print("✅ Données récupérées avec succès ! Voici un aperçu :")
    print("="*60)
    print(df_complet.head()) # Affiche les 5 premières lignes du DataFrame pour vérifier que tout est correct
    
    # 2. Analyser la consommation par ville
    conso_par_ville = analyser_consommation_par_ville(df_complet)
    
    # 3. Analyser la consommation par bâtiment
    conso_par_batiment = analyser_consommation_par_batiment(df_complet)

    # 4. Analyser la consommation par type d'énergie
    conso_par_type_energie = analyser_consommation_par_type_energie(df_complet)

    # 5. Analyser l'évolution de la consommation dans le temps
    evolu_conso_par_mois = analyser_evolution_consommation(df_complet)

    # 6. Analyser les pics de consommation
    top_pic_conso = analyser_top_pic_conso(df_complet)

    # 7. Comparer la consommation en semaine vs le weekend
    conso_semaine, conso_weekend = analyser_comparaison_semaine_weekend(df_complet)

    # 8. Analyser la consommation moyenne par capteur 
    conso_moy_par_capteur = analyser_conso_moyenne_par_capteur(df_complet)

    # 9. Exporter les résultats d'analyse dans des fichiers CSV
    print("="*60)
    print("\n Exportation des rapports d'analyse dans des fichiers CSV en cours...")
    export_données = exporter_donnee_csv(df_complet)