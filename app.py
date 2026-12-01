# app.py
# Ce fichier crée le site web avec Streamlit.

import streamlit as st
import matplotlib.pyplot as plt
from simulation import Simulation

# Configuration de la page
st.set_page_config(page_title="EVOLUTION SIMULATOR", page_icon="🧬")
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

# Streamlit relit le fichier à chaque clic.
# On garde donc la simulation en mémoire avec st.session_state.
if "simulation" not in st.session_state:
    st.session_state.simulation = None

# Boutons de contrôle
colonne1, colonne2, colonne3 = st.columns(3)
with colonne1:
    if st.button("▶️ Nouvelle simulation"):
        st.session_state.simulation = Simulation()
with colonne2:
    if st.button("⏭️ Avancer d'un jour"):
        if st.session_state.simulation is not None:
            st.session_state.simulation.passer_un_jour()
with colonne3:
    if st.button("🔄 Réinitialiser"):
        st.session_state.simulation = None

simulation = st.session_state.simulation

if simulation is None:
    st.info("Clique sur **▶️ Nouvelle simulation** pour commencer !")
else:
    # Les compteurs
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📅 Jour", simulation.jour)
    c2.metric("🐾 Population", simulation.population_actuelle())
    c3.metric("💀 Morts", simulation.nb_morts)
    c4.metric("🍃 Nourriture", len(simulation.nourriture))

    # La carte du monde
    st.subheader("🗺️ Carte du monde")
    figure, axes = plt.subplots(figsize=(8, 8))
    axes.set_xlim(0, simulation.largeur)
    axes.set_ylim(0, simulation.hauteur)
    axes.set_title(f"Jour {simulation.jour}")

    # La nourriture en vert
    nourriture_x = [aliment["x"] for aliment in simulation.nourriture]
    nourriture_y = [aliment["y"] for aliment in simulation.nourriture]
    axes.scatter(nourriture_x, nourriture_y, c="green", s=10, label="Nourriture")

    # Les créatures en bleu
    creatures_x = [creature.x for creature in simulation.creatures]
    creatures_y = [creature.y for creature in simulation.creatures]
    axes.scatter(creatures_x, creatures_y, c="blue", s=40, label="Créatures")

    axes.legend()
    st.pyplot(figure)

    # Message de fin de partie
    if simulation.population_actuelle() == 0:
        st.error("💀 Toutes les créatures sont mortes... Clique sur ▶️ Nouvelle simulation !")