# app.py
# Interface web d'EVOLUTION SIMULATOR.

import streamlit as st
import plotly.graph_objects as go
from simulation import Simulation
from creature import NOMS_CARACTERISTIQUES, PLAGES_CARACTERISTIQUES, PROBABILITES_CARACTERISTIQUES

st.set_page_config(page_title="EVOLUTION SIMULATOR", page_icon="🧬", layout="wide")
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

if "simulation" not in st.session_state:
    st.session_state.simulation = None
if "en_pause" not in st.session_state:
    st.session_state.en_pause = False
if "monstre_selectionne" not in st.session_state:
    st.session_state.monstre_selectionne = None

with st.sidebar:
    st.header("⚙️ Réglages du monde")
    vitesse = st.slider("⚡ Vitesse", 1, 10, 1)
    nb_creatures_depart = st.slider("🐾 Monstres au départ", 2, 200, 20, 2)
    taille_carte = st.slider("🔎 Taille de la carte", 40, 100, 75, 5, help="Réduis ce réglage pour afficher une carte plus petite et voir plus facilement tout le monde.")
    multiplier_nourriture = st.number_input(
        "🍃 Multiplicateur de nourriture", min_value=0.5, max_value=5.0,
        value=1.0, step=0.5,
    )
    st.divider()
    st.subheader("🧬 Caractéristiques génétiques")
    st.caption("Coche les caractères qui peuvent apparaître dans la population de départ.")
    caracteristiques_selectionnees = []
    for nom, nom_affiche in NOMS_CARACTERISTIQUES.items():
        minimum, maximum = PLAGES_CARACTERISTIQUES[nom]
        probabilite = int(PROBABILITES_CARACTERISTIQUES[nom] * 100)
        if st.checkbox(
            f"{nom_affiche} ({probabilite} %) ",
            value=False,
            key=f"gene_{nom}",
            help=f"Valeurs possibles : {minimum} à {maximum}. Probabilité réglée dans creature.py.",
        ):
            caracteristiques_selectionnees.append(nom)

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("▶️ Nouvelle simulation", use_container_width=True):
        st.session_state.simulation = Simulation(
            nb_creatures_depart=nb_creatures_depart,
            multiplier_nourriture=multiplier_nourriture,
            caracteristiques_aleatoires=caracteristiques_selectionnees,
        )
        st.session_state.en_pause = False
        st.session_state.monstre_selectionne = None
with col2:
    bouton_pause = "▶️ Reprendre" if st.session_state.en_pause else "⏸️ Pause"
    if st.button(bouton_pause, use_container_width=True):
        st.session_state.en_pause = not st.session_state.en_pause
with col3:
    if st.button("🔄 Réinitialiser", use_container_width=True):
        st.session_state.simulation = None
        st.session_state.en_pause = False
        st.session_state.monstre_selectionne = None

