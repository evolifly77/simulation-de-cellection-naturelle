# app.py
# Ce fichier crée le site web avec Streamlit.
d
import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D  # pour dessiner une légende fixe
from simulation import Simulation
from streamlit_autorefresh import st_autorefresh

# Configuration de la page
st.set_page_config(page_title="EVOLUTION SIMULATOR", page_icon="🧬")
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

# Le site se rafraîchit tout seul toutes les 0.5 secondes : c'est le temps qui passe !
st_autorefresh(interval=500, key="horloge")

# Streamlit relit le fichier à chaque clic.
# On garde donc la simulation et l'état de la pause en mémoire.
if "simulation" not in st.session_state:
    st.session_state.simulation = None
if "en_pause" not in st.session_state:
    st.session_state.en_pause = False

# Le réglage de la vitesse
vitesse = st.slider("⚡ Vitesse (étapes par mise à jour)", 1, 10, 1)
# Le multiplicateur de nourriture : 1 = juste assez, 2 = deux fois plus...
multiplier_nourriture = st.number_input("🍃 Multiplicateur de nourriture", 0.5, 5.0, 1.0, 0.5)

# Les boutons de contrôle, côte à côte
colonne1, colonne2, colonne3 = st.columns(3)
with colonne1:
    if st.button("▶️ Nouvelle simulation"):
        st.session_state.simulation = Simulation()
with colonne2:
    # Le bouton change de texte selon qu'on est en pause ou pas
    texte_bouton = "▶️ Reprendre" if st.session_state.en_pause else "⏸️ Pause"
    if st.button(texte_bouton):
        st.session_state.en_pause = not st.session_state.en_pause
with colonne3:
    if st.button("🔄 Réinitialiser"):
        st.session_state.simulation = None

simulation = st.session_state.simulation

if simulation is None:
    st.info("Clique sur **▶️ Nouvelle simulation** pour commencer !")
else:
    # On applique le multiplicateur choisi
    simulation.multiplier_nourriture = multiplier_nourriture

    # On fait avancer la simulation, sauf si elle est en pause
    if not st.session_state.en_pause:
        for numero_etape in range(vitesse):
            simulation.etape_de_journee()

    # Les compteurs
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📅 Jour", simulation.jour, "🌙 Nuit" if simulation.est_la_nuit() else "☀️ Jour")
    c2.metric("🐾 Population", simulation.population_actuelle())
    c3.metric("👶 Naissances", simulation.nb_naissances)
    c4.metric("💀 Morts", simulation.nb_morts)
    c5.metric("🍃 Nourriture", len(simulation.nourriture))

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
    axes.scatter(nourriture_x, nourriture_y, c="green", s=10)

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
    axes.scatter(creatures_x, creatures_y, c=couleurs_creatures, s=40)

    # Légende fixe : écrite une seule fois, elle ne bouge plus jamais
    legendes = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="green", markersize=8, label="🍃 Nourriture"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="orange", markersize=8, label="🧒 Bébé (moins de 5 jours)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="blue", markersize=8, label="🐾 Adulte"),
    ]
    axes.legend(handles=legendes, loc="upper right")

    st.pyplot(figure)

    # Message de fin de partie
    if simulation.population_actuelle() == 0:
        st.error("💀 Toutes les créatures sont mortes... Clique sur ▶️ Nouvelle simulation !")
