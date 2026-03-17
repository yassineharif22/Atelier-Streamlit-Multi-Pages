import streamlit as st
import pandas as pd
from data import generer_donnees, VILLES

st.set_page_config(
    page_title='Météo Maroc Dashboard',
    page_icon='🌤',
    layout='wide'  # ← layout wide = utilise toute la largeur
)

# ── Chargement des données ──────────────────────────────────
df = generer_donnees()

# ── En-tête ─────────────────────────────────────────────────
st.title('🌤 Météo Maroc — Tableau de Bord')
st.caption('Données simulées pour 5 villes · Juin 2024')
st.divider()

# ── Sélecteur de date dans la sidebar ───────────────────────
st.sidebar.header('🗓 Filtres globaux')
dates = sorted(df['date'].unique())
date_choisie = st.sidebar.select_slider(
    'Sélectionner une date',
    options=dates,
    value=dates[-1]  # Dernière date par défaut
)

# Sauvegarde en session_state pour que les autres pages y accèdent
st.session_state['date_choisie'] = date_choisie

# ── Données du jour sélectionné ─────────────────────────────
df_jour = df[df['date'] == date_choisie]

st.subheader(f'📅 Conditions du {date_choisie}')

# ── 5 cartes villes en colonnes ─────────────────────────────
cols = st.columns(5)
for i, (ville, row) in enumerate(df_jour.set_index('ville').iterrows()):
    with cols[i]:
        st.metric(
            label=f'🏙 {ville}',
            value=f"{row['temp_max']:.1f} °C",
            delta=f"min {row['temp_min']:.1f} °C"
        )
        st.caption(f"💧 Humidité : {row['humidite']}%")
        st.caption(f"🌧 Préc. : {row['precipitations']} mm")

st.divider()

# ── Tableau récapitulatif ────────────────────────────────────
st.subheader('📋 Récapitulatif du jour')
cols_affich = ['ville', 'temp_max', 'temp_min', 'temp_moy', 'humidite', 'precipitations', 'iqa']
st.dataframe(
    df_jour[cols_affich].set_index('ville'),
    use_container_width=True
)
