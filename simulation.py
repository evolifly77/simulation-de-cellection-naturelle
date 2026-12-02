# simulation.py
# Ce fichier gère le monde : les journées, la nourriture et la liste des créatures.

import random
from creature import Creature


class Simulation:
    """Le monde entier avec ses créatures et sa nourriture."""

    def __init__(self, nb_creatures_depart=20, largeur=100, hauteur=100, nourriture_par_jour=25):
        # La carte est un carré qui va de 0 à "largeur" et de 0 à "hauteur"
        self.largeur = largeur
        self.hauteur = hauteur
        self.nourriture_par_jour = nourriture_par_jour
        self.jour = 0
  # Tout le reste de ton initialisation...
  # Listes du monde
        self.creatures = []
        self.nourriture = []  

        # Compteurs pour les statistiques
        self.nb_morts = 0
        self.nb_naissances = 0
      
        # On crée les créatures du départ à des positions au hasard
        for i in range(nb_creatures_depart):
            nouvelle_creature = Creature(
                x=random.uniform(0, self.largeur),
                y=random.uniform(0, self.hauteur)
            )
            self.creatures.append(nouvelle_creature)
    def population_actuelle(self):
        return len([creature for creature in self.creatures if creature.vivant])
    

    def faire_pousser_nourriture(self):
        """Chaque jour, de la nouvelle nourriture apparaît au hasard."""
        for i in range(self.nourriture_par_jour):
            self.nourriture.append({
                "x": random.uniform(0, self.largeur),
                "y": random.uniform(0, self.hauteur),
                "energie": 30  # l'énergie donnée par un aliment
            })

    def passer_un_jour(self):
        """Fait avancer le monde d'une journée complète."""
        self.jour = self.jour + 1

        # 1. De la nourriture pousse
        self.faire_pousser_nourriture()

        # 2. Chaque créature vit sa journée
        for creature in self.creatures:
            if not creature.vivant:
                continue  # on ignore les créatures déjà mortes

            creature.vieillir()

            # Si la créature meurt de vieillesse, elle ne continue pas sa journée
            if not creature.vivant:
                continue

            # Elle cherche la nourriture la plus proche de sa position
            nourriture_la_plus_proche = None
            distance_min = 15.0  # distance à laquelle elle peut la repérer
            for aliment in self.nourriture:
                distance_x = aliment["x"] - creature.x
                distance_y = aliment["y"] - creature.y
                distance = (distance_x ** 2 + distance_y ** 2) ** 0.5
                if distance < distance_min:
                    distance_min = distance
                    nourriture_la_plus_proche = aliment

            # Si elle a repéré de la nourriture, elle va vers elle
            # Sinon, elle se déplace au hasard comme avant
            if nourriture_la_plus_proche is not None:
                creature.se_diriger_vers(nourriture_la_plus_proche["x"], nourriture_la_plus_proche["y"])
            else:
                creature.bouger()

            # Si elle n'a plus d'énergie, elle ne peut plus manger
            if not creature.vivant:
                continue

            # 3. Elle cherche la nourriture la plus proche
            nourriture_mangee = None
            distance_min = 3.0  # distance à laquelle elle peut voir/manger
            for aliment in self.nourriture:
                distance_x = aliment["x"] - creature.x
                distance_y = aliment["y"] - creature.y
                distance = (distance_x ** 2 + distance_y ** 2) ** 0.5
                if distance < distance_min:
                    distance_min = distance
                    nourriture_mangee = aliment

            # 4. Si elle a trouvé, elle mange
            if nourriture_mangee is not None:
                creature.manger(nourriture_mangee["energie"])
                self.nourriture.remove(nourriture_mangee)

        # 5. On enlève les créatures mortes et on compte les décès
        creatures_encore_vivantes = []

        for creature in self.creatures:
            if creature.vivant:
                creatures_encore_vivantes.append(creature)
            else:
                self.nb_morts += 1

        self.creatures = creatures_encore_vivantes
