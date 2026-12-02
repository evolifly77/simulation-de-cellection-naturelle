# app.py
# Interface du site EVOLUTION SIMULATOR.

import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from simulation import Simulation
from streamlit_autorefresh import st_autorefresh
from creature import NOMS_CARACTERISTIQUES, PLAGES_CARACTERISTIQUES


# Configuration de la page.
st.set_page_config(page_title="EVOLUTION SIMULATOR", page_icon="🧬")
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

# Le site se rafraîchit toutes les 0,5 seconde.
st_autorefresh(interval=500, key="horloge")

# Mémoire de la simulation et de la pause.
if "simulation" not in st.session_state:
    st.session_state.simulation = None
if "en_pause" not in st.session_state:
    st.session_state.en_pause = False

# Réglages.
vitesse = st.slider("⚡ Vitesse (étapes par mise à jour)", 1, 10, 1)
multiplier_nourriture = st.number_input(
    "🍃 Multiplicateur de nourriture",
    min_value=0.5,
    max_value=5.0,
    value=1.0,
    step=0.5,
)

# Choix des caractéristiques génétiques de départ.
st.subheader("🧬 Caractéristiques génétiques")
st.caption(
    "Coche les caractéristiques qui auront des valeurs aléatoires "
    "pour les monstres du début du monde. Les plages min/max se règlent dans creature.py."
)

caracteristiques_selectionnees = []
colonnes_genes = st.columns(2)

for index, (nom, nom_affiche) in enumerate(NOMS_CARACTERISTIQUES.items()):
    with colonnes_genes[index % 2]:
        if st.checkbox(
            nom_affiche,
            value=False,
            key=f"gene_{nom}",
            help=(
                f"Valeurs possibles : {PLAGES_CARACTERISTIQUES[nom][0]} "
                f"à {PLAGES_CARACTERISTIQUES[nom][1]}"
            ),
        ):
            caracteristiques_selectionnees.append(nom)

if caracteristiques_selectionnees:
    noms = [NOMS_CARACTERISTIQUES[nom] for nom in caracteristiques_selectionnees]
    st.caption("Caractéristiques activées : " + ", ".join(noms))
else:
    st.caption("Aucune caractéristique cochée : tous les monstres auront les valeurs normales.")

# Boutons de contrôle.
colonne1, colonne2, colonne3 = st.columns(3)

with colonne1:
    if st.button("▶️ Nouvelle simulation"):
        st.session_state.simulation = Simulation(
            multiplier_nourriture=multiplier_nourriture,
            caracteristiques_aleatoires=caracteristiques_selectionnees,
        )
        st.session_state.en_pause = False

with colonne2:
    texte_bouton = "▶️ Reprendre" if st.session_state.en_pause else "⏸️ Pause"
    if st.button(texte_bouton):
        st.session_state.en_pause = not st.session_state.en_pause

with colonne3:
    if st.button("🔄 Réinitialiser"):
        st.session_state.simulation = None
        st.session_state.en_pause = False

simulation = st.session_state.simulation

if simulation is None:
    st.info("Clique sur **▶️ Nouvelle simulation** pour commencer !")

else:
    # Le multiplicateur peut être ajusté pendant la simulation.
    simulation.multiplier_nourriture = multiplier_nourriture

    # Avancement du monde.
    if not st.session_state.en_pause:
        for _ in range(vitesse):
            simulation.etape_de_journee()

    # Statistiques générales.
    st.subheader("📊 Statistiques du monde")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(
        "📅 Jour",
        simulation.jour,
        "🌙 Nuit" if simulation.est_la_nuit() else "☀️ Jour",
    )
    c2.metric("🐾 Population", simulation.population_actuelle())
    c3.metric("👶 Naissances", simulation.nb_naissances)
    c4.metric("💀 Morts", simulation.nb_morts)
    c5.metric("🍃 Nourriture", len(simulation.nourriture))

    # Statistiques génétiques des créatures vivantes.
    if simulation.caracteristiques_aleatoires:
        st.subheader("🧬 Statistiques génétiques")
        st.caption(
            "Les statistiques portent sur les monstres vivants. "
            "'Avec variation' compte ceux dont la valeur est différente de la valeur normale."
        )
        statistiques = simulation.statistiques_genetiques()
        st.dataframe(
            statistiques,
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.info("Active une ou plusieurs caractéristiques génétiques avant de lancer un monde pour voir les statistiques génétiques.")

    # Carte du monde.
    st.subheader("🗺️ Carte du monde")
    figure, axes = plt.subplots(figsize=(8, 8))
    axes.set_xlim(0, simulation.largeur)
    axes.set_ylim(0, simulation.hauteur)
    axes.set_title(f"Jour {simulation.jour}")

    if simulation.est_la_nuit():
        axes.set_facecolor("black")

    # Nourriture.
    nourriture_x = [aliment["x"] for aliment in simulation.nourriture]
    nourriture_y = [aliment["y"] for aliment in simulation.nourriture]
    axes.scatter(nourriture_x, nourriture_y, c="green", s=10)

    # Bébés orange, adultes toujours bleus, même pendant la nuit.
    creatures_x = [creature.x for creature in simulation.creatures]
    creatures_y = [creature.y for creature in simulation.creatures]
    couleurs_creatures = [
        "orange" if creature.age < 5 else "blue"
        for creature in simulation.creatures
    ]
    axes.scatter(creatures_x, creatures_y, c=couleurs_creatures, s=40)

    legendes = [
        Line2D(
            [0], [0], marker="o", color="w", markerfacecolor="green",
            markersize=8, label="🍃 Nourriture"
        ),
        Line2D(
            [0], [0], marker="o", color="w", markerfacecolor="orange",
            markersize=8, label="🧒 Bébé (moins de 5 jours)"
        ),
        Line2D(
            [0], [0], marker="o", color="w", markerfacecolor="blue",
            markersize=8, label="🐾 Adulte"
        ),
    ]
    axes.legend(handles=legendes, loc="upper right")

    st.pyplot(figure)
    plt.close(figure)

    if simulation.population_actuelle() == 0:
        st.error("💀 Toutes les créatures sont mortes... Clique sur ▶️ Nouvelle simulation !")
