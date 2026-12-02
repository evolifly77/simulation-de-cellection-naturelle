# simulation.py
# Ce fichier gère le monde : journées, nourriture, reproduction et statistiques.

import random
from creature import (
    Creature,
    PLAGES_CARACTERISTIQUES,
    VALEURS_DEFAUT,
    NOMS_CARACTERISTIQUES,
)


class Simulation:
    """Le monde entier avec ses créatures et sa nourriture."""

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
        self.jour = 0

        self.caracteristiques_aleatoires = set(caracteristiques_aleatoires or [])
        self.creatures = []
        self.nourriture = []

        self.nb_morts = 0
        self.nb_naissances = 0
        self.tick = 0
        self.phase = "jour"

        for _ in range(nb_creatures_depart):
            self.creatures.append(
                Creature(
                    x=random.uniform(0, self.largeur),
                    y=random.uniform(0, self.hauteur),
                    caracteristiques_aleatoires=self.caracteristiques_aleatoires,
                )
            )

        self.faire_pousser_nourriture()

    def population_actuelle(self):
        return sum(1 for creature in self.creatures if creature.vivant)

    def faire_pousser_nourriture(self):
        quantite = max(1, round(self.population_actuelle() * self.multiplier_nourriture))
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

        for creature in self.creatures:
            if creature in deja_utilisees or not creature.peut_se_reproduire(self.jour):
                continue

            partenaire = None
            distance_min_carree = 1.5 ** 2

            for autre in self.creatures:
                if autre is creature or autre in deja_utilisees:
                    continue
                if not autre.peut_se_reproduire(self.jour):
                    continue

                dx = autre.x - creature.x
                dy = autre.y - creature.y
                distance_carree = dx * dx + dy * dy

                if distance_carree < distance_min_carree:
                    distance_min_carree = distance_carree
                    partenaire = autre

            if partenaire is None:
                continue

            creature.perdre_energie(25)
            partenaire.perdre_energie(25)
            creature.dernier_jour_reproduction = self.jour
            partenaire.dernier_jour_reproduction = self.jour
            deja_utilisees.add(creature)
            deja_utilisees.add(partenaire)

            for _ in range(random.randint(1, 3)):
                bebe = Creature(
                    x=(creature.x + partenaire.x) / 2 + random.uniform(-2, 2),
                    y=(creature.y + partenaire.y) / 2 + random.uniform(-2, 2),
                )

                # Hérédité simplifiée :
                # - deux parents avec le caractère : le bébé l'hérite ;
                # - un seul parent avec le caractère : 1 chance sur 2 ;
                # - aucun parent : le bébé ne l'a pas.
                for nom in self.caracteristiques_aleatoires:
                    parent1_a_le_gene = nom in creature.genes
                    parent2_a_le_gene = nom in partenaire.genes

                    if parent1_a_le_gene and parent2_a_le_gene:
                        bebe_a_le_gene = True
                    elif parent1_a_le_gene or parent2_a_le_gene:
                        bebe_a_le_gene = random.random() < 0.5
                    else:
                        bebe_a_le_gene = False

                    if bebe_a_le_gene:
                        bebe.genes.add(nom)

                        if parent1_a_le_gene and parent2_a_le_gene:
                            valeur = (getattr(creature, nom) + getattr(partenaire, nom)) / 2
                        elif parent1_a_le_gene:
                            valeur = getattr(creature, nom)
                        else:
                            valeur = getattr(partenaire, nom)

                        # Petite mutation de ±10 %.
                        valeur *= random.uniform(0.9, 1.1)

                        minimum, maximum = PLAGES_CARACTERISTIQUES[nom]
                        valeur = max(minimum, min(maximum, valeur))

                        if nom == "esperance_vie":
                            valeur = max(1, round(valeur))

                        setattr(bebe, nom, valeur)

                bebe.caracteristiques_disponibles = set(self.caracteristiques_aleatoires)
                bebe.energie_depart = min(bebe.energie_depart, bebe.energie_max)
                bebe.energie = bebe.energie_depart
                bebe.dernier_jour_reproduction = self.jour
                nouveaux_bebes.append(bebe)

        self.creatures.extend(nouveaux_bebes)
        self.nb_naissances += len(nouveaux_bebes)

    def statistiques_genetiques(self):
        """Calcule les statistiques uniquement parmi les créatures vivantes."""
        vivantes = [creature for creature in self.creatures if creature.vivant]
        total = len(vivantes)
        statistiques = []

        for nom in self.caracteristiques_aleatoires:
            porteuses = [creature for creature in vivantes if nom in creature.genes]
            valeurs = [getattr(creature, nom) for creature in porteuses]

            if valeurs:
                moyenne = round(sum(valeurs) / len(valeurs), 2)
                minimum = round(min(valeurs), 2)
                maximum = round(max(valeurs), 2)
            else:
                moyenne = minimum = maximum = None

            statistiques.append({
                "Caractéristique": NOMS_CARACTERISTIQUES[nom],
                "Monstres possédant le caractère": len(porteuses),
                "% de la population": round(len(porteuses) / total * 100, 1) if total else 0,
                "Intensité moyenne": moyenne,
                "Minimum": minimum,
                "Maximum": maximum,
            })

        return statistiques

    def etape_de_journee(self):
        if self.phase == "jour":
            for creature in self.creatures:
                if not creature.vivant:
                    continue

                nourriture_la_plus_proche = None
                distance_min_carree = 100.0 ** 2

                for aliment in self.nourriture:
                    dx = aliment["x"] - creature.x
                    dy = aliment["y"] - creature.y
                    distance_carree = dx * dx + dy * dy

                    if distance_carree < distance_min_carree:
                        distance_min_carree = distance_carree
                        nourriture_la_plus_proche = aliment

                if nourriture_la_plus_proche is not None:
                    creature.se_diriger_vers(
                        nourriture_la_plus_proche["x"],
                        nourriture_la_plus_proche["y"],
                    )

                if not creature.vivant:
                    continue

                nourriture_mangee = None
                distance_pour_manger_carree = 1.5 ** 2

                for aliment in self.nourriture:
                    dx = aliment["x"] - creature.x
                    dy = aliment["y"] - creature.y
                    distance_carree = dx * dx + dy * dy

                    if distance_carree < distance_pour_manger_carree:
                        distance_pour_manger_carree = distance_carree
                        nourriture_mangee = aliment

                if nourriture_mangee is not None:
                    creature.manger(nourriture_mangee["energie"])
                    self.nourriture.remove(nourriture_mangee)

        else:
            for creature in self.creatures:
                if creature.vivant:
                    creature.perdre_energie(0.2)

        self.tick += 1

        if self.phase == "jour" and self.tick >= self.ETAPES_PAR_JOUR:
            self.phase = "nuit"
            self.tick = 0

        elif self.phase == "nuit" and self.tick >= self.ETAPES_PAR_NUIT:
            self.phase = "jour"
            self.tick = 0
            self.jour += 1

            for creature in self.creatures:
                if creature.vivant:
                    creature.vieillir()

            self.faire_reproduction()

            nourriture_fraiche = []
            for aliment in self.nourriture:
                aliment["age_cycles"] += 1
                if aliment["age_cycles"] < 3:
                    nourriture_fraiche.append(aliment)
            self.nourriture = nourriture_fraiche

            self.faire_pousser_nourriture()

        creatures_encore_vivantes = []
        for creature in self.creatures:
            if creature.vivant:
                creatures_encore_vivantes.append(creature)
            else:
                self.nb_morts += 1

        self.creatures = creatures_encore_vivantes
