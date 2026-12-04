
import streamlit as st
import pandas as pd
import database
from urllib.parse import quote_plus

st.set_page_config(
    page_title="Vinted Hunter",
    page_icon="🔥",
    layout="wide"
)

database.creer_tables()

st.title("🔥 VINTED HUNTER")
st.subheader("Ton assistant intelligent de sourcing vêtements")
st.caption("Priorité aux vêtements achetés entre 35 et 50 €.")

st.divider()

# PARAMÈTRES
st.header("🎯 Paramètres de chasse")

col1, col2 = st.columns(2)

with col1:
    budget = st.number_input(
        "Budget total maximum (€)",
        min_value=10,
        max_value=1000,
        value=100,
        step=10
    )

with col2:
    seuil = st.number_input(
        "Bénéfice minimum visé (€)",
        min_value=1,
        value=15,
        step=1
    )

# HISTORIQUE ET BUDGET
conn = database.connecter()
df = pd.read_sql_query("SELECT * FROM annonces", conn)
conn.close()

depense = float(df["prix_achat"].sum()) if not df.empty else 0
budget_restant = budget - depense

st.metric("Budget restant", f"{budget_restant:.2f} €")
st.progress(min(max(depense / budget, 0.0), 1.0))
st.caption(f"Dépensé : {depense:.2f} € sur {budget:.2f} €")

if budget_restant <= 0:
    st.error("Budget épuisé : aucun nouvel achat à enregistrer.")

st.divider()

# RECHERCHE
st.header("🔎 Recherche de vêtements")

with st.form("recherche_form"):
    recherche = st.text_input(
        "Vêtement ou marque recherchée",
        placeholder="Nike, Ralph Lauren, veste, jean..."
    )
    rechercher = st.form_submit_button("Ouvrir Vinted")

if rechercher:
    if recherche.strip():
        url = (
            "https://www.vinted.fr/catalog?search_text="
            + quote_plus(recherche.strip())
        )
        st.link_button("Voir les annonces Vinted", url)
    else:
        st.warning("Entre une recherche.")

st.divider()

# ANALYSE
st.header("📦 Analyser une pépite")

with st.form("article_form"):
    nom = st.text_input("Nom de l'article")
    marque = st.text_input("Marque (facultatif)")

    achat = st.number_input(
        "Prix d'achat (€)",
        min_value=0.0,
        max_value=1000.0,
        step=1.0
    )

    revente = st.number_input(
        "Prix de revente estimé (€)",
        min_value=0.0,
        step=1.0
    )

    frais = st.number_input(
        "Frais supplémentaires (€)",
        min_value=0.0,
        step=1.0
    )

    lien = st.text_input("Lien de l'annonce (facultatif)")
    envoyer = st.form_submit_button("Analyser l'article")

if envoyer:
    benefice = revente - achat - frais

    if not nom.strip():
        st.warning("Entre une description.")
    elif achat > 100:
        st.error("Article refusé : le prix dépasse 100 €.")
    elif achat > budget_restant:
        st.error("Article refusé : budget restant insuffisant.")
    elif achat <= 0:
        st.error("Le prix d'achat doit être supérieur à zéro.")
    elif benefice < seuil:
        st.error(f"Article refusé : bénéfice inférieur à {seuil} €.")
    else:
        database.ajouter_annonce(nom, achat, revente, frais, lien)
        st.success("🔥 Article enregistré : pépite potentielle !")

        if 35 <= achat <= 50:
            st.success("⭐ PRIORITÉ MAXIMALE : prix dans ta zone idéale.")
        else:
            st.info("Opportunité secondaire : hors de la zone idéale.")

        st.metric("Bénéfice estimé", f"{benefice:.2f} €")

        if marque.strip():
            st.write("Marque :", marque)

        if lien:
            st.link_button("Voir l'annonce", lien)

st.divider()

# HISTORIQUE
st.header("📊 Historique des annonces")

conn = database.connecter()
df = pd.read_sql_query(
    "SELECT * FROM annonces ORDER BY date_ajout DESC",
    conn
)
conn.close()

if not df.empty:
    col1, col2, col3 = st.columns(3)

    col1.metric("Articles enregistrés", len(df))
    col2.metric("Bénéfice potentiel", f"{df['benefice'].sum():.2f} €")
    col3.metric(
        "Pépites enregistrées",
        int((df["benefice"] >= seuil).sum())
    )

    st.dataframe(df, use_container_width=True)
else:
    st.info("Aucune annonce enregistrée pour le moment.")
