# creature.py
# Ce fichier décrit une créature : ses caractéristiques et ses actions.

import random


# Valeurs normales utilisées lorsque la caractéristique n'est pas activée.
VALEURS_DEFAUT = {
    "vitesse": 1.0,
    "energie_max": 100.0,
    "esperance_vie": 15,
    "taille": 1.0,
    "energie_depart": 100.0,
}

# Plages utilisées pour les créatures du début du monde.
# Tu peux modifier les minimums et maximums directement ici.
PLAGES_CARACTERISTIQUES = {
    "vitesse": (0.5, 2.5),
    "energie_max": (50.0, 200.0),
    "esperance_vie": (10, 50),
    "taille": (0.5, 2.0),
    "energie_depart": (20.0, 100.0),
}

NOMS_CARACTERISTIQUES = {
    "vitesse": "Vitesse",
    "energie_max": "Énergie maximale",
    "esperance_vie": "Espérance de vie",
    "taille": "Taille",
    "energie_depart": "Énergie de départ",
}


class Creature:
    """Une créature qui vit dans le monde."""

    def __init__(self, x, y, caracteristiques_aleatoires=None):
        self.x = x
        self.y = y

        if caracteristiques_aleatoires is None:
            caracteristiques_aleatoires = set()

        self.caracteristiques_aleatoires = set(caracteristiques_aleatoires)

        # Valeurs normales par défaut.
        self.vitesse = VALEURS_DEFAUT["vitesse"]
        self.energie_max = VALEURS_DEFAUT["energie_max"]
        self.esperance_vie = VALEURS_DEFAUT["esperance_vie"]
        self.taille = VALEURS_DEFAUT["taille"]
        self.energie_depart = VALEURS_DEFAUT["energie_depart"]

        # Les caractéristiques cochées reçoivent une valeur aléatoire.
        for nom in self.caracteristiques_aleatoires:
            if nom not in PLAGES_CARACTERISTIQUES:
                continue

            minimum, maximum = PLAGES_CARACTERISTIQUES[nom]

            if nom == "esperance_vie":
                valeur = random.randint(int(minimum), int(maximum))
            else:
                valeur = random.uniform(minimum, maximum)

            setattr(self, nom, valeur)

        # L'énergie de départ ne peut pas dépasser la réserve maximale.
        self.energie_depart = min(self.energie_depart, self.energie_max)
        self.energie = self.energie_depart

        self.age = 0
        self.dernier_jour_reproduction = -2
        self.vivant = True

    def vieillir(self):
        """Fait vieillir la créature d'un jour."""
        self.age += 1
        if self.age >= self.esperance_vie:
            self.vivant = False

    def perdre_energie(self, montant):
        """Fait perdre de l'énergie à la créature."""
        self.energie -= montant
        if self.energie <= 0:
            self.energie = 0
            self.vivant = False

    def manger(self, energie_nourriture):
        """La créature mange et récupère de l'énergie."""
        self.energie = min(self.energie + energie_nourriture, self.energie_max)

    def bouger(self):
        """Déplacement aléatoire, conservé pour une utilisation future."""
        pas_x = random.uniform(-self.vitesse, self.vitesse)
        pas_y = random.uniform(-self.vitesse, self.vitesse)
        self.x += pas_x
        self.y += pas_y
        self.perdre_energie(0.1 * self.vitesse)

    def se_diriger_vers(self, cible_x, cible_y):
        """La créature avance vers un point précis."""
        distance_x = cible_x - self.x
        distance_y = cible_y - self.y
        distance = (distance_x ** 2 + distance_y ** 2) ** 0.5

        if distance > 0:
            distance_parcourue = min(self.vitesse, distance)
            self.x += (distance_x / distance) * distance_parcourue
            self.y += (distance_y / distance) * distance_parcourue

    def peut_se_reproduire(self, jour_actuel):
        """Une créature adulte, vivante et en forme peut se reproduire."""
        assez_energie = self.energie >= 50
        adulte = self.age >= 5
        repos_ok = (jour_actuel - self.dernier_jour_reproduction) >= 2
        return self.vivant and adulte and assez_energie and repos_ok
