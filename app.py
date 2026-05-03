import io
import importlib.util
import datetime
import streamlit as st
import pandas as pd
import plotly.express as px
from analyse import (
    recuperer_donnees_completes,
    analyser_consommation_par_ville,
    analyser_consommation_par_batiment,
    analyser_consommation_par_type_energie,
    analyser_evolution_consommation,
    analyser_top_pic_conso,
    analyser_comparaison_semaine_weekend,
    analyser_conso_moyenne_par_capteur,
)

st.set_page_config(
    page_title="EcoTrack Pro · Cockpit Énergie",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("<title>EcoTrack Pro · Cockpit Énergie</title>", unsafe_allow_html=True)

st.markdown(
    """
    <style>
    .main { background-color: #eef2ff; color: #0f172a; }
    .stApp {
        font-family: 'Segoe UI', 'Roboto', sans-serif;
    }
    .header {
        background: linear-gradient(135deg, #0f172a 0%, #2563eb 42%, #22c55e 100%);
        padding: 2rem 2.4rem 1.6rem;
        border-radius: 1.5rem;
        color: white;
        box-shadow: 0 18px 40px rgba(15, 23, 42, 0.18);
        margin-bottom: 1.3rem;
    }
    .header h1 { margin: 0; font-size: 2.4rem; letter-spacing: -0.04em; }
    .header p { margin: 0.55rem 0 0; font-size: 1rem; opacity: 0.92; line-height: 1.6; }
    .header-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin-top: 1.75rem; }
    .header-card {
        background: rgba(255,255,255,0.14);
        border: 1px solid rgba(255,255,255,0.16);
        border-radius: 1rem;
        padding: 1.15rem 1.25rem;
        color: white;
        min-height: 96px;
    }
    .header-card span { font-size: 1.35rem; display: inline-block; margin-bottom: 0.45rem; }
    .header-card strong { display: block; font-size: 1rem; margin-bottom: 0.4rem; }
    .header-card p { margin: 0; opacity: 0.85; font-size: 0.95rem; line-height: 1.45; }
    .metric-box {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border-radius: 1.2rem;
        padding: 1.3rem;
        border: 1px solid rgba(15, 23, 42, 0.09);
        box-shadow: 0 15px 30px rgba(15, 23, 42, 0.08);
    }
    .sidebar .block-container { padding-top: 2rem; background: #ffffff; border-radius: 1.2rem; box-shadow: 0 18px 40px rgba(15, 23, 42, 0.06); }
    .sidebar .css-18e3th9 { padding-top: 1rem; }
    .sidebar .stButton>button { background-color: #2563eb; color: white; border-radius: 0.9rem; }
    .sidebar .stDownloadButton>button { background-color: #22c55e; color: white; border-radius: 0.9rem; }
    .sidebar .stMarkdown p { color: #0f172a; }
    .sidebar .stSelectbox>div>div>div>span { color: #0f172a; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="header">
        <h1>EcoTrack Pro</h1>
        <p>Bienvenue dans votre cockpit énergétique dédié.</p>
        <p>Décidez plus rapidement avec une vue claire des consommations par ville, bâtiment et type d'énergie.</p>
        <div class="header-cards">
            <div class="header-card"><span>📈</span><strong>Visualisation premium</strong><p>Tableaux de bord clairs et structurés pour prendre des décisions rapides.</p></div>
            <div class="header-card"><span>🌿</span><strong>Performance durable</strong><p>Suivi des énergies pour améliorer votre efficacité et réduire les coûts.</p></div>
            <div class="header-card"><span>🔍</span><strong>Analyse fine</strong><p>Exploration des pics, des tendances et des usages par capteur.</p></div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner=False)
def charger_donnees():
    try:
        df = recuperer_donnees_completes()
    except Exception as exc:
        st.error("Impossible de charger les données depuis la base de données.")
        raise exc

    df["date_heure"] = pd.to_datetime(df["date_heure"])
    return df


def convertir_en_excel(df):
    buffer = io.BytesIO()
    engine = None
    if importlib.util.find_spec("openpyxl"):
        engine = "openpyxl"
    elif importlib.util.find_spec("xlsxwriter"):
        engine = "xlsxwriter"
    if engine is None:
        return None
    with pd.ExcelWriter(buffer, engine=engine) as writer:
        df.to_excel(writer, index=False, sheet_name="Données")
    return buffer.getvalue()


def filtrer_donnees(df, villes, batiments, types, plage_dates):
    debut, fin = plage_dates
    mask = (
        df["ville"].isin(villes)
        & df["batiment"].isin(batiments)
        & df["type_energie"].isin(types)
        & (df["date_heure"].dt.date >= debut)
        & (df["date_heure"].dt.date <= fin)
    )
    return df.loc[mask].copy()


df = charger_donnees()

with st.sidebar:
    st.subheader("Filtres")
    st.markdown("Affinez l'analyse par ville, bâtiment, type d'énergie et période.")
    theme_mode = st.radio("🎨 Choisir un thème", ["Clair", "Sombre"], index=0)

    villes_disponibles = sorted(df["ville"].unique())
    batiments_disponibles = sorted(df["batiment"].unique())
    types_disponibles = sorted(df["type_energie"].unique())

    if st.button("🔄 Réinitialiser les filtres"):
        st.session_state["villes_selectionnees"] = villes_disponibles
        st.session_state["batiments_selectionnes"] = batiments_disponibles
        st.session_state["types_selectionnes"] = types_disponibles
        st.session_state["periode_selection"] = [
            df["date_heure"].dt.date.min(),
            df["date_heure"].dt.date.max(),
        ]

    villes_selectionnees = st.multiselect(
        "📍 Villes",
        options=villes_disponibles,
        default=villes_disponibles,
        key="villes_selectionnees",
    )
    batiments_selectionnes = st.multiselect(
        "🏢 Bâtiments",
        options=batiments_disponibles,
        default=batiments_disponibles,
        key="batiments_selectionnes",
    )
    types_selectionnes = st.multiselect(
        "⚡ Type d'énergie",
        options=types_disponibles,
        default=types_disponibles,
        key="types_selectionnes",
    )

    plage_dates = st.date_input(
        "📅 Période",
        value=[
            df["date_heure"].dt.date.min(),
            df["date_heure"].dt.date.max(),
        ],
        min_value=df["date_heure"].dt.date.min(),
        max_value=df["date_heure"].dt.date.max(),
        key="periode_selection",
    )

    if not villes_selectionnees or not batiments_selectionnes or not types_selectionnes:
        st.warning(
            "🛑 Veuillez sélectionner au moins une ville, un bâtiment et un type d'énergie pour afficher les KPI et graphiques."
        )
        st.stop()

    if isinstance(plage_dates, (tuple, list)) and len(plage_dates) == 2:
        date_debut, date_fin = plage_dates
    elif hasattr(plage_dates, 'strftime'):
        date_debut = date_fin = plage_dates
    else:
        date_debut, date_fin = list(plage_dates)[0], list(plage_dates)[-1]

    if date_debut > date_fin:
        st.warning("🛑 La date de début doit être antérieure à la date de fin. Ajustez la période.")
        st.stop()

    st.markdown(
        f"**Période sélectionnée :** {date_debut.strftime('%d/%m/%Y')} → {date_fin.strftime('%d/%m/%Y')} "
    )

    plage_dates = [date_debut, date_fin]

    st.markdown("---")
    st.markdown("### Export des données")
    periode_temp = (
        plage_dates
        if isinstance(plage_dates, (tuple, list))
        else [plage_dates, plage_dates]
    )
    df_export = filtrer_donnees(
        df,
        villes_selectionnees,
        batiments_selectionnes,
        types_selectionnes,
        periode_temp,
    )
    csv_filtre = df_export.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Télécharger CSV",
        data=csv_filtre,
        file_name="ecotrack_donnees_filtrees.csv",
        mime="text/csv",
    )
    excel_filtre = convertir_en_excel(df_export)
    if excel_filtre is not None:
        st.download_button(
            label="Télécharger Excel",
            data=excel_filtre,
            file_name="ecotrack_donnees_filtrees.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
        st.info("Installez openpyxl ou xlsxwriter pour activer l'export Excel.")


theme_mode = st.session_state.get("theme_mode", "Clair")
if theme_mode == "Sombre":
    st.markdown(
        """
        <style>
        body, .main, .block-container { background: #0f172a !important; color: #e2e8f0 !important; }
        .stApp, .css-18e3th9, .css-1d391kg, .stMarkdown, .stText, .stMetricLabel, .stMetricValue { color: #e2e8f0 !important; }
        .metric-box, .sidebar .block-container, .stButton>button, .stDownloadButton>button { background: #1f2937 !important; border-color: #334155 !important; color: #e2e8f0 !important; }
        .header { background: linear-gradient(135deg, #0f172a 0%, #2563eb 42%, #22c55e 100%) !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

if isinstance(plage_dates, (tuple, list)):
    periode = plage_dates
else:
    periode = [plage_dates, plage_dates]


df_filtre = filtrer_donnees(
    df,
    villes_selectionnees,
    batiments_selectionnes,
    types_selectionnes,
    periode,
)

if df_filtre.empty:
    st.warning(
        "Aucune donnée ne correspond aux filtres sélectionnés. Ajustez votre sélection pour afficher des résultats."
    )
    st.stop()


# KPI
consommation_totale = df_filtre["consommation"].sum()
capteurs_actifs = df_filtre["capteur"].nunique()
batiments_actifs = df_filtre["batiment"].nunique()
villes_actives = df_filtre["ville"].nunique()
consommation_moyenne = df_filtre["consommation"].mean()
pic_max = df_filtre["consommation"].max()

# Insights prédictifs
dernieres_30 = df_filtre[df_filtre["date_heure"] >= pd.to_datetime(date_fin) - datetime.timedelta(days=29)]
prediction_30j = (
    dernieres_30["consommation"].mean() * 30
    if not dernieres_30.empty
    else None
)

seuil_anomalie = df_filtre["consommation"].mean() + 2 * df_filtre["consommation"].std()
anomalies = df_filtre[df_filtre["consommation"] > seuil_anomalie]

# Comparaison avec la période précédente
periode_duree = (date_fin - date_debut).days + 1
periode_prec_fin = date_debut - datetime.timedelta(days=1)
periode_prec_debut = periode_prec_fin - datetime.timedelta(days=periode_duree - 1)
df_precedent = df[
    (df["date_heure"].dt.date >= periode_prec_debut)
    & (df["date_heure"].dt.date <= periode_prec_fin)
]

if not df_precedent.empty:
    conso_tot_prev = df_precedent["consommation"].sum()
    conso_moy_prev = df_precedent["consommation"].mean()
    pic_max_prev = df_precedent["consommation"].max()
    delta_conso = (
        (consommation_totale - conso_tot_prev) / conso_tot_prev * 100
        if conso_tot_prev != 0
        else 0
    )
    delta_moy = (
        (consommation_moyenne - conso_moy_prev) / conso_moy_prev * 100
        if conso_moy_prev != 0
        else 0
    )
    delta_pic = (
        (pic_max - pic_max_prev) / pic_max_prev * 100
        if pic_max_prev != 0
        else 0
    )
else:
    conso_tot_prev = None
    delta_conso = None
    delta_moy = None
    delta_pic = None

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4, gap="large")
with kpi_col1:
    st.markdown("<div class='metric-box'>", unsafe_allow_html=True)
    st.metric(
        "⚡ Consommation totale",
        f"{consommation_totale:,.2f} kWh",
        f"{delta_conso:+.1f}%" if delta_conso is not None else "Pas de précédent",
    )
    st.markdown("</div>", unsafe_allow_html=True)
with kpi_col2:
    st.markdown("<div class='metric-box'>", unsafe_allow_html=True)
    st.metric("📡 Capteurs actifs", f"{capteurs_actifs}")
    st.markdown("</div>", unsafe_allow_html=True)
with kpi_col3:
    st.markdown("<div class='metric-box'>", unsafe_allow_html=True)
    st.metric(
        "🏢 Bâtiments actifs",
        f"{batiments_actifs}",
        f"{delta_moy:+.1f}%" if delta_moy is not None else "Pas de précédent",
    )
    st.markdown("</div>", unsafe_allow_html=True)
with kpi_col4:
    st.markdown("<div class='metric-box'>", unsafe_allow_html=True)
    st.metric(
        "🌍 Villes actives",
        f"{villes_actives}",
        f"{delta_pic:+.1f}%" if delta_pic is not None else "Pas de précédent",
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("---")

conso_ville = analyser_consommation_par_ville(df_filtre)
conso_batiment = analyser_consommation_par_batiment(df_filtre)
conso_type_energie = analyser_consommation_par_type_energie(df_filtre)
evolu_conso = analyser_evolution_consommation(df_filtre)
top_pic = analyser_top_pic_conso(df_filtre)
conso_semaine, conso_weekend = analyser_comparaison_semaine_weekend(df_filtre)
conso_moy_capteur = analyser_conso_moyenne_par_capteur(df_filtre)


if conso_ville.empty:
    meilleur_ville = "N/A"
else:
    meilleur_ville = conso_ville.iloc[0]["ville"]

if conso_batiment.empty:
    meilleur_batiment = "N/A"
else:
    meilleur_batiment = conso_batiment.iloc[0]["batiment"]

if conso_moy_capteur.empty:
    capteur_prioritaire = "N/A"
else:
    capteur_prioritaire = conso_moy_capteur.iloc[0]["capteur"]

if conso_type_energie.empty:
    type_prioritaire = "N/A"
else:
    type_prioritaire = conso_type_energie.iloc[0]["type_energie"]


tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Analyse détaillée", "Recommandations", "Insights"])

with tab1:
    st.subheader("Vue stratégique")
    st.markdown(
        "Analyse claire des tendances, des pics de consommation et des zones les plus intensives."
    )

    info_col1, info_col2, info_col3 = st.columns(3)
    info_col1.metric("Consommation moyenne", f"{consommation_moyenne:,.2f} kWh")
    info_col2.metric("Pic le plus élevé", f"{pic_max:,.2f} kWh")
    info_col3.metric("Écart semaine/weekend", f"{(conso_weekend - conso_semaine):+.2f} kWh")

    st.markdown("---")
    chart_col1, chart_col2 = st.columns((2, 1), gap="large")

    fig_ville = px.treemap(
        conso_ville,
        path=[px.Constant("Région"), "ville"],
        values="consommation",
        title="Part de la consommation par ville",
        color="consommation",
        color_continuous_scale="Aggrnyl",
        template="plotly_white",
    )
    fig_ville.update_layout(title_x=0.02, margin=dict(t=55, l=10, r=10, b=10))

    fig_type = px.pie(
        conso_type_energie,
        names="type_energie",
        values="consommation",
        title="Répartition par type d'énergie",
        hole=0.45,
        template="plotly_white",
        color_discrete_sequence=["#0f172a", "#2563eb", "#22c55e", "#f97316"],
    )
    fig_type.update_traces(textposition="inside", textinfo="percent+label")
    fig_type.update_layout(title_x=0.02, margin=dict(t=55, l=10, r=10, b=10))

    chart_col1.plotly_chart(fig_ville, use_container_width=True)
    chart_col2.plotly_chart(fig_type, use_container_width=True)

    st.markdown("---")
    trend_col1, trend_col2 = st.columns(2, gap="large")

    fig_batiment = px.bar(
        conso_batiment.sort_values(by="consommation", ascending=True),
        x="consommation",
        y="batiment",
        orientation="h",
        title="Consommation par bâtiment",
        labels={"consommation": "kWh", "batiment": "Bâtiment"},
        template="plotly_white",
        color="consommation",
        color_continuous_scale="Viridis",
    )
    fig_batiment.update_layout(title_x=0.02, margin=dict(t=55, l=10, r=10, b=10), plot_bgcolor="rgba(0,0,0,0)")

    fig_tendance = px.line(
        evolu_conso,
        x="date_heure",
        y="consommation",
        title="Évolution mensuelle de la consommation",
        labels={"date_heure": "Date", "consommation": "kWh"},
        template="plotly_white",
        markers=True,
        line_shape="spline",
        color_discrete_sequence=["#16a34a"],
    )
    fig_tendance.update_traces(line=dict(width=4), marker=dict(size=8))
    fig_tendance.update_layout(title_x=0.02, margin=dict(t=55, l=10, r=10, b=10), plot_bgcolor="rgba(0,0,0,0)")

    trend_col1.plotly_chart(fig_batiment, use_container_width=True)
    trend_col2.plotly_chart(fig_tendance, use_container_width=True)

    st.markdown("---")
    st.subheader("Points d'attention")
    top1, top2 = st.columns((2, 1), gap="large")

    with top1:
        st.markdown("**🔥 Top 5 des pics de consommation**")
        st.dataframe(
            top_pic[
                ["date_heure", "batiment", "ville", "capteur", "type_energie", "consommation"]
            ].sort_values(by="consommation", ascending=False),
            use_container_width=True,
            height=360,
        )

    with top2:
        st.markdown("**📊 Consommation moyenne par capteur**")
        st.dataframe(
            conso_moy_capteur,
            use_container_width=True,
            height=360,
        )

with tab2:
    st.subheader("Analyse détaillée")
    st.markdown(
        "Utilisez cette page pour explorer les données brutes, comparer les performances des bâtiments et identifier les opportunités d'économie."
    )

    detail_col1, detail_col2 = st.columns(2, gap="large")

    fig_week = px.pie(
        names=["Semaine", "Weekend"],
        values=[conso_semaine, conso_weekend],
        title="Consommation moyenne : semaine vs weekend",
        hole=0.4,
        template="plotly_white",
        color_discrete_sequence=["#2563eb", "#16a34a"],
    )
    fig_week.update_layout(title_x=0.02, plot_bgcolor="rgba(0,0,0,0)")

    fig_sensor = px.bar(
        conso_moy_capteur.sort_values(by="consommation", ascending=False),
        x="consommation",
        y="capteur",
        orientation="h",
        title="Consommation moyenne par capteur",
        labels={"consommation": "kWh", "capteur": "Capteur"},
        template="plotly_white",
        color="consommation",
        color_continuous_scale="Mint",
    )
    fig_sensor.update_layout(title_x=0.02, plot_bgcolor="rgba(0,0,0,0)")

    detail_col1.plotly_chart(fig_week, use_container_width=True)
    detail_col2.plotly_chart(fig_sensor, use_container_width=True)

    st.markdown("---")
    st.subheader("Données filtrées")
    st.dataframe(df_filtre.sort_values(by="date_heure", ascending=False).reset_index(drop=True), use_container_width=True, height=520)

with tab3:
    st.subheader("Recommandations opérationnelles")
    st.markdown(
        "Suivez ces actions prioritaires pour réduire les coûts énergétiques et limiter les pics de consommation."
    )

    card_col1, card_col2, card_col3 = st.columns(3, gap="large")
    card_col1.metric("Ville prioritaire", meilleur_ville, "📍 Consommation la plus élevée")
    card_col2.metric("Bâtiment prioritaire", meilleur_batiment, "🏢 Consommation maximale")
    card_col3.metric("Capteur prioritaire", capteur_prioritaire, f"⚡ Type : {type_prioritaire}")

    st.markdown("---")
    st.markdown(
        "### Suggestions clés"
        "\n- 🔥 Optimiser immédiatement le bâtiment le plus énergivore pour réduire les dépenses opérationnelles."
        "\n- 📊 Vérifier le capteur prioritaire afin de détecter des anomalies ou des consommations anormales."
        "\n- 💡 Réduire les usages du type d'énergie le plus consommé pour améliorer l'efficacité globale."
        "\n- 📈 Comparer cette période à la précédente pour mesurer l'impact des actions mises en place."
    )

    if conso_tot_prev is not None:
        st.info(
            f"La période précédente ({periode_prec_debut.strftime('%d/%m/%Y')} → {periode_prec_fin.strftime('%d/%m/%Y')}) affiche {conso_tot_prev:,.2f} kWh. "
            f"Cette période affiche {consommation_totale:,.2f} kWh, soit {delta_conso:+.1f}% "
            f"{'d\'augmentation' if delta_conso > 0 else 'de réduction'}."
        )
    else:
        st.info(
            "Aucune période précédente complète disponible pour comparaison. Les recommandations sont basées sur les données actuelles."
        )

with tab4:
    st.subheader("Insights & alertes")
    st.markdown(
        "Un aperçu des tendances futures et des anomalies détectées pour optimiser votre consommation."
    )

    insight_options_col1, insight_options_col2 = st.columns([2, 3], gap="large")
    filtre_mode = insight_options_col1.selectbox(
        "Filtrer la comparaison par",
        ["Global", "Ville", "Type d'énergie"],
    )

    insight_df = df_filtre.copy()
    previous_filter = df_precedent.copy()

    if filtre_mode == "Ville":
        selection_villes = insight_options_col2.multiselect(
            "Ville(s)", sorted(df_filtre["ville"].unique()), default=sorted(df_filtre["ville"].unique())
        )
        if selection_villes:
            insight_df = insight_df[insight_df["ville"].isin(selection_villes)]
            previous_filter = previous_filter[previous_filter["ville"].isin(selection_villes)]
    elif filtre_mode == "Type d'énergie":
        selection_types = insight_options_col2.multiselect(
            "Type(s) d'énergie",
            sorted(df_filtre["type_energie"].unique()),
            default=sorted(df_filtre["type_energie"].unique()),
        )
        if selection_types:
            insight_df = insight_df[insight_df["type_energie"].isin(selection_types)]
            previous_filter = previous_filter[previous_filter["type_energie"].isin(selection_types)]

    seuil_anomalie_loc = (
        insight_df["consommation"].mean() + 2 * insight_df["consommation"].std()
        if not insight_df.empty
        else 0
    )
    anomalies_loc = (
        insight_df[insight_df["consommation"] > seuil_anomalie_loc]
        if not insight_df.empty
        else pd.DataFrame(columns=insight_df.columns)
    )

    insight_col1, insight_col2, insight_col3 = st.columns(3, gap="large")
    insight_col1.metric(
        "Projection 30 jours",
        f"{prediction_30j:,.0f} kWh" if prediction_30j is not None else "N/A",
        "Sur la base des 30 derniers jours",
    )
    insight_col2.metric(
        "Anomalies détectées",
        f"{len(anomalies_loc)}",
        "Consommation > moyenne + 2 écarts-types",
    )
    insight_col3.metric("Type prioritaire", type_prioritaire, "Source dominante")

    st.markdown("---")
    if not df_precedent.empty:
        current_trend = (
            insight_df.groupby(insight_df["date_heure"].dt.date)["consommation"]
            .sum()
            .reset_index(name="consommation")
        )
        previous_trend = (
            previous_filter.groupby(previous_filter["date_heure"].dt.date)["consommation"]
            .sum()
            .reset_index(name="consommation")
        )
        current_trend["période"] = "Actuelle"
        previous_trend["période"] = "Précédente"
        trend_comparison = pd.concat([current_trend, previous_trend], ignore_index=True)

        fig_comparaison = px.line(
            trend_comparison,
            x="date_heure",
            y="consommation",
            color="période",
            title="Comparaison consommation : période actuelle vs précédente",
            labels={"date_heure": "Date", "consommation": "kWh", "période": "Période"},
            template="plotly_white",
            markers=True,
        )
        fig_comparaison.update_layout(title_x=0.02, margin=dict(t=55, l=10, r=10, b=10), plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_comparaison, use_container_width=True)
    else:
        st.info("Aucune période précédente complète disponible pour la comparaison visuelle.")

    st.markdown("---")
    fig_insight = px.sunburst(
        insight_df,
        path=["ville", "batiment", "type_energie"],
        values="consommation",
        color="consommation",
        color_continuous_scale="thermal",
        title="Distribution de la consommation par ville, bâtiment et type",
        template="plotly_white",
    )
    fig_insight.update_layout(title_x=0.02, margin=dict(t=55, l=10, r=10, b=10))
    st.plotly_chart(fig_insight, use_container_width=True)

    st.markdown("---")
    if len(anomalies_loc) > 0:
        st.warning(
            f"{len(anomalies_loc)} anomalie(s) de consommation détectée(s). Vérifiez les pics pour la période sélectionnée."
        )
        st.dataframe(
            anomalies_loc.sort_values(by="consommation", ascending=False).head(10),
            use_container_width=True,
            height=320,
        )
    else:
        st.success("Aucune anomalie majeure détectée. La consommation est stable pour cette période.")
