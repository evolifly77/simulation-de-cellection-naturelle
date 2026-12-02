# app.py
# Ce fichier crée le site web avec Streamlit.

import streamlit as st
import matplotlib.pyplot as plt
from simulation import Simulation
from streamlit_autorefresh import st_autorefresh

# Configuration de la page
st.set_page_config(page_title="EVOLUTION SIMULATOR", page_icon="🧬")
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

# Le site se rafraîchit tout seul toutes les 0.5 secondes : c'est le temps qui passe !
st_autorefresh(interval=500, key="horloge")

# Streamlit relit le fichier à chaque clic.
# On garde donc la simulation en mémoire avec st.session_state.
if "simulation" not in st.session_state:
    st.session_state.simulation = None

# Le réglage de la vitesse et le pause
vitesse = st.slider("⚡ Vitesse (étapes par mise à jour)", 1, 4, 1)
en_pause = st.checkbox("⏸️ Pause")
# Le multiplicateur de nourriture : 1 = juste assez, 2 = deux fois plus...
multiplier_nourriture = st.number_input("🍃 Multiplicateur de nourriture", 0.5, 5.0, 1.0, 0.5)

colonne1, colonne2 = st.columns(2)
with colonne1:
    if st.button("▶️ Nouvelle simulation"):
        st.session_state.simulation = Simulation()

with colonne2:
    if st.button("🔄 Réinitialiser"):
        st.session_state.simulation = None

simulation = st.session_state.simulation


if simulation is None:
    st.info("Clique sur **▶️ Nouvelle simulation** pour commencer !")
else:
    # On applique le multiplicateur choisi
    simulation.multiplier_nourriture = multiplier_nourriture

    # On fait avancer la simulation, sauf si elle est en pause
    if not en_pause:
        for numero_etape in range(vitesse):
            simulation.etape_de_journee()

    # Les compteurs
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📅 Jour", simulation.jour, "🌙 Nuit" if simulation.est_la_nuit() else "☀️ Jour")
    c2.metric("🐾 Population", simulation.population_actuelle())
    c3.metric("💀 Morts", simulation.nb_morts)
    c4.metric("🍃 Nourriture", len(simulation.nourriture))
    c5.metric("👶 Naissances", simulation.nb_naissances)
    
    # La carte du monde
    st.subheader("🗺️ Carte du monde")
    figure, axes = plt.subplots(figsize=(8, 8))
    axes.set_xlim(0, simulation.largeur)
    axes.set_ylim(0, simulation.hauteur)
    axes.set_title(f"Jour {simulation.jour}")

    # La nuit, le fond devient noir
    if simulation.est_la_nuit():
        axes.set_facecolor("black")

    # La nourriture en vert
    nourriture_x = [aliment["x"] for aliment in simulation.nourriture]
    nourriture_y = [aliment["y"] for aliment in simulation.nourriture]
    axes.scatter(nourriture_x, nourriture_y, c="green", s=10, label="Nourriture")

    # Les créatures : orange si bébé (moins de 5 jours), sinon bleu/blanc la nuit
    creatures_x = [creature.x for creature in simulation.creatures]
    creatures_y = [creature.y for creature in simulation.creatures]
    couleurs_creatures = []
    for creature in simulation.creatures:
        if creature.age < 5:
            couleurs_creatures.append("orange")  # les bébés
        elif simulation.est_la_nuit():
            couleurs_creatures.append("white")
        else:
            couleurs_creatures.append("blue")
    axes.scatter(creatures_x, creatures_y, c=couleurs_creatures, s=40, label="Créatures")
    
    axes.legend()
    st.pyplot(figure)

    # Message de fin de partie
    if simulation.population_actuelle() == 0:
        st.error("💀 Toutes les créatures sont mortes... Clique sur ▶️ Nouvelle simulation !")
