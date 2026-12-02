# app.py
# Interface du site EVOLUTION SIMULATOR.

import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from simulation import Simulation
from streamlit_autorefresh import st_autorefresh
from creature import NOMS_CARACTERISTIQUES, PLAGES_CARACTERISTIQUES


st.set_page_config(
    page_title="EVOLUTION SIMULATOR",
    page_icon="🧬",
    layout="wide",
)
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

st_autorefresh(interval=500, key="horloge")

if "simulation" not in st.session_state:
    st.session_state.simulation = None
if "en_pause" not in st.session_state:
    st.session_state.en_pause = False

# Les réglages sont dans la barre latérale pour laisser plus de place au monde.
with st.sidebar:
    st.header("⚙️ Réglages")
    vitesse = st.slider("⚡ Vitesse (étapes par mise à jour)", 1, 10, 1)
    multiplier_nourriture = st.number_input(
        "🍃 Multiplicateur de nourriture",
        min_value=0.5,
        max_value=5.0,
        value=1.0,
        step=0.5,
    )

    st.divider()
    st.subheader("🧬 Caractéristiques génétiques")
    st.caption(
        "Coche les caractères à activer. Chaque monstre a ensuite une probabilité "
        "individuelle de les obtenir. Les chances se règlent dans creature.py."
    )

    caracteristiques_selectionnees = []
    for nom, nom_affiche in NOMS_CARACTERISTIQUES.items():
        minimum, maximum = PLAGES_CARACTERISTIQUES[nom]
        if st.checkbox(
            nom_affiche,
            value=False,
            key=f"gene_{nom}",
            help=f"Plage possible : {minimum} à {maximum}",
        ):
            caracteristiques_selectionnees.append(nom)

# Commandes alignées horizontalement.
colonne1, colonne2, colonne3 = st.columns(3)
with colonne1:
    if st.button("▶️ Nouvelle simulation", use_container_width=True):
        st.session_state.simulation = Simulation(
            multiplier_nourriture=multiplier_nourriture,
            caracteristiques_aleatoires=caracteristiques_selectionnees,
        )
        st.session_state.en_pause = False

with colonne2:
    texte_bouton = "▶️ Reprendre" if st.session_state.en_pause else "⏸️ Pause"
    if st.button(texte_bouton, use_container_width=True):
        st.session_state.en_pause = not st.session_state.en_pause

with colonne3:
    if st.button("🔄 Réinitialiser", use_container_width=True):
        st.session_state.simulation = None
        st.session_state.en_pause = False

simulation = st.session_state.simulation

if simulation is None:
    st.info("Choisis tes caractéristiques dans les réglages, puis clique sur **Nouvelle simulation**.")
else:
    simulation.multiplier_nourriture = multiplier_nourriture

    if not st.session_state.en_pause:
        for _ in range(vitesse):
            simulation.etape_de_journee()

    # Indicateurs en une seule rangée.
    st.subheader("📊 État du monde")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📅 Jour", simulation.jour, "🌙 Nuit" if simulation.est_la_nuit() else "☀️ Jour")
    c2.metric("🐾 Population", simulation.population_actuelle())
    c3.metric("👶 Naissances", simulation.nb_naissances)
    c4.metric("💀 Morts", simulation.nb_morts)
    c5.metric("🍃 Nourriture", len(simulation.nourriture))

    # Les onglets évitent d'avoir à faire défiler la page pour passer de la carte aux stats.
    onglet_carte, onglet_genetique = st.tabs(["🗺️ Carte du monde", "🧬 Statistiques génétiques"])

    with onglet_carte:
        figure, axes = plt.subplots(figsize=(8, 7))
        axes.set_xlim(0, simulation.largeur)
        axes.set_ylim(0, simulation.hauteur)
        axes.set_title(f"Jour {simulation.jour}")

        if simulation.est_la_nuit():
            axes.set_facecolor("black")

        nourriture_x = [aliment["x"] for aliment in simulation.nourriture]
        nourriture_y = [aliment["y"] for aliment in simulation.nourriture]
        axes.scatter(nourriture_x, nourriture_y, c="green", s=10)

        creatures_x = [creature.x for creature in simulation.creatures]
        creatures_y = [creature.y for creature in simulation.creatures]
        # Les bébés sont orange ; les adultes sont toujours bleus, même la nuit.
        couleurs_creatures = [
            "orange" if creature.age < 5 else "blue"
            for creature in simulation.creatures
        ]
        axes.scatter(creatures_x, creatures_y, c=couleurs_creatures, s=40)

        legendes = [
            Line2D([0], [0], marker="o", color="w", markerfacecolor="green",
                   markersize=8, label="🍃 Nourriture"),
            Line2D([0], [0], marker="o", color="w", markerfacecolor="orange",
                   markersize=8, label="🧒 Bébé (moins de 5 jours)"),
            Line2D([0], [0], marker="o", color="w", markerfacecolor="blue",
                   markersize=8, label="🐾 Adulte"),
        ]
        axes.legend(handles=legendes, loc="upper right")
        st.pyplot(figure, use_container_width=False)
        plt.close(figure)

    with onglet_genetique:
        if simulation.caracteristiques_aleatoires:
            st.caption(
                "Les chiffres concernent les monstres vivants. "
                "L'intensité moyenne est calculée uniquement chez ceux qui possèdent le caractère."
            )
            st.dataframe(
                simulation.statistiques_genetiques(),
                hide_index=True,
                use_container_width=True,
            )
        else:
            st.info(
                "Aucun caractère génétique n'a été activé pour ce monde. "
                "Coche des caractères dans les réglages avant de créer une nouvelle simulation."
            )

    if simulation.population_actuelle() == 0:
        st.error("💀 Toutes les créatures sont mortes... Clique sur Nouvelle simulation pour recommencer.")
