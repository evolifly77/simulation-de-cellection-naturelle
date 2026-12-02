# simulation.py
# Ce fichier gère le monde : les journées, la nourriture et la liste des créatures.

import random
from creature import Creature


class Simulation:
    """Le monde entier avec ses créatures et sa nourriture."""
    # Le cycle jour/nuit : 120 étapes le jour + 120 la nuit = 2 minutes
    ETAPES_PAR_JOUR = 120
    ETAPES_PAR_NUIT = 120
    def __init__(self, nb_creatures_depart=20, largeur=100, hauteur=100, multiplier_nourriture=1.0):
        # La carte est un carré qui va de 0 à "largeur" et de 0 à "hauteur"
        self.largeur = largeur
        self.hauteur = hauteur
        self.multiplier_nourriture = multiplier_nourriture
        self.jour = 0
        # Tout le reste de ton initialisation...
        # Listes du monde
        self.creatures = []
        self.nourriture = []  

        # Compteurs pour les statistiques
        self.nb_morts = 0
        self.nb_naissances = 0
        # L'horloge du cycle jour/nuit
        self.tick = 0        # position dans la phase en cours
        self.phase = "jour"  # "jour" ou "nuit"
        # On crée les créatures du départ à des positions au hasard
        for i in range(nb_creatures_depart):
            nouvelle_creature = Creature(
                x=random.uniform(0, self.largeur),
                y=random.uniform(0, self.hauteur)
            )
            self.creatures.append(nouvelle_creature)

        # De la nourriture existe dès le début de la simulation
        self.faire_pousser_nourriture()
            
    def population_actuelle(self):
        return len([creature for creature in self.creatures if creature.vivant])
    

    def faire_pousser_nourriture(self):
        """Fait pousser la quantité de nourriture nécessaire aux créatures."""
        # La quantité de base : assez pour nourrir toutes les créatures vivantes
        quantite = round(self.population_actuelle() * self.multiplier_nourriture)
        if quantite < 1:
            quantite = 1  # il faut toujours un minimum de nourriture

        for i in range(quantite):
            self.nourriture.append({
                "x": random.uniform(0, self.largeur),
                "y": random.uniform(0, self.hauteur),
                "energie": 15,
                "age_cycles": 0  # nombre de cycles jour/nuit vécus par cet aliment
            })

    def est_la_nuit(self):
        """Renvoie True si on est la nuit."""
        return self.phase == "nuit"

        def faire_reproduction(self):
        """Fait se reproduire les créatures proches et en pleine forme."""
        nouveaux_bebes = []
        deja_utilisees = []  # les créatures qui se reproduisent à ce tour

        for creature in self.creatures:
            if not creature.peut_se_reproduire(self.jour):
                continue
            if creature in deja_utilisees:
                continue

            # On cherche un partenaire à moins de 1.5 unité
            partenaire = None
            distance_min = 1.5
            for autre in self.creatures:
                if autre is creature or not autre.peut_se_reproduire(self.jour):
                    continue
                if autre in deja_utilisees:
                    continue
                distance = ((autre.x - creature.x) ** 2 + (autre.y - creature.y) ** 2) ** 0.5
                if distance < distance_min:
                    distance_min = distance
                    partenaire = autre

            if partenaire is None:
                continue  # pas de partenaire à côté, on passe

            # Les deux parents paient le coût de la reproduction
            creature.perdre_energie(25)
            partenaire.perdre_energie(25)
            creature.dernier_jour_reproduction = self.jour
            partenaire.dernier_jour_reproduction = self.jour
            deja_utilisees.append(creature)
            deja_utilisees.append(partenaire)

            # Entre 1 et 3 bébés naissent près des parents
            nombre_bebes = random.randint(1, 3)
            for i in range(nombre_bebes):
                bebe = Creature(
                    x=creature.x + random.uniform(-2, 2),
                    y=creature.y + random.uniform(-2, 2)
                )
                # Hérédité : le bébé prend la moyenne des parents, avec ±10 % d'aléatoire
                bebe.vitesse = (creature.vitesse + partenaire.vitesse) / 2 * random.uniform(0.9, 1.1)
                bebe.energie_max = (creature.energie_max + partenaire.energie_max) / 2 * random.uniform(0.9, 1.1)
                bebe.energie = bebe.energie_max / 2
                bebe.esperance_vie = (creature.esperance_vie + partenaire.esperance_vie) / 2 * random.uniform(0.9, 1.1)
                bebe.taille = (creature.taille + partenaire.taille) / 2 * random.uniform(0.9, 1.1)
                nouveaux_bebes.append(bebe)

        # On ajoute les bébés au monde et on compte les naissances
        for bebe in nouveaux_bebes:
            self.creatures.append(bebe)
        self.nb_naissances = self.nb_naissances + len(nouveaux_bebes)

    def etape_de_journee(self):
        """Fait avancer le monde d'une petite étape."""

        if self.phase == "jour":
            # ☀️ LE JOUR : les créatures bougent et cherchent à manger
            for creature in self.creatures:
                if not creature.vivant:
                    continue

                # Elle cherche la nourriture la plus proche
                nourriture_la_plus_proche = None
                distance_min = 100.0

                for aliment in self.nourriture:
                    distance_x = aliment["x"] - creature.x
                    distance_y = aliment["y"] - creature.y
                    distance = (distance_x ** 2 + distance_y ** 2) ** 0.5

                    if distance < distance_min:
                        distance_min = distance
                        nourriture_la_plus_proche = aliment

                # Elle va vers la nourriture ou se déplace au hasard
                if nourriture_la_plus_proche is not None:
                    creature.se_diriger_vers(
                        nourriture_la_plus_proche["x"],
                        nourriture_la_plus_proche["y"]
                    )
                    
                # Si elle meurt pendant son déplacement, elle ne mange pas
                if not creature.vivant:
                    continue

                # Elle cherche de la nourriture à manger
                nourriture_mangee = None
                distance_pour_manger = 1.5

                for aliment in self.nourriture:
                    distance_x = aliment["x"] - creature.x
                    distance_y = aliment["y"] - creature.y
                    distance = (distance_x ** 2 + distance_y ** 2) ** 0.5

                    if distance < distance_pour_manger:
                        distance_pour_manger = distance
                        nourriture_mangee = aliment

                if nourriture_mangee is not None:
                    creature.manger(nourriture_mangee["energie"])
                    self.nourriture.remove(nourriture_mangee)

        else:
            # 🌙 LA NUIT : les créatures dorment
            for creature in self.creatures:
                if creature.vivant:
                    creature.perdre_energie(0.2)

        # On fait avancer l'horloge
        self.tick += 1

        if self.phase == "jour" and self.tick >= self.ETAPES_PAR_JOUR:
            # Le jour se termine, la nuit arrive
            self.phase = "nuit"
            self.tick = 0

        elif self.phase == "nuit" and self.tick >= self.ETAPES_PAR_NUIT:
            # La nuit se termine : nouvelle journée !
            self.phase = "jour"
            self.tick = 0
            self.jour += 1

            # Les créatures vieillissent une fois par jour
            for creature in self.creatures:
                if creature.vivant:
                    creature.vieillir()
            # La reproduction a lieu au début de chaque nouveau jour
            self.faire_reproduction()

            # La nourriture vieillit une fois par nuit
            nourriture_fraiche = []

            for aliment in self.nourriture:
                aliment["age_cycles"] += 1

                if aliment["age_cycles"] < 3:
                    nourriture_fraiche.append(aliment)

            self.nourriture = nourriture_fraiche

            # Nouvelle nourriture au début du jour
            self.faire_pousser_nourriture()

        # On enlève les créatures mortes et on compte les décès
        creatures_encore_vivantes = []

        for creature in self.creatures:
            if creature.vivant:
                creatures_encore_vivantes.append(creature)
            else:
                self.nb_morts += 1

        self.creatures = creatures_encore_vivantes
