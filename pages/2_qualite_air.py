import streamlit as st
import plotly.express as px
import pandas as pd
from data import generer_donnees, categorie_iqa

st.set_page_config(page_title='Qualité Air', page_icon='💨', layout='wide')

df = generer_donnees()

st.title('💨 Qualité de l\'Air')
st.divider()

# ── Récupérer la date depuis session_state si disponible ─────
# L'utilisateur a peut-être sélectionné une date sur l'accueil
date_defaut = df['date'].max()
if 'date_choisie' in st.session_state:
    date_defaut = st.session_state['date_choisie']

# ── Sidebar ─────────────────────────────────────────────────
st.sidebar.header('🎚 Filtres')
dates = sorted(df['date'].unique())
date_sel = st.sidebar.selectbox(
    'Date',
    options=dates,
    index=dates.index(date_defaut)
)

seuil_alerte = st.sidebar.slider(
    'Seuil d\'alerte IQA',
    min_value=50, max_value=200,
    value=100,
    help='Les villes au-dessus de ce seuil sont surlignées en rouge'
)

# ── Données du jour ──────────────────────────────────────────
df_jour = df[df['date'] == date_sel]

# ── Tableau de bord IQA par ville ───────────────────────────
st.subheader(f'🗓 Indice de Qualité de l\'Air — {date_sel}')
cols = st.columns(5)
for i, row in df_jour.iterrows():
    ville = row['ville']
    iqa = row['iqa']
    cat, couleur = categorie_iqa(iqa)
    col_idx = list(df_jour['ville']).index(ville)
    with cols[col_idx % 5]:
        # Alerte si au-dessus du seuil
        if iqa > seuil_alerte:
            st.error(f'⚠ {ville}')
        else:
            st.success(f'✓ {ville}')
        st.metric('IQA', iqa, delta=None)
        st.caption(f'Catégorie : **{cat}**')
        st.caption(f'PM2.5 : {row["pm25"]} μg/m3')
        st.caption(f'PM10 : {row["pm10"]} μg/m3')

st.divider()

# ── Graphique évolution IQA ──────────────────────────────────
st.subheader('📈 Évolution de l\'IQA sur 30 jours')
# Ligne horizontale de seuil
fig = px.line(
    df, x='date', y='iqa', color='ville',
    title='Indice Qualité Air — Toutes villes',
)
# Ajouter la ligne de seuil
fig.add_hline(
    y=seuil_alerte,
    line_dash='dash',
    line_color='red',
    annotation_text=f'Seuil alerte ({seuil_alerte})',
)
st.plotly_chart(fig, use_container_width=True)

# ── Tableau de synthèse ──────────────────────────────────────
st.divider()
col1, col2 = st.columns([2, 1])  # Colonnes de largeurs inégales

with col1:
    st.subheader('📋 Données complètes')
    st.dataframe(
        df_jour[['ville', 'iqa', 'pm25', 'pm10', 'humidite']].set_index('ville'),
        use_container_width=True
    )

with col2:
    st.subheader('📊 Répartition IQA')
    # Ajouter colonne catégorie
    df_jour = df_jour.copy()
    df_jour['categorie'] = df_jour['iqa'].apply(lambda x: categorie_iqa(x)[0])
    fig_pie = px.pie(
        df_jour, names='categorie', values='iqa',
        title='Répartition par catégorie'
    )
    st.plotly_chart(fig_pie, use_container_width=True)