@st.fragment(run_every="750ms")
def afficher_simulation():
    simulation = st.session_state.simulation
    if simulation is None:
        st.info("Choisis les réglages dans la barre latérale, puis clique sur **Nouvelle simulation**.")
    else:
        simulation.multiplier_nourriture = multiplier_nourriture
        if not st.session_state.en_pause:
            for _ in range(vitesse):
                simulation.etape_de_journee()

        sexes = simulation.statistiques_sexes()
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        c1.metric("📅 Jour", simulation.jour, "🌙 Nuit" if simulation.est_la_nuit() else "☀️ Jour")
        c2.metric("🐾 Population", simulation.population_actuelle())
        c3.metric("👶 Naissances", simulation.nb_naissances)
        c4.metric("💀 Morts", simulation.nb_morts)
        c5.metric("🍃 Nourriture", len(simulation.nourriture))
        c6.metric("⚥ Mâles / Femelles", f"{sexes['Mâles']} / {sexes['Femelles']}")

        onglet_carte, onglet_stats = st.tabs(["🗺️ Carte du monde", "📊 Statistiques"])
        with onglet_carte:
            st.caption("Clique sur un monstre pour ouvrir sa fiche individuelle.")
            nourriture_x = [a["x"] for a in simulation.nourriture]
            nourriture_y = [a["y"] for a in simulation.nourriture]
            vivantes = [c for c in simulation.creatures if c.vivant]
            couleurs = ["#F39C12" if c.age < 5 else "#2471A3" for c in vivantes]
            tailles = [max(8, min(22, 9 * c.taille)) for c in vivantes]
            ids = [c.id for c in vivantes]
            infos_hover = []
            for creature in vivantes:
                lignes_hover = [
                    f"<b>Monstre #{creature.id}</b>",
                    f"Sexe : {creature.sexe}",
                    f"Âge : {creature.age} jour(s)",
                    f"Énergie : {creature.energie:.1f} / {creature.energie_max:.1f}",
                    f"Mère : #{creature.mere_id}" if creature.mere_id is not None else "Mère : inconnue",
                    f"Père : #{creature.pere_id}" if creature.pere_id is not None else "Père : inconnu",
                    "<b>Caractéristiques génétiques :</b>",
                ]
                for nom, nom_affiche in NOMS_CARACTERISTIQUES.items():
                    valeur = getattr(creature, nom)
                    if nom in creature.genes:
                        origine = creature.origine_caracteristiques.get(nom, "Origine inconnue")
                        lignes_hover.append(
                            f"• {nom_affiche} : {valeur:.2f} — {origine}"
                        )
                    else:
                        lignes_hover.append(f"• {nom_affiche} : caractère absent")
                infos_hover.append("<br>".join(lignes_hover))

            figure = go.Figure()
            figure.add_trace(go.Scatter(
                x=nourriture_x, y=nourriture_y, mode="markers", name="Nourriture",
                marker=dict(color="green", size=5, opacity=0.75), hoverinfo="skip",
            ))
            figure.add_trace(go.Scatter(
                x=[c.x for c in vivantes], y=[c.y for c in vivantes],
                mode="markers", name="Monstres",
                marker=dict(color=couleurs, size=tailles, line=dict(width=1, color="white")),
                customdata=[[identifiant] for identifiant in ids],
                text=infos_hover, hovertemplate="%{text}<extra></extra>",
            ))
            # La carte prend toute la largeur disponible. Le curseur réduit aussi
            # sa hauteur : avec les axes à la même échelle, le monde entier rétrécit.
            hauteur_affichage = int(650 * taille_carte / 100)
            figure.update_layout(
                autosize=True,
                height=hauteur_affichage,
                uirevision="carte-stable",
                margin=dict(l=20, r=20, t=35, b=20),
                xaxis=dict(range=[0, simulation.largeur], title="", showgrid=False, zeroline=False),
                yaxis=dict(range=[0, simulation.hauteur], title="", showgrid=False, zeroline=False, scaleanchor="x", scaleratio=1),
                plot_bgcolor="#111111" if simulation.est_la_nuit() else "#EAF2F8",
                paper_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            )
            selection = st.plotly_chart(
                figure, use_container_width=True, key="carte_monstres",
                on_select="rerun", selection_mode="points",
            )
            try:
                points = selection.selection.points
                if points:
                    donnees = points[0].get("customdata")
                    if donnees:
                        st.session_state.monstre_selectionne = int(donnees[0])
            except (AttributeError, TypeError, KeyError, ValueError):
                pass

            identifiant = st.session_state.monstre_selectionne
            monstre = simulation.obtenir_creature(identifiant) if identifiant is not None else None
            if monstre is not None:
                st.divider()
                st.subheader(f"🔎 Fiche du monstre #{monstre.id}")
                if not monstre.vivant:
                    st.warning("Ce monstre est mort, mais ses informations sont conservées.")
                a, b, c, d = st.columns(4)
                a.metric("Sexe", "♂️ Mâle" if monstre.sexe == "Mâle" else "♀️ Femelle")
                b.metric("Âge", f"{monstre.age} jour(s)")
                c.metric("Énergie", f"{monstre.energie:.1f} / {monstre.energie_max:.1f}")
                d.metric("Taille", f"{monstre.taille:.2f}")
                st.write(f"**Mère :** #{monstre.mere_id}" if monstre.mere_id is not None else "**Mère :** inconnue (monstre de départ)")
                st.write(f"**Père :** #{monstre.pere_id}" if monstre.pere_id is not None else "**Père :** inconnu (monstre de départ)")
                lignes = []
                for nom, nom_affiche in NOMS_CARACTERISTIQUES.items():
                    valeur = getattr(monstre, nom)
                    origine = monstre.origine_caracteristiques.get(nom, "Valeur normale")
                    lignes.append({
                        "Caractéristique": nom_affiche,
                        "Valeur": round(valeur, 2),
                        "Possède le caractère": "Oui" if nom in monstre.genes else "Non",
                        "Origine": origine,
                    })
                st.dataframe(lignes, hide_index=True, use_container_width=True)
            else:
                st.info("Sélectionne un monstre sur la carte pour voir sa fiche.")

        with onglet_stats:
            st.subheader("⚥ Répartition des sexes")
            sx1, sx2, sx3, sx4 = st.columns(4)
            sx1.metric("♂️ Mâles", sexes["Mâles"])
            sx2.metric("♂️ Part des mâles", f"{sexes['% mâles']} %")
            sx3.metric("♀️ Femelles", sexes["Femelles"])
            sx4.metric("♀️ Part des femelles", f"{sexes['% femelles']} %")
            st.subheader("🧬 Statistiques génétiques")
            if simulation.caracteristiques_aleatoires:
                st.dataframe(simulation.statistiques_genetiques(), hide_index=True, use_container_width=True)
            else:
                st.info("Aucune caractéristique génétique n'a été activée pour ce monde.")

        if simulation.population_actuelle() == 0:
            st.error("💀 Toutes les créatures sont mortes... Lance une nouvelle simulation !")


afficher_simulation()
