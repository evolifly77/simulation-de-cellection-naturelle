# simulation.py
# Ce fichier gère le monde : les journées, la nourriture, la reproduction et les statistiques.

import random
from creature import (
    Creature,
    PLAGES_CARACTERISTIQUES,
    VALEURS_DEFAUT,
    NOMS_CARACTERISTIQUES,
)


class Simulation:
    """Le monde entier avec ses créatures et sa nourriture."""

    # 120 étapes le jour + 120 étapes la nuit = 2 minutes à 1 étape / 0,5 seconde.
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

        if caracteristiques_aleatoires is None:
            caracteristiques_aleatoires = []

        self.caracteristiques_aleatoires = set(caracteristiques_aleatoires)

        self.creatures = []
        self.nourriture = []

        self.nb_morts = 0
        self.nb_naissances = 0

        self.tick = 0
        self.phase = "jour"

        # L'historique : une ligne enregistrée à chaque nouveau jour
        self.historique = []

        # Création des créatures de départ.
        for _ in range(nb_creatures_depart):
            nouvelle_creature = Creature(
                x=random.uniform(0, self.largeur),
                y=random.uniform(0, self.hauteur),
                caracteristiques_aleatoires=self.caracteristiques_aleatoires,
            )
            self.creatures.append(nouvelle_creature)

        # Le multiplicateur est déjà connu : il s'applique dès le départ.
        self.faire_pousser_nourriture()

    def population_actuelle(self):
        """Renvoie le nombre de créatures vivantes."""
        return sum(1 for creature in self.creatures if creature.vivant)

    def faire_pousser_nourriture(self):
        """Fait pousser une quantité de nourriture liée à la population."""
        quantite = round(self.population_actuelle() * self.multiplier_nourriture)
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
        """Les créatures adultes proches peuvent se reproduire."""
        nouveaux_bebes = []
        deja_utilisees = set()

        for creature in self.creatures:
            if creature in deja_utilisees:
                continue
            if not creature.peut_se_reproduire(self.jour):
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

            # Les parents dépensent chacun 25 points d'énergie.
            creature.perdre_energie(25)
            partenaire.perdre_energie(25)

            creature.dernier_jour_reproduction = self.jour
            partenaire.dernier_jour_reproduction = self.jour
            deja_utilisees.add(creature)
            deja_utilisees.add(partenaire)

            nombre_bebes = random.randint(1, 3)

            for _ in range(nombre_bebes):
                bebe = Creature(
                    x=(creature.x + partenaire.x) / 2 + random.uniform(-2, 2),
                    y=(creature.y + partenaire.y) / 2 + random.uniform(-2, 2),
                )

                # Hérédité : moyenne des deux parents.
                # Une petite variation de ±10 % est appliquée uniquement
                # aux caractéristiques activées au départ du monde.
                for nom in ("vitesse", "energie_max", "esperance_vie", "taille", "energie_depart"):
                    valeur_parentale = (getattr(creature, nom) + getattr(partenaire, nom)) / 2

                    if nom in self.caracteristiques_aleatoires:
                        valeur_parentale *= random.uniform(0.9, 1.1)

                    if nom == "esperance_vie":
                        valeur_parentale = max(1, round(valeur_parentale))

                    setattr(bebe, nom, valeur_parentale)

                # L'énergie de départ ne peut pas dépasser l'énergie maximale.
                bebe.energie_depart = min(bebe.energie_depart, bebe.energie_max)
                bebe.energie = bebe.energie_depart
                bebe.caracteristiques_aleatoires = set(self.caracteristiques_aleatoires)

                # Un nouveau-né ne peut pas se reproduire immédiatement.
                bebe.dernier_jour_reproduction = self.jour
                nouveaux_bebes.append(bebe)

        self.creatures.extend(nouveaux_bebes)
        self.nb_naissances += len(nouveaux_bebes)

    def statistiques_genetiques(self):
        """
        Statistiques des créatures vivantes.
        'Avec variation' = valeur différente de la valeur normale par défaut.
        """
        vivantes = [creature for creature in self.creatures if creature.vivant]
        total = len(vivantes)
        statistiques = []

        for nom, valeur_defaut in VALEURS_DEFAUT.items():
            if nom not in self.caracteristiques_aleatoires:
                continue

            valeurs = [getattr(creature, nom) for creature in vivantes]

            if not valeurs:
                statistiques.append({
                    "Caractéristique": NOMS_CARACTERISTIQUES[nom],
                    "Monstres avec variation": 0,
                    "% avec variation": 0.0,
                    "Moyenne": None,
                    "Minimum": None,
                    "Maximum": None,
                })
                continue

            if nom == "esperance_vie":
                avec_variation = [v for v in valeurs if int(round(v)) != int(valeur_defaut)]
            else:
                avec_variation = [v for v in valeurs if abs(v - valeur_defaut) > 0.0001]

            statistiques.append({
                "Caractéristique": NOMS_CARACTERISTIQUES[nom],
                "Monstres avec variation": len(avec_variation),
                "% avec variation": round((len(avec_variation) / total) * 100, 1),
                "Moyenne": round(sum(valeurs) / len(valeurs), 2),
                "Minimum": round(min(valeurs), 2),
                "Maximum": round(max(valeurs), 2),
            })

        return statistiques

    def enregistrer_historique(self):
        """Enregistre un résumé du monde pour ce jour."""
        vivantes = [creature for creature in self.creatures if creature.vivant]
        ligne = {"Jour": self.jour, "Population": len(vivantes)}

        for nom in self.caracteristiques_aleatoires:
            valeurs = [getattr(creature, nom) for creature in vivantes]
            if valeurs:
                ligne["Moyenne " + NOMS_CARACTERISTIQUES[nom]] = round(sum(valeurs) / len(valeurs), 2)

        self.historique.append(ligne)

    def etape_de_journee(self):
        """Fait avancer le monde d'une petite étape."""

        if self.phase == "jour":
            # Chaque créature cherche la nourriture la plus proche.
            for creature in self.creatures:
                if not creature.vivant:
                    continue

                nourriture_la_plus_proche = None
                distance_min_carree = 100.0 ** 2

                # On compare les distances au carré : cela évite beaucoup de racines carrées.
                for aliment in self.nourriture:
                    dx = aliment["x"] - creature.x
                    dy = aliment["y"] - creature.y
                    distance_carree = dx * dx + dy * dy

                    if distance_carree < distance_min_carree:
                        distance_min_carree = distance_carree
                        nourriture_la_plus_proche = aliment

                # Si aucune nourriture n'est trouvée, la créature reste immobile.
                if nourriture_la_plus_proche is not None:
                    creature.se_diriger_vers(
                        nourriture_la_plus_proche["x"],
                        nourriture_la_plus_proche["y"],
                    )

                if not creature.vivant:
                    continue

                # Recherche de nourriture à portée de consommation.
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
            # La nuit : les créatures dorment.
            for creature in self.creatures:
                if creature.vivant:
                    creature.perdre_energie(0.05)

        # Horloge du cycle jour/nuit.
        self.tick += 1

        if self.phase == "jour" and self.tick >= self.ETAPES_PAR_JOUR:
            self.phase = "nuit"
            self.tick = 0

        elif self.phase == "nuit" and self.tick >= self.ETAPES_PAR_NUIT:
            self.phase = "jour"
            self.tick = 0
            self.jour += 1

            # Les créatures vieillissent une fois par jour.
            for creature in self.creatures:
                if creature.vivant:
                    creature.vieillir()

            # Reproduction au début de chaque nouveau jour.
            self.faire_reproduction()

            # La nourriture vieillit une fois par nuit.
            nourriture_fraiche = []
            for aliment in self.nourriture:
                aliment["age_cycles"] += 1
                if aliment["age_cycles"] < 3:
                    nourriture_fraiche.append(aliment)
            self.nourriture = nourriture_fraiche

            self.faire_pousser_nourriture()

            # On enregistre le résumé de ce jour dans l'historique.
            self.enregistrer_historique()

        # Retirer les morts et mettre à jour le compteur.
        creatures_encore_vivantes = []
        for creature in self.creatures:
            if creature.vivant:
                creatures_encore_vivantes.append(creature)
            else:
                self.nb_morts += 1

        self.creatures = creatures_encore_vivantes
