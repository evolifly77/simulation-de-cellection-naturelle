# app.py
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

from simulation import Simulation
from creature import NOMS_CARACTERISTIQUES, PLAGES_CARACTERISTIQUES, PROBABILITES_CARACTERISTIQUES

st.set_page_config(page_title="EVOLUTION SIMULATOR", page_icon="🧬", layout="wide")
st.title("🧬 EVOLUTION SIMULATOR")
st.caption("EVOLUTION SIMULATOR — par evolifly77 🧬")

DOSSIER_CARTE = Path(__file__).resolve().parent / "carte_component"
if not (DOSSIER_CARTE / "index.html").is_file():
    st.error("Le composant de la carte est introuvable. Il faut placer index.html dans le dossier carte_component, à côté de app.py.")
    st.code("app.py\ncreature.py\nsimulation.py\nrequirements.txt\ncarte_component/\n    index.html")
    st.stop()

afficher_carte = components.declare_component("evolution_simulator_carte_persistante_v2", path=str(DOSSIER_CARTE))

if "simulation" not in st.session_state:
    st.session_state.simulation = None
if "en_pause" not in st.session_state:
    st.session_state.en_pause = False
if "monstre_selectionne" not in st.session_state:
    st.session_state.monstre_selectionne = None

with st.sidebar:
    st.header("⚙️ Réglages du monde")
    vitesse = st.slider("⚡ Vitesse", 1, 10, 1)
    nb_creatures_depart = st.slider("🐾 Monstres au départ", 2, 100, 20, 2)
    taille_carte = st.slider("🔎 Taille de la carte", 40, 100, 75, 5)
    multiplier_nourriture = st.number_input("🍃 Multiplicateur de nourriture", min_value=0.5, max_value=10.0, value=1.0, step=0.5)
    st.divider()
    st.subheader("🧬 Caractéristiques génétiques")
    caracteristiques_selectionnees = []
    for nom, nom_affiche in NOMS_CARACTERISTIQUES.items():
        minimum, maximum = PLAGES_CARACTERISTIQUES[nom]
        probabilite = int(PROBABILITES_CARACTERISTIQUES[nom] * 100)
        if st.checkbox(f"{nom_affiche} ({probabilite} %)", value=False, key=f"gene_{nom}", help=f"Valeurs possibles : {minimum} à {maximum}."):
            caracteristiques_selectionnees.append(nom)

c1, c2, c3 = st.columns(3)
with c1:
    if st.button("▶️ Nouvelle simulation", use_container_width=True):
        st.session_state.simulation = Simulation(nb_creatures_depart=nb_creatures_depart, multiplier_nourriture=multiplier_nourriture, caracteristiques_aleatoires=caracteristiques_selectionnees)
        st.session_state.en_pause = False
        st.session_state.monstre_selectionne = None
with c2:
    if st.button("▶️ Reprendre" if st.session_state.en_pause else "⏸️ Pause", use_container_width=True):
        st.session_state.en_pause = not st.session_state.en_pause
with c3:
    if st.button("🔄 Réinitialiser", use_container_width=True):
        st.session_state.simulation = None
        st.session_state.en_pause = False
        st.session_state.monstre_selectionne = None

