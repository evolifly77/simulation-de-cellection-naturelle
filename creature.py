# creature.py
# Ce fichier décrit une créature : ses caractéristiques, son sexe et ses origines génétiques.

import random

VALEURS_DEFAUT = {
    "vitesse": 1.0,
    "energie_max": 100.0,
    "esperance_vie": 15,
    "taille": 1.0,
    "energie_depart": 100.0,
}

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

# Probabilité qu'un monstre du début du monde possède chaque caractère activé.
# Tu peux modifier ces valeurs : 0.40 = 40 %.
PROBABILITES_CARACTERISTIQUES = {
    "vitesse": 0.40,
    "energie_max": 0.40,
    "esperance_vie": 0.40,
    "taille": 0.40,
    "energie_depart": 0.40,
}


class Creature:
    """Une créature qui vit dans le monde."""

    def __init__(self, x, y, caracteristiques_aleatoires=None, identifiant=None, sexe=None):
        self.id = identifiant
        self.x = x
        self.y = y
        self.sexe = sexe or random.choice(["Mâle", "Femelle"])
        self.mere_id = None
        self.pere_id = None

        self.caracteristiques_aleatoires = set(caracteristiques_aleatoires or [])
        self.genes = set()
        self.origine_caracteristiques = {}
        self.mutations = set()

        for nom, valeur in VALEURS_DEFAUT.items():
            setattr(self, nom, valeur)

        # Chaque caractère activé a sa propre chance d'apparaître.
        for nom in self.caracteristiques_aleatoires:
            if nom not in PLAGES_CARACTERISTIQUES:
                continue
            probabilite = PROBABILITES_CARACTERISTIQUES.get(nom, 0.40)
            if random.random() < probabilite:
                minimum, maximum = PLAGES_CARACTERISTIQUES[nom]
                if nom == "esperance_vie":
                    valeur = random.randint(int(minimum), int(maximum))
                else:
                    valeur = random.uniform(minimum, maximum)
                setattr(self, nom, valeur)
                self.genes.add(nom)
                self.origine_caracteristiques[nom] = "Aléatoire (population de départ)"
            else:
                self.origine_caracteristiques[nom] = "Caractère non hérité / absent"

        self.energie_depart = min(self.energie_depart, self.energie_max)
        self.energie = self.energie_depart
        self.age = 0
        self.dernier_jour_reproduction = -2
        self.vivant = True

    def vieillir(self):
        self.age += 1
        if self.age >= self.esperance_vie:
            self.vivant = False

    def perdre_energie(self, montant):
        self.energie = max(0, self.energie - montant)
        if self.energie <= 0:
            self.vivant = False

    def manger(self, energie_nourriture):
        self.energie = min(self.energie + energie_nourriture, self.energie_max)

    def se_diriger_vers(self, cible_x, cible_y, facteur=1.0):
        """La créature avance vers un point précis, avec une vitesse ajustée."""
        distance_x = cible_x - self.x
        distance_y = cible_y - self.y
        distance = (distance_x ** 2 + distance_y ** 2) ** 0.5

        if distance > 0:
            vitesse_actuelle = self.vitesse * facteur
            distance_parcourue = min(vitesse_actuelle, distance)
            self.x += (distance_x / distance) * distance_parcourue
            self.y += (distance_y / distance) * distance_parcourue

        # Se déplacer coûte de l'énergie : plus rapide = plus coûteux
        self.perdre_energie(0.05 * self.vitesse * facteur)

    def peut_se_reproduire(self, jour_actuel):
        return (
            self.vivant
            and self.age >= 5
            and self.energie >= 25
            and (jour_actuel - self.dernier_jour_reproduction) >= 2
        )
