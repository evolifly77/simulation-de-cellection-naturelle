# simulation.py
# Ce fichier gère le monde, les créatures, la reproduction et les statistiques.

import random
from environnements import ENVIRONNEMENTS
from creature import (
    Creature,
    PLAGES_CARACTERISTIQUES,
    VALEURS_DEFAUT,
    NOMS_CARACTERISTIQUES,
)


class Simulation:
    ETAPES_PAR_JOUR = 120
    ETAPES_PAR_NUIT = 120

    def __init__(
        self,
        nb_creatures_depart=20,
        largeur=100,
        hauteur=100,
        multiplier_nourriture=1.0,
        caracteristiques_aleatoires=None,
    ):
        self.largeur = largeur
        self.hauteur = hauteur
        self.multiplier_nourriture = multiplier_nourriture
        self.caracteristiques_aleatoires = set(caracteristiques_aleatoires or [])
        self.jour = 0
        self.tick = 0
        self.phase = "jour"
        self.environnement = "Plaine"
        self.creatures = []
        self.creatures_mortes = []  # les monstres morts y restent, pour leur fiche
        self.nourriture = []
        self.nb_morts = 0
        self.nb_naissances = 0
        self.prochain_id = 1

        for _ in range(nb_creatures_depart):
            self.creatures.append(self.creer_creature(
                random.uniform(0, self.largeur),
                random.uniform(0, self.hauteur),
            ))
        self.faire_pousser_nourriture()
        # Historique : une ligne au départ, puis une ligne à chaque nouveau jour.
        self.historique_stats = []
        self.enregistrer_statistiques_jour()

    def enregistrer_statistiques_jour(self):
        """Enregistre les principales statistiques à la fin d'une journée."""
        sexes = self.statistiques_sexes()
        vivantes = [c for c in self.creatures if c.vivant]
        total = len(vivantes)
        bebes = sum(1 for c in vivantes if c.age < 5)

        ligne = {
            "Jour": self.jour,
            "Population": total,
            "Mâles": sexes["Mâles"],
            "Femelles": sexes["Femelles"],
            "Bébés": bebes,
            "Nourriture": len(self.nourriture),
            "Naissances cumulées": self.nb_naissances,
            "Morts cumulés": self.nb_morts,
        }

        # Une colonne par gène activé : sa part dans la population et sa moyenne.
        for nom in self.caracteristiques_aleatoires:
            porteuses = [c for c in vivantes if nom in c.genes]
            valeurs = [getattr(c, nom) for c in porteuses]
            ligne["% " + NOMS_CARACTERISTIQUES[nom]] = round(len(porteuses) / total * 100, 1) if total else 0.0
            ligne["Moyenne " + NOMS_CARACTERISTIQUES[nom]] = round(sum(valeurs) / len(valeurs), 2) if valeurs else 0.0

        self.historique_stats.append(ligne)

    def creer_creature(self, x, y, sexe=None):
        creature = Creature(
            x=x,
            y=y,
            caracteristiques_aleatoires=self.caracteristiques_aleatoires,
            identifiant=self.prochain_id,
            sexe=sexe,
        )
        self.prochain_id += 1
        return creature

    def population_actuelle(self):
        return sum(1 for c in self.creatures if c.vivant)

    def statistiques_sexes(self):
        vivantes = [c for c in self.creatures if c.vivant]
        total = len(vivantes)
        males = sum(1 for c in vivantes if c.sexe == "Mâle")
        femelles = total - males
        return {
            "Mâles": males,
            "Femelles": femelles,
            "% mâles": round(males / total * 100, 1) if total else 0,
            "% femelles": round(femelles / total * 100, 1) if total else 0,
        }

    def faire_pousser_nourriture(self):
        quantite_environnement = ENVIRONNEMENTS[self.environnement]["nourriture"]
        quantite = round(self.population_actuelle() * self.multiplier_nourriture * quantite_environnement)
        quantite = max(1, quantite)
        for _ in range(quantite):
            self.nourriture.append({
                "x": random.uniform(0, self.largeur),
                "y": random.uniform(0, self.hauteur),
                "energie": 15,
                "age_cycles": 0,
            })

    def est_la_nuit(self):
        return self.phase == "nuit"

    def faire_reproduction(self):
        nouveaux_bebes = []
        deja_utilisees = set()
        adultes = [c for c in self.creatures if c.peut_se_reproduire(self.jour)]

        for creature in adultes:
            if creature in deja_utilisees:
                continue

            # Une femelle doit trouver un mâle, et inversement.
            partenaires = [
                autre for autre in adultes
                if autre is not creature
                and autre not in deja_utilisees
                and autre.sexe != creature.sexe
            ]
            partenaire = None
            meilleure_distance = 1.5 ** 2
            for autre in partenaires:
                dx = autre.x - creature.x
                dy = autre.y - creature.y
                distance2 = dx * dx + dy * dy
                if distance2 < meilleure_distance:
                    meilleure_distance = distance2
                    partenaire = autre

            if partenaire is None:
                continue

            mere = creature if creature.sexe == "Femelle" else partenaire
            pere = partenaire if creature.sexe == "Femelle" else creature

            mere.perdre_energie(25)
            pere.perdre_energie(25)
            mere.dernier_jour_reproduction = self.jour
            pere.dernier_jour_reproduction = self.jour
            deja_utilisees.add(mere)
            deja_utilisees.add(pere)

            for _ in range(random.randint(1, 3)):
                bebe = self.creer_creature(
                    x=(mere.x + pere.x) / 2 + random.uniform(-2, 2),
                    y=(mere.y + pere.y) / 2 + random.uniform(-2, 2),
                )
                bebe.mere_id = mere.id
                bebe.pere_id = pere.id
                # Les gènes tirés à la création sont remplacés par ceux hérités.
                bebe.genes.clear()
                bebe.mutations.clear()

                for nom in VALEURS_DEFAUT:
                    mere_a = nom in mere.genes
                    pere_a = nom in pere.genes
                    recoit_gene = False

                    if nom in self.caracteristiques_aleatoires:
                        if mere_a and pere_a:
                            recoit_gene = True
                        elif mere_a or pere_a:
                            recoit_gene = random.random() < 0.5

                    if recoit_gene:
                        valeur = (getattr(mere, nom) + getattr(pere, nom)) / 2
                        if nom in self.caracteristiques_aleatoires:
                            valeur *= random.uniform(0.9, 1.1)
                        minimum, maximum = PLAGES_CARACTERISTIQUES[nom]
                        valeur = max(minimum, min(maximum, valeur))
                        bebe.genes.add(nom)
                        if mere_a and pere_a:
                            origine = "Mère + père"
                        elif mere_a:
                            origine = "Mère"
                        else:
                            origine = "Père"
                        if nom in self.caracteristiques_aleatoires:
                            bebe.mutations.add(nom)
                            origine += " (variation possible de mutation)"
                    else:
                        valeur = VALEURS_DEFAUT[nom]
                        origine = "Aucun des deux / caractère absent"

                    if nom == "esperance_vie":
                        valeur = int(round(valeur))
                    setattr(bebe, nom, valeur)
                    bebe.origine_caracteristiques[nom] = origine

                bebe.energie_depart = min(bebe.energie_depart, bebe.energie_max)
                bebe.energie = bebe.energie_depart
                bebe.caracteristiques_aleatoires = set(self.caracteristiques_aleatoires)
                bebe.dernier_jour_reproduction = self.jour
                nouveaux_bebes.append(bebe)

        self.creatures.extend(nouveaux_bebes)
        self.nb_naissances += len(nouveaux_bebes)

    def statistiques_genetiques(self):
        vivantes = [c for c in self.creatures if c.vivant]
        total = len(vivantes)
        statistiques = []
        for nom in self.caracteristiques_aleatoires:
            porteuses = [c for c in vivantes if nom in c.genes]
            valeurs = [getattr(c, nom) for c in porteuses]
            statistiques.append({
                "Caractéristique": NOMS_CARACTERISTIQUES[nom],
                "Monstres possédant le caractère": len(porteuses),
                "% de la population": round(len(porteuses) / total * 100, 1) if total else 0,
                "Intensité moyenne": round(sum(valeurs) / len(valeurs), 2) if valeurs else None,
                "Minimum observé": round(min(valeurs), 2) if valeurs else None,
                "Maximum observé": round(max(valeurs), 2) if valeurs else None,
            })
        return statistiques

    def obtenir_creature(self, identifiant):
        for creature in self.creatures + self.creatures_mortes:
            if creature.id == identifiant:
                return creature
        return None

    def etape_de_journee(self):
        if self.phase == "jour":
            for creature in self.creatures:
                if not creature.vivant:
                    continue

                aliment_proche = None
                distance_min = 100 ** 2
                for aliment in self.nourriture:
                    dx = aliment["x"] - creature.x
                    dy = aliment["y"] - creature.y
                    d2 = dx * dx + dy * dy
                    if d2 < distance_min:
                        distance_min = d2
                        aliment_proche = aliment

                if aliment_proche is not None:
                    creature.se_diriger_vers(
                        aliment_proche["x"],
                        aliment_proche["y"],
                        ENVIRONNEMENTS[self.environnement]["facteur_vitesse"],
                    )

                aliment_mange = None
                distance_manger = 1.5 ** 2
                for aliment in self.nourriture:
                    dx = aliment["x"] - creature.x
                    dy = aliment["y"] - creature.y
                    d2 = dx * dx + dy * dy
                    if d2 < distance_manger:
                        distance_manger = d2
                        aliment_mange = aliment
                if aliment_mange is not None:
                    creature.manger(aliment_mange["energie"])
                    self.nourriture.remove(aliment_mange)
        else:
            # La nuit : chaque environnement a son propre coût du sommeil.
            for creature in self.creatures:
                if creature.vivant:
                    creature.perdre_energie(ENVIRONNEMENTS[self.environnement]["cout_nuit"])

        self.tick += 1
        if self.phase == "jour" and self.tick >= self.ETAPES_PAR_JOUR:
            self.phase = "nuit"
            self.tick = 0
        elif self.phase == "nuit" and self.tick >= self.ETAPES_PAR_NUIT:
            self.phase = "jour"
            self.tick = 0
            self.jour += 1

            # Les monstres vieillissent une fois par jour.
            for creature in self.creatures:
                if creature.vivant:
                    creature.vieillir()

            # Reproduction au début de chaque nouveau jour.
            self.faire_reproduction()

            # On retire les monstres morts de la liste active.
            # Ils restent dans creatures_mortes pour consulter leur fiche.
            morts_du_jour = [c for c in self.creatures if not c.vivant]
            self.nb_morts += len(morts_du_jour)
            self.creatures_mortes.extend(morts_du_jour)
            self.creatures = [c for c in self.creatures if c.vivant]

            # La nourriture non mangée vieillit et disparaît après 3 cycles.
            for aliment in self.nourriture:
                aliment["age_cycles"] += 1
            self.nourriture = [a for a in self.nourriture if a["age_cycles"] < 3]

            # Nouvelle nourriture pour la journée.
            self.faire_pousser_nourriture()

            # On enregistre les statistiques de la journée.
            self.enregistrer_statistiques_jour()