@st.fragment(run_every="750ms")
def afficher_simulation():
    simulation = st.session_state.simulation
    if simulation is None:
        st.info("Choisis les réglages dans la barre latérale, puis clique sur Nouvelle simulation.")
        return
    simulation.multiplier_nourriture = multiplier_nourriture
    if not st.session_state.en_pause:
        for _ in range(vitesse):
            simulation.etape_de_journee()

    sexes = simulation.statistiques_sexes()
    m = st.columns(6)
    m[0].metric("📅 Jour", simulation.jour, "🌙 Nuit" if simulation.est_la_nuit() else "☀️ Jour")
    m[1].metric("🐾 Population", simulation.population_actuelle())
    m[2].metric("👶 Naissances", simulation.nb_naissances)
    m[3].metric("💀 Morts", simulation.nb_morts)
    m[4].metric("🍃 Nourriture", len(simulation.nourriture))
    m[5].metric("♂️ / ♀️", f"{sexes['Mâles']} / {sexes['Femelles']}")

    onglet_carte, onglet_stats, onglet_historique = st.tabs(["🗺️ Carte du monde", "🧬 Statistiques actuelles", "📈 Évolution au fil des jours"])
    with onglet_carte:
        st.caption("Survole un monstre pour voir ses informations. Clique dessus pour garder sa fiche ouverte.")
        monstres_donnees = []
        for creature in simulation.creatures:
            if not creature.vivant:
                continue
            genes = []
            for nom, nom_affiche in NOMS_CARACTERISTIQUES.items():
                if nom in creature.genes:
                    genes.append(f"{nom_affiche} : {getattr(creature, nom):.2f} — {creature.origine_caracteristiques.get(nom, 'Origine inconnue')}")
                else:
                    genes.append(f"{nom_affiche} : caractère absent")
            monstres_donnees.append({
                "id": creature.id, "x": creature.x, "y": creature.y,
                "sexe": creature.sexe, "age": creature.age,
                "energie": round(creature.energie, 1), "energie_max": round(creature.energie_max, 1),
                "mere_id": creature.mere_id, "pere_id": creature.pere_id,
                "couleur": "#F39C12" if creature.age < 5 else "#2471A3",
                "rayon": max(4, min(10, 5 * creature.taille)), "genes": genes,
            })
        aliments = [{"id": i, "x": a["x"], "y": a["y"]} for i, a in enumerate(simulation.nourriture)]
        selection = afficher_carte(monstres=monstres_donnees, nourriture=aliments, largeur=simulation.largeur, hauteur=simulation.hauteur, hauteur_affichage=int(650 * taille_carte / 100), key="carte_persistante_v2", default=None)
        if selection is not None:
            try: st.session_state.monstre_selectionne = int(selection)
            except (TypeError, ValueError): pass
        identifiant = st.session_state.monstre_selectionne
        monstre = simulation.obtenir_creature(identifiant) if identifiant is not None else None
        if monstre is not None:
            st.divider()
            st.subheader(f"🔎 Fiche du monstre #{monstre.id}")
            if not monstre.vivant: st.warning("Ce monstre est mort, mais ses informations sont conservées.")
            a, b, c, d = st.columns(4)
            a.metric("Sexe", "♂️ Mâle" if monstre.sexe == "Mâle" else "♀️ Femelle")
            b.metric("Âge", f"{monstre.age} jour(s)")
            c.metric("Énergie", f"{monstre.energie:.1f} / {monstre.energie_max:.1f}")
            d.metric("Taille", f"{monstre.taille:.2f}")
            st.write(f"**Mère :** #{monstre.mere_id}" if monstre.mere_id is not None else "**Mère :** inconnue (population de départ)")
            st.write(f"**Père :** #{monstre.pere_id}" if monstre.pere_id is not None else "**Père :** inconnu (population de départ)")
            lignes = [{"Caractéristique": nom_affiche, "Valeur": round(getattr(monstre, nom), 2), "Possède le caractère": "Oui" if nom in monstre.genes else "Non", "Origine": monstre.origine_caracteristiques.get(nom, "Valeur normale")} for nom, nom_affiche in NOMS_CARACTERISTIQUES.items()]
            st.dataframe(lignes, hide_index=True, use_container_width=True)
        else:
            st.info("Sélectionne un monstre sur la carte pour voir sa fiche.")

    with onglet_stats:
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("♂️ Mâles", sexes["Mâles"])
        s2.metric("♂️ Part des mâles", f"{sexes['% mâles']} %")
        s3.metric("♀️ Femelles", sexes["Femelles"])
        s4.metric("♀️ Part des femelles", f"{sexes['% femelles']} %")
        st.subheader("🧬 Statistiques génétiques")
        if simulation.caracteristiques_aleatoires:
            st.dataframe(simulation.statistiques_genetiques(), hide_index=True, use_container_width=True)
        else:
            st.info("Aucune caractéristique génétique activée pour ce monde.")

    with onglet_historique:
        historique = pd.DataFrame(simulation.historique_stats)
        if len(historique) < 2:
            st.info("Les graphiques apparaîtront après deux journées complètes.")
        else:
            h = historique.set_index("Jour")

            st.caption("🐾 Population totale du monde.")
            st.line_chart(h["Population"], color="#2471A3")

            col_gauche, col_droite = st.columns(2)
            with col_gauche:
                st.caption("♂️♀️ Répartition mâles / femelles.")
                st.line_chart(h[["Mâles", "Femelles"]])
            with col_droite:
                st.caption("🧒 Bébés (moins de 5 jours) et nourriture disponible.")
                st.line_chart(h[["Bébés", "Nourriture"]])

            st.caption("📅 Événements de chaque journée : naissances et morts du jour (pas les cumuls).")
            evenements = pd.DataFrame({
                "Naissances du jour": h["Naissances cumulées"].diff().fillna(historique["Naissances cumulées"].iloc[0]),
                "Morts du jour": h["Morts cumulés"].diff().fillna(historique["Morts cumulés"].iloc[0]),
            })
            st.bar_chart(evenements)

            colonnes_pct = [c for c in h.columns if c.startswith("% ")]
            if colonnes_pct:
                st.caption("🧬 Part de la population possédant chaque gène.")
                st.line_chart(h[colonnes_pct])

            colonnes_moy = [c for c in h.columns if c.startswith("Moyenne ")]
            if colonnes_moy:
                st.caption("📏 Intensité moyenne de chaque gène.")
                st.line_chart(h[colonnes_moy])

            with st.expander("🗂️ Voir le tableau complet"):
                st.dataframe(historique, use_container_width=True)

    if simulation.population_actuelle() == 0:
        st.error("💀 Toutes les créatures sont mortes... Lance une nouvelle simulation.")

afficher_simulation()
